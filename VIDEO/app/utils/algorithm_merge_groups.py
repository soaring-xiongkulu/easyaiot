"""算法任务合并流水线：分组解析、持久化配置与只读展示字段。

合并关系以数据库表 ``algorithm_task_merged_group`` 为准；未迁移（表中没有任何记录）时
回退环境变量 ``ALGORITHM_MERGED_GROUPS``（``;`` 分隔多组、``,`` 分隔任务 ID），
再回退单个 ``ALGORITHM_MERGED_TASK_IDS``。

组内任务共享一次解码、一次模型加载与一路编码，进程由组内首个任务（主任务）承载。
解析结果带 5 秒进程内缓存，避免健康检查与列表接口重复查库。
"""
from __future__ import annotations

import json
import os
import threading
import time
from typing import Dict, Iterable, List, Optional, Tuple

CACHE_TTL_SECONDS = 5.0

# 展示字段默认值：非合并任务统一置空，保证前端取值稳定
MERGED_FIELD_DEFAULTS: Dict[str, object] = {
    'merged_group_id': None,
    'merged_group_task_ids': [],
    'merged_member_count': 0,
    'merged_is_primary': False,
    'merged_primary_task_id': None,
    'merged_primary_task_name': None,
    'merged_primary_running': False,
    'merged_shared_pid': None,
    'merged_shared_node_id': None,
    'merged_shared_stream_key': None,
    'merged_shared_output_url': None,
}

_CACHE_LOCK = threading.Lock()
_CACHE: Dict[str, object] = {'ts': 0.0, 'state': None}


def _env_groups() -> List[Tuple[int, ...]]:
    """环境变量兜底配置（数据库未初始化时使用）。"""
    raw = (os.getenv('ALGORITHM_MERGED_GROUPS') or '').strip()
    if not raw:
        raw = (os.getenv('ALGORITHM_MERGED_TASK_IDS') or '').strip()
    groups: List[Tuple[int, ...]] = []
    for chunk in raw.replace('，', ',').split(';'):
        ids: List[int] = []
        for token in chunk.split(','):
            token = token.strip()
            if token.isdigit():
                value = int(token)
                if value > 0 and value not in ids:
                    ids.append(value)
        if len(ids) > 1:
            groups.append(tuple(ids))
    return groups


def _query_db_state() -> dict:
    """读取数据库中的合并组配置。

    返回 {'rows': [仅启用的组], 'initialized': 表中是否存在任何记录}。
    """
    from models import AlgorithmTaskMergedGroup

    rows = AlgorithmTaskMergedGroup.query.order_by(AlgorithmTaskMergedGroup.id.asc()).all()
    enabled: List[dict] = []
    for row in rows:
        task_ids = row.parsed_task_ids()
        if not row.enabled or len(task_ids) < 2:
            continue
        enabled.append({
            'id': int(row.id),
            'task_ids': tuple(task_ids),
            'group_name': row.group_name,
            'device_id': row.device_id,
        })
    return {'rows': enabled, 'initialized': bool(rows)}


def _cached_state(force: bool = False) -> Optional[dict]:
    """带 TTL 的数据库配置缓存；数据库不可用（无 app context/表未建）时返回 None。"""
    now = time.monotonic()
    with _CACHE_LOCK:
        state = _CACHE.get('state')
        ts = float(_CACHE.get('ts') or 0.0)
        if not force:
            if state is not None and now - ts < CACHE_TTL_SECONDS:
                return state
            if state is None and 0 < now - ts < 1.0:
                return None
    try:
        state = _query_db_state()
    except Exception:
        state = None
    with _CACHE_LOCK:
        _CACHE['state'] = state
        _CACHE['ts'] = now
    return state


def refresh_cache() -> None:
    """合并组配置变更后即时失效缓存。"""
    with _CACHE_LOCK:
        _CACHE['state'] = None
        _CACHE['ts'] = 0.0


def merged_groups() -> List[Tuple[int, ...]]:
    """返回全部启用中的合并组（数据库优先，未初始化时回退环境变量）。"""
    state = _cached_state()
    if state is not None:
        if state['rows']:
            return [row['task_ids'] for row in state['rows']]
        if state['initialized']:
            # 表中已有记录但全部解散：尊重界面配置，不再回退环境变量
            return []
    return _env_groups()


def merged_group_for(task_id) -> Optional[Tuple[int, ...]]:
    """返回任务所属合并组；不在任何合并组时返回 None。"""
    try:
        value = int(task_id)
    except (TypeError, ValueError):
        return None
    for group in merged_groups():
        if value in group:
            return group
    return None


def _group_db_id(group: Tuple[int, ...]) -> Optional[int]:
    state = _cached_state()
    for row in (state or {}).get('rows') or []:
        if tuple(row['task_ids']) == tuple(group):
            return int(row['id'])
    return None


def _primary_tasks(primary_ids: Iterable[int]) -> Dict[int, object]:
    """批量加载主任务，避免列表逐行查询。"""
    ids = [int(item) for item in primary_ids or [] if item]
    if not ids:
        return {}
    from models import AlgorithmTask

    try:
        rows = AlgorithmTask.query.filter(AlgorithmTask.id.in_(ids)).all()
    except Exception:
        return {}
    return {int(row.id): row for row in rows}


def _primary_stream_keys(primary_ids: Iterable[int]) -> Dict[int, str]:
    """批量读取主任务实际推流的 stream key（优先 publishing 状态）。"""
    ids = [int(item) for item in primary_ids or [] if item]
    if not ids:
        return {}
    from models import AlgorithmTaskStreamRuntime

    try:
        rows = AlgorithmTaskStreamRuntime.query.filter(
            AlgorithmTaskStreamRuntime.task_id.in_(ids)
        ).all()
    except Exception:
        return {}
    picked: Dict[int, Tuple[str, str]] = {}
    for row in rows:
        key = str(getattr(row, 'stream_key', '') or '').strip()
        if not key:
            continue
        task_id = int(row.task_id)
        status = str(getattr(row, 'status', '') or '').strip().lower()
        current = picked.get(task_id)
        if current is None or (status == 'publishing' and current[1] != 'publishing'):
            picked[task_id] = (key, status)
    return {task_id: value[0] for task_id, value in picked.items()}


def _primary_device_id(primary) -> Optional[str]:
    """取主任务绑定的首个摄像头 ID，用于生成任务级 stream key。"""
    if primary is None:
        return None
    try:
        devices = list(getattr(primary, 'devices', None) or [])
    except Exception:
        devices = []
    if devices:
        return str(getattr(devices[0], 'id', '') or '') or None
    return None


def _build_output_url(primary, primary_id: int, device_id: Optional[str],
                      stream_key: Optional[str]) -> Optional[str]:
    """推导合并流水线的输出地址；仅用于界面展示。"""
    if not stream_key:
        return None
    try:
        from app.utils.algorithm_task_identity import rewrite_task_stream_url

        base_url = getattr(primary, 'rtmp_output_url', None) if primary is not None else None
        if base_url and device_id:
            rewritten = rewrite_task_stream_url(base_url, primary_id, device_id)
            if rewritten:
                return rewritten
    except Exception:
        pass
    return f'rtmp://127.0.0.1:1935/ai/{stream_key}'


def merged_group_payload(group: Tuple[int, ...], primary=None,
                         runtime_stream_key: Optional[str] = None,
                         device_id: Optional[str] = None,
                         group_db_id: Optional[int] = None) -> Dict[str, object]:
    """组装单个合并组的只读展示字段。"""
    normalized = tuple(int(item) for item in group or ())
    primary_id = normalized[0] if normalized else None

    stream_key = runtime_stream_key
    if not stream_key and primary is not None and device_id and primary_id:
        try:
            from app.utils.algorithm_task_identity import build_task_stream_key

            stream_key = build_task_stream_key(primary_id, device_id)
        except Exception:
            stream_key = None

    return {
        'merged_group_id': group_db_id if group_db_id is not None else primary_id,
        'merged_group_task_ids': list(normalized),
        'merged_member_count': len(normalized),
        'merged_primary_task_id': primary_id,
        'merged_primary_task_name': getattr(primary, 'task_name', None) if primary is not None else None,
        'merged_primary_running': bool(getattr(primary, 'is_enabled', False)) if primary is not None else False,
        'merged_shared_pid': getattr(primary, 'service_process_id', None) if primary is not None else None,
        'merged_shared_node_id': getattr(primary, 'node_id', None) if primary is not None else None,
        'merged_shared_stream_key': stream_key,
        'merged_shared_output_url': _build_output_url(primary, primary_id, device_id, stream_key),
    }


def decorate_task_items(items: List[dict]) -> None:
    """为算法任务列表/详情结果就地补全合并流水线展示字段。"""
    for item in items or []:
        for key, default in MERGED_FIELD_DEFAULTS.items():
            item[key] = list(default) if isinstance(default, list) else default

    groups = merged_groups()
    if not groups or not items:
        return

    task_ids = set()
    for item in items:
        try:
            task_ids.add(int(item.get('id')))
        except (TypeError, ValueError):
            continue
    if not task_ids:
        return

    hit_groups = [group for group in groups if task_ids.intersection(group)]
    if not hit_groups:
        return

    primary_ids = [group[0] for group in hit_groups]
    primaries = _primary_tasks(primary_ids)
    runtime_keys = _primary_stream_keys(primary_ids)

    payload_by_task: Dict[int, Dict[str, object]] = {}
    for group in hit_groups:
        primary = primaries.get(int(group[0]))
        payload = merged_group_payload(
            group,
            primary,
            runtime_keys.get(int(group[0])),
            _primary_device_id(primary),
            _group_db_id(group),
        )
        for task_id in group:
            payload_by_task[int(task_id)] = payload

    for item in items:
        try:
            task_id = int(item.get('id'))
        except (TypeError, ValueError):
            continue
        payload = payload_by_task.get(task_id)
        if not payload:
            continue
        item.update(payload)
        item['merged_is_primary'] = task_id == int(payload.get('merged_primary_task_id') or 0)


def merged_group_snapshot(task_ids: Optional[Iterable[int]] = None) -> List[dict]:
    """返回合并组概要（只读），可按任务 ID 过滤命中组。"""
    groups = merged_groups()
    if not groups:
        return []
    if task_ids is not None:
        wanted = {int(item) for item in task_ids if item is not None}
        groups = [group for group in groups if wanted.intersection(group)]
        if not groups:
            return []

    primary_ids = [group[0] for group in groups]
    primaries = _primary_tasks(primary_ids)
    runtime_keys = _primary_stream_keys(primary_ids)
    snapshot: List[dict] = []
    for group in groups:
        primary = primaries.get(int(group[0]))
        group_db_id = _group_db_id(group)
        payload = merged_group_payload(
            group,
            primary,
            runtime_keys.get(int(group[0])),
            _primary_device_id(primary),
            group_db_id,
        )
        payload['group_id'] = group_db_id if group_db_id is not None else payload['merged_primary_task_id']
        payload['db_id'] = group_db_id
        payload['task_ids'] = payload['merged_group_task_ids']
        payload['primary_task_id'] = payload['merged_primary_task_id']
        payload['primary_task_name'] = payload['merged_primary_task_name']
        payload['device_id'] = _primary_device_id(primary)
        payload['member_count'] = payload['merged_member_count']
        payload['running'] = payload['merged_primary_running']
        payload['shared_pid'] = payload['merged_shared_pid']
        payload['shared_stream_key'] = payload['merged_shared_stream_key']
        payload['shared_output_url'] = payload['merged_shared_output_url']
        snapshot.append(payload)
    return snapshot


def _normalize_task_ids(task_ids) -> List[int]:
    normalized: List[int] = []
    for item in task_ids or []:
        try:
            value = int(item)
        except (TypeError, ValueError):
            continue
        if value > 0 and value not in normalized:
            normalized.append(value)
    return normalized


def upsert_group(task_ids, group_name: Optional[str] = None,
                 device_id: Optional[str] = None) -> dict:
    """创建或更新一个合并组（按摄像头维度唯一）。

    task_ids 首项为主任务；组内任务必须同属一个摄像头，且不能与其他组重叠。
    """
    from models import db, AlgorithmTask, AlgorithmTaskMergedGroup

    ids = _normalize_task_ids(task_ids)
    if len(ids) < 2:
        raise ValueError('合并流水线至少需要 2 个任务')

    tasks = AlgorithmTask.query.filter(AlgorithmTask.id.in_(ids)).all()
    found = {int(task.id) for task in tasks}
    missing = sorted(set(ids) - found)
    if missing:
        raise ValueError(f'任务不存在: {missing}')

    device_ids = set()
    for task in tasks:
        devices = list(getattr(task, 'devices', None) or [])
        if devices:
            device_ids.add(str(devices[0].id))
    if len(device_ids) > 1:
        raise ValueError(f'合并流水线只能包含同一摄像头的任务，当前包含: {sorted(device_ids)}')
    resolved_device = device_id or (device_ids.pop() if device_ids else None)

    state = _cached_state(force=True) or {'rows': []}
    for row in state['rows']:
        overlap = set(row['task_ids']).intersection(ids)
        if not overlap:
            continue
        if resolved_device and row.get('device_id') == resolved_device:
            continue
        raise ValueError(
            f'任务 {sorted(overlap)} 已属于其他合并流水线（设备 {row.get("device_id")}），请先解散'
        )

    row = None
    if resolved_device:
        row = AlgorithmTaskMergedGroup.query.filter_by(device_id=resolved_device).first()
    if row is None:
        row = AlgorithmTaskMergedGroup(enabled=True)
        db.session.add(row)
    row.task_ids = json.dumps(ids)
    row.device_id = resolved_device
    if group_name:
        row.group_name = group_name
    row.enabled = True
    db.session.commit()
    refresh_cache()
    return row.to_dict()


def dissolve_group(group_id) -> List[int]:
    """解散合并组（置为不可用并保留记录，避免回退环境变量）。返回解散前的成员任务 ID。"""
    from models import db, AlgorithmTaskMergedGroup

    try:
        group_id = int(group_id)
    except (TypeError, ValueError):
        raise ValueError('合并流水线 ID 非法')
    row = AlgorithmTaskMergedGroup.query.get(group_id)
    if row is None:
        raise ValueError('合并流水线不存在')
    task_ids = row.parsed_task_ids()
    row.enabled = False
    db.session.commit()
    refresh_cache()
    return task_ids