"""
算法管线（gpu_pipeline workload）平台侧编排服务。

职责边界：
  1. 按平台请求生成 pipeline.json（配置外置：源地址、模型、运行参数都由平台下发，节点不预置）；
  2. 通过 iot-node /workload/deploy 把配置与启动命令下发到计算节点，由 Agent 拉起 run_pipeline.py；
  3. 接收端侧心跳，回写任务存活状态；停止时回收 workload 与调度绑定。

端侧运行时前提：目标节点 /opt/easyaiot/GPU-PIPELINE/ 下已有 run_pipeline.py 与推理后端二进制
（见《盒子程序上线操作手册》GPU-PIPELINE 安装步骤）。

@author 翱翔的雄库鲁
@email andywebjava@163.com
@wechat EasyAIoT2025
"""
import json
import logging
import os
import threading
from datetime import datetime
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

WORKLOAD_TYPE_GPU_PIPELINE = 'gpu_pipeline'

PIPELINE_ROOT = os.getenv('GPU_PIPELINE_ROOT', '/opt/easyaiot/GPU-PIPELINE').rstrip('/')
PIPELINE_PYTHON = os.getenv('GPU_PIPELINE_PYTHON', '/usr/bin/python3')
DEFAULT_BIN = os.getenv('GPU_PIPELINE_BIN', f'{PIPELINE_ROOT}/build/gpu_pipeline.multi')
DEFAULT_RUN_ROOT = os.getenv('GPU_PIPELINE_RUN_ROOT', '/run/easyaiot')
VIDEO_SERVICE_PORT = os.getenv('VIDEO_SERVICE_PORT', '6000')
# 心跳超过该秒数未更新，视为端侧失联（与推流 worker 的 60~90s 口径一致）
HEARTBEAT_TIMEOUT_SECONDS = int(os.getenv('GPU_PIPELINE_HEARTBEAT_TIMEOUT', '90'))

MODES = ('live', 'offline')
INPUT_TYPES = ('rtsp', 'usb', 'image')

_video_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_registry_path = os.getenv(
    'GPU_PIPELINE_REGISTRY', os.path.join(_video_root, 'data', 'gpu_pipeline_tasks.json'))
_registry_lock = threading.Lock()


def _now():
    return datetime.utcnow()


def _load_registry() -> Dict[str, Dict[str, Any]]:
    try:
        with open(_registry_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        if isinstance(data, dict):
            return data
    except FileNotFoundError:
        return {}
    except Exception as e:
        logger.warning('读取管线任务登记表失败: %s', e)
    return {}


def _save_registry(data: Dict[str, Dict[str, Any]]) -> None:
    os.makedirs(os.path.dirname(_registry_path), exist_ok=True)
    tmp = f'{_registry_path}.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, _registry_path)


def _update_record(task_id: str, **fields) -> Optional[Dict[str, Any]]:
    with _registry_lock:
        data = _load_registry()
        record = data.get(task_id)
        if not record:
            return None
        record.update(fields)
        data[task_id] = record
        _save_registry(data)
        return dict(record)


def _safe_task_id(task_id: str) -> str:
    return ''.join(c if c.isalnum() or c in '-_.' else '-' for c in str(task_id))[:64] or 'pipeline'


def _heartbeat_url(payload: Dict[str, Any]) -> str:
    """端侧心跳回平台地址：优先显式配置，否则用 iot-node 探测到的控制面宿主机拼装。"""
    explicit = str(payload.get('heartbeatUrl') or os.getenv('GPU_PIPELINE_HEARTBEAT_URL') or '').strip()
    if explicit:
        return explicit
    try:
        from app.utils import node_client
        host = node_client.resolve_platform_host()
    except Exception as e:
        logger.debug('探测控制面宿主机失败: %s', e)
        host = ''
    if not host:
        return ''
    return f'http://{host}:{VIDEO_SERVICE_PORT}/video/gpu-pipeline/heartbeat'


def _allocate(payload: Dict[str, Any], task_id: str) -> Dict[str, Any]:
    """解析目标节点：显式 nodeId 直连，否则交给 iot-node 调度器分配。"""
    from app.utils import node_client

    target = payload.get('nodeId') or payload.get('node_id')
    if target:
        allocation = node_client.allocate_node(
            WORKLOAD_TYPE_GPU_PIPELINE, task_id,
            capabilities=['algorithm_realtime'],
            target_node_id=int(target),
        )
    else:
        allocation = node_client.allocate_node(
            WORKLOAD_TYPE_GPU_PIPELINE, task_id,
            capabilities=['algorithm_realtime'],
            prefer_gpu=True,
        )
    if not allocation.get('nodeId'):
        raise RuntimeError('未分配到可用计算节点')
    return allocation


def build_pipeline_doc(payload: Dict[str, Any], node_name: str = '') -> Dict[str, Any]:
    """把平台请求渲染为 pipeline.json 文档（字段语义见 pipeline.schema.json）。"""
    task_id = str(payload.get('taskId') or payload.get('task_id') or '').strip()
    if not task_id:
        raise ValueError('taskId 必填')
    mode = str(payload.get('mode') or 'live').strip().lower()
    if mode not in MODES:
        raise ValueError(f'mode 非法（仅 {"|".join(MODES)}）: {mode}')

    raw_inputs = payload.get('inputs') or []
    if not isinstance(raw_inputs, list) or not raw_inputs:
        raise ValueError('inputs 不能为空')
    run_dir = str(payload.get('runDir') or payload.get('run_dir')
                  or os.path.join(DEFAULT_RUN_ROOT, _safe_task_id(task_id)))

    inputs: List[Dict[str, Any]] = []
    names = []
    for item in raw_inputs:
        name = str(item.get('name') or '').strip()
        if not name:
            raise ValueError('input 缺少 name')
        kind = str(item.get('type') or 'rtsp').strip().lower()
        if kind not in INPUT_TYPES:
            raise ValueError(f'input {name} 的 type 非法（仅 {"|".join(INPUT_TYPES)}）: {kind}')
        entry: Dict[str, Any] = {
            'name': name,
            'type': kind,
            'width': int(item.get('width') or 704),
            'height': int(item.get('height') or 576),
            'fps': int(item.get('fps') or 25),
            'infer_every': int(item.get('infer_every') or 3),
            'fifo': str(item.get('fifo') or os.path.join(run_dir, f'{name}.fifo')),
        }
        if kind == 'image':
            path = str(item.get('path') or item.get('url') or '').strip()
            if not path:
                raise ValueError(f'image 输入 {name} 缺少 path')
            entry['path'] = path
        elif item.get('url'):
            entry['url'] = str(item['url']).strip()
        if item.get('gst'):
            entry['gst'] = str(item['gst'])
        publish = item.get('publish') or {}
        entry['publish'] = {
            'mode': str(publish.get('mode') or 'none').strip().lower(),
            'url': publish.get('url') or '',
        }
        inputs.append(entry)
        names.append(name)

    models: List[Dict[str, Any]] = []
    for item in payload.get('models') or []:
        ref = str(item.get('input') or '').strip()
        if ref not in names:
            raise ValueError(f'model 引用了不存在的 input: {ref}')
        engine = str(item.get('engine') or '').strip()
        if not engine:
            raise ValueError(f'model({ref}) 缺少 engine')
        models.append({
            'input': ref,
            'engine': engine,
            'labels': item.get('labels') or '',
            'conf': float(item.get('conf', 0.35)),
            'nms': float(item.get('nms', 0.45)),
            'tags': list(item.get('tags') or []),
        })
    if not models:
        raise ValueError('models 不能为空')

    return {
        'version': 1,
        'node': {
            'id': str(node_name or payload.get('nodeName') or '').strip() or 'unknown-node',
            'backend': str(payload.get('backend') or 'deepstream'),
        },
        'runtime': {
            'mode': mode,
            'bin': str(payload.get('bin') or DEFAULT_BIN),
            'run_dir': run_dir,
            'conf_out': os.path.join(run_dir, 'pipeline.multi.conf'),
            'restart_backoff_sec': int(payload.get('restartBackoffSec') or 5),
        },
        'inputs': inputs,
        'models': models,
        'sinks': payload.get('sinks') or [{'type': 'stdout'}],
    }


def deploy_pipeline(payload: Dict[str, Any]) -> Dict[str, Any]:
    """生成配置并下发到计算节点拉起管线（重复下发同一 taskId 会先停旧实例）。"""
    from app.utils import node_client

    task_id = str(payload.get('taskId') or payload.get('task_id') or '').strip()
    if not task_id:
        raise ValueError('taskId 必填')

    allocation = _allocate(payload, task_id)
    node_id = int(allocation['nodeId'])
    host = allocation.get('host')

    node_name = str(payload.get('nodeName') or '').strip()
    if not node_name:
        try:
            node = node_client.get_node(node_id)
            node_name = str(node.get('name') or node.get('nodeName') or f'node-{node_id}')
        except Exception as e:
            logger.debug('读取节点详情失败 node_id=%s: %s', node_id, e)
            node_name = f'node-{node_id}'

    doc = build_pipeline_doc(payload, node_name=node_name)
    safe_id = _safe_task_id(task_id)
    config_path = f'{PIPELINE_ROOT}/pipelines/{safe_id}.json'
    log_dir = f'{PIPELINE_ROOT}/logs/pipeline_{safe_id}'
    heartbeat_url = _heartbeat_url(payload)

    command = [PIPELINE_PYTHON, f'{PIPELINE_ROOT}/run_pipeline.py',
               '--config', config_path, '--node-id', node_name, '--task-id', task_id]
    if heartbeat_url:
        command += ['--heartbeat-url', heartbeat_url]

    env = {
        'GPU_PIPELINE_TASK_ID': task_id,
        'GPU_PIPELINE_NODE_ID': node_name,
        'PYTHONUNBUFFERED': '1',
    }
    if heartbeat_url:
        env['GPU_PIPELINE_HEARTBEAT_URL'] = heartbeat_url

    files = [{
        'path': config_path,
        'content': json.dumps(doc, ensure_ascii=False, indent=2),
    }]

    # 先停旧实例再下发，避免同 taskId 双实例抢同一批 FIFO
    try:
        node_client.stop_workload(node_id, WORKLOAD_TYPE_GPU_PIPELINE, task_id)
    except Exception as e:
        logger.debug('下发前停止旧管线实例失败（可忽略） task=%s: %s', task_id, e)

    result = node_client.deploy_workload(
        node_id=node_id,
        workload_type=WORKLOAD_TYPE_GPU_PIPELINE,
        workload_id=task_id,
        command=command,
        work_dir=PIPELINE_ROOT,
        log_dir=log_dir,
        env=env,
        gpu_ids=allocation.get('gpuIds'),
        files=files,
    )

    record = {
        'taskId': task_id,
        'nodeId': node_id,
        'nodeName': node_name,
        'host': host,
        'pid': result.get('pid'),
        'mode': doc['runtime']['mode'],
        'configPath': config_path,
        'logDir': log_dir,
        'heartbeatUrl': heartbeat_url,
        'status': 'running',
        'createdAt': _now().isoformat(),
        'updatedAt': _now().isoformat(),
        'lastHeartbeat': None,
    }
    with _registry_lock:
        data = _load_registry()
        data[task_id] = record
        _save_registry(data)

    logger.info('算法管线已下发 task=%s node=%s(%s) pid=%s',
                task_id, node_name, node_id, result.get('pid'))
    return dict(record)


def stop_pipeline(task_id: str, node_id: Optional[int] = None) -> Dict[str, Any]:
    """停止端侧管线并释放调度绑定。"""
    from app.utils import node_client

    task_id = str(task_id or '').strip()
    if not task_id:
        raise ValueError('taskId 必填')

    record = _load_registry().get(task_id) or {}
    target_node = node_id or record.get('nodeId')
    if not target_node:
        raise ValueError(f'无法确定任务 {task_id} 所在节点，请传 nodeId')

    node_client.stop_workload(int(target_node), WORKLOAD_TYPE_GPU_PIPELINE, task_id)
    try:
        node_client.release_workload(WORKLOAD_TYPE_GPU_PIPELINE, task_id)
    except Exception as e:
        logger.warning('释放管线调度绑定失败 task=%s: %s', task_id, e)

    updated = _update_record(task_id, status='stopped', updatedAt=_now().isoformat())
    logger.info('算法管线已停止 task=%s node=%s', task_id, target_node)
    return updated or {'taskId': task_id, 'nodeId': int(target_node), 'status': 'stopped'}


def list_pipelines() -> List[Dict[str, Any]]:
    """列出平台登记过的管线任务，并按心跳新鲜度标注存活状态。"""
    data = _load_registry()
    now = _now()
    result = []
    for record in data.values():
        item = dict(record)
        last = item.get('lastHeartbeat')
        alive = False
        if item.get('status') == 'running' and last:
            try:
                alive = (now - datetime.fromisoformat(last)).total_seconds() <= HEARTBEAT_TIMEOUT_SECONDS
            except ValueError:
                alive = False
            if not alive:
                item['status'] = 'stale'
        item['alive'] = alive
        result.append(item)
    return sorted(result, key=lambda r: r.get('updatedAt') or '', reverse=True)


def record_heartbeat(payload: Dict[str, Any]) -> Dict[str, Any]:
    """端侧心跳入库；返回 stop=True 可让端侧自行优雅退出。"""
    task_id = str(payload.get('taskId') or payload.get('task_id') or '').strip()
    if not task_id:
        raise ValueError('taskId 必填')
    status = str(payload.get('status') or 'running').strip().lower()
    record = _update_record(
        task_id,
        status=status,
        lastHeartbeat=_now().isoformat(),
        updatedAt=_now().isoformat(),
        pid=payload.get('pid'),
        exitCode=payload.get('exitCode'),
    )
    if record is None:
        logger.warning('收到未登记任务的管线心跳 task=%s（可能已在平台侧注销）', task_id)
    return {'taskId': task_id, 'accepted': True, 'stop': False}