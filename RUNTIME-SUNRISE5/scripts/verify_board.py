#!/usr/bin/env python3
"""Check live decode, BPU inference and detections on one or more local tasks."""
import argparse
import json
import time
import urllib.request

parser = argparse.ArgumentParser()
parser.add_argument("ports", type=int, nargs="+")
parser.add_argument("--seconds", type=int, default=30)
parser.add_argument("--expect", nargs="*", default=[])
parser.add_argument("--rtmp", action="store_true")
args = parser.parse_args()
if len(args.ports) != len(set(args.ports)) or args.seconds < 2:
    parser.error("需要不重复的 control_port 和至少 2 秒的采样时间")
client = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def sample(port):
    with client.open(f"http://127.0.0.1:{port}/health", timeout=3) as response:
        data = json.load(response)
    if (data.get("service") != "RUNTIME-SUNRISE5" or data.get("status") != "ok"
            or data.get("infer_ep") != "BPU" or data.get("decoder") != "hb_mm_mc"):
        raise RuntimeError(f"{port} 任务未就绪")
    return data


deadline = time.monotonic() + 40
while True:
    try:
        baseline = {port: sample(port) for port in args.ports}
        break
    except (OSError, RuntimeError) as error:
        if time.monotonic() >= deadline:
            raise SystemExit(f"板端任务等待超时 {error}") from error
        time.sleep(1)
seen = {port: set() for port in baseline}
start = time.monotonic()
for _ in range(args.seconds):
    time.sleep(1)
    for port, first in baseline.items():
        current = sample(port)
        m = current['metrics']
        if first['task_id'] != current['task_id'] or m['reconnects'] != first['metrics']['reconnects']:
            raise RuntimeError(f"{port} 任务被替换或发生重连")
        if m['last_infer_age_ms'] > 5000:
            raise RuntimeError(f"{port} 推理停滞")
        seen[port].update(item['class_name'] for item in current['detections'])
duration = time.monotonic() - start
for port, first in baseline.items():
    after = sample(port)['metrics']
    before = first['metrics']
    delta = {key: after[key] - before[key] for key in (
        'frames_decoded', 'bpu_completed', 'frames_published', 'detections', 'http_errors', 'rtmp_errors')}
    if min(delta['frames_decoded'], delta['bpu_completed']) <= 0 or delta['http_errors']:
        raise RuntimeError(f"{port} 任务未推进或上报失败 {delta}")
    if args.rtmp and (delta['frames_published'] <= 0 or delta['rtmp_errors']):
        raise RuntimeError(f"{port} 推流异常 {delta}")
    missing = set(args.expect) - seen[port]
    if missing:
        raise RuntimeError(f"{port} 缺少期望类别 {missing}")
    print(json.dumps(dict(task_id=first['task_id'], port=port, seconds=round(duration, 2),
                          classes=sorted(seen[port]), infer_fps=round(delta['bpu_completed']/duration, 2),
                          **delta), ensure_ascii=False))
