"""Backfill one snap space and one record space for every registered device."""

from __future__ import annotations

import logging
import os
import threading
import time
from typing import Any

from sqlalchemy import or_

from models import Device, RecordSpace, SnapSpace, db


logger = logging.getLogger(__name__)

_BACKFILL_FALSE_VALUES = frozenset({'0', 'false', 'no', 'off'})
_backfill_lock = threading.Lock()


def device_spaces_backfill_enabled() -> bool:
    """Return whether automatic device-space repair is enabled."""
    value = (os.getenv('DEVICE_SPACES_BACKFILL') or '1').strip().lower()
    return value not in _BACKFILL_FALSE_VALUES


def find_device_ids_missing_spaces() -> list[str]:
    """Find devices missing either their snap-space or record-space row."""
    snap_exists = db.session.query(SnapSpace.id).filter(
        SnapSpace.device_id == Device.id
    ).exists()
    record_exists = db.session.query(RecordSpace.id).filter(
        RecordSpace.device_id == Device.id
    ).exists()
    rows = (
        db.session.query(Device.id)
        .filter(or_(~snap_exists, ~record_exists))
        .order_by(Device.id.asc())
        .all()
    )
    return [row[0] for row in rows]


def ensure_device_space_rows(device_id: str) -> dict[str, Any]:
    """Ensure one device has both database space rows without using camera read paths."""
    result: dict[str, Any] = {
        'device_id': device_id,
        'device_found': False,
        'snap_created': False,
        'record_created': False,
        'errors': [],
    }
    try:
        device = db.session.get(Device, device_id)
        if device is None:
            return result
        result['device_found'] = True

        from app.services.record_space_service import create_record_space_for_device
        from app.services.snap_space_service import create_snap_space_for_device

        if SnapSpace.query.filter_by(device_id=device_id).first() is None:
            try:
                create_snap_space_for_device(device_id, device.name)
                result['snap_created'] = True
                logger.info('设备 %s 的抓拍空间已自动创建', device_id)
            except Exception as exc:
                result['errors'].append(f'抓拍空间: {exc}')
                logger.warning('为设备 %s 自动创建抓拍空间失败: %s', device_id, exc)

        if RecordSpace.query.filter_by(device_id=device_id).first() is None:
            try:
                create_record_space_for_device(device_id, device.name)
                result['record_created'] = True
                logger.info('设备 %s 的监控录像空间已自动创建', device_id)
            except Exception as exc:
                result['errors'].append(f'录像空间: {exc}')
                logger.warning('为设备 %s 自动创建监控录像空间失败: %s', device_id, exc)
    except Exception as exc:
        result['errors'].append(str(exc))
        logger.warning('检查设备 %s 空间失败: %s', device_id, exc)
    return result


def backfill_missing_device_spaces() -> dict[str, Any]:
    """Synchronously create missing space rows, serialized within this process."""
    stats: dict[str, Any] = {
        'enabled': device_spaces_backfill_enabled(),
        'missing_devices': 0,
        'processed_devices': 0,
        'snap_created': 0,
        'record_created': 0,
        'failed_devices': 0,
        'errors': [],
    }
    if not stats['enabled']:
        return stats

    with _backfill_lock:
        try:
            device_ids = find_device_ids_missing_spaces()
        except Exception as exc:
            db.session.rollback()
            logger.warning('查询缺失设备存储空间失败: %s', exc, exc_info=True)
            stats['errors'].append(str(exc))
            return stats

        stats['missing_devices'] = len(device_ids)
        if not device_ids:
            return stats

        for device_id in device_ids:
            result = ensure_device_space_rows(device_id)
            stats['processed_devices'] += 1
            stats['snap_created'] += int(bool(result.get('snap_created')))
            stats['record_created'] += int(bool(result.get('record_created')))
            errors = result.get('errors') or []
            if errors:
                stats['failed_devices'] += 1
                stats['errors'].extend(
                    f'{device_id}: {message}' for message in errors
                )

        logger.info(
            '设备存储空间补建完成: missing=%s processed=%s snap_created=%s '
            'record_created=%s failed=%s',
            stats['missing_devices'],
            stats['processed_devices'],
            stats['snap_created'],
            stats['record_created'],
            stats['failed_devices'],
        )
        return stats


def maybe_backfill_device_spaces_sync(*, parent_key: str | None, search: str | None) -> dict[str, Any]:
    """Backfill only when listing an unfiltered root space directory."""
    normalized_parent = (parent_key or 'root').strip().lower()
    if normalized_parent != 'root' or (search or '').strip():
        return {'enabled': device_spaces_backfill_enabled(), 'skipped': True}
    return backfill_missing_device_spaces()


def schedule_startup_device_spaces_backfill(app, delay_seconds: float = 5.0):
    """Schedule a one-shot repair shortly after VIDEO starts."""
    if not device_spaces_backfill_enabled():
        logger.info('设备存储空间自动补建已关闭（DEVICE_SPACES_BACKFILL=0）')
        return None

    def _run() -> None:
        if delay_seconds > 0:
            time.sleep(delay_seconds)
        try:
            with app.app_context():
                backfill_missing_device_spaces()
        except Exception as exc:
            logger.warning('启动时设备存储空间补建失败: %s', exc, exc_info=True)
            try:
                with app.app_context():
                    db.session.rollback()
            except Exception:
                pass

    thread = threading.Thread(
        target=_run,
        name='device-space-backfill',
        daemon=True,
    )
    thread.start()
    return thread
