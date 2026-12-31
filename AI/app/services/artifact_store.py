"""模型文件制品统一入口：md5 秒传 + 对象复用。

所有模型文件（权重、engine 等）的制品写入/查询都走这里：
1. 写入前先算文件 md5；
2. 用 md5 查 model_file_artifact，命中则直接复用已有 object_key（不重复上传，秒传）；
3. 未命中才上传 MinIO，并登记 md5、对象键、大小、格式、上传时间。
"""

import hashlib
import logging
import os

from db_models import db, ModelFileArtifact

logger = logging.getLogger(__name__)

BUCKET_MODELS = 'models'


def compute_md5(file_path: str, chunk_size: int = 1024 * 1024) -> str:
    """流式计算文件 md5，避免大文件一次性读入内存。"""
    digest = hashlib.md5()
    with open(file_path, 'rb') as fp:
        for chunk in iter(lambda: fp.read(chunk_size), b''):
            digest.update(chunk)
    return digest.hexdigest()


def find_by_md5(md5: str):
    """按 md5 查统一制品库（跨模型共享）。"""
    if not md5:
        return None
    return ModelFileArtifact.query.filter_by(md5=md5).first()


def split_bucket_key(path: str) -> tuple:
    """把「桶前缀/对象键」拆成 (bucket, key)；无桶前缀时按 models 桶处理。"""
    raw = str(path or '').strip()
    if not raw:
        return BUCKET_MODELS, ''
    if raw.startswith('export-bucket/'):
        return 'export-bucket', raw[len('export-bucket/'):]
    if raw.startswith(f'{BUCKET_MODELS}/'):
        return BUCKET_MODELS, raw[len(BUCKET_MODELS) + 1:]
    return BUCKET_MODELS, raw


def store_file(local_path: str, file_name: str, file_format: str, build_object_key, uploader) -> tuple:
    """统一写入入口。

    :param build_object_key: 无参函数，返回 MinIO 对象键（仅未命中 md5 时调用）
    :param uploader: (bucket, object_key, local_path) -> (ok, msg)
    :return: (record, instant) —— instant=True 表示秒传命中，已复用既有对象
    """
    md5 = compute_md5(local_path)
    existing = find_by_md5(md5)
    if existing is not None:
        logger.info('制品秒传命中: md5=%s 复用 key=%s file=%s', md5, existing.object_key, file_name)
        return existing, True

    object_key = build_object_key()
    upload_success, upload_error = uploader(BUCKET_MODELS, object_key, local_path)
    if not upload_success:
        raise RuntimeError(f'文件上传到 MinIO 失败: {upload_error or "未知错误"}')

    record = ModelFileArtifact(
        md5=md5,
        object_key=f'{BUCKET_MODELS}/{object_key}',
        file_name=file_name,
        file_size=os.path.getsize(local_path),
        format=(file_format or '').strip('.') or None,
    )
    db.session.add(record)
    db.session.commit()
    logger.info('制品已入库: md5=%s key=%s file=%s', md5, record.object_key, file_name)
    return record, False


def store_existing_object(local_path: str, file_name: str, file_format: str, object_key: str) -> tuple:
    """已存在于 MinIO 的文件只登记 md5（存量梳理/回填），不重复上传。

    :return: (record, instant) —— instant=True 表示该内容此前已入库
    """
    md5 = compute_md5(local_path)
    existing = find_by_md5(md5)
    if existing is not None:
        return existing, True

    record = ModelFileArtifact(
        md5=md5,
        object_key=object_key,
        file_name=file_name,
        file_size=os.path.getsize(local_path),
        format=(file_format or '').strip('.') or None,
    )
    db.session.add(record)
    db.session.commit()
    return record, False