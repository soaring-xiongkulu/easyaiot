"""Shared MinIO client construction with bounded request latency."""
from __future__ import annotations

import logging
import os

import urllib3
from flask import current_app
from minio import Minio


logger = logging.getLogger(__name__)


def _timeout_seconds(name: str, default: float) -> float:
    try:
        return max(float(os.getenv(name, str(default))), 0.1)
    except (TypeError, ValueError):
        logger.warning('%s 配置无效，使用默认值 %s 秒', name, default)
        return default


def create_minio_client() -> Minio:
    """Create a MinIO client that fails fast when storage is unreachable."""
    endpoint = current_app.config.get('MINIO_ENDPOINT', 'localhost:9000')
    access_key = current_app.config.get('MINIO_ACCESS_KEY', 'minioadmin')
    secret_key = current_app.config.get('MINIO_SECRET_KEY', 'minioadmin')
    secure_value = current_app.config.get('MINIO_SECURE', False)
    secure = secure_value if isinstance(secure_value, bool) else str(secure_value).lower() == 'true'
    http_client = urllib3.PoolManager(
        timeout=urllib3.Timeout(
            connect=_timeout_seconds('MINIO_CONNECT_TIMEOUT_SECONDS', 2),
            read=_timeout_seconds('MINIO_READ_TIMEOUT_SECONDS', 5),
        ),
        retries=urllib3.Retry(total=0, connect=0, read=0, redirect=0, status=0),
    )
    return Minio(
        endpoint,
        access_key=access_key,
        secret_key=secret_key,
        secure=secure,
        http_client=http_client,
    )
