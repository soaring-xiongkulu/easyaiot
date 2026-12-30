"""图库批量图片分析（二期）：批次/子项编排、并发调度、重试与进度汇总。

设计要点（报告9 第 9 章二期）：
- 选图两种入口：图库多选（objects）与"设备 + 时间范围"（服务端按 SnapImage 展开），
  两者都必须限制最大张数与预估字节数，避免一次点选把三个月的数据塞进队列；
- 推理统一走 AI 集群单图接口 /model/cluster/{model_id}/inference/run，
  VIDEO 侧不重复加载模型，也不搬运文件（input_source 直接给对象存储路径）；
- Worker 用线程池 + 全局 QPS 限速，失败重试 2 次（共 3 次尝试）后置 dead；
- 进程重启后由定时任务把孤儿 running 子项复位并续跑，避免批次卡死。
"""
from __future__ import annotations

import json
import logging
import os
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

import requests
from sqlalchemy import func

from app.utils.service_urls import normalize_to_shanghai_naive, shanghai_isoformat
from models import ImageAnalysisBatch, ImageAnalysisItem, SnapImage, db

logger = logging.getLogger(__name__)

MAX_BATCH_ITEMS = int(os.getenv('IMAGE_ANALYSIS_MAX_ITEMS') or 500)
MAX_BATCH_BYTES = int(os.getenv('IMAGE_ANALYSIS_MAX_BYTES') or 2 * 1024 ** 3)
DEFAULT_CONCURRENCY = int(os.getenv('IMAGE_ANALYSIS_CONCURRENCY') or 4)
MAX_CONCURRENCY = int(os.getenv('IMAGE_ANALYSIS_MAX_CONCURRENCY') or 8)
MAX_ATTEMPTS = int(os.getenv('IMAGE_ANALYSIS_MAX_ATTEMPTS') or 3)
RETRY_BACKOFF_SEC = float(os.getenv('IMAGE_ANALYSIS_RETRY_BACKOFF_SEC') or 2)
RATE_PER_MINUTE = int(os.getenv('IMAGE_ANALYSIS_RATE_PER_MIN') or 60)
INFERENCE_TIMEOUT_SEC = float(os.getenv('IMAGE_ANALYSIS_TIMEOUT_SEC') or 120)

BATCH_STATUSES = ('pending', 'running', 'completed', 'failed', 'cancelled')
ITEM_ACTIVE_STATUSES = ('pending', 'running')

_worker_lock = threading.Lock()
_active_workers: set = set()

_rate_lock = threading.Lock()
_next_slot_at = 0.0


# --------------------------------------------------------------------------- 基础

def _utcnow() -> datetime:
    return datetime.utcnow()


def _ai_service_base() -> str:
    return (os.getenv('AI_SERVICE_URL') or 'http://127.0.0.1:5000').rstrip('/')


def _positive_int(value: Any, field: str) -> int:
    try:
        number = int(value)
    except (TypeError, ValueError):
        raise ValueError('%s 非法' % field)
    if number <= 0:
        raise ValueError('%s 必须为正整数' % field)
    return number


def _parse_time(value: Any) -> Optional[datetime]:
    """前端时间（ISO 或 YYYY-MM-DD HH:mm:ss）统一转东八区墙钟，与 SnapImage.captured_at 比较。"""
    if value in (None, ''):
        return None
    if isinstance(value, datetime):
        return normalize_to_shanghai_naive(value)
    text = str(value).strip()
    if not text:
        return None
    if ' ' in text and 'T' not in text:
        text = text.replace(' ', 'T', 1)
    try:
        parsed = datetime.fromisoformat(text.replace('Z', '+00:00'))
    except ValueError:
        raise ValueError('时间格式非法: %s' % value)
    return normalize_to_shanghai_naive(parsed)


def _wait_rate_slot() -> None:
    """全局限速：所有批次共享同一个派发节奏，避免批量推理打满 GPU 影响实时算法任务。"""
    global _next_slot_at
    if RATE_PER_MINUTE <= 0:
        return
    interval = 60.0 / float(RATE_PER_MINUTE)
    with _rate_lock:
        now = time.monotonic()
        slot = max(now, _next_slot_at)
        _next_slot_at = slot + interval
    delay = slot - time.monotonic()
    if delay > 0:
        time.sleep(delay)


# --------------------------------------------------------------------------- 选图展开

def _targets_from_objects(objects: List[Any]) -> List[Dict[str, Any]]:
    """图库多选：按对象路径回查 SnapImage 补齐设备/抓拍时间/字节数（查不到也允许分析）。"""
    entries: List[Dict[str, Any]] = []
    seen = set()
    for raw in objects or []:
        if not isinstance(raw, dict):
            raise ValueError('objects 每项必须为对象')
        object_name = str(raw.get('object_name') or '').strip()
        if not object_name:
            raise ValueError('objects 缺少 object_name')
        if object_name in seen:
            continue
        seen.add(object_name)
        entries.append({
            'bucket_name': str(raw.get('bucket_name') or '').strip() or None,
            'object_name': object_name,
            'device_id': (str(raw.get('device_id')).strip() or None) if raw.get('device_id') else None,
            'captured_at': _parse_time(raw.get('captured_at')),
            'file_size': int(raw.get('size') or 0),
        })
    if len(entries) > MAX_BATCH_ITEMS:
        raise ValueError('单批最多 %d 张，当前 %d 张' % (MAX_BATCH_ITEMS, len(entries)))

    names = [entry['object_name'] for entry in entries]
    known: Dict[str, SnapImage] = {}
    for offset in range(0, len(names), 200):
        chunk = names[offset:offset + 200]
        for row in SnapImage.query.filter(SnapImage.object_name.in_(chunk)).all():
            known[row.object_name] = row
    for entry in entries:
        row = known.get(entry['object_name'])
        if row is None:
            continue
        entry['bucket_name'] = entry['bucket_name'] or row.bucket_name
        entry['device_id'] = entry['device_id'] or row.device_id
        entry['captured_at'] = entry['captured_at'] or row.captured_at
        if not entry['file_size']:
            entry['file_size'] = int(row.file_size or 0)
    for entry in entries:
        if not entry['bucket_name']:
            raise ValueError('对象 %s 缺少 bucket_name（图库外的对象需显式指定）' % entry['object_name'])
    return entries


def _targets_from_device_range(payload: Dict[str, Any]) -> tuple:
    """按设备 + 时间范围展开 SnapImage；必须限制张数与预估字节数。"""
    device_id = str(payload.get('device_id') or '').strip()
    if not device_id:
        raise ValueError('按设备筛选必须提供 device_id')
    start = _parse_time(payload.get('start_time') or payload.get('startTime'))
    end = _parse_time(payload.get('end_time') or payload.get('endTime'))
    if start is None or end is None:
        raise ValueError('按设备筛选必须提供起止时间')
    if start > end:
        raise ValueError('开始时间不能晚于结束时间')
    source = str(payload.get('source') or '').strip() or None
    space_id = payload.get('space_id')

    query = SnapImage.query.filter(SnapImage.device_id == device_id)
    query = query.filter(SnapImage.captured_at >= start, SnapImage.captured_at <= end)
    if source:
        query = query.filter(SnapImage.source == source)
    if space_id not in (None, ''):
        query = query.filter(SnapImage.space_id == int(space_id))
    total = query.count()
    if total == 0:
        raise ValueError('该设备在所选时间范围内没有抓拍图片')
    if total > MAX_BATCH_ITEMS:
        raise ValueError('该范围匹配 %d 张，超过单批上限 %d 张，请缩小时间范围'
                         % (total, MAX_BATCH_ITEMS))
    rows = query.order_by(SnapImage.captured_at.asc()).limit(MAX_BATCH_ITEMS).all()
    total_bytes = sum(int(row.file_size or 0) for row in rows)
    if total_bytes > MAX_BATCH_BYTES:
        raise ValueError('该范围预估 %.1fGB，超过单批上限 %.1fGB，请缩小时间范围'
                         % (total_bytes / 1024 ** 3, MAX_BATCH_BYTES / 1024 ** 3))
    entries = [{
        'bucket_name': row.bucket_name,
        'object_name': row.object_name,
        'device_id': row.device_id,
        'captured_at': row.captured_at,
        'file_size': int(row.file_size or 0),
    } for row in rows]
    return entries, {
        'device_id': device_id,
        'start_time': shanghai_isoformat(start),
        'end_time': shanghai_isoformat(end),
        'source': source,
        'space_id': space_id,
    }


def _resolve_targets(payload: Dict[str, Any]):
    objects = payload.get('objects')
    if objects:
        return _targets_from_objects(objects), 'objects', None
    entries, meta = _targets_from_device_range(payload)
    return entries, 'device_range', meta


# --------------------------------------------------------------------------- 批次与子项

def create_batch(payload: Dict[str, Any], created_by: Optional[str] = None) -> Dict[str, Any]:
    """创建批次并立即启动 Worker；创建前完成张数与字节数校验。"""
    model_id = _positive_int(payload.get('model_id'), 'model_id')
    service_id = payload.get('model_service_id')
    service_id = int(service_id) if service_id not in (None, '') else None
    try:
        concurrency = int(payload.get('concurrency') or DEFAULT_CONCURRENCY)
    except (TypeError, ValueError):
        concurrency = DEFAULT_CONCURRENCY
    concurrency = max(1, min(concurrency, MAX_CONCURRENCY))

    entries, mode, meta = _resolve_targets(payload or {})
    if not entries:
        raise ValueError('未选择任何图片')
    total_bytes = sum(int(entry.get('file_size') or 0) for entry in entries)
    if total_bytes > MAX_BATCH_BYTES:
        raise ValueError('预估 %.1fGB，超过单批上限 %.1fGB，请减少张数'
                         % (total_bytes / 1024 ** 3, MAX_BATCH_BYTES / 1024 ** 3))

    batch = ImageAnalysisBatch(
        status='pending', model_id=model_id, model_service_id=service_id,
        service_name=(str(payload.get('service_name') or '').strip() or None),
        input_mode=mode,
        filter_payload=json.dumps(meta, ensure_ascii=False) if meta else None,
        total=len(entries), concurrency=concurrency, created_by=created_by,
    )
    db.session.add(batch)
    db.session.flush()
    for entry in entries:
        db.session.add(ImageAnalysisItem(
            batch_id=batch.id, bucket_name=entry['bucket_name'],
            object_name=entry['object_name'],
            filename=os.path.basename(entry['object_name']),
            device_id=entry.get('device_id'), captured_at=entry.get('captured_at'),
            status='pending', attempts=0,
        ))
    db.session.commit()
    logger.info('创建批量分析批次 batch=%s total=%d mode=%s model=%s',
                batch.id, batch.total, mode, model_id)
    start_worker(batch.id)
    return batch.to_dict()


def list_batches(status: Optional[str] = None, page: int = 1, page_size: int = 20) -> Dict[str, Any]:
    query = ImageAnalysisBatch.query
    if status:
        if status not in BATCH_STATUSES:
            raise ValueError('状态非法: %s' % status)
        query = query.filter(ImageAnalysisBatch.status == status)
    page = max(1, int(page or 1))
    page_size = min(100, max(1, int(page_size or 20)))
    total = query.count()
    rows = (query.order_by(ImageAnalysisBatch.id.desc())
            .offset((page - 1) * page_size).limit(page_size).all())
    return {'items': [row.to_dict() for row in rows], 'total': total,
            'page': page, 'page_size': page_size}


def get_batch(batch_id: Any) -> ImageAnalysisBatch:
    try:
        bid = int(batch_id)
    except (TypeError, ValueError):
        raise ValueError('batch_id 非法')
    batch = db.session.get(ImageAnalysisBatch, bid)
    if batch is None:
        raise ValueError('批次不存在: %s' % batch_id)
    return batch


def batch_detail(batch_id: Any) -> Dict[str, Any]:
    batch = get_batch(batch_id)
    counts = dict(db.session.query(ImageAnalysisItem.status, func.count(ImageAnalysisItem.id))
                  .filter(ImageAnalysisItem.batch_id == batch.id)
                  .group_by(ImageAnalysisItem.status).all())
    data = batch.to_dict()
    data['status_counts'] = {status: int(counts.get(status, 0))
                             for status in ('pending', 'running', 'done', 'dead', 'cancelled')}
    return data


def list_items(batch_id: Any, status: Optional[str] = None, page: int = 1,
               page_size: int = 20) -> Dict[str, Any]:
    batch = get_batch(batch_id)
    query = ImageAnalysisItem.query.filter(ImageAnalysisItem.batch_id == batch.id)
    if status:
        query = query.filter(ImageAnalysisItem.status == str(status))
    page = max(1, int(page or 1))
    page_size = min(200, max(1, int(page_size or 20)))
    total = query.count()
    rows = (query.order_by(ImageAnalysisItem.id.asc())
            .offset((page - 1) * page_size).limit(page_size).all())
    return {'items': [row.to_dict() for row in rows], 'total': total,
            'page': page, 'page_size': page_size}


def cancel_batch(batch_id: Any) -> Dict[str, Any]:
    batch = get_batch(batch_id)
    if batch.status in ('completed', 'failed', 'cancelled'):
        return batch.to_dict()
    batch.status = 'cancelled'
    batch.finished_at = batch.finished_at or _utcnow()
    (ImageAnalysisItem.query
     .filter(ImageAnalysisItem.batch_id == batch.id,
             ImageAnalysisItem.status.in_(ITEM_ACTIVE_STATUSES))
     .update({ImageAnalysisItem.status: 'cancelled'}, synchronize_session=False))
    db.session.commit()
    return batch.to_dict()


def retry_items(item_ids: Any = None, batch_id: Any = None) -> Dict[str, Any]:
    """重跑失败子项：item_ids 优先，否则按 batch_id 复位该批次全部 dead 子项。"""
    query = ImageAnalysisItem.query
    if item_ids:
        if not isinstance(item_ids, (list, tuple)):
            raise ValueError('item_ids 必须为数组')
        ids = [int(item) for item in item_ids]
        query = query.filter(ImageAnalysisItem.id.in_(ids))
    elif batch_id not in (None, ''):
        query = query.filter(ImageAnalysisItem.batch_id == get_batch(batch_id).id)
    else:
        raise ValueError('缺少 item_ids 或 batch_id')
    rows = query.filter(ImageAnalysisItem.status.in_(('dead', 'cancelled'))).all()
    if not rows:
        raise ValueError('没有可重试的子项（仅失败/已取消的子项可重跑）')
    for row in rows:
        row.status = 'pending'
        row.attempts = 0
        row.error = None
        row.finished_at = None
    batch_ids = {row.batch_id for row in rows}
    for bid in batch_ids:
        batch = db.session.get(ImageAnalysisBatch, bid)
        if batch is None:
            continue
        batch.status = 'pending'
        batch.finished_at = None
        batch.error_message = None
    db.session.commit()
    for bid in batch_ids:
        start_worker(bid)
    return {'reset': len(rows), 'batch_ids': sorted(batch_ids)}


# --------------------------------------------------------------------------- Worker

def _refresh_counters(batch_id: int) -> Optional[ImageAnalysisBatch]:
    counts = dict(db.session.query(ImageAnalysisItem.status, func.count(ImageAnalysisItem.id))
                  .filter(ImageAnalysisItem.batch_id == batch_id)
                  .group_by(ImageAnalysisItem.status).all())
    batch = db.session.get(ImageAnalysisBatch, batch_id)
    if batch is None:
        return None
    batch.succeeded = int(counts.get('done', 0))
    batch.dead = int(counts.get('dead', 0))
    batch.failed = batch.dead
    db.session.commit()
    return batch


def _finalize_batch(batch_id: int) -> None:
    db.session.expire_all()
    batch = _refresh_counters(batch_id)
    if batch is None:
        return
    if batch.status == 'cancelled':
        (ImageAnalysisItem.query
         .filter(ImageAnalysisItem.batch_id == batch_id,
                 ImageAnalysisItem.status.in_(ITEM_ACTIVE_STATUSES))
         .update({ImageAnalysisItem.status: 'cancelled'}, synchronize_session=False))
        batch.finished_at = batch.finished_at or _utcnow()
    else:
        batch.finished_at = _utcnow()
        batch.status = 'failed' if (batch.succeeded == 0 and batch.dead > 0) else 'completed'
        if batch.status == 'failed':
            batch.error_message = '全部子项推理失败'
    db.session.commit()
    logger.info('批量分析批次结束 batch=%s status=%s success=%s dead=%s',
                batch_id, batch.status, batch.succeeded, batch.dead)


def _run_inference(model_id: int, item: ImageAnalysisItem) -> Dict[str, Any]:
    payload = {
        'inference_type': 'image',
        'input_source': '/api/v1/buckets/%s/objects/download?prefix=%s'
                        % (item.bucket_name, item.object_name),
        'model_id': model_id,
    }
    url = '%s/model/cluster/%d/inference/run' % (_ai_service_base(), model_id)
    response = requests.post(url, json=payload, timeout=INFERENCE_TIMEOUT_SEC)
    try:
        data = response.json()
    except ValueError:
        raise ValueError('AI 服务返回非 JSON（HTTP %s）' % response.status_code)
    if response.status_code >= 400 or int(data.get('code') or 0) != 0:
        raise ValueError(str(data.get('msg') or 'HTTP %s' % response.status_code))
    body = data.get('data') if isinstance(data.get('data'), dict) else {}
    result = body.get('result') if isinstance(body.get('result'), dict) else {}
    if not result:
        raise ValueError('AI 未返回推理结果')
    detections = result.get('detections') if isinstance(result.get('detections'), list) else []
    return {
        'detection_count': int(result.get('detection_count') or len(detections)),
        'annotated_url': result.get('result_url') or result.get('image_url'),
        'result_json_url': result.get('json_url'),
    }


def _process_item(item_id: int, model_id: int) -> None:
    item = db.session.get(ImageAnalysisItem, item_id)
    if item is None or item.status != 'pending':
        return
    item.status = 'running'
    item.started_at = _utcnow()
    item.attempts = (item.attempts or 0) + 1
    db.session.commit()

    while True:
        try:
            outcome = _run_inference(model_id, item)
            item.status = 'done'
            item.detection_count = outcome['detection_count']
            item.annotated_url = outcome['annotated_url']
            item.result_json_url = outcome['result_json_url']
            item.error = None
            item.finished_at = _utcnow()
            db.session.commit()
            return
        except Exception as exc:
            item.error = (str(exc) or exc.__class__.__name__)[:500]
            logger.warning('批量分析子项失败 item=%s attempts=%s: %s',
                           item_id, item.attempts, item.error)
            if item.attempts >= MAX_ATTEMPTS:
                item.status = 'dead'
                item.finished_at = _utcnow()
                db.session.commit()
                return
            item.attempts += 1
            db.session.commit()
            time.sleep(RETRY_BACKOFF_SEC * (2 ** (item.attempts - 2)))


def _process_item_in_app(app, item_id: int, model_id: int) -> None:
    with app.app_context():
        try:
            _process_item(item_id, model_id)
        except Exception:
            logger.exception('批量分析子项执行异常 item=%s', item_id)
            db.session.rollback()
        finally:
            db.session.remove()


def _run_batch(batch_id: int) -> None:
    from flask import current_app

    batch = db.session.get(ImageAnalysisBatch, batch_id)
    if batch is None or batch.status not in ('pending', 'running'):
        return
    batch.status = 'running'
    batch.started_at = batch.started_at or _utcnow()
    db.session.commit()

    model_id = int(batch.model_id)
    concurrency = max(1, min(int(batch.concurrency or DEFAULT_CONCURRENCY), MAX_CONCURRENCY))
    app = current_app._get_current_object()
    executor = ThreadPoolExecutor(max_workers=concurrency,
                                 thread_name_prefix='analysis-%s' % batch_id)
    try:
        while True:
            db.session.expire_all()
            batch = db.session.get(ImageAnalysisBatch, batch_id)
            if batch is None or batch.status == 'cancelled':
                break
            pending_ids = [row[0] for row in
                           db.session.query(ImageAnalysisItem.id)
                           .filter(ImageAnalysisItem.batch_id == batch_id,
                                   ImageAnalysisItem.status == 'pending')
                           .order_by(ImageAnalysisItem.id).limit(concurrency).all()]
            if pending_ids:
                futures = []
                for item_id in pending_ids:
                    _wait_rate_slot()
                    futures.append(executor.submit(_process_item_in_app, app, item_id, model_id))
                for future in futures:
                    future.result()
                _refresh_counters(batch_id)
                continue
            running = (db.session.query(func.count(ImageAnalysisItem.id))
                       .filter(ImageAnalysisItem.batch_id == batch_id,
                               ImageAnalysisItem.status == 'running').scalar() or 0)
            if running == 0:
                break
            time.sleep(0.5)
    finally:
        executor.shutdown(wait=True)
    _finalize_batch(batch_id)


def _worker_entry(app, batch_id: int) -> None:
    try:
        with app.app_context():
            _run_batch(batch_id)
    except Exception as exc:
        logger.exception('批量分析批次执行失败 batch=%s', batch_id)
        try:
            with app.app_context():
                db.session.rollback()
                batch = db.session.get(ImageAnalysisBatch, batch_id)
                if batch is not None and batch.status not in ('completed', 'failed', 'cancelled'):
                    batch.status = 'failed'
                    batch.error_message = str(exc)[:500]
                    batch.finished_at = _utcnow()
                    db.session.commit()
        except Exception:
            logger.exception('批量分析批次失败状态落库失败 batch=%s', batch_id)
    finally:
        with _worker_lock:
            _active_workers.discard(batch_id)


def start_worker(batch_id: int) -> bool:
    """同一批次只允许一个 Worker 线程（同进程内幂等）。"""
    from flask import current_app

    with _worker_lock:
        if batch_id in _active_workers:
            return False
        _active_workers.add(batch_id)
    app = current_app._get_current_object()
    thread = threading.Thread(target=_worker_entry, args=(app, batch_id),
                              name='image-analysis-batch-%s' % batch_id, daemon=True)
    thread.start()
    return True


def resume_interrupted_batches(min_age_sec: int = 60) -> Dict[str, Any]:
    """调度兜底：进程重启/线程异常退出后，把孤儿 running 子项复位并续跑批次。"""
    cutoff = _utcnow() - timedelta(seconds=max(10, int(min_age_sec or 60)))
    batches = (ImageAnalysisBatch.query
               .filter(ImageAnalysisBatch.status.in_(('pending', 'running')),
                       ImageAnalysisBatch.updated_at <= cutoff)
               .all())
    resumed = []
    for batch in batches:
        with _worker_lock:
            if batch.id in _active_workers:
                continue
        (ImageAnalysisItem.query
         .filter(ImageAnalysisItem.batch_id == batch.id,
                 ImageAnalysisItem.status == 'running')
         .update({ImageAnalysisItem.status: 'pending'}, synchronize_session=False))
        db.session.commit()
        if start_worker(batch.id):
            resumed.append(batch.id)
    return {'scanned': len(batches), 'resumed': resumed}


def batch_limits() -> Dict[str, Any]:
    return {
        'max_items': MAX_BATCH_ITEMS,
        'max_bytes': MAX_BATCH_BYTES,
        'default_concurrency': DEFAULT_CONCURRENCY,
        'max_concurrency': MAX_CONCURRENCY,
        'max_attempts': MAX_ATTEMPTS,
        'rate_per_minute': RATE_PER_MINUTE,
    }