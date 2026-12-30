"""抓拍对象存储生命周期规则（报告9 第 7.3 节）。

全量帧/事件帧/抽样帧三类前缀分别配置独立保留期，由存储侧按前缀过期；
应用侧只清理包索引（`expire_packages`），不逐对象列举删除。
规则按前缀生效，因此保留天数取全局默认值（节点级策略覆盖不影响对象过期）。
"""
from __future__ import annotations

import logging
import os
from typing import Any, Dict, List, Optional

from minio.error import S3Error

from app.services import snap_package_service as package_service

logger = logging.getLogger(__name__)

RULE_PREFIXES = {
    package_service.KIND_FULL: package_service.KIND_SPACE[package_service.KIND_FULL],
    package_service.KIND_EVENT: package_service.KIND_SPACE[package_service.KIND_EVENT],
    package_service.KIND_SAMPLE: package_service.KIND_SPACE[package_service.KIND_SAMPLE],
}

ENV_KEYS = {
    package_service.KIND_FULL: 'SNAP_FULL_RETENTION_DAYS',
    package_service.KIND_EVENT: 'SNAP_EVENT_RETENTION_DAYS',
    package_service.KIND_SAMPLE: 'SNAP_SAMPLE_RETENTION_DAYS',
}


def lifecycle_enabled() -> bool:
    return (os.getenv('SNAP_LIFECYCLE_ENABLED') or 'true').strip().lower() != 'false'


def retention_days(kind: str) -> int:
    default = int((package_service.DEFAULT_POLICY.get(kind) or {}).get('retention_days') or 0)
    raw = os.getenv(ENV_KEYS[kind])
    try:
        value = int(raw) if raw not in (None, '') else default
    except (TypeError, ValueError):
        value = default
    return max(1, value)


def desired_rules() -> List[Dict[str, Any]]:
    """三类帧各一条前缀过期规则，规则 ID 固定，便于对账与幂等判断。"""
    rules = []
    for kind, prefix in RULE_PREFIXES.items():
        rules.append({
            'ID': 'snap-%s-retention' % kind,
            'Status': 'Enabled',
            'Filter': {'Prefix': prefix + '/'},
            'Expiration': {'Days': retention_days(kind)},
        })
    return rules


def normalize_rule(rule: Any) -> Dict[str, Any]:
    """同时兼容 dict 与 minio 的 Rule 对象，统一成对账用的字典形态。"""
    if isinstance(rule, dict):
        filter_node = rule.get('Filter') or {}
        prefix = filter_node.get('Prefix')
        if prefix is None:
            prefix = rule.get('Prefix') or ''
        days = (rule.get('Expiration') or {}).get('Days')
        return {
            'ID': rule.get('ID') or '',
            'Status': str(rule.get('Status') or 'Enabled'),
            'Filter': {'Prefix': str(prefix)},
            'Expiration': {'Days': int(days or 0)},
        }
    filter_node = getattr(rule, 'rule_filter', None)
    expiration = getattr(rule, 'expiration', None)
    return {
        'ID': str(getattr(rule, 'rule_id', '') or ''),
        'Status': str(getattr(rule, 'status', 'Enabled') or 'Enabled'),
        'Filter': {'Prefix': str(getattr(filter_node, 'prefix', '') or '')},
        'Expiration': {'Days': int(getattr(expiration, 'days', 0) or 0)},
    }


def _signatures(rules: Optional[List[Any]]) -> set:
    return {(rule['Filter']['Prefix'], rule['Expiration']['Days'], rule['Status'])
            for rule in (normalize_rule(item) for item in (rules or []))}


def _build_config(rules: List[Dict[str, Any]]) -> Any:
    """minio-py 7.x 只接受 LifecycleConfig 对象；缺失时退回 dict 以便旧版本可用。"""
    try:
        from minio.commonconfig import ENABLED, Filter
        from minio.lifecycleconfig import Expiration, LifecycleConfig, Rule
    except ImportError:
        return {'Rules': rules}
    return LifecycleConfig([
        Rule(
            ENABLED,
            expiration=Expiration(days=rule['Expiration']['Days']),
            rule_filter=Filter(prefix=rule['Filter']['Prefix']),
            rule_id=rule['ID'],
        )
        for rule in rules
    ])


def get_snap_lifecycle(client=None) -> Optional[List[Dict[str, Any]]]:
    bucket = package_service.snap_bucket()
    client = client or package_service.minio_client()
    try:
        config = client.get_bucket_lifecycle(bucket)
    except S3Error as exc:
        if exc.code != 'NoSuchLifecycleConfiguration':
            raise
        logger.info('抓拍桶 %s 暂无生命周期规则: %s', bucket, exc)
        return None
    rules = getattr(config, 'rules', None)
    if rules is None and isinstance(config, dict):
        rules = config.get('Rules')
    return [normalize_rule(rule) for rule in (rules or [])]


def apply_snap_lifecycle(client=None, force: bool = False) -> Dict[str, Any]:
    """幂等下发：规则一致时不下发，避免定时任务反复改配置。"""
    if not lifecycle_enabled():
        return {'enabled': False, 'applied': False, 'bucket': package_service.snap_bucket()}
    bucket = package_service.snap_bucket()
    client = client or package_service.minio_client()
    package_service.ensure_bucket(client, bucket)
    desired = desired_rules()
    current = get_snap_lifecycle(client)
    # set_bucket_lifecycle 会替换整桶规则，不能覆盖其他业务的配置。
    managed = {(rule['ID'], rule['Filter']['Prefix']) for rule in desired}
    if any((rule['ID'], rule['Filter']['Prefix']) not in managed for rule in current or []):
        raise ValueError(f'抓拍桶 {bucket} 包含其他生命周期规则，请使用独立桶')
    if not force and current is not None and _signatures(current) == _signatures(desired):
        return {'enabled': True, 'applied': False, 'bucket': bucket, 'rules': desired}
    client.set_bucket_lifecycle(bucket, _build_config(desired))
    logger.info('抓拍桶 %s 生命周期规则已下发: %s', bucket,
                [(rule['Filter']['Prefix'], rule['Expiration']['Days']) for rule in desired])
    return {'enabled': True, 'applied': True, 'bucket': bucket, 'rules': desired}