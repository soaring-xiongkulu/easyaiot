#!/usr/bin/env python3
"""
自研 TensorRT 引擎的平台契约壳（与 run_deploy.py 同构）

平台通过 iot-node 的 deploy_workload 拉起本脚本，注入 MODEL_PATH / SERVICE_ID /
PORT / MINIO_* 等环境变量。本脚本只做平台侧契约，不介入引擎内部实现：

1. 把 MODEL_PATH 解析为节点本地 engine 文件（MinIO / http(s) 地址自动下载）
2. 按 TRT_ENGINE_CMD 拉起自研 TRT 进程（或接管 TRT_ENGINE_BASE_URL 已运行的进程）
3. 暴露平台约定的 GET /health、POST /inference（以及 /stop、/restart）
4. 向 AI 模块上报心跳，复用既有 inference_endpoint 回写与状态流转

这样「allocate_node → deploy_workload → 心跳/endpoint 回写」链路完全复用，
模型仍由节点从 MinIO 拉取，引擎保持纯自研 TensorRT。

环境变量
--------
平台注入（与 run_deploy.py 一致）
  MODEL_PATH     引擎文件路径：本地绝对路径 / http(s) URL / MinIO 对象地址（必填）
  MODEL_ID / MODEL_VERSION / SERVICE_ID / SERVICE_NAME / SERVER_IP / PORT / LOG_PATH
  MINIO_ENDPOINT / MINIO_ACCESS_KEY / MINIO_SECRET_KEY / MINIO_SECURE
  MINIO_BUCKET   裸对象名下载时使用的 bucket，默认 models
  AI_SERVICE_API AI 模块地址，心跳上报用

引擎契约（本脚本新增）
  TRT_ENGINE_CMD          启动命令模板，占位符 {model} {model_dir} {classes} {port} {service_id} {model_id}
                          cli 模式另支持 {image} {conf} {iou}
  TRT_ENGINE_CLASSES_PATH 类别名文件（{classes} 占位符取值），如节点上的 coco.names
  TRT_ENGINE_MODE         service（默认，子进程自带 HTTP）| cli（每请求执行一次命令）
  TRT_ENGINE_BASE_URL     已运行引擎的 HTTP 地址；设置后不再启动子进程
  TRT_ENGINE_HTTP_PORT    子进程 HTTP 端口，默认自动分配
  TRT_ENGINE_HEALTH_PATH  默认 /health
  TRT_ENGINE_INFER_PATH   默认 /inference
  TRT_ENGINE_READY_TIMEOUT 等待引擎就绪的秒数，默认 180
  TRT_ENGINE_RESTART_LIMIT 进程异常退出的最大自动重启次数，默认 5
  TRT_ENGINE_MODEL_DIR    engine 缓存目录，默认 <AI_ROOT>/models/<MODEL_ID>

pipeline 模式（TRT_PIPELINE_MODE=1，一路流 + 一组引擎 + 画框推流）
  TRT_PIPELINE_MODE       1 表示走 gst 拉流 | gpu_pipeline 多 --model 推流分支
  TRT_PIPELINE_SPEC       引擎清单 JSON：{"width":704,"height":576,"fps":25,
                          "infer_every":2,"models":[{"engine":"models/x.engine",
                          "classes":"models/coco.names","conf":0.35,"nms":0.45,"tag":"person"}]}
  TRT_PIPELINE_INPUT      视频源：rtsp://... 或 /dev/video0（USB 摄像头）
  TRT_PIPELINE_OUTPUT     推流地址 rtmp://...；为空则 --no-rtmp
  TRT_PIPELINE_BIN        gpu_pipeline 路径，默认 /opt/easyaiot/GPU-PIPELINE/build/gpu_pipeline
  TRT_PIPELINE_BIN_MULTI  多路模式二进制，默认与 TRT_PIPELINE_BIN 同目录的 gpu_pipeline.multi
  TRT_PIPELINE_WIDTH/HEIGHT/FPS/INFER_EVERY 覆盖 spec 顶层同名参数

多路模式（spec 里出现非空 streams 数组即启用，此时忽略 TRT_PIPELINE_INPUT）
  {"streams":[{"name":"hk76","input":"rtsp://.../102","width":704,"height":576,
               "fps":25,"infer_every":3,"push_url":"rtmp://.../ai/hk76_sub",
               "live_push_url":"rtmp://.../live/hk76_sub",
               "models":[{"engine":"models/x.engine","classes":"models/coco.names",
                          "conf":0.35,"nms":0.45,"tag":"person"}]},
              {"name":"usb","input":"/dev/video0","width":640,"height":480,
               "fps":25,"infer_every":2,"v4l2_ctrl":"exposure_auto=1,exposure_absolute=150,gain=60",
               "push_url":"rtmp://.../live/usbcam","models":[...]}]}
  本脚本为每路生成 FIFO 和解码进程，再用 gpu_pipeline --streams 单进程承载全部流，
  共享同一份 CUDA 上下文与引擎实例；/health 会额外返回各流 fps/infer_ms。

引擎侧返回约定（/inference）
  顶层直接给结果对象，或 {code,msg,data}；检测框列表键名支持
  predictions / detections / boxes / results / objects；
  单框字段支持 class|class_id|cls、class_name|label|name、
  confidence|score|conf、bbox|box|xyxy。本脚本会归一化成平台的
  {code,msg,data:{predictions:[{class,class_name,confidence,bbox}]}}。
"""
import hashlib
import json
import logging
import os
import re
import shlex
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

MODEL_FORMAT = os.getenv('MODEL_FORMAT', 'tensorrt').strip().lower() or 'tensorrt'
ENGINE_MODES = ('service', 'cli')

# pipeline 模式：一路流 + 一组引擎 + 画框推流（TRT_PIPELINE_MODE=1 时生效）
PIPELINE_MODE = (os.getenv('TRT_PIPELINE_MODE') or '').strip().lower() in ('1', 'true', 'yes', 'on')
PIPELINE_WARMUP_SECONDS = 60
PIPELINE_FRAME_FRESH_SECONDS = 15

PREDICTION_LIST_KEYS = ('predictions', 'detections', 'boxes', 'results', 'objects')
CLASS_KEYS = ('class', 'class_id', 'cls', 'label_id', 'category_id')
NAME_KEYS = ('class_name', 'label', 'name', 'category')
CONF_KEYS = ('confidence', 'score', 'conf', 'probability')
BBOX_KEYS = ('bbox', 'box', 'xyxy', 'rect')

_state = {
    'engine_ready': False,
    'engine_pid': None,
    'engine_mode': 'service',
    'engine_base_url': '',
    'model_path': '',
    'last_error': '',
    'stopping': False,
    'restart_count': 0,
}
_state_lock = threading.Lock()
_engine_process = None
_engine_process_lock = threading.Lock()

# pipeline 模式独立状态：进程 + 最近一帧检测结果 + 最新 [STAT]
_pipeline_process = None
_pipeline_lock = threading.Lock()
_pipeline_state = {
    'ready': False,
    'pid': None,
    'fps': None,
    'infer_ms': None,
    'last_frame_ts': None,
    'last_predictions': [],
    'started_at': None,
    'last_error': '',
    'restart_count': 0,
    'command': '',
}

logger = logging.getLogger('trt_deploy')
logger.setLevel(logging.INFO)
logger.propagate = False


def _service_log_dir() -> str:
    log_path = os.getenv('LOG_PATH')
    if log_path:
        return log_path
    ai_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    return os.path.join(ai_root, 'logs', str(os.getenv('SERVICE_ID', 'unknown')))


def _setup_logging() -> None:
    log_dir = _service_log_dir()
    try:
        os.makedirs(log_dir, exist_ok=True)
    except OSError as exc:
        print('[TRT] 创建日志目录失败 %s: %s' % (log_dir, exc), file=sys.stderr)
        log_dir = tempfile.mkdtemp(prefix='trt_log_')
    fmt = logging.Formatter('[TRT] %(asctime)s - %(levelname)s - %(message)s')
    try:
        file_handler = logging.FileHandler(
            os.path.join(log_dir, datetime.now().strftime('%Y-%m-%d') + '.log'),
            encoding='utf-8',
        )
        file_handler.setFormatter(fmt)
        logger.addHandler(file_handler)
    except OSError as exc:
        print('[TRT] 日志文件不可写: %s' % exc, file=sys.stderr)
    console = logging.StreamHandler(sys.stderr)
    console.setFormatter(fmt)
    logger.addHandler(console)


def _env_int(name: str, default: int) -> int:
    raw = os.getenv(name)
    if not raw:
        return default
    try:
        return int(str(raw).strip())
    except (TypeError, ValueError):
        logger.warning('%s=%s 不是整数，使用默认值 %s', name, raw, default)
        return default


def _minio_scheme() -> str:
    secure = (os.getenv('MINIO_SECURE') or '').strip().lower()
    return 'https' if secure in ('1', 'true', 'yes', 'on') else 'http'


def _ai_root() -> str:
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _model_dir() -> str:
    explicit = (os.getenv('TRT_ENGINE_MODEL_DIR') or '').strip()
    if explicit:
        return explicit
    model_id = (os.getenv('MODEL_ID') or 'unknown').strip() or 'unknown'
    return os.path.join(_ai_root(), 'models', model_id)


def _engine_suffix(path: str) -> str:
    suffix = os.path.splitext(path or '')[1].lower()
    return suffix if suffix in ('.engine', '.plan', '.trt') else '.engine'


def _download(url: str, dest: str, timeout: int = 600) -> tuple:
    """流式下载到 dest，先写临时文件再原子替换，避免半截文件被当成可用引擎。"""
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    tmp_dest = dest + '.part'
    try:
        request = Request(url, headers={'User-Agent': 'easyaiot-trt-deploy'})
        with urlopen(request, timeout=timeout) as response, open(tmp_dest, 'wb') as handle:
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                handle.write(chunk)
        if not os.path.isfile(tmp_dest) or os.path.getsize(tmp_dest) == 0:
            raise ValueError('下载内容为空')
        os.replace(tmp_dest, dest)
        return True, ''
    except (HTTPError, URLError, ValueError, OSError) as exc:
        if os.path.exists(tmp_dest):
            try:
                os.remove(tmp_dest)
            except OSError:
                pass
        return False, str(exc)


def _object_url_from_minio(ref: str) -> str:
    """把 MinIO 对象地址换算成可直连的下载 URL。

    支持三种写法：
      /api/v1/buckets/{bucket}/objects/download?prefix={key}
      {bucket}/{key}（首段命中 MINIO_BUCKET 或已知模型桶）
      {key}（按 MINIO_BUCKET 处理）
    """
    endpoint = (os.getenv('MINIO_ENDPOINT') or '').strip().rstrip('/')
    if not endpoint:
        return ''
    default_bucket = (os.getenv('MINIO_BUCKET') or 'models').strip() or 'models'
    parsed = urlparse(ref)
    if parsed.path.startswith('/api/v1/buckets/'):
        prefix = ''
        for item in (parsed.query or '').split('&'):
            if item.startswith('prefix='):
                prefix = item[len('prefix='):]
                break
        bucket = parsed.path.split('/api/v1/buckets/', 1)[1].split('/')[0]
        key = prefix
    else:
        parts = parsed.path.lstrip('/').split('/', 1)
        if len(parts) == 2 and parts[0] in (default_bucket, 'models', 'datasets'):
            bucket, key = parts[0], parts[1]
        else:
            bucket, key = default_bucket, parsed.path.lstrip('/')
    if not bucket or not key:
        return ''
    return '%s://%s/%s/%s' % (_minio_scheme(), endpoint, bucket, key)


def resolve_engine_file(model_ref: str) -> tuple:
    """解析 MODEL_PATH → 节点本地 engine 文件路径。返回 (path, error)。"""
    ref = (model_ref or '').strip()
    if not ref:
        return '', 'MODEL_PATH 未设置'

    if os.path.isfile(ref) and os.path.getsize(ref) > 0:
        return ref, ''

    lower = ref.lower()
    if lower.startswith(('http://', 'https://')):
        dest = os.path.join(_model_dir(), 'model' + _engine_suffix(urlparse(ref).path))
        if os.path.isfile(dest) and os.path.getsize(dest) > 0:
            logger.info('engine 已缓存: %s', dest)
            return dest, ''
        logger.info('从 URL 下载 engine: %s', ref)
        ok, error = _download(ref, dest)
        if ok:
            logger.info('engine 下载完成: %s (%s 字节)', dest, os.path.getsize(dest))
            return dest, ''
        return '', 'engine 下载失败: %s' % error

    # MinIO 对象地址：优先经 AI 模块代理（同源鉴权已由平台处理），再退回直连 MinIO
    ai_api = (os.getenv('AI_SERVICE_API') or '').strip().rstrip('/')
    candidate_urls = []
    if ref.startswith('/api/v1/buckets/') and ai_api:
        candidate_urls.append(ai_api + ref)
    minio_url = _object_url_from_minio(ref)
    if minio_url:
        candidate_urls.append(minio_url)

    if not candidate_urls:
        return '', '模型文件不存在且无法从 MinIO 下载: %s' % ref

    dest = os.path.join(_model_dir(), 'model' + _engine_suffix(ref))
    if os.path.isfile(dest) and os.path.getsize(dest) > 0:
        logger.info('engine 已缓存: %s', dest)
        return dest, ''

    errors = []
    for url in candidate_urls:
        logger.info('从 MinIO 拉取 engine: %s', url)
        ok, error = _download(url, dest)
        if ok:
            logger.info('engine 下载完成: %s (%s 字节)', dest, os.path.getsize(dest))
            return dest, ''
        errors.append('%s -> %s' % (url, error))
    return '', 'engine 下载失败: %s' % '; '.join(errors)


def _pick(mapping: dict, keys: tuple):
    for key in keys:
        if key in mapping and mapping[key] is not None:
            return mapping[key]
    return None


def _normalize_prediction(item) -> dict:
    """把引擎自研输出的一行结果对齐到平台字段。"""
    if not isinstance(item, dict):
        return {}
    class_id = _pick(item, CLASS_KEYS)
    class_name = _pick(item, NAME_KEYS)
    confidence = _pick(item, CONF_KEYS)
    bbox = _pick(item, BBOX_KEYS)
    normalized = {}
    if class_id is not None:
        try:
            normalized['class'] = int(class_id)
        except (TypeError, ValueError):
            normalized['class'] = class_id
    if class_name is not None:
        normalized['class_name'] = str(class_name)
    elif isinstance(class_id, (int, float)):
        normalized['class_name'] = str(int(class_id))
    if confidence is not None:
        try:
            normalized['confidence'] = float(confidence)
        except (TypeError, ValueError):
            pass
    if isinstance(bbox, (list, tuple)) and len(bbox) >= 4:
        try:
            normalized['bbox'] = [float(bbox[index]) for index in range(4)]
        except (TypeError, ValueError):
            pass
    elif isinstance(bbox, dict):
        left = bbox.get('x1', bbox.get('left'))
        top = bbox.get('y1', bbox.get('top'))
        right = bbox.get('x2', bbox.get('right'))
        bottom = bbox.get('y2', bbox.get('bottom'))
        if None not in (left, top, right, bottom):
            try:
                normalized['bbox'] = [float(left), float(top), float(right), float(bottom)]
            except (TypeError, ValueError):
                pass
    return normalized


def _find_predictions(payload):
    """在引擎/平台两种返回结构里定位检测框列表。"""
    if isinstance(payload, list):
        return payload
    if not isinstance(payload, dict):
        return None
    for key in PREDICTION_LIST_KEYS:
        value = payload.get(key)
        if isinstance(value, list):
            return value
    data = payload.get('data')
    if isinstance(data, dict):
        for key in PREDICTION_LIST_KEYS:
            value = data.get(key)
            if isinstance(value, list):
                return value
    return None


def normalize_inference_payload(payload: dict, model_path: str) -> dict:
    """把引擎输出包装成平台 /inference 契约。"""
    if not isinstance(payload, dict):
        payload = {'predictions': payload if isinstance(payload, list) else []}
    if payload.get('code') not in (None, 0, '0') and payload.get('msg'):
        return {
            'code': payload.get('code'),
            'msg': payload.get('msg'),
            'data': payload.get('data') if isinstance(payload.get('data'), dict) else {},
        }

    raw_predictions = _find_predictions(payload)
    if raw_predictions is None:
        return {
            'code': 502,
            'msg': '引擎返回结构不符合契约：未找到检测框列表（%s）'
                   % '|'.join(PREDICTION_LIST_KEYS),
            'data': {},
        }

    predictions = []
    for item in raw_predictions:
        normalized = _normalize_prediction(item)
        if normalized:
            predictions.append(normalized)

    data = {'predictions': predictions}
    source_data = payload.get('data') if isinstance(payload.get('data'), dict) else payload
    for key in ('result_image_path', 'result_image_base64', 'cost_ms', 'inference_time'):
        if key in source_data and source_data.get(key) is not None:
            data[key] = source_data[key]
    if model_path:
        data['model_path'] = model_path
    return {'code': 0, 'msg': '推理成功', 'data': data}


def _local_ip() -> str:
    explicit = (os.getenv('POD_IP') or os.getenv('SERVER_IP') or '').strip()
    if explicit:
        return explicit
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.connect(('8.8.8.8', 80))
        ip = sock.getsockname()[0]
        sock.close()
        return ip
    except OSError:
        return '127.0.0.1'


def _service_name() -> str:
    explicit = (os.getenv('SERVICE_NAME') or '').strip()
    if explicit:
        return explicit
    model_id = (os.getenv('MODEL_ID') or 'unknown').strip() or 'unknown'
    version = (os.getenv('MODEL_VERSION') or 'V1.0.0').strip() or 'V1.0.0'
    return 'model_%s_%s_%s' % (model_id, MODEL_FORMAT, version)


def _free_port() -> int:
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.bind(('127.0.0.1', 0))
        return sock.getsockname()[1]
    finally:
        sock.close()


def _tcp_ready(host: str, port: int, timeout: float = 1.0) -> bool:
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(timeout)
    try:
        sock.connect((host, int(port)))
        return True
    except (OSError, ValueError):
        return False
    finally:
        try:
            sock.close()
        except OSError:
            pass


def _engine_endpoint() -> str:
    base = _state.get('engine_base_url') or ''
    if base:
        return base.rstrip('/')
    explicit = (os.getenv('TRT_ENGINE_BASE_URL') or '').strip()
    if explicit:
        return explicit.rstrip('/')
    port = _env_int('TRT_ENGINE_HTTP_PORT', 0)
    if port:
        return 'http://127.0.0.1:%s' % port
    return ''


def _engine_classes_path() -> str:
    return (os.getenv('TRT_ENGINE_CLASSES_PATH') or '').strip()


def _render_engine_cmd(template: str, model_path: str, engine_port: int) -> list:
    values = {
        'model': model_path,
        'model_dir': os.path.dirname(model_path or ''),
        'classes': _engine_classes_path(),
        'port': str(engine_port),
        'service_id': (os.getenv('SERVICE_ID') or '').strip(),
        'model_id': (os.getenv('MODEL_ID') or '').strip(),
    }
    rendered = template
    for key, value in values.items():
        rendered = rendered.replace('{%s}' % key, value)
    return shlex.split(rendered)


def _start_engine() -> tuple:
    """拉起自研引擎进程。返回 (ok, error)。"""
    global _engine_process
    template = (os.getenv('TRT_ENGINE_CMD') or '').strip()
    if not template:
        return False, 'TRT_ENGINE_CMD 未配置：请填写拉起自研 TRT 进程的命令模板'

    model_path = _state.get('model_path') or ''
    engine_port = _env_int('TRT_ENGINE_HTTP_PORT', 0) or _free_port()
    command = _render_engine_cmd(template, model_path, engine_port)
    if not command:
        return False, 'TRT_ENGINE_CMD 解析为空'

    log_dir = _service_log_dir()
    os.makedirs(log_dir, exist_ok=True)
    stdout_path = os.path.join(log_dir, 'engine.stdout.log')
    try:
        stdout_handle = open(stdout_path, 'ab', buffering=0)
    except OSError as exc:
        return False, '引擎日志不可写: %s' % exc

    env = os.environ.copy()
    env['PYTHONUNBUFFERED'] = '1'
    env['MODEL_PATH'] = model_path
    env['TRT_ENGINE_HTTP_PORT'] = str(engine_port)
    try:
        process = subprocess.Popen(
            command,
            cwd=os.path.dirname(model_path) or None,
            env=env,
            stdout=stdout_handle,
            stderr=subprocess.STDOUT,
        )
    except (OSError, ValueError) as exc:
        stdout_handle.close()
        return False, '引擎进程启动失败: %s（命令: %s）' % (exc, ' '.join(command))
    finally:
        try:
            stdout_handle.close()
        except OSError:
            pass

    with _engine_process_lock:
        _engine_process = process
    with _state_lock:
        _state['engine_pid'] = process.pid
        _state['engine_base_url'] = 'http://127.0.0.1:%s' % engine_port
    logger.info('自研引擎已拉起 pid=%s port=%s cmd=%s', process.pid, engine_port, ' '.join(command))
    return True, ''


def _wait_engine_ready(timeout: int) -> tuple:
    """等待引擎就绪：先等 TCP 端口，再按需探 HTTP 健康路径。"""
    mode = _state.get('engine_mode')
    if mode == 'cli':
        return True, ''
    base = _engine_endpoint()
    if not base:
        return False, '无法确定引擎地址（TRT_ENGINE_BASE_URL / TRT_ENGINE_HTTP_PORT 均未就绪）'
    parsed = urlparse(base)
    host = parsed.hostname or '127.0.0.1'
    port = parsed.port or 80
    health_path = (os.getenv('TRT_ENGINE_HEALTH_PATH') or '/health').strip() or '/health'

    deadline = time.time() + max(5, timeout)
    last_error = ''
    while time.time() < deadline:
        process = _engine_process
        if process is not None and process.poll() is not None:
            return False, '引擎进程已退出 returncode=%s，查看 engine.stdout.log' % process.returncode
        if _tcp_ready(host, port):
            try:
                request = Request(base + health_path, headers={'User-Agent': 'easyaiot-trt-deploy'})
                with urlopen(request, timeout=3) as response:
                    if response.status < 500:
                        logger.info('引擎就绪: %s%s HTTP %s', base, health_path, response.status)
                        return True, ''
                    last_error = 'health HTTP %s' % response.status
            except HTTPError as exc:
                if exc.code < 500:
                    logger.info('引擎就绪: %s%s HTTP %s', base, health_path, exc.code)
                    return True, ''
                last_error = 'health HTTP %s' % exc.code
            except (URLError, OSError) as exc:
                last_error = str(exc)
        time.sleep(1)
    return False, '等待引擎就绪超时（%ss）: %s' % (timeout, last_error or '端口未监听')


def _supervise_engine() -> None:
    """引擎异常退出时按上限重启，避免平台看到假绿。"""
    limit = _env_int('TRT_ENGINE_RESTART_LIMIT', 5)
    while not _state.get('stopping'):
        process = _engine_process
        if process is None:
            return
        returncode = process.wait()
        if _state.get('stopping'):
            return
        with _state_lock:
            _state['engine_ready'] = False
            _state['last_error'] = '引擎退出 returncode=%s' % returncode
            _state['restart_count'] = int(_state.get('restart_count') or 0) + 1
            restarts = _state['restart_count']
        logger.error('引擎异常退出 returncode=%s，累计重启 %s/%s', returncode, restarts, limit)
        if restarts > limit:
            logger.error('引擎重启次数超过上限 %s，停止自动恢复', limit)
            return
        time.sleep(min(30, 2 * restarts))
        ok, error = _start_engine()
        if not ok:
            logger.error('引擎重启失败: %s', error)
            continue
        ok, error = _wait_engine_ready(_env_int('TRT_ENGINE_READY_TIMEOUT', 180))
        with _state_lock:
            _state['engine_ready'] = ok
            _state['last_error'] = '' if ok else error
        if ok:
            logger.info('引擎已自动恢复')


def _proxy_inference(body: bytes, content_type: str) -> tuple:
    """把推理请求原样转发给自研引擎，返回 (payload, error)。"""
    base = _engine_endpoint()
    if not base:
        return None, '引擎地址未就绪'
    path = (os.getenv('TRT_ENGINE_INFER_PATH') or '/inference').strip() or '/inference'
    request = Request(
        base + path,
        data=body,
        headers={'Content-Type': content_type or 'application/octet-stream'},
        method='POST',
    )
    try:
        with urlopen(request, timeout=_env_int('TRT_ENGINE_INFER_TIMEOUT', 120)) as response:
            raw = response.read()
    except HTTPError as exc:
        detail = ''
        try:
            detail = exc.read().decode('utf-8', 'replace')[:400]
        except OSError:
            pass
        return None, '引擎推理 HTTP %s %s' % (exc.code, detail)
    except (URLError, OSError) as exc:
        return None, '引擎推理请求失败: %s' % exc
    try:
        return json.loads(raw.decode('utf-8')), ''
    except (ValueError, UnicodeDecodeError) as exc:
        return None, '引擎返回非 JSON: %s' % exc


def _run_cli_inference(saved_path: str, conf: str, iou: str) -> tuple:
    """cli 模式：每次推理执行一次命令，读取 stdout JSON。"""
    template = (os.getenv('TRT_ENGINE_CMD') or '').strip()
    if not template:
        return None, 'TRT_ENGINE_CMD 未配置'
    rendered = template
    values = {
        'model': _state.get('model_path') or '',
        'model_dir': os.path.dirname(_state.get('model_path') or ''),
        'classes': _engine_classes_path(),
        'image': saved_path,
        'conf': str(conf or '0.25'),
        'iou': str(iou or '0.45'),
        'service_id': (os.getenv('SERVICE_ID') or '').strip(),
        'model_id': (os.getenv('MODEL_ID') or '').strip(),
    }
    for key, value in values.items():
        rendered = rendered.replace('{%s}' % key, value)
    try:
        completed = subprocess.run(
            shlex.split(rendered),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=_env_int('TRT_ENGINE_INFER_TIMEOUT', 120),
        )
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        return None, '引擎命令执行失败: %s' % exc
    if completed.returncode != 0:
        return None, '引擎命令退出码 %s: %s' % (
            completed.returncode,
            completed.stderr.decode('utf-8', 'replace')[:400],
        )
    stdout = completed.stdout.decode('utf-8', 'replace').strip()
    if not stdout:
        return None, '引擎命令无 stdout 输出'
    try:
        return json.loads(stdout), ''
    except ValueError as exc:
        return None, '引擎 stdout 非 JSON: %s' % exc


def _parse_multipart(handler) -> tuple:
    """解析 multipart 的 file 与参数；返回 (文件字节, 文件名, 参数dict, error)。

    不使用 cgi 模块（Python 3.13 已移除），单文件场景手写边界切分即可。
    """
    content_type = handler.headers.get('Content-Type', '')
    length = int(handler.headers.get('Content-Length') or 0)
    body = handler.rfile.read(length) if length else b''
    marker = 'boundary='
    index = content_type.find(marker)
    if index < 0:
        return None, '', {}, '缺少 multipart boundary'
    boundary = content_type[index + len(marker):].split(';')[0].strip().strip('"')
    if not boundary:
        return None, '', {}, 'multipart boundary 为空'
    delimiter = b'--' + boundary.encode('utf-8')

    params = {}
    file_bytes = None
    filename = ''
    for part in body.split(delimiter):
        if not part or part.strip(b'\r\n') in (b'', b'--'):
            continue
        if part.startswith(b'\r\n'):
            part = part[2:]
        head_end = part.find(b'\r\n\r\n')
        if head_end < 0:
            continue
        headers_blob = part[:head_end].decode('utf-8', 'replace')
        content = part[head_end + 4:]
        if content.endswith(b'\r\n'):
            content = content[:-2]
        name = ''
        for line in headers_blob.split('\r\n'):
            if not line.lower().startswith('content-disposition:'):
                continue
            for segment in line.split(';'):
                segment = segment.strip()
                if segment.startswith('name='):
                    name = segment[len('name='):].strip('"')
                elif segment.startswith('filename='):
                    filename = segment[len('filename='):].strip('"')
        if not name:
            continue
        if name == 'file':
            file_bytes = content
        else:
            params[name] = content.decode('utf-8', 'replace')
    if file_bytes is None:
        return None, '', params, '未找到文件（字段名 file）'
    return file_bytes, filename or 'upload.jpg', params, ''


class InferenceHandler(BaseHTTPRequestHandler):
    server_version = 'easyaiot-trt-deploy/1.0'
    protocol_version = 'HTTP/1.1'

    def log_message(self, fmt, *args):
        logger.debug('%s - %s', self.address_string(), fmt % args)

    def _send_json(self, payload: dict, status: int = 200) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        try:
            self.wfile.write(body)
        except OSError:
            pass

    def do_GET(self):
        if self.path.split('?')[0] != '/health':
            self._send_json({'code': 404, 'msg': 'not found'}, 404)
            return
        if PIPELINE_MODE:
            self._send_json(_pipeline_health_payload())
            return
        with _state_lock:
            ready = bool(_state.get('engine_ready'))
            payload = {
                'status': 'healthy' if ready else 'degraded',
                'model_loaded': ready,
                'service_name': _service_name(),
                'model_format': MODEL_FORMAT,
                'engine': {
                    'mode': _state.get('engine_mode'),
                    'ready': ready,
                    'pid': _state.get('engine_pid'),
                    'base_url': _state.get('engine_base_url'),
                    'restart_count': _state.get('restart_count'),
                    'last_error': _state.get('last_error'),
                },
            }
        self._send_json(payload)

    def do_POST(self):
        path = self.path.split('?')[0]
        if path == '/stop':
            self._send_json({'code': 0, 'msg': '服务正在停止'})
            shutdown_engine()
            os._exit(0)
            return
        if path == '/restart':
            ok, error = restart_engine()
            self._send_json({'code': 0 if ok else 500, 'msg': error or '引擎已重启'})
            return
        if path != '/inference':
            self._send_json({'code': 404, 'msg': 'not found'}, 404)
            return
        self._handle_inference()

    def _handle_inference(self):
        if PIPELINE_MODE:
            length = int(self.headers.get('Content-Length') or 0)
            if length:
                try:
                    self.rfile.read(length)
                except OSError:
                    pass
            with _pipeline_lock:
                predictions = list(_pipeline_state.get('last_predictions') or [])
            self._send_json({'code': 0, 'msg': 'pipeline', 'data': {'predictions': predictions}})
            return
        with _state_lock:
            ready = bool(_state.get('engine_ready'))
            last_error = _state.get('last_error') or ''
            mode = _state.get('engine_mode')
        if not ready and mode != 'cli':
            self._send_json({'code': 503, 'msg': '引擎未就绪: %s' % (last_error or '启动中')}, 503)
            return

        length = int(self.headers.get('Content-Length') or 0)
        content_type = self.headers.get('Content-Type', '')
        model_path = _state.get('model_path') or ''

        try:
            if mode == 'cli':
                if 'multipart/form-data' in content_type:
                    raw_bytes, filename, params, error = _parse_multipart(self)
                    if error:
                        self._send_json({'code': 400, 'msg': error}, 400)
                        return
                    suffix = os.path.splitext(filename)[1] or '.jpg'
                    temp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
                    try:
                        temp.write(raw_bytes)
                        temp.close()
                        payload, error = _run_cli_inference(
                            temp.name, params.get('conf_thres'), params.get('iou_thres')
                        )
                    finally:
                        try:
                            os.remove(temp.name)
                        except OSError:
                            pass
                    if error:
                        self._send_json({'code': 500, 'msg': '推理失败: %s' % error}, 500)
                        return
                    self._send_json(normalize_inference_payload(payload, model_path))
                    return
                body = self.rfile.read(length) if length else b''
                try:
                    request_json = json.loads(body.decode('utf-8')) if body else {}
                except (ValueError, UnicodeDecodeError):
                    self._send_json({'code': 400, 'msg': 'cli 模式请求体必须是 JSON'}, 400)
                    return
                image = request_json.get('image_path') or request_json.get('image') or ''
                if not image or not os.path.isfile(image):
                    self._send_json(
                        {'code': 400, 'msg': 'cli 模式需要 JSON 字段 image_path 且文件存在'}, 400
                    )
                    return
                payload, error = _run_cli_inference(
                    image, request_json.get('conf_thres'), request_json.get('iou_thres')
                )
                if error:
                    self._send_json({'code': 500, 'msg': '推理失败: %s' % error}, 500)
                    return
                self._send_json(normalize_inference_payload(payload, model_path))
                return

            # 常驻引擎只吃图片二进制：把 multipart / JSON 统一转成原始字节再转发
            if 'multipart/form-data' in content_type:
                raw_bytes, _filename, _params, error = _parse_multipart(self)
                if error:
                    self._send_json({'code': 400, 'msg': error}, 400)
                    return
                body = raw_bytes
                content_type = 'application/octet-stream'
            elif 'application/json' in content_type:
                raw_body = self.rfile.read(length) if length else b''
                try:
                    request_json = json.loads(raw_body.decode('utf-8')) if raw_body else {}
                except (ValueError, UnicodeDecodeError):
                    self._send_json({'code': 400, 'msg': '请求体 JSON 解析失败'}, 400)
                    return
                image_path = request_json.get('image_path') or request_json.get('image') or ''
                if not image_path or not os.path.isfile(image_path):
                    self._send_json(
                        {'code': 400, 'msg': '需要 multipart 文件或 JSON 字段 image_path（文件需存在）'},
                        400,
                    )
                    return
                with open(image_path, 'rb') as handle:
                    body = handle.read()
                content_type = 'application/octet-stream'
            else:
                body = self.rfile.read(length) if length else b''

            payload, error = _proxy_inference(body, content_type)
            if error:
                self._send_json({'code': 502, 'msg': '推理失败: %s' % error}, 502)
                return
            self._send_json(normalize_inference_payload(payload, model_path))
        except Exception as exc:  # noqa: BLE001 - 单请求异常不能带崩服务
            logger.error('推理处理异常: %s', exc, exc_info=True)
            self._send_json({'code': 500, 'msg': '推理异常: %s' % exc}, 500)


def _pipeline_bin() -> str:
    return (os.getenv('TRT_PIPELINE_BIN') or '').strip() or \
        '/opt/easyaiot/GPU-PIPELINE/build/gpu_pipeline'


def _pipeline_root() -> str:
    """gpu_pipeline 所在的 GPU-PIPELINE 根目录（engine/classes 相对路径的基准）。"""
    return os.path.dirname(os.path.dirname(os.path.abspath(_pipeline_bin())))


def _pipeline_spec() -> dict:
    raw = (os.getenv('TRT_PIPELINE_SPEC') or '').strip()
    if not raw:
        return {}
    try:
        spec = json.loads(raw)
    except (ValueError, TypeError) as exc:
        logger.error('TRT_PIPELINE_SPEC 不是合法 JSON: %s', exc)
        return {}
    if not isinstance(spec, dict):
        logger.error('TRT_PIPELINE_SPEC 必须是 JSON 对象')
        return {}
    return spec


def _pipeline_cache_dir() -> str:
    """pipeline 模式下拉取引擎/类别文件的缓存目录（同一服务共用，按引用哈希区分文件）。"""
    explicit = (os.getenv('TRT_PIPELINE_CACHE_DIR') or '').strip()
    if explicit:
        return explicit
    key = (os.getenv('SERVICE_ID') or os.getenv('MODEL_ID') or 'pipeline').strip() or 'pipeline'
    return os.path.join(_ai_root(), 'models', key)


def _pipeline_cache_name(ref: str) -> str:
    """给远端引用生成稳定的缓存文件名：<sha1前10位>_<原始文件名>。

    多个引擎共用同一缓存目录时不会互相覆盖（service 模式固定写 model.engine 的做法不适用多模型）。
    """
    parsed = urlparse(ref)
    name = os.path.basename(parsed.path or '')
    if '.' not in name:
        prefix = ''
        for item in (parsed.query or '').split('&'):
            if item.startswith('prefix='):
                prefix = item[len('prefix='):]
                break
        name = os.path.basename(prefix) or name
    name = name or 'asset.bin'
    digest = hashlib.sha1(ref.encode('utf-8')).hexdigest()[:10]
    return '%s_%s' % (digest, name)


def _resolve_pipeline_download(ref: str, label: str) -> tuple:
    """把远端引用（http(s) / MinIO 对象地址）下载到本地缓存。返回 (path, error)。"""
    dest = os.path.join(_pipeline_cache_dir(), _pipeline_cache_name(ref))
    if os.path.isfile(dest) and os.path.getsize(dest) > 0:
        logger.info('%s 命中缓存: %s', label, dest)
        return dest, ''

    urls = []
    lower = ref.lower()
    if lower.startswith(('http://', 'https://')):
        urls.append(ref)
    else:
        # MinIO 对象地址：优先经 AI 模块代理（同源鉴权由平台处理），再退回直连 MinIO
        ai_api = (os.getenv('AI_SERVICE_API') or '').strip().rstrip('/')
        if ref.startswith('/api/v1/buckets/') and ai_api:
            urls.append(ai_api + ref)
        minio_url = _object_url_from_minio(ref)
        if minio_url:
            urls.append(minio_url)

    if not urls:
        return '', '%s 既不是本地文件也不可下载: %s' % (label, ref)

    errors = []
    for url in urls:
        logger.info('从远端拉取 %s: %s', label, url)
        ok, error = _download(url, dest)
        if ok:
            logger.info('%s 下载完成: %s (%s 字节)', label, dest, os.path.getsize(dest))
            return dest, ''
        errors.append('%s -> %s' % (url, error))
    return '', '%s 下载失败: %s' % (label, '; '.join(errors))


def _resolve_pipeline_asset(ref: str, label: str) -> tuple:
    """engine/classes 路径解析：本地绝对/相对路径优先，缺失时从 MinIO（或 http）下载到缓存目录。"""
    value = (ref or '').strip()
    if not value:
        return '', '%s 未配置' % label
    candidates = [value]
    if not os.path.isabs(value):
        candidates.append(os.path.join(_pipeline_root(), value))
    for path in candidates:
        if os.path.isfile(path) and os.path.getsize(path) > 0:
            return path, ''
    path, error = _resolve_pipeline_download(value, label)
    if path:
        logger.info('%s 经 MinIO 解析为 %s', label, path)
        return path, ''
    return '', '%s 文件不存在且无法下载: %s' % (label, error or value)


def _pipeline_input_cmd(input_ref: str, width: int, height: int,
                        fps: int = 25, v4l2_ctrl: str = '',
                        live_fifo: str = '') -> str:
    """生成采集命令：stdout 输出 NV12 给推理管线。

    live_fifo 非空时在采集端分出一路原始流（I420）写入该 FIFO，由独立进程编码后
    推送到管理端 live 流；分支使用 leaky queue，直播链路异常时只丢帧不影响推理主链。
    """
    if input_ref.startswith('/dev/video'):
        dev = shlex.quote(input_ref)
        ctrls = (v4l2_ctrl or '').strip()
        prefix = ''
        if ctrls:
            # USB 摄像头自动曝光会压低帧率，启动前写入手动曝光/增益
            prefix = 'v4l2-ctl -d %s --set-ctrl=%s >/dev/null 2>&1; ' % (dev, ctrls)
        if live_fifo:
            return prefix + (
                'gst-launch-1.0 -q v4l2src device=%s ! '
                'video/x-raw,format=YUY2,width=%d,height=%d,framerate=%d/1 ! tee name=t '
                't. ! queue leaky=downstream max-size-buffers=3 ! '
                'videoconvert ! video/x-raw,format=NV12 ! fdsink fd=1 '
                't. ! queue leaky=downstream max-size-buffers=3 ! '
                'videoconvert ! video/x-raw,format=I420 ! filesink location=%s sync=false'
            ) % (dev, width, height, fps, shlex.quote(live_fifo))
        return prefix + (
            'gst-launch-1.0 -q v4l2src device=%s ! '
            'video/x-raw,format=YUY2,width=%d,height=%d,framerate=%d/1 ! '
            'videoconvert ! video/x-raw,format=NV12 ! fdsink fd=1'
        ) % (dev, width, height, fps)
    if live_fifo:
        return (
            'gst-launch-1.0 -q rtspsrc location=%s protocols=tcp latency=100 ! '
            'rtph264depay ! h264parse ! nvv4l2decoder ! nvvidconv ! '
            'video/x-raw,format=NV12,width=%d,height=%d ! tee name=t '
            't. ! queue ! fdsink fd=1 '
            't. ! queue leaky=downstream max-size-buffers=3 ! '
            'videoconvert ! video/x-raw,format=I420 ! filesink location=%s sync=false'
        ) % (shlex.quote(input_ref), width, height, shlex.quote(live_fifo))
    return (
        'gst-launch-1.0 -q rtspsrc location=%s protocols=tcp latency=100 ! '
        'rtph264depay ! h264parse ! nvv4l2decoder ! nvvidconv ! '
        'video/x-raw,format=NV12,width=%d,height=%d ! fdsink fd=1'
    ) % (shlex.quote(input_ref), width, height)


def _pipeline_live_ffmpeg_cmd(live_fifo: str, stream: dict) -> str:
    """把采集端分流出的原始流编码推送到 live 地址（管理端二次分析用原始画面）。"""
    width = int(stream.get('width') or 704)
    height = int(stream.get('height') or 576)
    fps = int(stream.get('fps') or 25)
    gop = max(fps * 2, 25)
    bitrate = (os.getenv('TRT_PIPELINE_LIVE_BITRATE') or '1500k').strip() or '1500k'
    return (
        'ffmpeg -nostdin -hide_banner -loglevel warning -fflags nobuffer '
        '-f rawvideo -pix_fmt yuv420p -s %dx%d -r %d -i %s -an '
        '-c:v libx264 -preset ultrafast -tune zerolatency -pix_fmt yuv420p '
        '-g %d -b:v %s -maxrate %s -bufsize %s -f flv %s'
    ) % (width, height, fps, shlex.quote(live_fifo), gop,
         bitrate, bitrate, bitrate, shlex.quote(stream['live_push_url']))


def _resolve_pipeline_models(models: object) -> tuple:
    """把 models 数组解析成 --model 参数列表。返回 (args, error)。"""
    if not isinstance(models, list) or not models:
        return [], 'models 未配置'
    args = []
    for index, item in enumerate(models):
        if not isinstance(item, dict):
            return [], 'models[%d] 不是 JSON 对象' % index
        engine_path, error = _resolve_pipeline_asset(
            item.get('engine') or item.get('model_path'), 'models[%d].engine' % index
        )
        if not engine_path:
            return [], error
        classes_path = ''
        classes_ref = (item.get('classes') or item.get('names') or '').strip()
        if classes_ref:
            classes_path, error = _resolve_pipeline_asset(
                classes_ref, 'models[%d].classes' % index
            )
            if not classes_path:
                return [], error
        tag = str(item.get('tag') or item.get('name') or ('model%d' % index))
        conf = str(item.get('conf') if item.get('conf') is not None else 0.35)
        nms = str(item.get('nms') if item.get('nms') is not None else 0.45)
        args += ['--model', '%s:%s:%s:%s:%s' % (engine_path, classes_path, conf, nms, tag)]
    return args, ''


def _pipeline_stream_specs(spec: dict) -> list:
    """解析 engine_spec.streams（多路模式）。未配置返回空列表。"""
    raw = spec.get('streams')
    if not isinstance(raw, list) or not raw:
        return []
    streams = []
    for index, item in enumerate(raw):
        if not isinstance(item, dict):
            raise ValueError('streams[%d] 不是 JSON 对象' % index)
        name = str(item.get('name') or '').strip() or ('stream%d' % index)
        input_ref = (item.get('input') or item.get('input_source') or '').strip()
        if not input_ref:
            raise ValueError('streams[%d].input 未配置' % index)
        models = item.get('models')
        if not isinstance(models, list) or not models:
            raise ValueError('streams[%d].models 未配置' % index)
        streams.append({
            'name': name,
            'input': input_ref,
            'width': int(item.get('width') or 704),
            'height': int(item.get('height') or 576),
            'fps': int(item.get('fps') or 25),
            'infer_every': int(item.get('infer_every') or 2),
            'push_url': (item.get('push_url') or item.get('output') or '').strip(),
            'live_push_url': (item.get('live_push_url') or item.get('live_output') or '').strip(),
            'v4l2_ctrl': (item.get('v4l2_ctrl') or '').strip(),
            'models': models,
        })
    return streams


def _pipeline_child_log(work_dir: str, stream_name: str, kind: str) -> str:
    """采集/直播子进程的错误日志重定向片段（便于定位 USB/RTSP 采集异常）。"""
    path = os.path.join(work_dir, '%s.%s.log' % (stream_name, kind))
    return '2>>%s' % shlex.quote(path)


def _multi_stream_command(streams: list) -> tuple:
    """多路模式：生成 multi.conf + 启动脚本。返回 (command, error)。"""
    binary = (os.getenv('TRT_PIPELINE_BIN_MULTI') or '').strip()
    if not binary:
        binary = os.path.join(os.path.dirname(_pipeline_bin()), 'gpu_pipeline.multi')
    if not os.path.isfile(binary):
        return '', '多路管线可执行文件不存在: %s' % binary

    work_dir = os.path.join(_service_log_dir(), 'multi')
    try:
        os.makedirs(work_dir, exist_ok=True)
    except OSError as exc:
        return '', '多路工作目录不可写: %s' % exc

    conf_lines = ['# 由 run_trt_deploy.py 依据 engine_spec.streams 生成']
    launch_lines = []
    fifo_list = []
    for index, stream in enumerate(streams):
        model_args, error = _resolve_pipeline_models(stream['models'])
        if error:
            return '', 'streams[%d](%s): %s' % (index, stream['name'], error)
        fifo = os.path.join(work_dir, '%s.fifo' % stream['name'])
        fifo_list.append(fifo)
        conf_lines.append('stream %s %d %d %d %d %s %s' % (
            stream['name'], stream['width'], stream['height'], stream['fps'],
            stream['infer_every'], fifo, stream['push_url'] or '-',
        ))
        for model_index in range(0, len(model_args), 2):
            conf_lines.append('model %s %s' % (stream['name'], model_args[model_index + 1]))
        live_url = stream.get('live_push_url') or ''
        live_fifo = ''
        if live_url:
            # 同一采集进程分出原始流：平台在管理端对同一路视频跑其余模型，避免二次采集冲突
            live_fifo = os.path.join(work_dir, '%s.live.fifo' % stream['name'])
            fifo_list.append(live_fifo)
        gst_cmd = _pipeline_input_cmd(
            stream['input'], stream['width'], stream['height'], stream['fps'],
            stream['v4l2_ctrl'], live_fifo,
        )
        if live_fifo:
            # 直播编码进程可能因 SRS 抖动退出重连，用守护 fd 保持 FIFO 读端，避免采集端 EPIPE 被杀
            launch_lines.append(
                '( exec 3<>%s; while :; do sleep 3600; done ) &' % shlex.quote(live_fifo)
            )
            launch_lines.append('PIDS+=($!)')
            launch_lines.append('( while true; do %s; sleep 2; done ) %s &'
                                % (_pipeline_live_ffmpeg_cmd(live_fifo, stream),
                                   _pipeline_child_log(work_dir, stream['name'], 'live')))
            launch_lines.append('PIDS+=($!)')
        launch_lines.append('%s > %s %s &' % (
            gst_cmd, shlex.quote(fifo), _pipeline_child_log(work_dir, stream['name'], 'capture'),
        ))
        launch_lines.append('PIDS+=($!)')

    conf_path = os.path.join(work_dir, 'multi.conf')
    script_path = os.path.join(work_dir, 'multi_launch.sh')
    try:
        with open(conf_path, 'w', encoding='utf-8') as handle:
            handle.write('\n'.join(conf_lines) + '\n')
        script = [
            '#!/bin/bash',
            'set -u',
            'WORK=%s' % shlex.quote(work_dir),
            'PIDS=()',
            'cleanup() { for p in "${PIDS[@]:-}"; do pkill -P "$p" 2>/dev/null; kill "$p" 2>/dev/null; done; }',
            'trap cleanup EXIT INT TERM',
            'mkdir -p "$WORK"',
            'rm -f %s' % ' '.join(shlex.quote(item) for item in fifo_list),
            'mkfifo %s' % ' '.join(shlex.quote(item) for item in fifo_list),
        ]
        script += launch_lines
        script += [
            '%s --streams %s' % (shlex.quote(binary), shlex.quote(conf_path)),
            'echo "[multi] gpu_pipeline 已退出"',
        ]
        with open(script_path, 'w', encoding='utf-8') as handle:
            handle.write('\n'.join(script) + '\n')
        os.chmod(script_path, 0o755)
    except OSError as exc:
        return '', '多路配置写入失败: %s' % exc

    logger.info('多路模式：%s 路流，配置文件 %s', len(streams), conf_path)
    return '/bin/bash %s' % shlex.quote(script_path), ''


def _pipeline_command() -> tuple:
    """拼出 gst 拉流 | gpu_pipeline 多 --model 的完整命令。返回 (command, error)。"""
    spec = _pipeline_spec()
    bin_path = _pipeline_bin()

    try:
        streams = _pipeline_stream_specs(spec)
    except (ValueError, TypeError) as exc:
        return '', '多路配置非法: %s' % exc
    if streams:
        return _multi_stream_command(streams)

    if not os.path.isfile(bin_path):
        return '', 'pipeline 可执行文件不存在: %s' % bin_path

    input_ref = (os.getenv('TRT_PIPELINE_INPUT') or spec.get('input') or '').strip()
    if not input_ref:
        return '', 'TRT_PIPELINE_INPUT 未配置（rtsp://... 或 /dev/video0）'

    width = _env_int('TRT_PIPELINE_WIDTH', int(spec.get('width') or 704))
    height = _env_int('TRT_PIPELINE_HEIGHT', int(spec.get('height') or 576))
    fps = _env_int('TRT_PIPELINE_FPS', int(spec.get('fps') or 25))
    infer_every = _env_int('TRT_PIPELINE_INFER_EVERY', int(spec.get('infer_every') or 2))

    models = spec.get('models')
    if not isinstance(models, list) or not models:
        return '', 'TRT_PIPELINE_SPEC.models 未配置'

    model_args, error = _resolve_pipeline_models(models)
    if error:
        return '', error

    args = [
        bin_path, '--width', str(width), '--height', str(height),
        '--fps', str(fps), '--infer-every', str(infer_every),
    ]
    args += model_args

    push_url = (os.getenv('TRT_PIPELINE_OUTPUT') or '').strip()
    if push_url:
        args += ['--rtmp', push_url]
    else:
        args.append('--no-rtmp')

    rendered = ' '.join(shlex.quote(part) for part in args)
    v4l2_ctrl = (os.getenv('TRT_PIPELINE_V4L2_CTRL') or str(spec.get('v4l2_ctrl') or '')).strip()
    return '%s | %s' % (
        _pipeline_input_cmd(input_ref, width, height, fps, v4l2_ctrl), rendered), ''


def _stat_number(line: str, keys: tuple):
    for key in keys:
        match = re.search(r'%s[^0-9\-]{0,4}(-?[0-9]+(?:\.[0-9]+)?)' % key, line, re.I)
        if match:
            try:
                return float(match.group(1))
            except ValueError:
                continue
    return None


def _absorb_pipeline_line(line: str) -> None:
    """从 gpu_pipeline 的 stdout 收集 [STAT] 指标与每帧检测 JSON。"""
    if '[STAT]' in line:
        fps = _stat_number(line, ('fps',))
        infer_ms = _stat_number(line, ('infer_ms', 'infer-ms', 'inferms', 'infer'))
        stream_match = re.search(r'\[STAT\]\[([^\]]+)\]', line)
        with _pipeline_lock:
            if fps is not None:
                _pipeline_state['fps'] = fps
            if infer_ms is not None:
                _pipeline_state['infer_ms'] = infer_ms
            _pipeline_state['last_frame_ts'] = time.time()
            if stream_match:
                name = stream_match.group(1)
                streams = _pipeline_state.setdefault('streams', {})
                entry = dict(streams.get(name) or {})
                if fps is not None:
                    entry['fps'] = fps
                if infer_ms is not None:
                    entry['infer_ms'] = infer_ms
                entry['updated_at'] = int(time.time())
                streams[name] = entry
        return
    if line.startswith('{') and '"frame"' in line:
        try:
            payload = json.loads(line)
        except ValueError:
            return
        predictions = _find_predictions(payload)
        with _pipeline_lock:
            _pipeline_state['last_frame_ts'] = time.time()
            if predictions is not None:
                _pipeline_state['last_predictions'] = predictions


def _pipeline_reader(process, log_handle) -> None:
    """持续读 stdout，写 pipeline.log 并解析指标/检测行。"""
    try:
        for raw_line in iter(process.stdout.readline, b''):
            if not raw_line:
                break
            try:
                log_handle.write(raw_line)
            except (OSError, ValueError):
                pass
            text = raw_line.decode('utf-8', 'replace').strip()
            if text:
                try:
                    _absorb_pipeline_line(text)
                except Exception as exc:  # noqa: BLE001 - 解析失败不影响推流
                    logger.debug('pipeline 行解析失败: %s (%s)', exc, text[:200])
    finally:
        try:
            process.stdout.close()
        except OSError:
            pass
        try:
            log_handle.close()
        except OSError:
            pass


def _kill_stale_pipeline(log_dir: str) -> None:
    """清理上一次残留的管线进程。

    run_trt_deploy 被强杀或 ai-service 重启时，gpu_pipeline / gst / 编码 ffmpeg 会
    变成孤儿继续占用 /dev/video0 与 FIFO，新管线一启动就退出（本次 #13 即如此）。
    启动前按服务日志目录唯一匹配清理，保证重启能真正拉起。
    """
    marker = (log_dir or '').rstrip('/') + '/'
    if len(marker) < 6:
        return
    try:
        subprocess.run(['pkill', '-9', '-f', marker], check=False,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except (OSError, ValueError):
        return
    time.sleep(1.0)


def _start_pipeline() -> tuple:
    """拉起 gst | gpu_pipeline 管道进程。返回 (ok, error)。"""
    global _pipeline_process
    command, error = _pipeline_command()
    if not command:
        return False, error

    log_dir = _service_log_dir()
    try:
        os.makedirs(log_dir, exist_ok=True)
    except OSError as exc:
        return False, 'pipeline 日志目录不可写: %s' % exc
    _kill_stale_pipeline(log_dir)
    log_file = os.path.join(log_dir, 'pipeline.log')
    try:
        log_handle = open(log_file, 'ab', buffering=0)
    except OSError as exc:
        return False, 'pipeline 日志不可写: %s' % exc

    env = os.environ.copy()
    env['PYTHONUNBUFFERED'] = '1'
    try:
        process = subprocess.Popen(
            ['/bin/bash', '-lc', command],
            cwd=_pipeline_root() if os.path.isdir(_pipeline_root()) else None,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )
    except (OSError, ValueError) as exc:
        log_handle.close()
        return False, 'pipeline 启动失败: %s（命令: %s）' % (exc, command)

    with _pipeline_lock:
        _pipeline_process = process
        _pipeline_state.update({
            'ready': True,
            'pid': process.pid,
            'fps': None,
            'infer_ms': None,
            'last_frame_ts': None,
            'last_predictions': [],
            'streams': {},
            'started_at': time.time(),
            'last_error': '',
            'command': command,
        })
    threading.Thread(target=_pipeline_reader, args=(process, log_handle), daemon=True).start()
    logger.info('pipeline 已拉起 pid=%s 日志=%s', process.pid, log_file)
    logger.info('pipeline 命令: %s', command)
    return True, ''


def _pipeline_alive() -> bool:
    process = _pipeline_process
    return process is not None and process.poll() is None


def _pipeline_health_payload() -> dict:
    now = time.time()
    with _pipeline_lock:
        state = dict(_pipeline_state)
    started_at = state.get('started_at') or now
    last_frame_ts = state.get('last_frame_ts')
    alive = _pipeline_alive()
    fresh = last_frame_ts is not None and (now - last_frame_ts) <= PIPELINE_FRAME_FRESH_SECONDS
    if last_frame_ts is None:
        # 拉流/建引擎有冷启动时间，宽限期内以进程存活为准
        fresh = (now - started_at) <= PIPELINE_WARMUP_SECONDS
    healthy = bool(alive and fresh)
    payload = {
        'status': 'healthy' if healthy else 'unhealthy',
        'pid': state.get('pid'),
        'fps': state.get('fps'),
        'infer_ms': state.get('infer_ms'),
        'last_frame_ts': int(last_frame_ts) if last_frame_ts else None,
        'uptime': int(now - started_at),
        'mode': 'pipeline',
        'service_name': _service_name(),
        'restart_count': state.get('restart_count'),
        'last_error': state.get('last_error') or '',
    }
    streams = state.get('streams') or {}
    if streams:
        payload['mode'] = 'pipeline-multi'
        payload['stream_count'] = len(streams)
        payload['streams'] = [
            {'name': name, **detail} for name, detail in streams.items()
        ]
    return payload


def _process_descendants(pid: int) -> list:
    """枚举 pid 的全部后代（bash 管道可能落在独立进程组，需逐个回收）。"""
    children = {}
    try:
        entries = os.listdir('/proc')
    except OSError:
        return []
    for entry in entries:
        if not entry.isdigit():
            continue
        try:
            with open('/proc/%s/stat' % entry, 'rb') as handle:
                data = handle.read().decode('utf-8', 'replace')
        except OSError:
            continue
        try:
            fields = data[data.rfind(')') + 2:].split()
            parent = int(fields[1])
        except (ValueError, IndexError):
            continue
        children.setdefault(parent, []).append(int(entry))
    result, stack = [], [pid]
    while stack:
        for child in children.get(stack.pop(), []):
            result.append(child)
            stack.append(child)
    return result


def _shutdown_pipeline() -> None:
    global _pipeline_process
    with _pipeline_lock:
        process = _pipeline_process
        _pipeline_state['ready'] = False
    if process is None:
        return
    descendants = _process_descendants(process.pid)
    try:
        os.killpg(os.getpgid(process.pid), signal.SIGTERM)
    except OSError:
        try:
            process.terminate()
        except OSError:
            pass
    for pid in descendants:
        try:
            os.kill(pid, signal.SIGTERM)
        except OSError:
            pass
    try:
        process.wait(timeout=10)
    except subprocess.TimeoutExpired:
        logger.warning('pipeline 未在 10s 内退出，强制结束')
    for pid in descendants + [process.pid]:
        try:
            os.kill(pid, signal.SIGKILL)
        except OSError:
            pass
    logger.info('pipeline 进程已停止（含 %s 个子进程）', len(descendants))


def _supervise_pipeline() -> None:
    limit = _env_int('TRT_ENGINE_RESTART_LIMIT', 5)
    while not _state.get('stopping'):
        process = _pipeline_process
        if process is None:
            return
        returncode = process.wait()
        if _state.get('stopping'):
            return
        with _pipeline_lock:
            _pipeline_state['ready'] = False
            _pipeline_state['restart_count'] = int(_pipeline_state.get('restart_count') or 0) + 1
            restarts = _pipeline_state['restart_count']
            _pipeline_state['last_error'] = 'pipeline 退出 returncode=%s' % returncode
        logger.error('pipeline 异常退出 returncode=%s，累计重启 %s/%s', returncode, restarts, limit)
        if restarts > limit:
            logger.error('pipeline 重启次数超过上限 %s，停止自动恢复', limit)
            return
        time.sleep(min(30, 2 * restarts))
        ok, error = _start_pipeline()
        if not ok:
            logger.error('pipeline 重启失败: %s', error)
            continue
        logger.info('pipeline 已自动恢复')


def _restart_pipeline() -> tuple:
    _shutdown_pipeline()
    with _state_lock:
        _state['stopping'] = False
        _state['last_error'] = ''
    with _pipeline_lock:
        _pipeline_state['restart_count'] = 0
    ok, error = _start_pipeline()
    if ok:
        threading.Thread(target=_supervise_pipeline, daemon=True).start()
    return ok, error


def shutdown_engine() -> None:
    with _state_lock:
        _state['stopping'] = True
        _state['engine_ready'] = False
    if PIPELINE_MODE:
        _shutdown_pipeline()
        return
    process = _engine_process
    if process is None:
        return
    try:
        process.terminate()
        process.wait(timeout=10)
    except subprocess.TimeoutExpired:
        logger.warning('引擎未在 10s 内退出，强制结束')
        try:
            process.kill()
        except OSError:
            pass
    except OSError:
        pass
    logger.info('引擎进程已停止')


def restart_engine() -> tuple:
    if PIPELINE_MODE:
        return _restart_pipeline()
    if _state.get('engine_mode') == 'cli':
        return True, ''
    shutdown_engine()
    with _state_lock:
        _state['stopping'] = False
        _state['restart_count'] = 0
        _state['last_error'] = ''
    ok, error = _start_engine()
    if not ok:
        return False, error
    ok, error = _wait_engine_ready(_env_int('TRT_ENGINE_READY_TIMEOUT', 180))
    with _state_lock:
        _state['engine_ready'] = ok
        _state['last_error'] = '' if ok else error
    if ok:
        threading.Thread(target=_supervise_engine, daemon=True).start()
    return ok, error


def _heartbeat_target() -> str:
    explicit = (os.getenv('AI_SERVICE_API') or os.getenv('AI_PUBLIC_URL') or '').strip()
    if explicit:
        return explicit.rstrip('/')
    host = (os.getenv('EASYAIOT_PLATFORM_HOST') or '').strip()
    if not host:
        for key in ('GATEWAY_URL', 'JAVA_BACKEND_URL'):
            raw = (os.getenv(key) or '').strip()
            if raw:
                host = urlparse(raw).hostname or ''
                if host:
                    break
    port = (os.getenv('AI_SERVICE_PORT') or '5000').strip() or '5000'
    if host and host not in ('127.0.0.1', 'localhost'):
        return 'http://%s:%s' % (host, port)
    return 'http://127.0.0.1:%s' % port


def _heartbeat_loop(port: int) -> None:
    base = _heartbeat_target()
    url = base + '/model/deploy_service/heartbeat'
    service_id_raw = (os.getenv('SERVICE_ID') or '').strip()
    try:
        service_id = int(service_id_raw)
    except (TypeError, ValueError):
        logger.error('SERVICE_ID 无效（%s），心跳不会上报', service_id_raw or '未设置')
        return
    server_ip = _local_ip()
    logger.info('心跳目标: %s', url)
    while not _state.get('stopping'):
        try:
            payload = {
                'service_id': service_id,
                'service_name': _service_name(),
                'server_ip': server_ip,
                'port': port,
                'inference_endpoint': 'http://%s:%s/inference' % (server_ip, port),
                'process_id': os.getpid(),
                'model_version': (os.getenv('MODEL_VERSION') or 'V1.0.0'),
                'format': MODEL_FORMAT,
            }
            model_id = (os.getenv('MODEL_ID') or '').strip()
            if model_id:
                try:
                    payload['model_id'] = int(model_id)
                except (TypeError, ValueError):
                    pass
            log_path = os.getenv('LOG_PATH')
            if log_path:
                payload['log_path'] = log_path
            request = Request(
                url,
                data=json.dumps(payload).encode('utf-8'),
                headers={'Content-Type': 'application/json'},
                method='POST',
            )
            with urlopen(request, timeout=8) as response:
                body = response.read().decode('utf-8', 'replace')
            try:
                result = json.loads(body)
            except ValueError:
                result = {}
            if result.get('code') == 0:
                logger.info('心跳上报成功: %s@%s:%s', payload['service_name'], server_ip, port)
                if (result.get('data') or {}).get('should_stop'):
                    logger.info('收到停止指令，退出服务')
                    shutdown_engine()
                    os._exit(0)
            else:
                logger.warning('心跳返回异常: %s', result.get('msg') or body[:200])
        except (HTTPError, URLError, OSError) as exc:
            logger.warning('心跳上报失败: %s', exc)
        except Exception as exc:  # noqa: BLE001 - 心跳线程不能中断
            logger.error('心跳异常: %s', exc, exc_info=True)
        time.sleep(60)


def main() -> None:
    _setup_logging()
    logger.info('=' * 60)
    logger.info('自研 TensorRT 引擎契约壳启动（等价 run_deploy.py）')
    logger.info('=' * 60)

    port_raw = (os.getenv('PORT') or '8000').strip()
    try:
        port = int(port_raw)
    except ValueError:
        logger.error('PORT 无效: %s', port_raw)
        sys.exit(1)

    model_ref = (os.getenv('MODEL_PATH') or '').strip()
    if PIPELINE_MODE:
        logger.info('运行模式: pipeline（一路流 + 一组引擎 + 画框推流）')
        with _state_lock:
            _state['engine_mode'] = 'pipeline'
        ok, error = _start_pipeline()
        with _pipeline_lock:
            _pipeline_state['ready'] = ok
            _pipeline_state['last_error'] = '' if ok else error
        if ok:
            threading.Thread(target=_supervise_pipeline, daemon=True).start()
        else:
            # 不退出：让 /health 明确报 unhealthy，平台可据此展示错误
            logger.error('pipeline 启动失败: %s', error)
            print('[TRT] ❌ %s' % error, file=sys.stderr)

        threading.Thread(target=_heartbeat_loop, args=(port,), daemon=True).start()
        bind_host = (os.getenv('BIND_HOST') or '0.0.0.0').strip() or '0.0.0.0'
        server = ThreadingHTTPServer((bind_host, port), InferenceHandler)
        logger.info('服务地址: http://%s:%s', _local_ip(), port)
        logger.info('健康检查: http://%s:%s/health', _local_ip(), port)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            logger.info('收到中断信号')
        finally:
            shutdown_engine()
            server.server_close()
        return

    model_path, error = resolve_engine_file(model_ref)
    if not model_path:
        logger.error('引擎文件不可用: %s', error)
        print('[TRT] ❌ %s' % error, file=sys.stderr)
        sys.exit(1)
    with _state_lock:
        _state['model_path'] = model_path

    mode = (os.getenv('TRT_ENGINE_MODE') or 'service').strip().lower() or 'service'
    if mode not in ENGINE_MODES:
        logger.error('TRT_ENGINE_MODE=%s 不支持，仅支持 %s', mode, '/'.join(ENGINE_MODES))
        sys.exit(1)
    with _state_lock:
        _state['engine_mode'] = mode

    if mode == 'service':
        base_url = (os.getenv('TRT_ENGINE_BASE_URL') or '').strip()
        if base_url:
            with _state_lock:
                _state['engine_base_url'] = base_url.rstrip('/')
            logger.info('接管已运行引擎: %s', base_url.rstrip('/'))
        else:
            ok, error = _start_engine()
            if not ok:
                logger.error('引擎启动失败: %s', error)
                print('[TRT] ❌ %s' % error, file=sys.stderr)
                sys.exit(1)
        timeout = _env_int('TRT_ENGINE_READY_TIMEOUT', 180)
        ok, error = _wait_engine_ready(timeout)
        with _state_lock:
            _state['engine_ready'] = ok
            _state['last_error'] = '' if ok else error
        if not ok:
            logger.error('引擎未就绪: %s', error)
            shutdown_engine()
            print('[TRT] ❌ 引擎未就绪: %s' % error, file=sys.stderr)
            sys.exit(1)
        if not base_url:
            threading.Thread(target=_supervise_engine, daemon=True).start()
    else:
        with _state_lock:
            _state['engine_ready'] = True
        logger.info('cli 模式：每次请求执行 %s', (os.getenv('TRT_ENGINE_CMD') or '')[:120])

    threading.Thread(target=_heartbeat_loop, args=(port,), daemon=True).start()

    bind_host = (os.getenv('BIND_HOST') or '0.0.0.0').strip() or '0.0.0.0'
    server = ThreadingHTTPServer((bind_host, port), InferenceHandler)
    logger.info('服务地址: http://%s:%s', _local_ip(), port)
    logger.info('健康检查: http://%s:%s/health', _local_ip(), port)
    logger.info('推理接口: http://%s:%s/inference', _local_ip(), port)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        logger.info('收到中断信号')
    finally:
        shutdown_engine()
        server.server_close()


if __name__ == '__main__':
    main()
