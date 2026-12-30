"""
抓拍图片管理服务
@author 翱翔的雄库鲁
@email andywebjava@163.com
@wechat EasyAIoT2025
"""
import io
import logging
import os
import zipfile
from datetime import datetime
from typing import Dict, List, Optional

from flask import current_app
from minio.error import S3Error
from sqlalchemy import tuple_

from models import db, SnapSpace, SnapImage, SnapPackage
from app.services.snap_space_service import get_minio_client
from app.services.playback_disk_guard_service import get_snap_staging_dir
from app.utils.service_urls import minio_storage_enabled
from app.services.space_file_metadata_service import (
    delete_snap_images_metadata,
    sync_snap_images_from_minio,
)

logger = logging.getLogger(__name__)


def list_snap_images(
    space_id: int,
    device_id: Optional[str] = None,
    page_no: int = 1,
    page_size: int = 20,
    search: Optional[str] = None,
    start_time: Optional[datetime] = None,
    end_time: Optional[datetime] = None,
    source: Optional[str] = None,
) -> Dict:
    """获取抓拍图片列表（数据库分页）"""
    try:
        snap_space = SnapSpace.query.get_or_404(space_id)
        query = SnapImage.query.filter_by(space_id=space_id)

        effective_device_id = device_id or snap_space.device_id
        if effective_device_id:
            query = query.filter(SnapImage.device_id == effective_device_id)
        elif not device_id:
            logger.warning(f"抓拍空间 {space_id} 没有关联设备，返回空列表")
            return {'items': [], 'total': 0, 'page_no': page_no, 'page_size': page_size}

        if search:
            query = query.filter(SnapImage.filename.ilike(f'%{search}%'))
        if start_time:
            query = query.filter(SnapImage.captured_at >= start_time)
        if end_time:
            query = query.filter(SnapImage.captured_at <= end_time)
        if source:
            query = query.filter(SnapImage.source == source)

        query = query.order_by(SnapImage.captured_at.desc())
        pagination = query.paginate(page=page_no, per_page=page_size, error_out=False)

        return {
            'items': [item.to_list_item() for item in pagination.items],
            'total': pagination.total,
            'page_no': page_no,
            'page_size': page_size,
        }
    except Exception as e:
        logger.error(f"获取抓拍图片列表失败: {str(e)}", exc_info=True)
        raise RuntimeError(f"获取抓拍图片列表失败: {str(e)}")


def delete_snap_images(space_id: int, object_names: Optional[List[str]] = None,
                       *, image_ids: Optional[List[int]] = None) -> Dict:
    """按空间内的图片索引定位对象。旧客户端只传文件名时，拒绝跨桶重名的请求。"""
    SnapSpace.query.get_or_404(space_id)
    query = SnapImage.query.filter_by(space_id=space_id)
    if image_ids is not None:
        if not image_ids or any(type(key) is not int or key <= 0 for key in image_ids):
            raise ValueError('image_ids 必须为正整数数组')
        keys = list(dict.fromkeys(image_ids))
        records = query.filter(SnapImage.id.in_(keys)).all()
        by_key = {row.id: row for row in records}
    else:
        if not object_names or any(not isinstance(key, str) or not key for key in object_names):
            raise ValueError('object_names 必须为非空字符串数组')
        keys = list(dict.fromkeys(object_names))
        records = query.filter(SnapImage.object_name.in_(keys)).all()
        by_key = {}
        for row in records:
            by_key[row.object_name] = None if row.object_name in by_key else row

    failed = []
    removed = []
    client = None
    use_minio = minio_storage_enabled()
    for key in keys:
        row = by_key.get(key)
        if row is None:
            failed.append(str(key))
            continue
        try:
            if not use_minio and row.source in ('event', 'sample'):
                raise ValueError('对象存储未启用，无法删除盒子上传的图片')
            if use_minio:
                if client is None:
                    client = get_minio_client()
                client.remove_object(row.bucket_name, row.object_name)
            else:
                root = os.path.realpath(get_snap_staging_dir())
                path = os.path.join(root, row.object_name)
                if os.path.isabs(row.url) and os.path.isfile(row.url):
                    path = row.url
                if os.path.commonpath([root, os.path.realpath(path)]) != root:
                    raise ValueError('抓拍路径超出本地抓拍目录')
                if os.path.isfile(path):
                    os.remove(path)
            removed.append(row)
        except Exception as exc:
            failed.append(row.object_name)
            logger.warning('删除抓拍图片失败: %s/%s, error=%s', row.bucket_name, row.object_name, exc)

    if removed:
        try:
            # 事件帧和抽样帧是一图一包，删除后也要停用包预览和下载。
            package_keys = [(row.bucket_name, row.object_name) for row in removed
                            if row.source in ('event', 'sample')]
            if package_keys:
                SnapPackage.query.filter(
                    SnapPackage.kind.in_(('event', 'sample')),
                    tuple_(SnapPackage.bucket_name, SnapPackage.object_key).in_(package_keys),
                ).update({SnapPackage.status: 'expired'}, synchronize_session='fetch')
            for row in removed:
                db.session.delete(row)
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise

    return {
        'deleted_count': len(removed),
        'failed_count': len(failed),
        'failed_objects': failed,
    }


def get_snap_image(space_id: int, object_name: str):
    """获取抓拍图片内容"""
    import mimetypes
    import os

    try:
        snap_space = SnapSpace.query.get_or_404(space_id)
        record = (SnapImage.query.filter_by(space_id=space_id, object_name=object_name)
                  .order_by((SnapImage.bucket_name == snap_space.bucket_name).desc()).first())
        bucket_name = record.bucket_name if record else snap_space.bucket_name

        if not minio_storage_enabled():
            local_path = (record.url if record and record.url else '').strip()
            if local_path.startswith('/video/'):
                local_path = ''
            if not local_path or not os.path.isfile(local_path):
                local_path = os.path.join(get_snap_staging_dir(), object_name.replace('/', os.sep))
            if not os.path.isfile(local_path):
                raise ValueError(f"图片不存在: {object_name}")
            with open(local_path, 'rb') as handle:
                content = handle.read()
            filename = object_name.split('/')[-1]
            guessed, _ = mimetypes.guess_type(filename)
            return content, guessed or 'image/jpeg', filename

        minio_client = get_minio_client()
        if not minio_client.bucket_exists(bucket_name):
            raise ValueError(f"抓拍空间的MinIO bucket不存在: {bucket_name}")

        try:
            stat = minio_client.stat_object(bucket_name, object_name)
            data = minio_client.get_object(bucket_name, object_name)
            content = data.read()
            data.close()
            data.release_conn()
            return content, stat.content_type, object_name.split('/')[-1]
        except S3Error as e:
            if e.code == 'NoSuchKey':
                raise ValueError(f"图片不存在: {object_name}")
            raise
    except Exception as e:
        logger.error(f"获取抓拍图片失败: {str(e)}", exc_info=True)
        raise RuntimeError(f"获取抓拍图片失败: {str(e)}")


def cleanup_old_images_by_save_time(space_id: int, save_time_hours: int) -> Dict:
    """根据保存时长（小时）清理旧的抓拍图片"""
    try:
        from app.services.space_save_time_service import save_time_cutoff_naive

        snap_space = SnapSpace.query.get_or_404(space_id)
        bucket_name = snap_space.bucket_name
        save_mode = snap_space.save_mode

        if not snap_space.device_id:
            return {'processed_count': 0, 'deleted_count': 0, 'archived_count': 0, 'error_count': 0}

        cutoff_time = save_time_cutoff_naive(save_time_hours)
        if cutoff_time is None:
            return {'processed_count': 0, 'deleted_count': 0, 'archived_count': 0, 'error_count': 0}
        records = SnapImage.query.filter(
            SnapImage.space_id == space_id,
            SnapImage.device_id == snap_space.device_id,
            # 事件/抽样帧由抓拍包生命周期管理，旧空间的归档和清理只处理本桶。
            SnapImage.bucket_name == bucket_name,
            SnapImage.source.notin_(('event', 'sample')),
            SnapImage.captured_at < cutoff_time,
        ).all()

        if not records:
            return {'processed_count': 0, 'deleted_count': 0, 'archived_count': 0, 'error_count': 0}

        minio_client = get_minio_client()
        if not minio_client.bucket_exists(bucket_name):
            return {'processed_count': 0, 'deleted_count': 0, 'archived_count': 0, 'error_count': 0}

        archive_bucket_name = current_app.config.get('MINIO_ARCHIVE_BUCKET', 'snap-archive')
        if save_mode == 1 and not minio_client.bucket_exists(archive_bucket_name):
            minio_client.make_bucket(archive_bucket_name)

        processed_count = deleted_count = archived_count = error_count = 0

        if save_mode == 0:
            object_names = []
            for record in records:
                try:
                    minio_client.remove_object(bucket_name, record.object_name)
                    object_names.append(record.object_name)
                    deleted_count += 1
                    processed_count += 1
                except Exception as e:
                    error_count += 1
                    logger.error(f"删除图片失败: {record.object_name}, error={e}")
            delete_snap_images_metadata(bucket_name, object_names)
        else:
            try:
                zip_buffer = io.BytesIO()
                removed_names = []
                with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
                    for record in records:
                        try:
                            data = minio_client.get_object(bucket_name, record.object_name)
                            file_content = data.read()
                            data.close()
                            data.release_conn()
                            zip_file.writestr(record.filename, file_content)
                            minio_client.remove_object(bucket_name, record.object_name)
                            removed_names.append(record.object_name)
                            deleted_count += 1
                        except Exception as e:
                            error_count += 1
                            logger.error(f"处理图片失败: {record.object_name}, error={e}")

                if zip_buffer.tell() > 0:
                    zip_buffer.seek(0)
                    archive_object_name = f"{snap_space.device_id}/{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.zip"
                    minio_client.put_object(
                        archive_bucket_name,
                        archive_object_name,
                        zip_buffer,
                        length=zip_buffer.tell(),
                        content_type='application/zip',
                    )
                    archived_count += 1
                    processed_count += len(removed_names)
                    delete_snap_images_metadata(bucket_name, removed_names)
            except Exception as e:
                error_count += len(records)
                logger.error(f"归档抓拍图片失败: error={e}", exc_info=True)

        return {
            'processed_count': processed_count,
            'deleted_count': deleted_count,
            'archived_count': archived_count,
            'error_count': error_count,
        }
    except Exception as e:
        logger.error(f"清理过期图片失败: {str(e)}", exc_info=True)
        raise RuntimeError(f"清理过期图片失败: {str(e)}")


def sync_snap_images_metadata(space_id: int) -> Dict:
    """从 MinIO 同步抓拍元数据到数据库"""
    return sync_snap_images_from_minio(space_id)
