#!/usr/bin/env python3
"""Compile one private VIDEO-compatible INI per Sunrise 5 stream."""
import argparse
import configparser
import hashlib
import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit


def require(test, message):
    if not test:
        raise ValueError(message)


def text(value, field):
    require(isinstance(value, str) and value.strip() and not any(c in value for c in '\r\n\0'),
            f'{field} 必须为非空单行字符串')
    return value.strip()


def integer(value, field, low, high):
    require(type(value) is int and low <= value <= high, f'{field} 必须在 {low}–{high} 之间')
    return str(value)


def asset(value, base, suffixes):
    raw = text(value, '模型或类别文件')
    if raw.startswith('builtin:'):
        name = raw[8:]
        require(name in ('yolov8_640x640_nv12.bin', 'coco.names'), '未知内置文件')
        path = Path(__file__).resolve().parents[1] / 'models' / name
        if name.endswith('.bin') and not path.exists():
            path = Path('/opt/hobot/model/x5/basic') / name
    else:
        path = base / raw
    require(path.suffix.lower() in suffixes and path.is_file() and path.stat().st_size,
            f'文件不存在、为空或扩展名错误 {path}')
    return path.absolute()


def compile_tasks(manifest, image_root):
    raw = json.loads(manifest.read_text(encoding='utf-8'))
    require(isinstance(raw, dict) and raw.get('version') == 1, '清单 version 必须为 1')
    for key in ('control_plane', 'remote_access'):
        require(isinstance(raw.get(key, {}), dict) and not raw.get(key, {}).get('enabled'), f'独立清单暂不支持 {key}，平台任务由 VIDEO 下发')
    models = {}
    business_model_ids = {}
    require(isinstance(raw.get('models'), dict) and raw['models'], 'models 必须为非空对象')
    for name, spec in raw['models'].items():
        require(isinstance(spec, dict), f'{name} 必须是对象')
        path = asset(spec['path'], manifest.parent, ('.bin',))
        labels = asset(spec['classes'], manifest.parent, ('.names', '.txt'))
        if spec.get('sha256'):
            with path.open('rb') as src:
                digest = hashlib.sha256()
                for block in iter(lambda: src.read(1024 * 1024), b''):
                    digest.update(block)
            require(digest.hexdigest() == spec['sha256'].lower(), f'{name} SHA256 校验失败')
        model_id = spec.get('model_id', spec.get('business_model_id', name))
        model_id = text(str(model_id), 'model_id')
        require(model_id not in business_model_ids,
                f'业务模型 ID 重复: {model_id} ({business_model_ids.get(model_id)} / {name})')
        business_model_ids[model_id] = name
        models[name] = (str(path), str(labels), model_id)
    tasks = raw.get('tasks')
    require(isinstance(tasks, list) and tasks, 'tasks 必须为非空数组')
    result, ports = {}, set()
    for index, task in enumerate(tasks):
        require(isinstance(task, dict), 'task 必须为对象')
        key = text(task['id'], 'id')
        require(re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}', key) and key not in result,
                '任务 ID 重复或非法')
        port = integer(task.get('control_port', 8201 + index), 'control_port', 1024, 65535)
        require(port not in ports, f'{key} control_port 重复')
        ports.add(port)
        source = text(task['rtsp_url'], 'rtsp_url')
        parsed = urlsplit(source)
        require(parsed.scheme in ('rtsp', 'rtsps') and parsed.hostname and parsed.port != 0,
                f'{key} 需要 RTSP 地址')
        selected = task['models']
        require(isinstance(selected, list) and selected and all(isinstance(n, str) for n in selected)
                and len(set(selected)) == len(selected),
                f'{key} 需要不重复的模型列表')
        runtime = {**raw.get('runtime', {}), **task.get('runtime', {})}
        ai = {'frame_skip': integer(runtime.get('frame_skip', 1), 'frame_skip', 1, 1000)}
        for i, name in enumerate(selected):
            require(name in models, f'{key} 未定义模型 {name}')
            for field, value in zip(('model_path', 'classes_path', 'model_id'), models[name]):
                ai[field + (f'_{i}' if i else '')] = value
        alarm = {**raw.get('alarm', {}), **task.get('alarm', {})}
        enabled = alarm.get('enabled', False)
        require(type(enabled) is bool, 'alarm.enabled 必须是布尔值')
        confidence = alarm.get('confidence_threshold', .35)
        require(type(confidence) in (int, float) and 0 < confidence < 1, '置信度必须在 (0,1) 范围内')
        names = alarm.get('alert_class_names', [])
        require(isinstance(names, list) and all(isinstance(n, str) for n in names), '类别需为字符串数组')
        video = {'device_id': text(task.get('device_id', key), 'device_id'),
                 'device_name': text(task.get('device_name', key), 'device_name'),
                 'algorithm_name': text(task.get('algorithm_name', 'detection'), 'algorithm_name'),
                 'task_type': 'realtime'}
        for field, section in [('heartbeat_url', task), ('alert_hook_url', alarm)]:
            if section.get(field):
                value = text(section[field], field)
                url = urlsplit(value)
                require(url.scheme in ('http', 'https') and url.hostname, f'{field} 必须是 HTTP(S) 地址')
                video[field] = value
        cfg = configparser.ConfigParser(interpolation=None)
        cfg.optionxform = str
        cfg['video'] = {'rtsp_url': source}
        if task.get('rtmp_url'):
            output = text(task['rtmp_url'], 'rtmp_url')
            require(urlsplit(output).scheme in ('rtmp', 'rtmps') and urlsplit(output).hostname,
                    f'{key} 推流地址应为 RTMP(S)')
            cfg['video']['rtmp_url'] = output
            cfg['video']['fps'] = integer(runtime.get('fps', 15), 'fps', 1, 60)
            cfg['video']['bitrate_kbps'] = integer(runtime.get('bitrate_kbps', 2500), 'bitrate_kbps', 128, 30000)
            cfg['features'] = {'enable_rtmp': 'true'}
        cfg['ai'] = ai
        cfg['task'] = {'id': key, 'control_port': port, 'target': 'sunrise5'}
        cfg['video_task'] = video
        cfg['alarm'] = {
            'enable': str(enabled).lower(), 'image_dir': str(image_root / key),
            'confidence_threshold': str(confidence),
            'cooldown_time': integer(alarm.get('cooldown_time', 30), 'cooldown_time', 0, 86400),
            'alert_class_names': json.dumps(names, ensure_ascii=False),
        }
        cfg['regions'] = {}
        for label, points in task.get('regions', {}).items():
            require(re.fullmatch(r'[\w-]+', label), '区域名称只能包含字母、数字、下划线和连字符')
            require(isinstance(points, list) and len(points) >= 3, '区域至少需要三个点')
            for point in points:
                if isinstance(point, dict):
                    point = [point['x'], point['y']]
                require(isinstance(point, list) and len(point) == 2 and all(
                    type(n) in (float, int) and 0 <= n <= 1 for n in point), '区域坐标必须归一化')
            cfg['regions'][label] = json.dumps(points, allow_nan=False)
        result[key] = cfg
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('manifest', type=Path)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--image-root', type=Path, default=Path('/var/lib/easyaiot/sunrise5/alerts'))
    args = parser.parse_args()
    try:
        configs = compile_tasks(args.manifest.resolve(), args.image_root)
        for task_id, cfg in configs.items():
            if args.output:
                args.output.mkdir(parents=True, exist_ok=True, mode=0o700)
                with (args.output / f'{task_id}.ini').open('x', encoding='utf-8') as out:
                    os.fchmod(out.fileno(), 0o600)
                    cfg.write(out, space_around_delimiters=False)
            print(task_id, cfg['task']['control_port'])
    except (ValueError, OSError, TypeError, AttributeError, KeyError, configparser.Error) as exc:
        sys.exit(f'清单校验失败 {exc}')


if __name__ == '__main__':
    main()
