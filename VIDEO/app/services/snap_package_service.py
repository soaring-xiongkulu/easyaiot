"""盒子抓拍采集的云端支撑：策略下发、事件窗口、上传凭证、包索引。

契约与盒子侧两个采集载体（SENTINEL Python agent / RUNTIME capture task）一致：
- GET  /video/snap/capture-policy
- GET  /video/snap/event/active
- POST /video/snap/upload-ticket
- POST /video/snap/upload-complete

设计要点（报告第 5、6、7 章）：
- 全量帧只落 snap_package（包级元数据），不逐张写 snap_image；
- 事件帧/抽样帧本轮也只落 snap_package，图片可寻址 URL 由后续阶段接入图库；
- 上传走预签名 PUT 直连对象存储，盒子不持有对象存储凭证；
- 过期依赖对象存储生命周期规则（按前缀），应用侧只标记/清理索引。
"""
from __future__ import annotations

import hashlib
import io
import json
import logging
import os
import tempfile
import threading
import zipfile
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional
from urllib.parse import quote

import requests
from flask import current_app, has_app_context
from minio import Minio
from sqlalchemy import func, or_, tuple_

from app.services.snap_space_service import SNAP_SPACE_BUCKET
from app.utils.service_urls import shanghai_isoformat
from models import (Alert, db, Device, EdgeComputeNode, SnapCapturePolicy, SnapImage,
                    SnapPackage, SnapSampleAnalysis, SnapSpace)

logger = logging.getLogger(__name__)

KIND_FULL = 'full'
KIND_EVENT = 'event'
KIND_SAMPLE = 'sample'
KINDS = (KIND_FULL, KIND_EVENT, KIND_SAMPLE)

KIND_SPACE = {
    KIND_FULL: 'snap-full',
    KIND_EVENT: 'snap-event',
    KIND_SAMPLE: 'snap-sample',
}
SPACE_KIND = {value: key for key, value in KIND_SPACE.items()}

# 画质档位单张字节，仅用于预算估算与前端提示。
# 2026-12-23 真机标定：Hikvision 192.168.2.138 主码流 720p 快照实测 132KB/张（247ms）。
# 1080p / 640p 按像素面积等比换算（JPEG 体积近似与像素数正相关）：
#   1080p = 132KB × (1920×1080)/(1280×720) ≈ 297KB → 取整 300KB
#   640p  = 132KB × (640×360)/(1280×720)  ≈ 33KB  → 取整 35KB
TIER_BYTES = {'1080p': 300 * 1024, '720p': 132 * 1024, '640p': 35 * 1024}
TIER_NAMES = tuple(TIER_BYTES.keys())

# 单盒上行基线 15Mbps = 控制面信令 5Mbps（会话信令/策略配额/机器人指令，不承载视频码率）
# + 业务承载 10Mbps（视频流 + 抓拍图 + 断网补传）；抓拍预算只取业务承载 10Mbps × 70% ≈ 7Mbps。
# 2026-12-29 修订：原口径为整条链路 1Mbps × 70%（7.56GB/天）。
LINK_BUDGET_BYTES_PER_DAY = 10000000 * 0.7 * 86400 / 8

DEFAULT_POLICY: Dict[str, Any] = {
    'slot_count': 100,
    'upload_jitter_sec': 1,
    'upload_rate_limit_kbps': 700,
    # 业务承载 10Mbps 的分层整形额度（P1 视频 / P2 抓拍突发 / P3 断网补传），
    # 三者上限都是天花板，不叠加成可用带宽；总池 = min(uplink_total_kbps, 实测可用 × 0.7)。
    'uplink_total_kbps': 10000,
    'video_rate_limit_kbps': 5000,
    'snapshot_burst_kbps': 5000,
    'backfill_rate_limit_kbps': 3000,
    'max_package_mb': 52,
    'disk_quota_gb': 20,
    'overflow_policy': 'drop_oldest',
    'full': {
        'enabled': True,
        'capture_interval_sec': 10,
        'upload_interval_sec': 600,
        'retention_days': 3,
        'stream': 'main',
        'pack_scope': 'camera',
        'resolution_tier': '1080p',
    },
    'event': {
        'enabled': True,
        'capture_interval_sec': 5,
        'retention_days': 4,
        'stream': 'main',
        'slot_second': None,
        'priority': 'high',
    },
    'sample': {
        'enabled': True,
        'sample_interval_sec': 300,
        'retention_days': 5,
        'stream': 'main',
        'auto_analyze': False,
        'analysis_model_id': 0,
    },
    'camera_overrides': {},
}

EVENT_ACTIVE_WINDOW_SEC = int(os.getenv('SNAP_EVENT_ACTIVE_WINDOW_SEC') or 120)
MAX_CAMERAS_PER_NODE = int(os.getenv('SNAP_CAPTURE_MAX_CAMERAS') or 8)
MAX_OBJECTS_PER_TICKET = 4
MAX_IMAGE_BYTES = 5 * 1024 * 1024
MAX_MANIFEST_BYTES = 2 * 1024 * 1024


# --------------------------------------------------------------------------- 基础

def snap_bucket() -> str:
    """抓拍包只能使用独立桶，错误配置仅阻止新采集链路。"""
    bucket = (os.getenv('SNAP_CAPTURE_BUCKET') or '').strip() or 'snap-capture'
    reserved = {SNAP_SPACE_BUCKET, 'snap-archive'}
    if has_app_context():
        reserved.add(current_app.config.get('MINIO_ARCHIVE_BUCKET'))
    if bucket in reserved or (has_app_context() and SnapSpace.query.filter_by(bucket_name=bucket).first()):
        raise ValueError(f'SNAP_CAPTURE_BUCKET 必须使用独立桶，不能复用图库或归档桶 {bucket}')
    return bucket


def minio_client() -> Minio:
    endpoint = (os.getenv('MINIO_UPLOAD_ENDPOINT') or os.getenv('MINIO_ENDPOINT') or 'localhost:9000').strip()
    if endpoint.startswith('http://'):
        endpoint = endpoint[len('http://'):]
    if endpoint.startswith('https://'):
        endpoint = endpoint[len('https://'):]
    endpoint = endpoint.rstrip('/')
    secure = (os.getenv('MINIO_UPLOAD_SECURE') or os.getenv('MINIO_SECURE') or 'false').lower() == 'true'
    return Minio(
        endpoint,
        access_key=os.getenv('MINIO_ACCESS_KEY', 'minioadmin'),
        secret_key=os.getenv('MINIO_SECRET_KEY', ''),
        secure=secure,
    )


def ensure_bucket(client: Minio, bucket: str) -> None:
    if not client.bucket_exists(bucket):
        client.make_bucket(bucket)


def utc_from_epoch(value: Any) -> Optional[datetime]:
    """盒子传的是 epoch 秒；库里统一存 UTC naive，展示层再转东八区。"""
    if value in (None, ''):
        return None
    try:
        seconds = float(value)
    except (TypeError, ValueError):
        return None
    if seconds <= 0:
        return None
    return datetime.fromtimestamp(seconds, tz=timezone.utc).replace(tzinfo=None)


def epoch_from_utc(value: Optional[datetime]) -> Optional[int]:
    if value is None:
        return None
    return int(value.replace(tzinfo=timezone.utc).timestamp())


def parse_time_value(value: Any) -> Optional[datetime]:
    """兼容 epoch 秒与 ISO 字符串（含 +0800 无冒号写法），统一返回 UTC naive。"""
    if value in (None, ''):
        return None
    if isinstance(value, (int, float)):
        return utc_from_epoch(value)
    text = str(value).strip()
    try:
        return utc_from_epoch(float(text))
    except ValueError:
        pass
    normalized = text.replace('Z', '+00:00')
    if len(normalized) >= 5 and normalized[-5] in '+-' and normalized[-3] != ':':
        normalized = normalized[:-2] + ':' + normalized[-2:]
    try:
        parsed = datetime.fromisoformat(normalized)
    except ValueError:
        return None
    if parsed.tzinfo is not None:
        parsed = parsed.astimezone(timezone.utc).replace(tzinfo=None)
    return parsed


def object_prefix(kind: str, node_id: int, device_id: str) -> str:
    return '%s/box%d/%s/' % (KIND_SPACE[kind], int(node_id), device_id)


# --------------------------------------------------------------------------- 策略

def _load_policy_row(scope: str, node_id: Optional[int]) -> Optional[SnapCapturePolicy]:
    query = SnapCapturePolicy.query.filter_by(scope=scope)
    if node_id is None:
        query = query.filter(SnapCapturePolicy.node_id.is_(None))
    else:
        query = query.filter(SnapCapturePolicy.node_id == int(node_id))
    return query.first()


def _merge(base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
    merged = dict(base)
    for key, value in (override or {}).items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = _merge(merged[key], value)
        else:
            merged[key] = value
    return merged


def _row_payload(row: Optional[SnapCapturePolicy]) -> Dict[str, Any]:
    if row is None or not row.payload:
        return {}
    try:
        payload = json.loads(row.payload)
    except (TypeError, ValueError):
        logger.warning('snap_capture_policy#%s payload 不是合法 JSON，已忽略', getattr(row, 'id', None))
        return {}
    return payload if isinstance(payload, dict) else {}


def effective_policy(node_id: int) -> Dict[str, Any]:
    """全局默认 → 全局行 → 节点行 三层叠加，返回可直接下发的策略字典。"""
    payload = dict(DEFAULT_POLICY)
    global_row = _load_policy_row('global', None)
    payload = _merge(payload, _row_payload(global_row))
    node_row = _load_policy_row('node', node_id)
    payload = _merge(payload, _row_payload(node_row))
    version = max(
        int(getattr(global_row, 'policy_version', 0) or 0),
        int(getattr(node_row, 'policy_version', 0) or 0),
        0,
    )
    payload['policy_version'] = version
    payload['node_id'] = int(node_id)
    return payload


def capture_node_id(node: EdgeComputeNode) -> int:
    """抓拍节点身份 = 计算节点 ID。

    设备接入节点（`Device.ingress_node_id`）、推流 `target_node_id`、告警
    `edge_node_id` 与盒子自身的 `COMPUTE_NODE_ID` 都是计算节点口径；抓拍链路必须
    与之一致，否则按节点查不到相机。未上报 compute_node_id 时回退 edge 主键。
    """
    try:
        compute_id = int(getattr(node, 'compute_node_id', 0) or 0)
    except (TypeError, ValueError):
        compute_id = 0
    return compute_id if compute_id > 0 else int(node.id)


def resolve_capture_node(node_id: Any) -> Optional[EdgeComputeNode]:
    """按抓拍节点身份解析 EdgeComputeNode：先匹配 compute_node_id，再回退主键。"""
    try:
        wanted = int(node_id)
    except (TypeError, ValueError):
        return None
    if wanted <= 0:
        return None
    # compute_node_id 为可选列（未登记计算节点 ID 的部署没有该列），存在时才参与匹配
    if hasattr(EdgeComputeNode, 'compute_node_id'):
        node = (EdgeComputeNode.query
                .filter(EdgeComputeNode.compute_node_id == wanted)
                .first())
        if node is not None:
            return node
    return EdgeComputeNode.query.get(wanted)


def capture_node_ids() -> List[int]:
    """按 edge 主键升序返回抓拍节点身份清单，用于槽位排名。"""
    ids: List[int] = []
    for node in EdgeComputeNode.query.order_by(EdgeComputeNode.id.asc()).all():
        node_id = capture_node_id(node)
        if node_id not in ids:
            ids.append(node_id)
    return ids


def compute_slot_index(node_id: int, slot_count: int) -> int:
    """云端按抓拍节点身份升序生成排名；节点不存在时用 id % slot_count 兜底。"""
    slot_count = max(1, int(slot_count or 100))
    try:
        ids = capture_node_ids()
        if int(node_id) in ids:
            return ids.index(int(node_id)) % slot_count
    except Exception as exc:  # 排名失败不允许阻断策略下发
        logger.warning('计算抓拍槽位失败，回退取模: %s', exc)
    return int(node_id) % slot_count


def _policy_camera_overrides(payload: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    overrides = payload.get('camera_overrides') or {}
    if not isinstance(overrides, dict):
        return {}
    return {str(key): value for key, value in overrides.items() if isinstance(value, dict)}


def build_cameras(node_id: int, payload: Dict[str, Any]) -> List[Dict[str, Any]]:
    """列出该节点接入的相机；ONVIF 标记与快照地址由策略覆盖提供。"""
    overrides = _policy_camera_overrides(payload)
    devices = (Device.query
               .filter(Device.ingress_node_id == int(node_id))
               .order_by(Device.id.asc())
               .limit(MAX_CAMERAS_PER_NODE)
               .all())
    cameras: List[Dict[str, Any]] = []
    for device in devices:
        override = overrides.get(str(device.id), {})
        rtsp_main = (override.get('rtsp_main') or device.rtsp_direct or '').strip()
        if not rtsp_main and (device.source or '').strip().lower().startswith('rtsp'):
            rtsp_main = (device.source or '').strip()
        cameras.append({
            'device_id': device.id,
            'device_name': device.name or device.id,
            'onvif': bool(override.get('onvif', False)),
            'snapshot_url': override.get('snapshot_url') or '',
            'rtsp_main': rtsp_main,
            'rtsp_sub': override.get('rtsp_sub') or '',
            'username': override.get('username') or device.username or '',
            'password': override.get('password') or device.password or '',
        })
    return cameras


def policy_budget(payload: Dict[str, Any], camera_count: int) -> Dict[str, Any]:
    """预算估算（前端展示与保存校验共用；>90% 拒绝保存由前端执行）。

    单张字节按实机标定值（720p=132KB）与像素换算档位计算，上传耗时按实际限速折算。
    """
    full = payload.get('full') or {}
    interval = max(1, int(full.get('capture_interval_sec') or 10))
    tier = str(full.get('resolution_tier') or '1080p')
    tier_bytes = TIER_BYTES.get(tier, TIER_BYTES['1080p'])
    daily_bytes = camera_count * (86400.0 / interval) * tier_bytes
    uplink_kbps = int(payload.get('uplink_total_kbps') or DEFAULT_POLICY['uplink_total_kbps'])
    budget_bytes = uplink_kbps * 1000.0 * 0.7 * 86400.0 / 8.0
    ratio = daily_bytes / budget_bytes if budget_bytes else 0.0
    upload_interval = max(60, int(full.get('upload_interval_sec') or 600))
    package_bytes = (upload_interval // interval) * tier_bytes
    rate_kbps = int(payload.get('upload_rate_limit_kbps')
                    or DEFAULT_POLICY['upload_rate_limit_kbps'])
    return {
        'daily_bytes': int(daily_bytes),
        'budget_ratio': round(ratio, 4),
        'tier': tier,
        'tier_bytes': int(tier_bytes),
        'package_bytes': int(package_bytes),
        'package_upload_seconds': int(package_bytes * 8 / (rate_kbps * 1000)) if package_bytes else 0,
    }


def upsert_policy(scope: str, node_id: Optional[int], payload: Dict[str, Any]) -> SnapCapturePolicy:
    if scope not in ('global', 'node'):
        raise ValueError('scope 仅支持 global/node')
    if scope == 'node' and not node_id:
        raise ValueError('节点策略必须提供 node_id')
    row = _load_policy_row(scope, None if scope == 'global' else int(node_id))
    if row is None:
        row = SnapCapturePolicy(
            scope=scope,
            node_id=None if scope == 'global' else int(node_id),
            policy_version=1,
            payload=json.dumps(payload or {}, ensure_ascii=False),
        )
        db.session.add(row)
    else:
        row.payload = json.dumps(payload or {}, ensure_ascii=False)
        row.policy_version = int(row.policy_version or 1) + 1
    db.session.commit()
    return row


def build_policy_response(node_id: int) -> Dict[str, Any]:
    payload = effective_policy(node_id)
    slot_count = int(payload.get('slot_count') or 100)
    cameras = build_cameras(node_id, payload)
    response = dict(payload)
    response['node_id'] = int(node_id)
    response['slot_count'] = slot_count
    response['slot_index'] = compute_slot_index(node_id, slot_count)
    response['cameras'] = cameras
    response['budget'] = policy_budget(payload, max(1, len(cameras)))
    return response


# --------------------------------------------------------------------------- 事件

def active_events(node_id: int, window_sec: int = EVENT_ACTIVE_WINDOW_SEC) -> List[Dict[str, Any]]:
    """近窗口内有告警的设备即为“事件进行中”，盒子据此续期事件帧抓拍。"""
    cutoff = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(seconds=window_sec)
    rows = (db.session.query(Alert.device_id, func.min(Alert.time), func.max(Alert.time))
            .filter(or_(Alert.edge_node_id == int(node_id), Alert.node_id == int(node_id)))
            .filter(Alert.time >= cutoff)
            .group_by(Alert.device_id)
            .all())
    events = []
    for device_id, first_time, last_time in rows:
        events.append({
            'device_id': device_id,
            'since': first_time.isoformat() if first_time else None,
            'until': last_time.isoformat() if last_time else None,
        })
    return events


# --------------------------------------------------------------------------- 上传

def validate_node_device(node_id: int, device_id: str) -> Device:
    device = Device.query.get(device_id)
    if not device:
        raise ValueError('设备不存在: %s' % device_id)
    if device.ingress_node_id is not None and int(device.ingress_node_id) != int(node_id):
        raise ValueError('节点只能上传其接入设备的抓拍数据')
    return device


def _retention_days(payload: Dict[str, Any], kind: str) -> int:
    if kind == KIND_FULL:
        return int((payload.get('full') or {}).get('retention_days') or 3)
    if kind == KIND_EVENT:
        return int((payload.get('event') or {}).get('retention_days') or 4)
    return int((payload.get('sample') or {}).get('retention_days') or 5)


def _max_object_bytes(kind: str, payload: Dict[str, Any], object_key: str) -> int:
    if object_key.endswith('.json'):
        return MAX_MANIFEST_BYTES
    if kind == KIND_FULL:
        return int(payload.get('max_package_mb') or 52) * 1024 * 1024
    return MAX_IMAGE_BYTES


def _get_or_create_package(kind: str, node_id: int, device_id: str, object_key: str,
                           bucket: str) -> SnapPackage:
    row = SnapPackage.query.filter_by(bucket_name=bucket, object_key=object_key).first()
    if row is None:
        row = SnapPackage(
            kind=kind,
            node_id=int(node_id),
            device_id=device_id,
            space_code=KIND_SPACE[kind],
            bucket_name=bucket,
            object_key=object_key,
            status='uploading',
        )
        db.session.add(row)
        db.session.flush()
    return row


def issue_upload_tickets(node_id: int, kind: str, device_id: str,
                         objects: List[Dict[str, Any]]) -> Dict[str, str]:
    if kind not in KINDS:
        raise ValueError('kind 仅支持 full/event/sample')
    if not isinstance(objects, list) or not objects or len(objects) > MAX_OBJECTS_PER_TICKET:
        raise ValueError('objects 必须包含 1~%d 个对象' % MAX_OBJECTS_PER_TICKET)
    validate_node_device(node_id, device_id)
    payload = effective_policy(node_id)
    prefix = object_prefix(kind, node_id, device_id)
    suffix_allow = {'.zip', '.json'} if kind == KIND_FULL else {'.jpg'}

    bucket = snap_bucket()
    client = minio_client()
    ensure_bucket(client, bucket)
    urls: Dict[str, str] = {}
    zip_key = ''
    zip_size = 0
    manifest_key = ''
    image_keys: List[str] = []
    for item in objects:
        if not isinstance(item, dict):
            raise ValueError('objects 条目必须是对象')
        key = str(item.get('object_key') or '').strip()
        if not key.startswith(prefix):
            raise ValueError('对象路径必须以 %s 开头' % prefix)
        if os.path.splitext(key)[1].lower() not in suffix_allow:
            raise ValueError('对象后缀不被允许: %s' % key)
        size = int(item.get('bytes') or 0)
        limit = _max_object_bytes(kind, payload, key)
        if size <= 0 or size > limit:
            raise ValueError('对象大小非法: %s（上限 %d 字节）' % (key, limit))
        if kind == KIND_FULL and key.endswith('.json'):
            manifest_key = key
        elif kind == KIND_FULL:
            zip_key = key
            zip_size = size
        else:
            image_keys.append(key)
        urls[key] = client.presigned_put_object(bucket, key, expires=timedelta(minutes=5))

    if kind == KIND_FULL:
        if not zip_key:
            raise ValueError('全量包必须包含 .zip 对象')
        if manifest_key and manifest_key != zip_key[:-4] + '.manifest.json':
            raise ValueError('manifest 对象必须与包同名')
        row = _get_or_create_package(kind, node_id, device_id, zip_key, bucket)
        row.content_type = 'application/zip'
        if manifest_key:
            row.manifest_key = manifest_key
        row.file_size = max(int(row.file_size or 0), zip_size)
    else:
        for key in image_keys:
            row = _get_or_create_package(kind, node_id, device_id, key, bucket)
            row.content_type = 'image/jpeg'
    db.session.commit()
    return urls


def complete_upload(node_id: int, data: Dict[str, Any]) -> SnapPackage:
    kind = str(data.get('kind') or '').strip().lower()
    if kind not in KINDS:
        raise ValueError('kind 仅支持 full/event/sample')
    device_id = str(data.get('device_id') or '').strip()
    object_key = str(data.get('object_key') or '').strip()
    if not object_key:
        raise ValueError('缺少 object_key')
    validate_node_device(node_id, device_id)
    if not object_key.startswith(object_prefix(kind, node_id, device_id)):
        raise ValueError('对象路径不属于该节点/设备')

    bucket = snap_bucket()
    client = minio_client()
    try:
        stat = client.stat_object(bucket, object_key)
    except Exception as exc:
        raise ValueError('对象尚未上传成功: %s' % exc)

    payload = effective_policy(node_id)
    row = _get_or_create_package(kind, node_id, device_id, object_key, bucket)
    reported = int(data.get('bytes') or 0)
    if reported and int(stat.size) != reported:
        raise ValueError('对象大小与上报不一致: 实际 %s / 上报 %s' % (stat.size, reported))

    window_start = parse_time_value(data.get('window_start'))
    window_end = parse_time_value(data.get('window_end'))
    if kind == KIND_FULL:
        if window_start is None or window_end is None or window_end <= window_start:
            raise ValueError('全量包必须带合法的 window_start/window_end')
        expected = int(data.get('expected') or 0)
        actual = int(data.get('actual') or 0)
        row.expected_count = max(0, expected)
        row.actual_count = max(0, actual)
        row.missing_count = max(0, expected - actual)
        manifest_key = str(data.get('manifest_key') or '').strip()
        if not manifest_key or manifest_key != object_key[:-4] + '.manifest.json':
            raise ValueError('manifest_key 必须与包对象同名')
        row.manifest_key = manifest_key
    else:
        captured = parse_time_value(data.get('captured_at') or data.get('captured_at_ts')
                                    or data.get('window_end'))
        if captured is None:
            raise ValueError('事件/抽样帧必须带 captured_at')
        window_start = captured
        window_end = captured
        row.expected_count = 1
        row.actual_count = 1
        row.missing_count = 0
    row.window_start = window_start
    row.window_end = window_end
    row.file_size = int(stat.size)
    row.etag = (stat.etag or '').strip('"')
    row.sha256 = str(data.get('sha256') or '')[:64]
    row.status = 'ready'
    retention_days = _retention_days(payload, kind)
    base_time = window_end or datetime.now(timezone.utc).replace(tzinfo=None)
    row.expires_at = base_time + timedelta(days=retention_days)
    if kind != KIND_FULL:
        index_package_image(row)
    db.session.commit()
    return row


# --------------------------------------------------------------------------- 图库接入

def _shanghai_naive_from_utc(value: datetime) -> datetime:
    """SnapImage.captured_at 沿用东八区墙钟口径，与既有抓拍图片保持一致。"""
    return value + timedelta(hours=8)


def ensure_device_snap_space(device_id: str) -> SnapSpace:
    """事件帧/抽样帧统一归档到设备抓拍空间（按 device_id 一对一，幂等）。"""
    space = SnapSpace.query.filter_by(device_id=device_id).first()
    if space is not None:
        return space
    space = SnapSpace(
        space_name='抓拍采集 · %s' % device_id,
        space_code=('SNAPCAP_%s' % device_id)[:255],
        bucket_name=SNAP_SPACE_BUCKET,
        save_mode=0,
        save_time=0,
        save_time_custom=True,
        description='盒子采集的事件帧/抽样帧自动归档',
        device_id=device_id,
    )
    db.session.add(space)
    db.session.flush()
    return space


def index_package_image(row: SnapPackage) -> Optional[SnapImage]:
    """把事件/抽样帧写成图库可见的 SnapImage（全量帧不逐张入库）。"""
    if row.kind == KIND_FULL or not row.object_key:
        return None
    space = ensure_device_snap_space(row.device_id)
    bucket = row.bucket_name or snap_bucket()
    member = os.path.basename(row.object_key)
    url = '/video/snap/package/member?package_id=%d&member=%s' % (row.id, quote(member))
    captured = row.window_end or datetime.now(timezone.utc).replace(tzinfo=None)
    image = SnapImage.query.filter_by(bucket_name=bucket, object_name=row.object_key).first()
    if image is None:
        image = SnapImage(
            space_id=space.id,
            device_id=row.device_id,
            object_name=row.object_key,
            bucket_name=bucket,
            filename=member,
            file_size=int(row.file_size or 0),
            content_type=row.content_type or 'image/jpeg',
            etag=row.etag or '',
            url=url,
            captured_at=_shanghai_naive_from_utc(captured),
            source=row.kind,
        )
        db.session.add(image)
    else:
        image.space_id = space.id
        image.device_id = row.device_id
        image.filename = member
        image.file_size = int(row.file_size or image.file_size or 0)
        image.content_type = row.content_type or image.content_type or 'image/jpeg'
        image.etag = row.etag or image.etag or ''
        image.url = url
        image.captured_at = _shanghai_naive_from_utc(captured)
        image.source = row.kind
    return image


# --------------------------------------------------------------------------- 清理

def expire_packages(now: Optional[datetime] = None) -> int:
    """索引侧过期标记；对象本体由对象存储生命周期规则（按前缀）删除。"""
    now = now or datetime.now(timezone.utc).replace(tzinfo=None)
    expired = SnapPackage.query.filter(
        SnapPackage.status == 'ready', SnapPackage.expires_at < now,
    )
    # 先移除同桶同路径的图库索引，避免过期图片继续出现在列表里。
    keys = expired.filter(SnapPackage.kind.in_((KIND_EVENT, KIND_SAMPLE))).with_entities(
        SnapPackage.bucket_name, SnapPackage.object_key,
    )
    SnapImage.query.filter(
        SnapImage.source.in_((KIND_EVENT, KIND_SAMPLE)),
        tuple_(SnapImage.bucket_name, SnapImage.object_name).in_(keys.statement),
    ).delete(synchronize_session='fetch')
    count = expired.update({SnapPackage.status: 'expired'}, synchronize_session='fetch')
    db.session.commit()
    return count


# --------------------------------------------------------------------------- 包查询（前端）

MAX_EXPORT_MEMBERS = 20
MAX_EXPORT_BYTES = 20 * 1024 * 1024

MEMBER_CACHE_DIR = (os.getenv('SNAP_MEMBER_CACHE_DIR')
                    or os.path.join(tempfile.gettempdir(), 'snap-member-cache')).strip()
MEMBER_CACHE_BYTES = int(os.getenv('SNAP_MEMBER_CACHE_BYTES') or 2 * 1024 ** 3)
MEMBER_READ_LIMIT = threading.BoundedSemaphore(int(os.getenv('SNAP_MEMBER_CONCURRENCY') or 4))
_member_cache_writes = 0


def parse_frontend_time(value: Any) -> Optional[datetime]:
    """前端筛选时间按东八区墙钟解释（naive ISO），返回 UTC naive；epoch 与带时区串原样兼容。"""
    if value in (None, ''):
        return None
    if isinstance(value, (int, float)):
        return utc_from_epoch(value)
    text = str(value).strip()
    if not text:
        return None
    try:
        return utc_from_epoch(float(text))
    except ValueError:
        pass
    normalized = text.replace(' ', 'T').replace('Z', '+00:00')
    if len(normalized) >= 5 and normalized[-5] in '+-' and normalized[-3] != ':':
        normalized = normalized[:-2] + ':' + normalized[-2:]
    try:
        parsed = datetime.fromisoformat(normalized)
    except ValueError:
        return None
    if parsed.tzinfo is not None:
        return parsed.astimezone(timezone.utc).replace(tzinfo=None)
    return parsed - timedelta(hours=8)


def get_package(package_id: Any) -> SnapPackage:
    try:
        pid = int(package_id)
    except (TypeError, ValueError):
        raise ValueError('package_id 非法')
    row = SnapPackage.query.get(pid)
    if row is None:
        raise ValueError('抓拍包不存在: %s' % package_id)
    return row


def list_packages(kind: Optional[str] = None, node_id: Any = None, device_id: Optional[str] = None,
                  status: Optional[str] = None, start: Any = None, end: Any = None,
                  page: int = 1, page_size: int = 20) -> Dict[str, Any]:
    """按节点/设备/类别/状态/时间窗分页查包索引（不访问对象存储）。"""
    query = SnapPackage.query
    if kind:
        if kind not in KINDS:
            raise ValueError('kind 仅支持 full/event/sample')
        query = query.filter(SnapPackage.kind == kind)
    if node_id not in (None, ''):
        query = query.filter(SnapPackage.node_id == int(node_id))
    if device_id:
        query = query.filter(SnapPackage.device_id == str(device_id))
    if status:
        query = query.filter(SnapPackage.status == str(status))
    start_dt = parse_frontend_time(start)
    end_dt = parse_frontend_time(end)
    if start_dt is not None:
        query = query.filter(or_(SnapPackage.window_end.is_(None), SnapPackage.window_end >= start_dt))
    if end_dt is not None:
        query = query.filter(or_(SnapPackage.window_start.is_(None), SnapPackage.window_start < end_dt))

    page = max(1, int(page or 1))
    page_size = min(100, max(1, int(page_size or 20)))
    total = query.count()
    rows = (query.order_by(SnapPackage.window_end.desc(), SnapPackage.id.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all())
    return {'items': [row.to_dict() for row in rows], 'total': total,
            'page': page, 'page_size': page_size}


def package_stats(node_id: Any = None, device_id: Optional[str] = None,
                  start: Any = None, end: Any = None) -> Dict[str, Any]:
    """包统计/存储用量：总量、按类别、按日（东八区）、按节点，含缺帧与占用字节。"""
    query = SnapPackage.query
    if node_id not in (None, ''):
        query = query.filter(SnapPackage.node_id == int(node_id))
    if device_id:
        query = query.filter(SnapPackage.device_id == str(device_id))
    start_dt = parse_frontend_time(start)
    end_dt = parse_frontend_time(end)
    if start_dt is not None:
        query = query.filter(or_(SnapPackage.window_end.is_(None), SnapPackage.window_end >= start_dt))
    if end_dt is not None:
        query = query.filter(or_(SnapPackage.window_start.is_(None), SnapPackage.window_start < end_dt))
    rows = (query.with_entities(SnapPackage.kind, SnapPackage.node_id, SnapPackage.window_end,
                                SnapPackage.file_size, SnapPackage.expected_count,
                                SnapPackage.actual_count, SnapPackage.missing_count)
            .all())

    def _blank() -> Dict[str, int]:
        return {'package_count': 0, 'expected': 0, 'actual': 0, 'missing': 0, 'bytes': 0}

    totals = _blank()
    by_kind: Dict[str, Dict[str, int]] = {}
    by_day: Dict[str, Dict[str, int]] = {}
    by_node: Dict[int, Dict[str, int]] = {}

    def _accumulate(bucket: Dict[str, int], row) -> None:
        bucket['package_count'] += 1
        bucket['expected'] += int(row.expected_count or 0)
        bucket['actual'] += int(row.actual_count or 0)
        bucket['missing'] += int(row.missing_count or 0)
        bucket['bytes'] += int(row.file_size or 0)

    for row in rows:
        _accumulate(totals, row)
        _accumulate(by_kind.setdefault(row.kind or 'unknown', _blank()), row)
        day_key = ((row.window_end + timedelta(hours=8)).date().isoformat()
                   if row.window_end else 'unknown')
        _accumulate(by_day.setdefault(day_key, _blank()), row)
        _accumulate(by_node.setdefault(int(row.node_id or 0), _blank()), row)

    node_names = {int(node.id): (node.name or 'box%d' % int(node.id))
                  for node in EdgeComputeNode.query.all()}
    return {
        'totals': totals,
        'by_kind': by_kind,
        'by_day': [dict(date=key, **value) for key, value in sorted(by_day.items())],
        'by_node': [dict(node_id=key, node_name=node_names.get(key, 'box%d' % key), **value)
                    for key, value in sorted(by_node.items())],
        'range': {'startTime': start, 'endTime': end},
    }


class _S3RangeFile(io.RawIOBase):
    """只按需 Range 读取的对象文件视图，供 zipfile 解析中央目录与单个成员。

    带 512KB 预读缓冲：zipfile 会以 4KB 粒度小读，若逐次回源会把单张图放大成上百次 Range 请求。
    """

    READ_AHEAD = 512 * 1024

    def __init__(self, client: Minio, bucket: str, key: str, size: int):
        super().__init__()
        self._client = client
        self._bucket = bucket
        self._key = key
        self._size = max(0, int(size))
        self._pos = 0
        self._buffer = b''
        self._buffer_start = 0

    def readable(self) -> bool:
        return True

    def seekable(self) -> bool:
        return True

    def writable(self) -> bool:
        return False

    def tell(self) -> int:
        return self._pos

    def seek(self, offset: int, whence: int = 0) -> int:
        if whence == 0:
            pos = offset
        elif whence == 1:
            pos = self._pos + offset
        elif whence == 2:
            pos = self._size + offset
        else:
            raise ValueError('不支持的 whence: %s' % whence)
        self._pos = max(0, int(pos))
        return self._pos

    def read(self, n: int = -1) -> bytes:
        if n is None or n < 0:
            n = self._size - self._pos
        n = min(int(n), self._size - self._pos)
        if n <= 0:
            return b''
        offset = self._pos - self._buffer_start
        if self._buffer and 0 <= offset < len(self._buffer) and offset + n <= len(self._buffer):
            data = self._buffer[offset:offset + n]
            self._pos += len(data)
            return data

        length = min(max(n, self.READ_AHEAD), self._size - self._pos)
        response = self._client.get_object(self._bucket, self._key, offset=self._pos, length=length)
        try:
            chunk = response.read()
        finally:
            response.close()
            response.release_conn()
        self._buffer = chunk
        self._buffer_start = self._pos
        data = self._buffer[:n]
        self._pos += len(data)
        return data


def _object_bytes(client: Minio, bucket: str, key: str, limit: int) -> bytes:
    response = client.get_object(bucket, key)
    try:
        data = response.read(limit + 1)
    finally:
        response.close()
        response.release_conn()
    if len(data) > limit:
        raise ValueError('对象超过大小上限: %s' % key)
    return data


def _object_size(client: Minio, row: SnapPackage) -> int:
    size = int(row.file_size or 0)
    if size > 0:
        return size
    return int(client.stat_object(row.bucket_name or snap_bucket(), row.object_key).size)


def _slot_iso_from_name(name: str) -> Optional[str]:
    stem = os.path.splitext(os.path.basename(str(name or '')))[0]
    digits = stem[:14]
    if len(digits) == 14 and digits.isdigit():
        try:
            return shanghai_isoformat(datetime.strptime(digits, '%Y%m%d%H%M%S'))
        except ValueError:
            return None
    return None


def _load_manifest(row: SnapPackage) -> Optional[Dict[str, Any]]:
    """优先读同名 `.manifest.json`；缺失/损坏返回 None，由调用方回退解析 zip 中央目录。"""
    candidates: List[str] = []
    if row.manifest_key:
        candidates.append(row.manifest_key)
    if row.object_key.endswith('.zip'):
        candidates.append(row.object_key[:-4] + '.manifest.json')
    client = minio_client()
    bucket = row.bucket_name or snap_bucket()
    for key in dict.fromkeys(candidates):
        try:
            raw = _object_bytes(client, bucket, key, MAX_MANIFEST_BYTES)
            manifest = json.loads(raw.decode('utf-8'))
            if isinstance(manifest, dict):
                return manifest
        except Exception as exc:
            logger.info('读取 manifest 失败 %s: %s', key, exc)
    return None


def zip_entries(row: SnapPackage) -> List[Dict[str, Any]]:
    """EOCD 兜底：只读 zip 尾部中央目录，不整包下载。"""
    client = minio_client()
    bucket = row.bucket_name or snap_bucket()
    size = _object_size(client, row)
    entries: List[Dict[str, Any]] = []
    with zipfile.ZipFile(_S3RangeFile(client, bucket, row.object_key, size)) as archive:
        for info in archive.infolist():
            if info.is_dir():
                continue
            entries.append({
                'name': info.filename,
                'bytes': int(info.file_size or 0),
                'compressed_bytes': int(info.compress_size or 0),
                'slot_ts': _slot_iso_from_name(info.filename),
                'missing': False,
            })
    entries.sort(key=lambda item: item['name'])
    return entries


def package_detail(package_id: Any) -> Dict[str, Any]:
    row = get_package(package_id)
    result: Dict[str, Any] = {'package': row.to_dict(), 'manifest': None,
                              'entries': [], 'source': None}
    if row.kind != KIND_FULL:
        result['entries'] = [{
            'name': os.path.basename(row.object_key),
            'bytes': int(row.file_size or 0),
            'slot_ts': shanghai_isoformat(row.window_end) if row.window_end else None,
            'missing': False,
        }]
        result['source'] = 'single'
        return result
    if row.status != 'ready':
        return result

    manifest = _load_manifest(row)
    if manifest is not None:
        entries = []
        for item in manifest.get('entries') or []:
            if not isinstance(item, dict) or not item.get('name'):
                continue
            entries.append({
                'name': str(item.get('name')),
                'bytes': int(item.get('bytes') or 0),
                'slot_ts': item.get('slot_ts'),
                'actual_ts': item.get('actual_ts'),
                'fetch_ms': item.get('fetch_ms'),
                'sha256': item.get('sha256') or '',
                'missing': bool(item.get('missing')),
            })
        result.update({'manifest': manifest, 'entries': entries, 'source': 'manifest'})
        return result

    result.update({'entries': zip_entries(row), 'source': 'zip'})
    return result


def normalize_member_name(name: Any) -> str:
    text = str(name or '').replace('\\', '/').strip()
    if not text:
        raise ValueError('缺少 member')
    if text.startswith('/') or '..' in text.split('/'):
        raise ValueError('成员名非法: %s' % name)
    if os.path.splitext(text)[1].lower() not in ('.jpg', '.jpeg', '.png'):
        raise ValueError('成员不是图片: %s' % name)
    return text


def _read_zip_members(row: SnapPackage, names: List[str]) -> Dict[str, bytes]:
    client = minio_client()
    bucket = row.bucket_name or snap_bucket()
    size = _object_size(client, row)
    result: Dict[str, bytes] = {}
    with zipfile.ZipFile(_S3RangeFile(client, bucket, row.object_key, size)) as archive:
        available = set(archive.namelist())
        for name in names:
            if name not in available:
                raise ValueError('包内不存在成员: %s' % name)
            with archive.open(name) as fp:
                data = fp.read(MAX_IMAGE_BYTES + 1)
            if len(data) > MAX_IMAGE_BYTES:
                raise ValueError('成员超过单张大小上限: %s' % name)
            result[name] = data
    return result


def _member_cache_path(row: SnapPackage, member: str, thumb: bool) -> str:
    raw = '%s|%s|%s|%s' % (row.bucket_name, row.object_key, member, 'thumb' if thumb else 'raw')
    digest = hashlib.sha1(raw.encode('utf-8')).hexdigest()
    return os.path.join(MEMBER_CACHE_DIR, digest + ('.thumb.jpg' if thumb else '.member'))


def _make_thumbnail(data: bytes) -> bytes:
    try:
        from PIL import Image
    except ImportError:  # 无 Pillow 时退回原图，不阻断查看
        logger.warning('未安装 Pillow，缩略图退回原图')
        return data
    with Image.open(io.BytesIO(data)) as image:
        image = image.convert('RGB')
        image.thumbnail((320, 320))
        out = io.BytesIO()
        image.save(out, 'JPEG', quality=80)
        return out.getvalue()


def _prune_member_cache() -> None:
    entries = []
    total = 0
    try:
        with os.scandir(MEMBER_CACHE_DIR) as iterator:
            for entry in iterator:
                if not entry.is_file():
                    continue
                stat = entry.stat()
                entries.append((stat.st_mtime, stat.st_size, entry.path))
                total += stat.st_size
    except FileNotFoundError:
        return
    if total <= MEMBER_CACHE_BYTES:
        return
    entries.sort()
    for _, size, path in entries:
        if total <= MEMBER_CACHE_BYTES:
            break
        try:
            os.remove(path)
            total -= size
        except OSError:
            continue


def _write_member_cache(path: str, data: bytes) -> None:
    global _member_cache_writes
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp_path = path + '.tmp'
        with open(tmp_path, 'wb') as fp:
            fp.write(data)
        os.replace(tmp_path, path)
    except OSError as exc:
        logger.warning('写成员缓存失败 %s: %s', path, exc)
        return
    _member_cache_writes += 1
    if _member_cache_writes % 64 == 0:
        _prune_member_cache()


def _read_single_object(row: SnapPackage) -> bytes:
    """事件/抽样帧是单对象，直接按对象读取（不走 zip 中央目录）。"""
    client = minio_client()
    bucket = row.bucket_name or snap_bucket()
    response = client.get_object(bucket, row.object_key)
    try:
        data = response.read(MAX_IMAGE_BYTES + 1)
    finally:
        response.close()
        response.release_conn()
    if len(data) > MAX_IMAGE_BYTES:
        raise ValueError('对象超过单张大小上限: %s' % row.object_key)
    return data


def read_package_member(package_id: Any, member: Any, thumb: bool = False) -> tuple:
    row = get_package(package_id)
    if row.status != 'ready':
        raise ValueError('包尚未就绪: %s' % row.status)
    name = normalize_member_name(member)
    if row.kind != KIND_FULL and name != os.path.basename(row.object_key):
        raise ValueError('成员不存在: %s' % member)
    cache_path = _member_cache_path(row, name, thumb)
    if os.path.isfile(cache_path):
        try:
            os.utime(cache_path, None)
            with open(cache_path, 'rb') as fp:
                return fp.read(), 'image/jpeg'
        except OSError:
            pass
    with MEMBER_READ_LIMIT:
        data = _read_zip_members(row, [name])[name] if row.kind == KIND_FULL else _read_single_object(row)
        if thumb:
            data = _make_thumbnail(data)
        _write_member_cache(cache_path, data)
    return data, 'image/jpeg'


def presign_package_download(package_id: Any) -> Dict[str, Any]:
    row = get_package(package_id)
    if row.status != 'ready':
        raise ValueError('包尚未就绪: %s' % row.status)
    client = minio_client()
    bucket = row.bucket_name or snap_bucket()
    # proxy_url 走 nginx 同源代理（/api/v1/buckets → MinIO），避免 https 页面直连 http:9000
    # 被浏览器按“不安全下载”拦截，也避免预签名地址里的内网 host 对终端不可达。
    proxy_url = '/api/v1/buckets/%s/objects/download?prefix=%s' % (bucket, quote(row.object_key, safe=''))
    return {
        'url': client.presigned_get_object(bucket, row.object_key, expires=timedelta(minutes=30)),
        'proxy_url': proxy_url,
        'filename': os.path.basename(row.object_key),
        'expires_in': 1800,
    }


def export_package_members(package_id: Any, members: List[Any]) -> Dict[str, Any]:
    """从包内抽取指定成员重新打包下发（上限 20 张 / 20MB），避免下载整包。"""
    row = get_package(package_id)
    if row.kind != KIND_FULL:
        raise ValueError('仅全量包支持成员导出')
    if row.status != 'ready':
        raise ValueError('包尚未就绪: %s' % row.status)
    if not isinstance(members, list) or not members:
        raise ValueError('members 必须是非空数组')
    if len(members) > MAX_EXPORT_MEMBERS:
        raise ValueError('一次最多导出 %d 张' % MAX_EXPORT_MEMBERS)
    names = list(dict.fromkeys(normalize_member_name(item) for item in members))
    with MEMBER_READ_LIMIT:
        blobs = _read_zip_members(row, names)
    total = sum(len(data) for data in blobs.values())
    if total > MAX_EXPORT_BYTES:
        raise ValueError('导出内容超过 %dMB 上限' % (MAX_EXPORT_BYTES // (1024 * 1024)))
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_STORED) as archive:
        for name in names:
            archive.writestr(name, blobs[name])
    stem = os.path.splitext(os.path.basename(row.object_key))[0]
    return {'content': buffer.getvalue(), 'filename': '%s_export.zip' % stem,
            'count': len(names), 'bytes': total}


# --------------------------------------------------------------------------- 策略配置（前端）

POLICY_MAX_PAYLOAD_BYTES = 32 * 1024


def _clamp_int(payload: Dict[str, Any], key: str, low: int, high: int, label: str) -> None:
    value = payload.get(key)
    if value is None:
        return
    try:
        number = int(value)
    except (TypeError, ValueError):
        raise ValueError('%s 必须是整数' % label)
    if number < low or number > high:
        raise ValueError('%s 必须在 %d~%d 之间' % (label, low, high))
    payload[key] = number


def _check_choice(payload: Dict[str, Any], key: str, choices: tuple, label: str) -> None:
    value = payload.get(key)
    if value is None:
        return
    if value not in choices:
        raise ValueError('%s 仅支持 %s' % (label, '/'.join(choices)))


QUEUE_CAP_KEYS = (
    ('video_rate_limit_kbps', '视频推流上限'),
    ('snapshot_burst_kbps', '抓拍突发上限'),
    ('backfill_rate_limit_kbps', '断网补传上限'),
)


def _assert_queue_caps(payload: Dict[str, Any]) -> None:
    """分层整形：单队列上限是天花板，不得大于业务承载总池（各上限不叠加成可用带宽）。"""
    total = int(payload.get('uplink_total_kbps') or DEFAULT_POLICY['uplink_total_kbps'])
    for key, label in QUEUE_CAP_KEYS:
        value = payload.get(key)
        if value is None:
            continue
        if int(value) > total:
            raise ValueError('%s %dkbps 超过业务承载总池 %dkbps' % (label, int(value), total))


def validate_policy_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """校验并规整前端提交的策略片段（只校验已知字段，未知字段透传）。"""
    if not isinstance(payload, dict):
        raise ValueError('payload 必须是对象')
    if len(json.dumps(payload, ensure_ascii=False)) > POLICY_MAX_PAYLOAD_BYTES:
        raise ValueError('策略内容过大')

    cleaned = json.loads(json.dumps(payload, ensure_ascii=False))
    _clamp_int(cleaned, 'slot_count', 60, 600, '槽位数')
    _clamp_int(cleaned, 'upload_jitter_sec', 0, 5, '错峰抖动')
    _clamp_int(cleaned, 'upload_rate_limit_kbps', 256, 1024, '上行限速')
    _clamp_int(cleaned, 'uplink_total_kbps', 2000, 20000, '业务承载总池')
    _clamp_int(cleaned, 'video_rate_limit_kbps', 512, 20000, '视频推流上限')
    _clamp_int(cleaned, 'snapshot_burst_kbps', 256, 20000, '抓拍突发上限')
    _clamp_int(cleaned, 'backfill_rate_limit_kbps', 256, 20000, '断网补传上限')
    _clamp_int(cleaned, 'max_package_mb', 8, 52, '单包体积上限')
    _clamp_int(cleaned, 'disk_quota_gb', 5, 80, '本地缓冲配额')
    _check_choice(cleaned, 'overflow_policy', ('drop_oldest', 'degrade_sub', 'extend_interval'), '超预算策略')
    if 'camera_overrides' in cleaned and not isinstance(cleaned['camera_overrides'], dict):
        raise ValueError('camera_overrides 必须是对象')

    full = cleaned.get('full')
    if isinstance(full, dict):
        _clamp_int(full, 'capture_interval_sec', 1, 60, '全量帧采集间隔')
        _clamp_int(full, 'upload_interval_sec', 60, 3600, '打包上传周期')
        _clamp_int(full, 'retention_days', 1, 30, '全量帧保留天数')
        _check_choice(full, 'stream', ('snapshot', 'main', 'sub'), '全量帧取流方式')
        _check_choice(full, 'pack_scope', ('camera', 'box'), '打包粒度')
        _check_choice(full, 'resolution_tier', TIER_NAMES, '画质档位')
        interval = int(full.get('capture_interval_sec') or DEFAULT_POLICY['full']['capture_interval_sec'])
        upload_interval = int(full.get('upload_interval_sec') or DEFAULT_POLICY['full']['upload_interval_sec'])
        if 86400 % upload_interval != 0:
            raise ValueError('打包上传周期必须能整除 86400')
        if upload_interval % interval != 0:
            raise ValueError('打包上传周期必须是采集间隔的整数倍')

    event = cleaned.get('event')
    if isinstance(event, dict):
        _clamp_int(event, 'capture_interval_sec', 1, 60, '事件帧采集间隔')
        _clamp_int(event, 'retention_days', 1, 30, '事件帧保留天数')
        _check_choice(event, 'stream', ('main', 'sub'), '事件帧取流方式')
        if event.get('slot_second') is not None:
            _clamp_int(event, 'slot_second', 0, 59, '事件起始秒')

    sample = cleaned.get('sample')
    if isinstance(sample, dict):
        _clamp_int(sample, 'sample_interval_sec', 60, 3600, '抽样间隔')
        _clamp_int(sample, 'retention_days', 1, 30, '抽样帧保留天数')
        _clamp_int(sample, 'analysis_model_id', 0, 999999, '分析模型 ID')
        _check_choice(sample, 'stream', ('main', 'sub'), '抽样帧取流方式')
        if 'auto_analyze' in sample:
            sample['auto_analyze'] = bool(sample['auto_analyze'])
    return cleaned


def _assert_policy_budget(payload: Dict[str, Any], camera_count: int) -> Dict[str, Any]:
    """服务端兜底：队列上限不得超池、>90% 拒绝保存；单包超上限、限速低于下限同样拒绝。"""
    _assert_queue_caps(payload)
    budget = policy_budget(payload, max(1, int(camera_count or 1)))
    if budget['budget_ratio'] > 0.9:
        raise ValueError('带宽预算 %.1f%% 超过 90%% 上限，请降低画质档位或放宽采集间隔'
                         % (budget['budget_ratio'] * 100))
    max_package_bytes = int(payload.get('max_package_mb') or 52) * 1024 * 1024
    if budget['package_bytes'] > max_package_bytes:
        raise ValueError('单包 %.1fMB 超过上限 %dMB，需按路拆包或缩短上传周期'
                         % (budget['package_bytes'] / 1048576.0, payload.get('max_package_mb') or 52))
    upload_interval = int((payload.get('full') or {}).get('upload_interval_sec')
                          or DEFAULT_POLICY['full']['upload_interval_sec'])
    required_kbps = budget['package_bytes'] * 8 / float(upload_interval) / 1000 * 1.3
    limit_kbps = int(payload.get('upload_rate_limit_kbps')
                     or DEFAULT_POLICY['upload_rate_limit_kbps'])
    if limit_kbps < required_kbps:
        raise ValueError('上行限速 %dkbps 低于所需 %.0fkbps（含 30%% 余量）'
                         % (limit_kbps, required_kbps))
    return budget


def _policy_row_version(scope: str, node_id: Optional[int]) -> int:
    row = _load_policy_row(scope, None if scope == 'global' else int(node_id))
    return int(getattr(row, 'policy_version', 0) or 0)


def policy_config(node_id: Any = None) -> Dict[str, Any]:
    """管理页面读取：全局片段、节点覆盖片段、生效策略、相机清单与预算。"""
    target_node = None
    if node_id not in (None, ''):
        target_node = int(node_id)
    global_row = _load_policy_row('global', None)
    result: Dict[str, Any] = {
        'global_payload': _row_payload(global_row),
        'global_version': int(getattr(global_row, 'policy_version', 0) or 0),
        'effective_global': _merge(dict(DEFAULT_POLICY), _row_payload(global_row)),
        'defaults': DEFAULT_POLICY,
        'tiers': TIER_BYTES,
        'budget_bytes_per_day': LINK_BUDGET_BYTES_PER_DAY,
        'nodes': [],
    }
    nodes = EdgeComputeNode.query.order_by(EdgeComputeNode.id.asc()).all()
    node_map = {capture_node_id(node): node for node in nodes}
    result['nodes'] = [{'id': capture_node_id(node),
                        'name': node.name or ('box%d' % capture_node_id(node)),
                        'status': node.status} for node in nodes]

    if target_node is None:
        return result
    node = node_map.get(target_node)
    if node is None:
        raise ValueError('节点不存在: %s' % target_node)
    node_row = _load_policy_row('node', target_node)
    effective = effective_policy(target_node)
    cameras = build_cameras(target_node, effective)
    result.update({
        'node_id': target_node,
        'node': {'id': target_node, 'name': node.name or ('box%d' % target_node),
                 'status': node.status},
        'node_payload': _row_payload(node_row),
        'node_version': int(getattr(node_row, 'policy_version', 0) or 0),
        'effective': effective,
        'cameras': cameras,
        'camera_count': len(cameras),
        'budget': policy_budget(effective, max(1, len(cameras))),
    })
    return result


def save_policy_config(scope: str, node_id: Any, payload: Dict[str, Any]) -> Dict[str, Any]:
    """保存策略片段：先校验字段与预算（节点级按实际相机数），再落库升版本。"""
    cleaned = validate_policy_payload(payload)
    target_node = None
    if scope == 'node':
        if node_id in (None, ''):
            raise ValueError('节点策略必须提供 node_id')
        target_node = int(node_id)
        if resolve_capture_node(target_node) is None:
            raise ValueError('节点不存在: %s' % target_node)
        merged = _merge(effective_policy(target_node), cleaned)
        cameras = build_cameras(target_node, merged)
        _assert_policy_budget(merged, max(1, len(cameras)))
    elif scope == 'global':
        merged = _merge(dict(DEFAULT_POLICY), cleaned)
        _assert_policy_budget(merged, 1)
    else:
        raise ValueError('scope 仅支持 global/node')

    row = upsert_policy(scope, target_node, cleaned)
    logger.info('抓拍策略已保存 scope=%s node=%s version=%s operator=web',
                scope, target_node, row.policy_version)
    result = policy_config(target_node)
    result['saved'] = {'scope': scope, 'node_id': target_node,
                       'policy_version': int(row.policy_version or 0)}
    return result


def parse_node_ids(value: Any) -> List[int]:
    """兼容逗号串、JSON 数组与 Python 列表，去重并丢弃非法值。"""
    if isinstance(value, str):
        text = value.strip()
        if text.startswith('['):
            try:
                value = json.loads(text)
            except ValueError:
                value = text
        else:
            value = text.split(',')
    if not isinstance(value, (list, tuple)):
        value = [value]
    ids: List[int] = []
    for item in value:
        try:
            node = int(str(item).strip())
        except (TypeError, ValueError):
            continue
        if node > 0 and node not in ids:
            ids.append(node)
    return ids


def _node_brief(node_id: int) -> Dict[str, Any]:
    node = resolve_capture_node(node_id)
    if node is None:
        return {'node_id': int(node_id), 'name': 'box%d' % int(node_id), 'exists': False}
    return {'node_id': int(node_id), 'name': node.name or ('box%d' % int(node_id)),
            'status': node.status, 'exists': True}


def policy_preview(node_ids: Any) -> Dict[str, Any]:
    """多节点预览：逐节点返回生效策略下的相机数与预算（不读写策略行）。"""
    ids = parse_node_ids(node_ids)
    if not ids:
        raise ValueError('node_ids 不能为空')
    items = []
    for node_id in ids:
        info = _node_brief(node_id)
        if not info['exists']:
            items.append(dict(info, ok=False, msg='节点不存在'))
            continue
        payload = effective_policy(node_id)
        cameras = build_cameras(node_id, payload)
        items.append(dict(info, ok=True, policy_version=int(payload.get('policy_version') or 0),
                          camera_count=len(cameras),
                          budget=policy_budget(payload, max(1, len(cameras)))))
    return {'budget_bytes_per_day': LINK_BUDGET_BYTES_PER_DAY, 'items': items}


def apply_policy_batch(node_ids: Any, payload: Dict[str, Any], dry_run: bool = False) -> Dict[str, Any]:
    """策略批量应用：逐节点合并生效策略→预算校验，dry_run 只回预览不落库。"""
    ids = parse_node_ids(node_ids)
    if not ids:
        raise ValueError('node_ids 不能为空')
    cleaned = validate_policy_payload(payload or {})
    results: List[Dict[str, Any]] = []
    for node_id in ids:
        info = _node_brief(node_id)
        if not info['exists']:
            results.append(dict(info, ok=False, msg='节点不存在'))
            continue
        try:
            merged = _merge(effective_policy(node_id), cleaned)
            cameras = build_cameras(node_id, merged)
            budget = _assert_policy_budget(merged, max(1, len(cameras)))
        except ValueError as exc:
            results.append(dict(info, ok=False, msg=str(exc)))
            continue
        item = dict(info, ok=True, camera_count=len(cameras), budget=budget)
        if dry_run:
            item['policy_version'] = _policy_row_version('node', node_id)
        else:
            row = upsert_policy('node', node_id, cleaned)
            item['policy_version'] = int(row.policy_version or 0)
            logger.info('抓拍策略批量应用 node=%s version=%s', node_id, item['policy_version'])
        results.append(item)
    return {'dry_run': bool(dry_run), 'results': results,
            'saved_count': 0 if dry_run else sum(1 for item in results if item['ok']),
            'rejected_count': sum(1 for item in results if not item['ok'])}


# --------------------------------------------------------------------------- 抽样帧扫描与自动分析

SAMPLE_SCAN_PREFIX = 'snap-sample/'
SAMPLE_SCAN_LOOKBACK_DAYS = int(os.getenv('SNAP_SAMPLE_SCAN_LOOKBACK_DAYS') or 7)
SAMPLE_ANALYSIS_TIMEOUT_SEC = float(os.getenv('SNAP_SAMPLE_ANALYSIS_TIMEOUT_SEC') or 30)


def _parse_sample_key(object_key: str) -> Optional[tuple]:
    """解析 snap-sample/box{N}/{device}/{YYYYMMDD}/{HHMMSS}.jpg。"""
    parts = str(object_key or '').split('/')
    if len(parts) < 5 or parts[0] != SAMPLE_SCAN_PREFIX.rstrip('/'):
        return None
    box = parts[1]
    if not box.startswith('box'):
        return None
    try:
        node_id = int(box[3:])
    except ValueError:
        return None
    device_id = parts[2]
    if not device_id:
        return None
    stem = os.path.splitext(parts[-1])[0]
    captured = None
    try:
        if len(stem) >= 14 and stem[:14].isdigit():
            captured = datetime.strptime(stem[:14], '%Y%m%d%H%M%S') - timedelta(hours=8)
        elif (len(stem) >= 6 and stem[:6].isdigit()
              and len(parts[-2]) == 8 and parts[-2].isdigit()):
            # 盒子按日期目录 + 时分秒命名：snap-sample/box1/cam/20261221/235000.jpg
            captured = datetime.strptime(parts[-2] + stem[:6], '%Y%m%d%H%M%S') - timedelta(hours=8)
    except ValueError:
        captured = None
    return node_id, device_id, captured


def _ai_service_base() -> str:
    return (os.getenv('AI_SERVICE_URL') or 'http://127.0.0.1:5000').rstrip('/')


def _ai_request(path: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    response = requests.post('%s%s' % (_ai_service_base(), path), json=payload,
                             timeout=SAMPLE_ANALYSIS_TIMEOUT_SEC)
    try:
        data = response.json()
    except ValueError:
        raise ValueError('AI 服务返回非 JSON（HTTP %s）' % response.status_code)
    if response.status_code >= 400 or int(data.get('code') or 0) != 0:
        raise ValueError(str(data.get('msg') or 'HTTP %s' % response.status_code))
    return data


def submit_sample_analysis(row: SnapPackage, model_id: Any = None) -> Dict[str, Any]:
    """提交单张抽样帧给 AI 图片推理；一条包只保留一条分析记录，重试原地更新。"""
    try:
        model = int(model_id or 0)
    except (TypeError, ValueError):
        model = 0
    record = SnapSampleAnalysis.query.filter_by(package_id=row.id).first()
    if record is None:
        record = SnapSampleAnalysis(package_id=row.id, node_id=row.node_id,
                                    device_id=row.device_id, object_key=row.object_key,
                                    model_id=model, status='submitted')
        db.session.add(record)
    record.node_id = row.node_id
    record.device_id = row.device_id
    record.object_key = row.object_key
    record.model_id = model
    payload = {
        'inference_type': 'image',
        'input_source': '/api/v1/buckets/%s/objects/download?prefix=%s'
                        % (row.bucket_name or snap_bucket(), row.object_key),
        'model_id': model,
    }
    try:
        data = _ai_request('/inference/%d/inference/run' % model, payload)
        body = data.get('data') if isinstance(data.get('data'), dict) else {}
        task_id = body.get('record_id')
        record.task_id = str(task_id) if task_id not in (None, '') else None
        record.status = 'submitted' if record.task_id else 'error'
        record.message = None if record.task_id else 'AI 未返回任务号'
    except Exception as exc:
        record.status = 'error'
        record.task_id = None
        record.message = str(exc)[:500]
        logger.warning('抽样帧分析提交失败 package=%s: %s', row.id, exc)
    db.session.commit()
    return record.to_dict()


def scan_sample_objects(lookback_days: Any = None, analyze: Optional[bool] = None) -> Dict[str, Any]:
    """扫描 snap-sample/ 最近 N 天对象，补建包索引与图库行；按需触发自动分析。

    幂等：已 ready 的包跳过；盒子漏报上传完成时这里兜底补登记。
    """
    days = max(1, int(lookback_days or SAMPLE_SCAN_LOOKBACK_DAYS))
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    bucket = snap_bucket()
    client = minio_client()
    ensure_bucket(client, bucket)
    created = skipped = submitted = failed = 0
    for obj in client.list_objects(bucket, prefix=SAMPLE_SCAN_PREFIX, recursive=True):
        key = str(getattr(obj, 'object_name', '') or '')
        parsed = _parse_sample_key(key)
        if parsed is None:
            continue
        modified = getattr(obj, 'last_modified', None)
        modified_utc = None
        if modified is not None:
            modified_utc = (modified.astimezone(timezone.utc) if modified.tzinfo
                            else modified.replace(tzinfo=timezone.utc))
            if modified_utc < cutoff:
                continue
        node_id, device_id, captured = parsed
        existing = SnapPackage.query.filter_by(bucket_name=bucket, object_key=key).first()
        if existing is not None and existing.status in ('ready', 'expired'):
            skipped += 1
            continue
        if captured is None and modified_utc is not None:
            captured = modified_utc.replace(tzinfo=None)
        row = existing or _get_or_create_package(KIND_SAMPLE, node_id, device_id, key, bucket)
        row.status = 'ready'
        row.content_type = row.content_type or 'image/jpeg'
        row.file_size = int(getattr(obj, 'size', 0) or row.file_size or 0)
        row.etag = str(getattr(obj, 'etag', '') or row.etag or '').strip('"')
        row.window_start = captured or row.window_start
        row.window_end = captured or row.window_end
        row.expected_count = 1
        row.actual_count = 1
        row.missing_count = 0
        policy = effective_policy(node_id)
        base_time = row.window_end or datetime.now(timezone.utc).replace(tzinfo=None)
        row.expires_at = base_time + timedelta(days=_retention_days(policy, KIND_SAMPLE))
        db.session.flush()
        index_package_image(row)
        db.session.commit()
        created += 1
        auto = bool((policy.get('sample') or {}).get('auto_analyze'))
        if analyze is not None:
            auto = bool(analyze)
        if auto:
            result = submit_sample_analysis(row, (policy.get('sample') or {}).get('analysis_model_id'))
            if result.get('status') == 'submitted':
                submitted += 1
            else:
                failed += 1
    return {'prefix': SAMPLE_SCAN_PREFIX, 'lookback_days': days, 'created': created,
            'skipped': skipped, 'submitted': submitted, 'failed': failed}


def list_sample_analysis(node_id: Any = None, device_id: Optional[str] = None,
                         status: Optional[str] = None, page: int = 1,
                         page_size: int = 20) -> Dict[str, Any]:
    query = SnapSampleAnalysis.query
    if node_id not in (None, ''):
        query = query.filter(SnapSampleAnalysis.node_id == int(node_id))
    if device_id:
        query = query.filter(SnapSampleAnalysis.device_id == str(device_id))
    if status:
        query = query.filter(SnapSampleAnalysis.status == str(status))
    page = max(1, int(page or 1))
    page_size = min(100, max(1, int(page_size or 20)))
    total = query.count()
    rows = (query.order_by(SnapSampleAnalysis.id.desc())
            .offset((page - 1) * page_size).limit(page_size).all())
    return {'items': [row.to_dict() for row in rows], 'total': total,
            'page': page, 'page_size': page_size}


def retry_sample_analysis(analysis_id: Any = None, package_id: Any = None) -> Dict[str, Any]:
    """重试某条抽样帧分析：优先用记录上的模型，否则回退节点策略里的默认模型。"""
    record = None
    if analysis_id not in (None, ''):
        try:
            aid = int(analysis_id)
        except (TypeError, ValueError):
            raise ValueError('analysis_id 非法')
        record = SnapSampleAnalysis.query.get(aid)
        if record is None:
            raise ValueError('分析记录不存在: %s' % analysis_id)
        package_id = record.package_id
    elif package_id in (None, ''):
        raise ValueError('缺少 analysis_id 或 package_id')
    row = get_package(package_id)
    if row.kind != KIND_SAMPLE:
        raise ValueError('仅抽样帧支持自动分析')
    model_id = getattr(record, 'model_id', None)
    if model_id is None:
        model_id = (effective_policy(row.node_id).get('sample') or {}).get('analysis_model_id')
    result = submit_sample_analysis(row, model_id)
    if result.get('status') != 'submitted':
        raise ValueError(result.get('message') or 'AI 分析提交失败')
    return result