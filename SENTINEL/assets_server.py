#!/usr/bin/env python3
"""
EasyAIoT 节点资产只读服务

给管理端"节点资产自动发现"提供最小暴露面：只读列出节点上可用于管线部署的
TensorRT 引擎（*.engine / *.plan）与类别文件（*.names），不提供任何写入能力。

接口：
  GET /health
      -> {"code":0,"msg":"success","data":{"status":"ok","service":"easyaiot-assets"}}
  GET /assets?root=/opt/easyaiot
      -> {"code":0,"msg":"success","data":{
             "root":"/opt/easyaiot",
             "dirs":[{"path":"/opt/easyaiot/GPU-PIPELINE/models",
                      "engines":["yolov11n-fp16.engine"],
                      "names":["coco.names","onnx/fire.names"]}],
             "engineCount":5, "namesCount":9, "scanMs":12}}
  GET /preflight?cache_dir=/opt/easyaiot/model-cache/engines
      -> {"code":0,"msg":"success","data":{
             "ok":true,"platform":"jetson","soc":"NVIDIA Jetson Orin Nano",
             "trt_version":"8.5.2","cuda_version":"11.4","gpu_arch":"sm_87",
             "scripts_version":"5c3e23bd0e1a4f27",
             "checks":[{"key":"trtexec","label":"trtexec 可执行",
                        "ok":true,"detail":"...","hint":""}, ...]}}
  POST /build_engine
      body {"onnx_url":"http://平台/model/7/download?format=onnx",
            "alias":"fire","precision":"fp16","model_id":7,
            "easyaiot_api":"http://192.168.0.240:5000","names":"fire\\nperson",
            "force_rebuild":false,"output_dir":"/opt/easyaiot/GPU-PIPELINE/models"}
      -> {"code":0,"msg":"success","data":{"task_id":"...","status":"downloading",...}}
  GET /build_engine/status?task_id=xxx
      -> {"code":0,"msg":"success","data":{"task_id":"...","status":"building|success|failed",
             "engine_path":"...","engine_md5":"...","engine_size":123,
             "scripts_version":"...","exit_code":0,...}}
  GET /build_engine/log?task_id=xxx&cursor=0
      -> {"code":0,"msg":"success","data":{"chunk":"...","cursor":123,"eof":false,
             "status":"building"}}
  GET /build_engine/tasks
      -> {"code":0,"msg":"success","data":{"items":[{...任务摘要...}]}}

约束：
  - GET 只读；root 必须落在白名单 /opt/easyaiot 之内（realpath 前缀校验）；
  - 只返回文件名，不返回文件内容；
  - /preflight 只做探测：写测试文件用完即删，不修改任何业务文件；
  - /build_engine 是唯一的写入接口：只按调用方给的 onnx 构建到指定目录，
    不删除任何既有文件（默认强制重建时由 build_engine.sh 自行原子替换）；
  - 默认监听 0.0.0.0:9170，可用 ASSETS_LISTEN_HOST / ASSETS_LISTEN_PORT 覆盖。
"""
import hashlib
import json
import logging
import os
import re
import shutil
import subprocess
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

ALLOWED_ROOT = '/opt/easyaiot'
DEFAULT_SCAN_ROOT = os.environ.get('ASSETS_SCAN_ROOT', ALLOWED_ROOT)
LISTEN_HOST = os.environ.get('ASSETS_LISTEN_HOST', '0.0.0.0')
LISTEN_PORT = int(os.environ.get('ASSETS_LISTEN_PORT', '9170'))
# 扫描边界：防止误把大目录全量遍历
MAX_SCAN_DEPTH = 6
MAX_REL_DEPTH = 4
MAX_ENGINES = 200
MAX_NAMES = 400
MAX_ENTRIES = 20000
CACHE_TTL = 5.0
ENGINE_SUFFIXES = ('.engine', '.plan')
NAMES_SUFFIX = '.names'
SKIP_DIR_NAMES = {'node_modules', '__pycache__', 'lost+found', 'proc', 'sys'}

# 预检：engine 构建缓存目录与资源阈值
DEFAULT_ENGINE_CACHE_DIR = os.environ.get(
    'ASSETS_ENGINE_CACHE', '/opt/easyaiot/model-cache/engines'
)
PREFLIGHT_CACHE_ROOTS = (ALLOWED_ROOT, '/tmp', '/var/tmp')
TRTEXEC_CANDIDATES = (
    '/usr/src/tensorrt/bin/trtexec',
    '/usr/local/tensorrt/bin/trtexec',
    '/usr/local/cuda/bin/trtexec',
)
TRT_HEADER_CANDIDATES = (
    '/usr/include/aarch64-linux-gnu/NvInferVersion.h',
    '/usr/include/x86_64-linux-gnu/NvInferVersion.h',
    '/usr/include/NvInferVersion.h',
    '/usr/local/include/NvInferVersion.h',
    '/usr/local/cuda/include/NvInferVersion.h',
)
# Jetson 显存与内存共享，阈值给小一些；x86 独显给 2GB
MIN_GPU_FREE_MB_JETSON = 800
MIN_GPU_FREE_MB_X86 = 2048
MIN_DISK_FREE_MB = 2048
PROBE_TIMEOUT = 8

# 构建 engine：脚本与产物目录（产物目录必须在白名单内，前端会把路径写进部署参数）
BUILD_SCRIPT = os.environ.get(
    'BUILD_ENGINE_SCRIPT', '/opt/easyaiot/GPU-PIPELINE/scripts/build_engine.sh'
)
BUILD_OUTPUT_DIR = os.environ.get('BUILD_ENGINE_OUTPUT_DIR', '/opt/easyaiot/GPU-PIPELINE/models')
BUILD_WORK_DIR = os.environ.get('BUILD_ENGINE_WORK_DIR', '/opt/easyaiot/model-cache/build')
BUILD_MAX_SECONDS = int(os.environ.get('BUILD_ENGINE_MAX_SECONDS', '3600'))
BUILD_MAX_TASKS = 50
ONNX_DOWNLOAD_TIMEOUT = int(os.environ.get('BUILD_ENGINE_DOWNLOAD_TIMEOUT', '600'))
ONNX_MAX_BYTES = int(os.environ.get('BUILD_ENGINE_MAX_ONNX_MB', '2048')) * 1024 * 1024
ENGINE_PRECISIONS = ('fp16', 'int8', 'fp32')
LOG_CHUNK_BYTES = 65536

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
logger = logging.getLogger('easyaiot-assets')

_cache = {'at': 0.0, 'root': None, 'data': None}


def _safe_root(raw):
    """校验扫描根目录落在白名单内，返回应使用的（逻辑）路径；不合法返回 None。

    节点上常见 /opt/easyaiot/GPU-PIPELINE -> /home/nvidia/easyaiot/GPU-PIPELINE 这类软链，
    这里允许"逻辑路径在白名单内"的情况，并继续按逻辑路径扫描/返回，
    以便前端直接把路径写进部署参数。
    """
    allowed = os.path.realpath(ALLOWED_ROOT)
    logical = os.path.abspath(raw or DEFAULT_SCAN_ROOT)

    def under(path):
        return path == allowed or path.startswith(allowed + os.sep)

    if under(logical):
        return logical
    try:
        if under(os.path.realpath(logical)):
            return logical
    except OSError:
        return None
    return None


def _scan(root):
    started = time.time()
    base_depth = root.rstrip(os.sep).count(os.sep)
    engines = []
    names = []
    visited = 0
    truncated = False
    seen_dirs = set()
    # followlinks=True：节点上的模型目录常是软链，必须跟随；用 inode 集合防环
    for current, dirnames, filenames in os.walk(root, followlinks=True):
        try:
            st = os.stat(current)
            key = (st.st_dev, st.st_ino)
        except OSError:
            dirnames[:] = []
            continue
        if key in seen_dirs:
            dirnames[:] = []
            continue
        seen_dirs.add(key)
        visited += len(filenames) + len(dirnames)
        if visited > MAX_ENTRIES:
            truncated = True
            break
        depth = current.rstrip(os.sep).count(os.sep) - base_depth
        dirnames[:] = sorted(
            d for d in dirnames if not d.startswith('.') and d not in SKIP_DIR_NAMES
        )
        if depth >= MAX_SCAN_DEPTH:
            dirnames[:] = []
        for name in filenames:
            lower = name.lower()
            if lower.endswith(ENGINE_SUFFIXES):
                if len(engines) < MAX_ENGINES:
                    engines.append(os.path.join(current, name))
            elif lower.endswith(NAMES_SUFFIX):
                if len(names) < MAX_NAMES:
                    names.append(os.path.join(current, name))

    groups = {}
    for path in engines:
        groups.setdefault(os.path.dirname(path), []).append(path)

    dirs = []
    for engine_dir in sorted(groups):
        prefix = engine_dir + os.sep
        rel_engines = sorted(os.path.basename(p) for p in groups[engine_dir])
        rel_names = []
        for path in names:
            if not path.startswith(prefix):
                continue
            rel = path[len(prefix):]
            if rel.count(os.sep) <= MAX_REL_DEPTH:
                rel_names.append(rel)
        dirs.append({
            'path': engine_dir,
            'engines': rel_engines,
            'names': sorted(rel_names),
        })

    return {
        'root': root,
        'allowedRoot': ALLOWED_ROOT,
        'host': os.uname().nodename if hasattr(os, 'uname') else '',
        'dirs': dirs,
        'engineCount': len(engines),
        'namesCount': len(names),
        'truncated': truncated,
        'scanMs': int((time.time() - started) * 1000),
    }


def _scan_cached(root):
    now = time.time()
    if _cache['root'] == root and _cache['data'] is not None and now - _cache['at'] < CACHE_TTL:
        return _cache['data']
    data = _scan(root)
    _cache.update({'at': now, 'root': root, 'data': data})
    return data


def _run(cmd, timeout=PROBE_TIMEOUT):
    """执行探测命令，失败/超时统一返回 (-1, '')，不影响预检其他项。"""
    try:
        proc = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=timeout,
            text=True,
            errors='replace',
        )
        return proc.returncode, proc.stdout or ''
    except (OSError, subprocess.SubprocessError):
        return -1, ''


def _read_text(path):
    try:
        with open(path, 'r', encoding='utf-8', errors='replace') as fh:
            return fh.read()
    except OSError:
        return ''


def _device_tree_text(path):
    text = _read_text(path)
    return text.replace('\x00', ' ').strip()


def _is_jetson():
    return 'nvidia,tegra' in _device_tree_text('/proc/device-tree/compatible').lower()


def _detect_soc():
    """归一化 SoC 标识（orin/xavier/tx2/nano）：与 engine 制品登记的 soc 口径一致，
    可读型号另由 soc_model 返回，避免把 "NVIDIA Orin Nano Developer Kit" 直接塞进制品字段。"""
    model = _device_tree_text('/proc/device-tree/model').strip()
    lower = model.lower()
    compat = _device_tree_text('/proc/device-tree/compatible').lower()
    if 'orin' in lower or 'tegra234' in compat:
        return 'orin'
    if 'xavier' in lower or 'tegra194' in compat:
        return 'xavier'
    if 'tx2' in lower or 'tegra186' in compat:
        return 'tx2'
    if 'nano' in lower or 'tegra210' in compat:
        return 'nano'
    return lower or ''


def _detect_trt_version():
    """TensorRT 版本：C++ 头文件 > 环境变量 > Debian 包元数据。"""
    for header in TRT_HEADER_CANDIDATES:
        text = _read_text(header)
        if not text:
            continue
        parts = []
        for macro in ('NV_TENSORRT_MAJOR', 'NV_TENSORRT_MINOR', 'NV_TENSORRT_PATCH'):
            match = re.search(r'#define\s+%s\s+(\d+)' % macro, text)
            parts.append(match.group(1) if match else '')
        if parts[0]:
            return '.'.join(p for p in parts if p)
    env_version = os.environ.get('TRT_VERSION', '').strip()
    if env_version:
        return env_version
    code, out = _run(['dpkg', '-l'])
    if code == 0:
        match = re.search(r'libnvinfer\d*\s+\S+\s+(\d+\.\d+\.\d+)', out)
        if match:
            return match.group(1)
    return ''


def _detect_cuda_version():
    for path in ('/usr/local/cuda/version.txt', '/usr/local/cuda/version.json'):
        match = re.search(r'(\d+\.\d+)', _read_text(path))
        if match:
            return match.group(1)
    code, out = _run(['nvcc', '--version'])
    if code == 0:
        match = re.search(r'release\s+(\d+\.\d+)', out)
        if match:
            return match.group(1)
    # 非登录 shell 的 PATH 里可能没有 nvcc（JetPack 默认安装位置）
    nvcc_bin = '/usr/local/cuda/bin/nvcc'
    if os.path.isfile(nvcc_bin):
        code, out = _run([nvcc_bin, '--version'])
        if code == 0:
            match = re.search(r'release\s+(\d+\.\d+)', out)
            if match:
                return match.group(1)
    code, out = _run(['dpkg', '-l'])
    if code == 0:
        match = re.search(r'libcudart-(\d+)-(\d+)\s', out)
        if match:
            return '%s.%s' % (match.group(1), match.group(2))
    return ''


def _detect_gpu_arch(soc, jetson):
    """GPU 架构（sm_XX）：用于 engine 制品命中校验。"""
    if jetson:
        lower = (soc or '').lower()
        # 顺序敏感：Orin 必须排在 Nano 之前（Orin Nano 也是 sm_87）
        for keyword, arch in (
            ('orin', 'sm_87'),
            ('xavier', 'sm_72'),
            ('tx2', 'sm_62'),
            ('nano', 'sm_53'),
            ('tx1', 'sm_53'),
        ):
            if keyword in lower:
                return arch
    code, out = _run(['nvidia-smi', '--query-gpu=compute_cap', '--format=csv,noheader'])
    if code == 0:
        match = re.search(r'(\d+)\.(\d+)', out)
        if match:
            return 'sm_%s%s' % (match.group(1), match.group(2))
    return ''


def _detect_jetpack():
    """L4T 版本精确映射 JetPack 小版本（用于制品分组与命中优选，必须精确到 5.1.1/5.1.4）。"""
    text = _read_text('/etc/nv_tegra_release')
    if not text:
        return ''
    major_match = re.search(r'R(\d+)\s+\(release\)', text)
    if not major_match:
        return ''
    l4t_major = major_match.group(1)
    rev_match = re.search(r'REVISION:\s*([\d.]+)', text)
    rev_minor = (rev_match.group(1).split('.')[0] if rev_match else '')
    mapping = {
        ('35', '3'): '5.1.1',
        ('35', '4'): '5.1.2',
        ('35', '5'): '5.1.3',
        ('35', '6'): '5.1.4',
        ('36', '2'): '6.0',
        ('36', '3'): '6.1',
        ('36', '4'): '6.2',
    }
    mapped = mapping.get((l4t_major, rev_minor))
    if mapped:
        return mapped
    if l4t_major == '35':
        return '5.1.x'
    if l4t_major == '34':
        return '5.0.x'
    if l4t_major == '32':
        return '4.6.x'
    return 'L4T R%s' % l4t_major


def _find_trtexec():
    found = shutil.which('trtexec')
    if found:
        return found, True
    for candidate in TRTEXEC_CANDIDATES:
        if os.path.isfile(candidate) and os.access(candidate, os.X_OK):
            return candidate, False
    return '', False


def _check_trtexec(trt_version):
    path, in_path = _find_trtexec()
    if not path:
        return {
            'key': 'trtexec',
            'label': 'trtexec 是否在 PATH',
            'ok': False,
            'detail': '未找到 trtexec',
            'hint': 'JetPack 自带 /usr/src/tensorrt/bin/trtexec，请把它加入 PATH 或安装 tensorrt 包',
        }
    version_text = f'（TensorRT {trt_version}）' if trt_version else ''
    if in_path:
        detail = f'{path}{version_text}'
    else:
        detail = f'{path}{version_text} 不在 PATH，仅可按绝对路径调用'
    return {
        'key': 'trtexec',
        'label': 'trtexec 是否在 PATH',
        'ok': True,
        'detail': detail,
        'hint': '' if in_path else '建议把 TensorRT bin 目录加入 PATH，构建脚本依赖 trtexec',
    }


def _check_gpu_memory(jetson):
    min_mb = MIN_GPU_FREE_MB_JETSON if jetson else MIN_GPU_FREE_MB_X86
    if jetson:
        # Jetson 显存与系统内存共享，用 MemAvailable 近似可用显存
        text = _read_text('/proc/meminfo')
        avail = re.search(r'MemAvailable:\s+(\d+)\s+kB', text)
        total = re.search(r'MemTotal:\s+(\d+)\s+kB', text)
        if not avail:
            return {
                'key': 'gpu_memory',
                'label': '显存是否够',
                'ok': False,
                'detail': '无法读取 /proc/meminfo',
                'hint': '请确认容器没有屏蔽 /proc 只读信息',
            }
        avail_mb = int(avail.group(1)) // 1024
        total_mb = int(total.group(1)) // 1024 if total else 0
        ok = avail_mb >= min_mb
        detail = f'可用 {avail_mb} MB / 共 {total_mb} MB（阈值 {min_mb} MB）'
        hint = '' if ok else '显存不足：先停止在跑的推理服务，或改用更小的模型/精度'
        return {
            'key': 'gpu_memory',
            'label': '显存是否够',
            'ok': ok,
            'detail': detail,
            'hint': hint,
        }

    code, out = _run([
        'nvidia-smi',
        '--query-gpu=memory.total,memory.used',
        '--format=csv,noheader,nounits',
    ])
    if code != 0 or not out.strip():
        return {
            'key': 'gpu_memory',
            'label': '显存是否够',
            'ok': False,
            'detail': 'nvidia-smi 不可用',
            'hint': '请确认 NVIDIA 驱动与容器 GPU 直通正常',
        }
    first = out.strip().splitlines()[0]
    numbers = [int(n) for n in re.findall(r'\d+', first)[:2]]
    if len(numbers) < 2:
        return {
            'key': 'gpu_memory',
            'label': '显存是否够',
            'ok': False,
            'detail': f'无法解析 nvidia-smi 输出：{first}',
            'hint': '',
        }
    total_mb, used_mb = numbers
    avail_mb = max(total_mb - used_mb, 0)
    ok = avail_mb >= min_mb
    return {
        'key': 'gpu_memory',
        'label': '显存是否够',
        'ok': ok,
        'detail': f'可用 {avail_mb} MB / 共 {total_mb} MB（阈值 {min_mb} MB）',
        'hint': '' if ok else '显存不足：先释放 GPU 或改用更小的模型/精度',
    }


def _safe_cache_dir(raw):
    """缓存目录必须落在允许写入的根目录内。"""
    logical = os.path.abspath(raw or DEFAULT_ENGINE_CACHE_DIR)
    for root in PREFLIGHT_CACHE_ROOTS:
        real_root = os.path.realpath(root)
        if logical == root or logical.startswith(root + os.sep):
            return logical
        if logical == real_root or logical.startswith(real_root + os.sep):
            return logical
    return None


def _check_cache_dir(raw):
    target = _safe_cache_dir(raw)
    if not target:
        return {
            'key': 'cache_dir',
            'label': '磁盘缓存目录可写',
            'ok': False,
            'detail': f'目录不在允许范围：{raw}',
            'hint': '允许 %s 或 /tmp 下的目录' % ALLOWED_ROOT,
        }, ''
    probe_path = ''
    try:
        os.makedirs(target, exist_ok=True)
        probe_path = os.path.join(target, '.easyaiot_preflight_%d.tmp' % os.getpid())
        with open(probe_path, 'w', encoding='utf-8') as fh:
            fh.write('preflight')
        os.remove(probe_path)
        probe_path = ''
    except OSError as exc:
        if probe_path and os.path.exists(probe_path):
            try:
                os.remove(probe_path)
            except OSError:
                pass
        return {
            'key': 'cache_dir',
            'label': '磁盘缓存目录可写',
            'ok': False,
            'detail': f'{target} 不可写：{exc}',
            'hint': '请检查目录权限或磁盘是否写满',
        }, target
    try:
        usage = shutil.disk_usage(target)
        free_mb = usage.free // 1024 // 1024
    except OSError:
        free_mb = -1
    ok = free_mb < 0 or free_mb >= MIN_DISK_FREE_MB
    detail = f'{target} 可写'
    if free_mb >= 0:
        detail += f'，剩余 {free_mb} MB（阈值 {MIN_DISK_FREE_MB} MB）'
    return {
        'key': 'cache_dir',
        'label': '磁盘缓存目录可写',
        'ok': ok,
        'detail': detail,
        'hint': '' if ok else '磁盘剩余空间不足，清理后再构建 engine',
    }, target


def _preflight(cache_dir):
    jetson = _is_jetson()
    soc = _detect_soc()
    trt_version = _detect_trt_version()
    cuda_version = _detect_cuda_version()
    gpu_arch = _detect_gpu_arch(soc, jetson)
    trtexec_check = _check_trtexec(trt_version)
    memory_check = _check_gpu_memory(jetson)
    cache_check, resolved_cache = _check_cache_dir(cache_dir)
    checks = [trtexec_check, memory_check, cache_check]
    return {
        'ok': all(item['ok'] for item in checks),
        'platform': 'jetson' if jetson else 'x86',
        'soc': soc,
        'soc_model': _device_tree_text('/proc/device-tree/model').strip(),
        'jetpack': _detect_jetpack(),
        'trt_version': trt_version,
        'cuda_version': cuda_version,
        'gpu_arch': gpu_arch,
        'cache_dir': resolved_cache or '',
        'checks': checks,
        'checkedAt': int(time.time()),
        **_script_fields(),
    }


# ---------- 节点构建脚本指纹：平台用它做「脚本版本巡检」 ----------
_script_cache = {'at': 0.0, 'path': '', 'data': None}


def _script_meta():
    """返回构建脚本的指纹（sha256 前 16 位作为 scripts_version）。"""
    path = os.path.abspath(BUILD_SCRIPT)
    now = time.time()
    if _script_cache['path'] == path and now - _script_cache['at'] < 30 and _script_cache['data']:
        return _script_cache['data']
    data = {
        'path': path,
        'exists': False,
        'sha256': '',
        'scripts_version': '',
        'bytes': 0,
        'mtime': 0,
    }
    try:
        if os.path.isfile(path):
            digest = hashlib.sha256()
            with open(path, 'rb') as handle:
                for chunk in iter(lambda: handle.read(1024 * 1024), b''):
                    digest.update(chunk)
            stat = os.stat(path)
            hexdigest = digest.hexdigest()
            data.update({
                'exists': True,
                'sha256': hexdigest,
                'scripts_version': hexdigest[:16],
                'bytes': stat.st_size,
                'mtime': int(stat.st_mtime),
            })
    except OSError as exc:
        logger.warning('读取构建脚本指纹失败 %s: %s', path, exc)
    _script_cache.update({'at': now, 'path': path, 'data': data})
    return data


def _script_fields():
    meta = _script_meta()
    return {
        'scripts_version': meta['scripts_version'],
        'script_path': meta['path'],
        'script_exists': meta['exists'],
        'script_bytes': meta['bytes'],
        'script_mtime': meta['mtime'],
    }


# ---------- engine 构建任务：POST /build_engine ----------
_builds = {}
# 可重入锁：_start_build 在持锁时调用 _task_snapshot，同一线程需要重复进入
_builds_lock = threading.RLock()


def _task_snapshot(task, with_log=False):
    with _builds_lock:
        snapshot = {
            key: task.get(key)
            for key in (
                'task_id', 'status', 'model_id', 'precision', 'alias', 'onnx_name',
                'engine_path', 'engine_md5', 'engine_size', 'exit_code', 'error',
                'duration_ms', 'started_at', 'finished_at', 'scripts_version',
                'register', 'log_bytes',
            )
        }
        tasks = _builds
        running = [tid for tid, item in tasks.items() if item.get('status') in ('queued', 'downloading', 'building')]
    snapshot['running_tasks'] = len(running)
    if with_log:
        snapshot['log_cursor'] = snapshot.get('log_bytes') or 0
    return snapshot


def _update_task(task, **fields):
    with _builds_lock:
        task.update(fields)


def _append_log(task, text):
    path = task.get('log_path')
    if not path:
        return
    try:
        with open(path, 'a', encoding='utf-8', errors='replace') as handle:
            handle.write(text if text.endswith('\n') else text + '\n')
    except OSError:
        pass
    with _builds_lock:
        try:
            task['log_bytes'] = os.path.getsize(path)
        except OSError:
            task['log_bytes'] = task.get('log_bytes') or 0


def _download_onnx(url, dest, task):
    request = urllib.request.Request(url, headers={'User-Agent': 'easyaiot-assets/1.0'})
    downloaded = 0
    with urllib.request.urlopen(request, timeout=ONNX_DOWNLOAD_TIMEOUT) as response, open(dest, 'wb') as handle:
        while True:
            chunk = response.read(1024 * 256)
            if not chunk:
                break
            downloaded += len(chunk)
            if downloaded > ONNX_MAX_BYTES:
                raise RuntimeError('onnx 文件超过上限 %d MB' % (ONNX_MAX_BYTES // 1024 // 1024))
            handle.write(chunk)
    if downloaded <= 0:
        raise RuntimeError('onnx 下载为空文件')
    return downloaded


def _build_worker(task, onnx_path, engine_path, calibration_cache, env_extra):
    started = time.time()
    try:
        _update_task(task, status='building', started_at=int(started))
        cmd = [
            'bash', BUILD_SCRIPT, onnx_path, engine_path,
            task['precision'],
        ]
        if calibration_cache:
            cmd.append(calibration_cache)
        env = os.environ.copy()
        # 构建脚本按以下环境变量决定是否自动上报六项元数据到平台
        env.update(env_extra)
        _append_log(task, '[build] %s' % ' '.join(cmd))
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            errors='replace',
            env=env,
            cwd=os.path.dirname(BUILD_SCRIPT) or None,
        )
        assert process.stdout is not None
        for line in process.stdout:
            _append_log(task, line.rstrip('\n'))
        exit_code = process.wait(timeout=BUILD_MAX_SECONDS)
        duration_ms = int((time.time() - started) * 1000)
        if exit_code != 0:
            _update_task(
                task, status='failed', exit_code=exit_code, duration_ms=duration_ms,
                finished_at=int(time.time()), error='构建脚本退出码 %d' % exit_code,
            )
            _append_log(task, '[build] 失败：退出码 %d（耗时 %dms）' % (exit_code, duration_ms))
            return
        if not (os.path.isfile(engine_path) and os.path.getsize(engine_path) > 0):
            _update_task(
                task, status='failed', exit_code=0, duration_ms=duration_ms,
                finished_at=int(time.time()), error='构建脚本成功但未生成 engine：%s' % engine_path,
            )
            return
        engine_md5, engine_size = _file_digest(engine_path)
        # 脚本自己打印的登记结果（含「秒传」字样）用于前端展示
        register = '秒传' if '秒传' in _read_log_text(task) else ('ok' if '制品登记成功' in _read_log_text(task) else '')
        _update_task(
            task, status='success', exit_code=0, duration_ms=duration_ms,
            finished_at=int(time.time()), engine_md5=engine_md5,
            engine_size=engine_size, register=register,
        )
        _append_log(task, '[build] 完成：%s（%d 字节，耗时 %dms）' % (engine_path, engine_size, duration_ms))
    except subprocess.TimeoutExpired:
        _update_task(
            task, status='failed', exit_code=-1,
            duration_ms=int((time.time() - started) * 1000),
            finished_at=int(time.time()), error='构建超时（>%ds）' % BUILD_MAX_SECONDS,
        )
        try:
            process.kill()
        except Exception:  # noqa: BLE001 进程可能已退出
            pass
    except Exception as exc:  # noqa: BLE001 构建线程必须兜底，否则任务永远卡在 building
        logger.exception('构建 engine 失败 task=%s', task.get('task_id'))
        _update_task(
            task, status='failed', exit_code=-1,
            duration_ms=int((time.time() - started) * 1000),
            finished_at=int(time.time()), error=str(exc),
        )
        _append_log(task, '[build] 异常：%s' % exc)


def _file_digest(path):
    digest = hashlib.md5()
    size = 0
    with open(path, 'rb') as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b''):
            digest.update(chunk)
            size += len(chunk)
    return digest.hexdigest(), size


def _read_log_text(task, limit=20000):
    path = task.get('log_path')
    if not path or not os.path.isfile(path):
        return ''
    try:
        with open(path, 'r', encoding='utf-8', errors='replace') as handle:
            return handle.read()[-limit:]
    except OSError:
        return ''


def _read_log_chunk(task, cursor):
    path = task.get('log_path')
    if not path or not os.path.isfile(path):
        return '', int(cursor or 0), True
    try:
        size = os.path.getsize(path)
    except OSError:
        return '', int(cursor or 0), True
    start = max(int(cursor or 0), 0)
    if start > size:
        start = 0
    with open(path, 'rb') as handle:
        handle.seek(start)
        chunk = handle.read(LOG_CHUNK_BYTES)
    text = chunk.decode('utf-8', errors='replace')
    new_cursor = start + len(chunk)
    eof = new_cursor >= size
    return text, new_cursor, eof


def _safe_build_dir(raw, default):
    """构建产物/工作目录同样必须落在白名单内；不合法时返回 None。"""
    logical = os.path.abspath(raw or default)
    allowed = os.path.realpath(ALLOWED_ROOT)
    if logical == allowed or logical.startswith(allowed + os.sep):
        return logical
    try:
        real = os.path.realpath(logical)
        if real == allowed or real.startswith(allowed + os.sep):
            return logical
    except OSError:
        return None
    return None


def _segment(value, default='model'):
    text = re.sub(r'[^0-9A-Za-z._-]+', '_', str(value or '')).strip('_.')
    return text or default


def _start_build(payload):
    """创建并启动构建任务；返回 (task_snapshot, http_status, message)。"""
    onnx_url = str(payload.get('onnx_url') or '').strip()
    onnx_path = str(payload.get('onnx_path') or '').strip()
    if not onnx_url and not onnx_path:
        return None, 400, '缺少必要参数：onnx_url（或 onnx_path）'

    precision = str(payload.get('precision') or 'fp16').strip().lower()
    if precision not in ENGINE_PRECISIONS:
        return None, 400, '精度仅支持 fp16|int8|fp32'

    meta = _script_meta()
    if not meta['exists']:
        return None, 400, '构建脚本不存在：%s（可用 BUILD_ENGINE_SCRIPT 覆盖）' % meta['path']

    model_id = payload.get('model_id')
    try:
        model_id = int(model_id) if str(model_id or '').strip() else None
    except (TypeError, ValueError):
        model_id = None

    alias = _segment(payload.get('alias') or (('model-%s' % model_id) if model_id else 'model'))
    output_dir = _safe_build_dir(payload.get('output_dir'), BUILD_OUTPUT_DIR)
    if not output_dir:
        return None, 403, '输出目录不在白名单内：%s' % payload.get('output_dir')
    work_root = _safe_build_dir(BUILD_WORK_DIR, BUILD_WORK_DIR)
    if not work_root:
        return None, 400, '构建工作目录不在白名单内：%s' % BUILD_WORK_DIR

    engine_path = os.path.join(output_dir, '%s-%s.engine' % (alias, precision))

    # 同一产物路径已有任务在跑时直接复用，避免重复抢占 GPU（脚本自身也有文件锁）
    with _builds_lock:
        for existing in _builds.values():
            if existing.get('engine_path') == engine_path and existing.get('status') in (
                'queued', 'downloading', 'building'
            ):
                return _task_snapshot(existing), 200, '复用进行中的构建任务'
        if len(_builds) >= BUILD_MAX_TASKS:
            done = sorted(
                (item for item in _builds.values() if item.get('status') in ('success', 'failed')),
                key=lambda item: item.get('finished_at') or 0,
            )
            for item in done[:max(len(_builds) - BUILD_MAX_TASKS + 1, 1)]:
                _builds.pop(item['task_id'], None)

    task_id = time.strftime('%Y%m%d%H%M%S') + '-' + uuid.uuid4().hex[:8]
    work_dir = os.path.join(work_root, task_id)
    try:
        os.makedirs(work_dir, exist_ok=True)
        os.makedirs(output_dir, exist_ok=True)
    except OSError as exc:
        return None, 500, '创建构建目录失败：%s' % exc

    onnx_name = _segment(payload.get('onnx_name') or os.path.basename(urllib.parse.urlparse(onnx_url).path), 'model.onnx')
    if not onnx_name.lower().endswith('.onnx'):
        onnx_name += '.onnx'

    task = {
        'task_id': task_id,
        'status': 'downloading' if onnx_url else 'queued',
        'model_id': model_id,
        'precision': precision,
        'alias': alias,
        'onnx_name': onnx_name,
        'onnx_path': onnx_path or os.path.join(work_dir, onnx_name),
        'engine_path': engine_path,
        'engine_md5': '',
        'engine_size': 0,
        'exit_code': None,
        'error': '',
        'duration_ms': 0,
        'started_at': None,
        'finished_at': None,
        'scripts_version': meta['scripts_version'],
        'register': '',
        'log_path': os.path.join(work_dir, 'build.log'),
        'log_bytes': 0,
    }
    with _builds_lock:
        _builds[task_id] = task

    # 发布类别文件：显式给出 names 时写 <output_dir>/<alias>.names（GPU-PIPELINE 约定）
    names = payload.get('names')
    if names:
        if isinstance(names, (list, tuple)):
            names_text = '\n'.join(str(item) for item in names)
        else:
            names_text = str(names).replace('\\n', '\n')
        names_path = os.path.join(output_dir, '%s.names' % alias)
        try:
            with open(names_path, 'w', encoding='utf-8') as handle:
                handle.write(names_text if names_text.endswith('\n') else names_text + '\n')
            with _builds_lock:
                task['names_path'] = names_path
            _append_log(task, '[build] 已写入类别文件 %s' % names_path)
        except OSError as exc:
            _append_log(task, '[build] 写入类别文件失败 %s: %s' % (names_path, exc))

    env_extra = {}
    easyaiot_api = str(payload.get('easyaiot_api') or '').strip()
    register_model_id = payload.get('register_model_id') or model_id
    if easyaiot_api and register_model_id:
        env_extra['EASYAIOT_API'] = easyaiot_api
        env_extra['EASYAIOT_MODEL_ID'] = str(register_model_id)
    if str(payload.get('force_rebuild') or '').strip().lower() in ('1', 'true', 'yes', 'on'):
        env_extra['FORCE_REBUILD'] = '1'
    if str(payload.get('int8_qdq_onnx') or '').strip().lower() in ('1', 'true', 'yes', 'on'):
        env_extra['TRT_INT8_QDQ_ONNX'] = '1'

    engine_path_local = engine_path
    calibration_cache = str(payload.get('calibration_cache') or '').strip()

    def _runner():
        try:
            if onnx_url:
                _append_log(task, '[build] 下载 onnx：%s' % onnx_url)
                size = _download_onnx(onnx_url, task['onnx_path'], task)
                _append_log(task, '[build] onnx 已下载 %d 字节 -> %s' % (size, task['onnx_path']))
                _update_task(task, status='queued')
            if not (os.path.isfile(task['onnx_path']) and os.path.getsize(task['onnx_path']) > 0):
                raise RuntimeError('onnx 文件不存在或为空：%s' % task['onnx_path'])
            _build_worker(task, task['onnx_path'], engine_path_local, calibration_cache, env_extra)
        except Exception as exc:  # noqa: BLE001 下载阶段失败也要落到任务状态
            logger.exception('构建任务准备失败 task=%s', task_id)
            _update_task(
                task, status='failed', exit_code=-1, error=str(exc),
                finished_at=int(time.time()),
            )
            _append_log(task, '[build] 失败：%s' % exc)

    threading.Thread(target=_runner, name='build-%s' % task_id, daemon=True).start()
    return _task_snapshot(task), 200, 'success'


class AssetsHandler(BaseHTTPRequestHandler):
    server_version = 'EasyAIoT-Assets/1.0'
    sys_version = ''

    def _send(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path in ('/health', '/healthz'):
            self._send(200, {
                'code': 0,
                'msg': 'success',
                'data': {'status': 'ok', 'service': 'easyaiot-assets', 'port': LISTEN_PORT},
            })
            return
        if parsed.path == '/assets':
            raw = (parse_qs(parsed.query).get('root') or [DEFAULT_SCAN_ROOT])[0]
            safe = _safe_root(raw)
            if not safe:
                self._send(403, {'code': 403, 'msg': f'路径不在白名单内：{raw}', 'data': None})
                return
            if not os.path.isdir(safe):
                self._send(200, {
                    'code': 0,
                    'msg': 'success',
                    'data': {
                        'root': safe, 'dirs': [], 'engineCount': 0, 'namesCount': 0,
                        'exists': False, **_script_fields(),
                    },
                })
                return
            try:
                data = _scan_cached(safe)
            except Exception as exc:  # noqa: BLE001 只读探测，统一返回错误体
                logger.exception('扫描 %s 失败', safe)
                self._send(500, {'code': 500, 'msg': f'扫描失败：{exc}', 'data': None})
                return
            data.update(_script_fields())
            self._send(200, {'code': 0, 'msg': 'success', 'data': data})
            return
        if parsed.path == '/preflight':
            query = parse_qs(parsed.query)
            cache_dir = (query.get('cache_dir') or [DEFAULT_ENGINE_CACHE_DIR])[0]
            try:
                data = _preflight(cache_dir)
            except Exception as exc:  # noqa: BLE001 预检失败统一返回错误体
                logger.exception('预检失败 cache_dir=%s', cache_dir)
                self._send(500, {'code': 500, 'msg': f'预检失败：{exc}', 'data': None})
                return
            self._send(200, {'code': 0, 'msg': 'success', 'data': data})
            return
        if parsed.path == '/build_engine/status':
            query = parse_qs(parsed.query)
            task_id = (query.get('task_id') or [''])[0]
            with _builds_lock:
                task = _builds.get(task_id)
            if not task:
                self._send(404, {'code': 404, 'msg': f'构建任务不存在：{task_id}', 'data': None})
                return
            self._send(200, {'code': 0, 'msg': 'success', 'data': _task_snapshot(task)})
            return
        if parsed.path == '/build_engine/log':
            query = parse_qs(parsed.query)
            task_id = (query.get('task_id') or [''])[0]
            with _builds_lock:
                task = _builds.get(task_id)
            if not task:
                self._send(404, {'code': 404, 'msg': f'构建任务不存在：{task_id}', 'data': None})
                return
            try:
                cursor = int((query.get('cursor') or ['0'])[0] or 0)
            except ValueError:
                cursor = 0
            chunk, new_cursor, eof = _read_log_chunk(task, cursor)
            self._send(200, {
                'code': 0,
                'msg': 'success',
                'data': {
                    'task_id': task_id,
                    'status': task.get('status'),
                    'chunk': chunk,
                    'cursor': new_cursor,
                    'eof': eof,
                    'error': task.get('error') or '',
                },
            })
            return
        if parsed.path == '/build_engine/tasks':
            with _builds_lock:
                items = [_task_snapshot(task) for task in _builds.values()]
            items.sort(key=lambda item: item.get('started_at') or 0, reverse=True)
            self._send(200, {'code': 0, 'msg': 'success', 'data': {'items': items}})
            return
        self._send(404, {'code': 404, 'msg': f'未知路径：{parsed.path}', 'data': None})

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path != '/build_engine':
            self._send(405, {'code': 405, 'msg': '只支持 GET 与 POST /build_engine', 'data': None})
            return
        try:
            length = int(self.headers.get('Content-Length') or 0)
            raw = self.rfile.read(length) if length > 0 else b'{}'
            payload = json.loads(raw.decode('utf-8') or '{}')
            if not isinstance(payload, dict):
                raise ValueError('请求体必须是 JSON 对象')
        except (ValueError, UnicodeDecodeError) as exc:
            self._send(400, {'code': 400, 'msg': f'请求体解析失败：{exc}', 'data': None})
            return
        try:
            snapshot, status, message = _start_build(payload)
        except Exception as exc:  # noqa: BLE001 构建入口兜底
            logger.exception('启动构建失败')
            self._send(500, {'code': 500, 'msg': f'启动构建失败：{exc}', 'data': None})
            return
        if snapshot is None:
            self._send(status, {'code': status, 'msg': message, 'data': None})
            return
        self._send(status, {'code': 0, 'msg': message, 'data': snapshot})

    def do_PUT(self):
        self._send(405, {'code': 405, 'msg': '只支持 GET 与 POST /build_engine', 'data': None})

    do_DELETE = do_PUT

    def log_message(self, fmt, *args):
        logger.info('%s %s', self.address_string(), fmt % args)


def create_server():
    server = ThreadingHTTPServer((LISTEN_HOST, LISTEN_PORT), AssetsHandler)
    server.daemon_threads = True
    return server


def run_server():
    logger.info('节点资产服务启动 %s:%s（白名单 %s）', LISTEN_HOST, LISTEN_PORT, ALLOWED_ROOT)
    create_server().serve_forever()


if __name__ == '__main__':
    run_server()