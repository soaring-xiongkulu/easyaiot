"""抓拍带宽标定脚本（报告9 第 3.4 节）。

用对象存储里真实的抓拍图统计"单张字节/分辨率分布"，再按单盒业务承载 10Mbps 预算
重算各配置档位（路数 × 间隔 × 画质），输出实测与估算对比及建议档位。

典型用法（在 video-service 容器内执行，需能访问对象存储）：

    python tools/snap_bandwidth_calibrate.py
    python tools/snap_bandwidth_calibrate.py --prefix snap-event/ --sample 300 --probe 80
    python tools/snap_bandwidth_calibrate.py --bucket snap-space-36 --prefix "" --markdown

说明：
- 只统计对象大小（HEAD 级）再抽样下载少量对象读取宽高，不会遍历整桶；
- 分辨率分档：>=1600 像素记 1080p 档，1000~1599 记 720p 档，其余记 640p 档；
- 某档样本不足时会在结论里显式提示，不会用少样本硬算。
"""
from __future__ import annotations

import argparse
import os
import sys
from datetime import datetime
from typing import Dict, List, Optional, Tuple


DEFAULT_PREFIXES = ['snap-full/', 'snap-event/', 'snap-sample/']
REPORT_DEFAULT_BYTES = {'1080p': 250 * 1024, '720p': 90 * 1024, '640p': 60 * 1024}
CLASS_ORDER = ['1080p', '720p', '640p', '未探测']

# 报告 3.4 的配置档位：(路数, 采集间隔秒, 画质档位)
CONFIG_ROWS = [
    (1, 10, '1080p'),
    (1, 5, '1080p'),
    (1, 5, '720p'),
    (2, 5, '720p'),
    (4, 10, '1080p'),
    (4, 10, '720p'),
    (4, 10, '640p'),
    (4, 5, '720p'),
    (4, 5, '640p'),
]


def build_client():
    """与 snap_package_service.minio_client 保持一致的环境变量口径。"""
    from minio import Minio

    endpoint = (os.getenv('MINIO_UPLOAD_ENDPOINT') or os.getenv('MINIO_ENDPOINT') or 'localhost:9000').strip()
    for prefix in ('http://', 'https://'):
        if endpoint.startswith(prefix):
            endpoint = endpoint[len(prefix):]
    endpoint = endpoint.rstrip('/')
    secure = (os.getenv('MINIO_UPLOAD_SECURE') or os.getenv('MINIO_SECURE') or 'false').lower() == 'true'
    return Minio(
        endpoint,
        access_key=os.getenv('MINIO_ACCESS_KEY', 'minioadmin'),
        secret_key=os.getenv('MINIO_SECRET_KEY', ''),
        secure=secure,
    )


def classify(width: Optional[int]) -> str:
    if not width:
        return '未探测'
    if width >= 1600:
        return '1080p'
    if width >= 1000:
        return '720p'
    return '640p'


def percentile(values: List[int], ratio: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    pos = min(len(ordered) - 1, max(0, int(round(ratio * (len(ordered) - 1)))))
    return float(ordered[pos])


def collect(client, bucket: str, prefix: str, sample: int) -> List[Dict]:
    """列出对象并保留 size；采样上限避免大桶全量遍历。"""
    items: List[Dict] = []
    try:
        for obj in client.list_objects(bucket, prefix=prefix or None, recursive=True):
            if not (obj.object_name or '').lower().endswith(('.jpg', '.jpeg', '.png')):
                continue
            items.append({
                'bucket': bucket,
                'key': obj.object_name,
                'size': int(obj.size or 0),
                'width': None,
                'height': None,
            })
            if sample and len(items) >= sample:
                break
    except Exception as e:  # 桶不存在/权限不足不应中断整体标定
        print('[WARN] 列举失败 bucket=%s prefix=%s err=%s' % (bucket, prefix, e), file=sys.stderr)
    return items


def probe_dims(client, item: Dict, max_bytes: int = 4 * 1024 * 1024) -> None:
    """下载前若干字节解码宽高；失败则保持 None（归入未探测）。"""
    try:
        import cv2
        import numpy as np

        resp = client.get_object(item['bucket'], item['key'])
        try:
            data = resp.read(max_bytes)
        finally:
            resp.close()
            resp.release_conn()
        if not data:
            return
        img = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
        if img is not None and img.size:
            item['width'] = int(img.shape[1])
            item['height'] = int(img.shape[0])
    except Exception:
        return


def bucket_stats(items: List[Dict]) -> Dict[str, Dict]:
    stats: Dict[str, Dict] = {}
    for name in CLASS_ORDER:
        if name == '未探测':
            group = [it for it in items if it['width'] is None]
        else:
            group = [it for it in items if it['width'] is not None and classify(it['width']) == name]
        sizes = [it['size'] for it in group]
        if not sizes:
            continue
        widths = sorted(it['width'] for it in group if it['width'])
        st = {
            'count': len(sizes),
            'mean': sum(sizes) / len(sizes),
            'p50': percentile(sizes, 0.5),
            'p95': percentile(sizes, 0.95),
            'width_min': widths[0] if widths else 0,
            'width_max': widths[-1] if widths else 0,
        }
        stats[name] = st
    return stats


def bandwidth_rows(usable_bytes_per_day: float, window_sec: int,
                   measured: Dict[str, Dict]) -> List[Dict]:
    rows = []
    for streams, interval, grade in CONFIG_ROWS:
        if grade in measured and measured[grade]['count'] >= 5:
            per_image = measured[grade]['mean']
            per_image_p95 = measured[grade]['p95']
            source = '实测'
        else:
            per_image = float(REPORT_DEFAULT_BYTES[grade])
            per_image_p95 = per_image
            source = '估算*'
        frames_per_day = 86400.0 / interval
        daily = frames_per_day * streams * per_image
        daily_p95 = frames_per_day * streams * per_image_p95
        pct = daily / usable_bytes_per_day * 100 if usable_bytes_per_day else 0.0
        pct_p95 = daily_p95 / usable_bytes_per_day * 100 if usable_bytes_per_day else 0.0
        per_stream_pkg = window_sec / interval * per_image
        upload_min = per_stream_pkg * 8 / 700000.0 / 60
        # 判定用 P95 保守口径：均值达标但尾部超支同样算警告/拒绝
        worst_pct = max(pct, pct_p95)
        if worst_pct > 90:
            verdict = '拒绝（超预算）'
        elif worst_pct > 70:
            verdict = '警告（偏紧）'
        else:
            verdict = '可接受'
        rows.append({
            'streams': streams,
            'interval': interval,
            'grade': grade,
            'per_image': per_image,
            'source': source,
            'daily': daily,
            'pct': pct,
            'pct_p95': pct_p95,
            'pkg': per_stream_pkg,
            'upload_min': upload_min,
            'verdict': verdict,
        })
    return rows


def fmt_bytes(value: float) -> str:
    if value >= 1024 ** 3:
        return '%.2fGB' % (value / 1024 ** 3)
    if value >= 1024 ** 2:
        return '%.1fMB' % (value / 1024 ** 2)
    return '%.0fKB' % (value / 1024)


def render_markdown(scan: List[Tuple[str, str]], stats: Dict[str, Dict], rows: List[Dict],
                    usable_bytes_per_day: float, budget_kbps: float, usable_ratio: float,
                    window_sec: int) -> str:
    lines: List[str] = []
    lines.append('# 抓拍带宽标定结果（自动生成）')
    lines.append('')
    lines.append('- 生成时间：%s' % datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    lines.append('- 扫描范围：%s' % ', '.join('%s%s' % (b, p or '/') for b, p in scan))
    lines.append('- 预算口径：单盒 %g kbps × 可用系数 %g = %s/天；打包窗口 %ds'
                 % (budget_kbps, usable_ratio, fmt_bytes(usable_bytes_per_day), window_sec))
    lines.append('')
    lines.append('## 1. 分辨率与单张字节（实测）')
    lines.append('')
    lines.append('| 档次 | 样本数 | 宽度范围 | 均值 | 中位数 | P95 | 估算基准 |')
    lines.append('|---|---|---|---|---|---|---|')
    for name in ['1080p', '720p', '640p', '未探测']:
        if name not in stats:
            continue
        st = stats[name]
        base = fmt_bytes(REPORT_DEFAULT_BYTES[name]) if name in REPORT_DEFAULT_BYTES else '-'
        width_range = '%d~%d' % (st['width_min'], st['width_max']) if st['width_max'] else '-'
        lines.append('| %s | %d | %s | %s | %s | %s | %s |' % (
            name, st['count'], width_range, fmt_bytes(st['mean']), fmt_bytes(st['p50']),
            fmt_bytes(st['p95']), base))
    lines.append('')
    lines.append('## 2. 配置档位预算复算')
    lines.append('')
    lines.append('| 路数 × 间隔 | 画质 | 单张 | 来源 | 日增/盒 | 占预算(均值) | 占预算(P95) | 单包/路 | 预计上传 | 结论 |')
    lines.append('|---|---|---|---|---|---|---|---|---|---|')
    for r in rows:
        lines.append('| %d × %ds | %s | %s | %s | %s | %.0f%% | %.0f%% | %s | %.1f 分钟 | %s |' % (
            r['streams'], r['interval'], r['grade'], fmt_bytes(r['per_image']), r['source'],
            fmt_bytes(r['daily']), r['pct'], r['pct_p95'], fmt_bytes(r['pkg']),
            r['upload_min'], r['verdict']))
    lines.append('')
    lines.append('> `估算*` 表示该档样本不足 5 张，回落到报告 3.4 的估算值（250/90/60KB）；结论按 P95 保守口径判定。')
    lines.append('')
    lines.append('## 3. 结论与建议')
    lines.append('')
    ok_rows = [r for r in rows if max(r['pct'], r['pct_p95']) <= 70]
    if ok_rows:
        single = [r for r in ok_rows if r['streams'] == 1]
        if single:
            best = max(single, key=lambda r: (r['source'] == '实测', r['interval'], -r['pct_p95']))
            lines.append('- 实测 P95 口径下推荐默认档位（单路）：**%d 路 × %ds × %s**'
                         '（P95 占预算 %.0f%%，单包 %s）。'
                         % (best['streams'], best['interval'], best['grade'],
                            best['pct_p95'], fmt_bytes(best['pkg'])))
        multi = [r for r in ok_rows if r['streams'] > 1]
        if multi:
            best_multi = max(multi, key=lambda r: (r['source'] == '实测', r['streams'], r['interval']))
            lines.append('- 多路可选上限：**%d 路 × %ds × %s**（P95 占预算 %.0f%%，单包 %s）。'
                         % (best_multi['streams'], best_multi['interval'], best_multi['grade'],
                            best_multi['pct_p95'], fmt_bytes(best_multi['pkg'])))
    else:
        lines.append('- 所有档位在 P95 口径下均超过 70% 预算，需要降档或缩短保留期后再评估。')
    # 实测与报告估算偏差提示：偏差 >50% 说明报告默认值不适用于现场画质
    big_gap = []
    for grade, st in stats.items():
        if grade not in REPORT_DEFAULT_BYTES or st['count'] < 5:
            continue
        base = REPORT_DEFAULT_BYTES[grade]
        ratio = st['mean'] / base
        if ratio >= 1.5 or ratio <= 0.67:
            big_gap.append('%s 实测 %s vs 估算 %s（%.1f 倍）'
                           % (grade, fmt_bytes(st['mean']), fmt_bytes(base), ratio))
    if big_gap:
        lines.append('- 实测与报告估算偏差较大：%s；建议把该实测值固化到管理页预算校验的默认基准。'
                     % '；'.join(big_gap))
    unavailable = [g for g in ['1080p', '720p', '640p'] if g not in stats or stats[g]['count'] < 5]
    if unavailable:
        lines.append('- 样本不足的档次：%s。需在盒子上按该档开启一次采集（至少 5 张）后重跑本脚本，'
                     '当前这些档位仍按报告估算值参与计算。' % '、'.join(unavailable))
    worst = max(rows, key=lambda r: r['pct_p95'])
    lines.append('- 最高占用档位：%d 路 × %ds × %s，P95 占预算 %.0f%%（%s）。'
                 % (worst['streams'], worst['interval'], worst['grade'], worst['pct_p95'], worst['verdict']))
    lines.append('- 预算校验阈值沿用报告口径：>70% 黄色警告、>90% 拒绝保存。')
    lines.append('')
    return '\n'.join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description='抓拍带宽标定（报告9 3.4）')
    parser.add_argument('--bucket', action='append', default=None,
                        help='对象存储桶，可重复；默认 SNAP_CAPTURE_BUCKET 或 snap-capture')
    parser.add_argument('--prefix', action='append', default=None,
                        help='对象前缀，可重复；默认扫描 snap-full/ snap-event/ snap-sample/')
    parser.add_argument('--sample', type=int, default=200, help='每个桶/前缀最多统计对象数（默认 200）')
    parser.add_argument('--probe', type=int, default=60, help='每个桶/前缀最多下载探测宽高的数量（默认 60）')
    parser.add_argument('--budget-kbps', type=float, default=10000.0,
                        help='单盒业务承载上行预算（默认 10000，即 10Mbps；与可用系数相乘得抓拍预算）')
    parser.add_argument('--usable-ratio', type=float, default=0.7, help='可用系数（默认 0.7）')
    parser.add_argument('--window-sec', type=int, default=600, help='打包窗口秒数（默认 600）')
    parser.add_argument('--out', default='', help='把 Markdown 结果写入指定文件')
    parser.add_argument('--markdown', action='store_true', help='在终端直接打印 Markdown')
    args = parser.parse_args()

    buckets = args.bucket or [(os.getenv('SNAP_CAPTURE_BUCKET') or 'snap-capture').strip()]
    prefixes: List[str]
    if args.prefix is not None:
        prefixes = args.prefix
    elif len(buckets) == 1 and buckets[0] == (os.getenv('SNAP_CAPTURE_BUCKET') or 'snap-capture').strip():
        prefixes = DEFAULT_PREFIXES
    else:
        prefixes = ['']

    client = build_client()
    scan: List[Tuple[str, str]] = []
    all_items: List[Dict] = []
    for bucket in buckets:
        for prefix in prefixes:
            items = collect(client, bucket, prefix, args.sample)
            scan.append((bucket, prefix))
            print('[INFO] bucket=%s prefix=%s 对象数=%d' % (bucket, prefix or '/', len(items)), file=sys.stderr)
            all_items.extend(items)

    if not all_items:
        print('[ERROR] 未扫描到任何图片对象：请确认桶/前缀正确，或盒子上尚未产生抓拍数据。', file=sys.stderr)
        return 2

    for item in all_items[:max(0, args.probe)]:
        probe_dims(client, item)

    stats = bucket_stats(all_items)
    usable_bytes_per_day = args.budget_kbps * 1000 / 8 * args.usable_ratio * 86400
    rows = bandwidth_rows(usable_bytes_per_day, args.window_sec, stats)

    print('=== 分辨率与单张字节（实测） ===')
    for name in ['1080p', '720p', '640p', '未探测']:
        if name in stats:
            st = stats[name]
            width_range = '%d~%d' % (st['width_min'], st['width_max']) if st['width_max'] else '-'
            print('%-6s 样本=%-4d 宽度=%-9s 均值=%-9s 中位数=%-9s P95=%s' % (
                name, st['count'], width_range, fmt_bytes(st['mean']), fmt_bytes(st['p50']),
                fmt_bytes(st['p95'])))
    print()
    print('=== 配置档位预算复算（单盒预算 %s/天） ===' % fmt_bytes(usable_bytes_per_day))
    for r in rows:
        print('%d路×%ds %-6s 单张=%-8s 日增=%-9s 均值占比=%3.0f%% P95占比=%3.0f%% 单包=%-8s 上传=%.1f分 %s' % (
            r['streams'], r['interval'], r['grade'], fmt_bytes(r['per_image']), fmt_bytes(r['daily']),
            r['pct'], r['pct_p95'], fmt_bytes(r['pkg']), r['upload_min'], r['verdict']))

    markdown = render_markdown(scan, stats, rows, usable_bytes_per_day, args.budget_kbps,
                               args.usable_ratio, args.window_sec)
    if args.out:
        with open(args.out, 'w', encoding='utf-8') as fh:
            fh.write(markdown + '\n')
        print('\n[INFO] Markdown 已写入 %s' % args.out, file=sys.stderr)
    if args.markdown:
        print()
        print(markdown)
    return 0


if __name__ == '__main__':
    sys.exit(main())