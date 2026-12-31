"""抓拍桶生命周期规则单元测试。

覆盖：三类前缀与默认保留天数、环境变量覆盖、幂等（规则一致不重复下发）、
强制下发、无规则时首次下发、开关关闭。MinIO 客户端全部用假对象替换。
"""

import pytest

from app.services import snap_lifecycle_service as service
from app.services import snap_package_service as package_service


class FakeMinio:
    def __init__(self, existing=None):
        self.config = existing
        self.set_calls = []
        self.created = []

    def bucket_exists(self, bucket):
        return True

    def make_bucket(self, bucket):
        self.created.append(bucket)

    def get_bucket_lifecycle(self, bucket):
        if self.config is None:
            return None
        return self.config

    def set_bucket_lifecycle(self, bucket, config):
        self.set_calls.append(config)
        self.config = config


@pytest.fixture(autouse=True)
def clean_env(monkeypatch):
    for key in ('SNAP_CAPTURE_BUCKET', 'SNAP_LIFECYCLE_ENABLED', 'SNAP_FULL_RETENTION_DAYS',
                'SNAP_EVENT_RETENTION_DAYS', 'SNAP_SAMPLE_RETENTION_DAYS'):
        monkeypatch.delenv(key, raising=False)


def test_desired_rules_default_retention():
    rules = service.desired_rules()
    by_prefix = {(rule['Filter']['Prefix']): rule['Expiration']['Days'] for rule in rules}
    assert by_prefix == {'snap-full/': 3, 'snap-event/': 4, 'snap-sample/': 5}
    assert {rule['Status'] for rule in rules} == {'Enabled'}
    assert {rule['ID'] for rule in rules} == {
        'snap-full-retention', 'snap-event-retention', 'snap-sample-retention'}


def test_env_override_retention(monkeypatch):
    monkeypatch.setenv('SNAP_FULL_RETENTION_DAYS', '7')
    monkeypatch.setenv('SNAP_SAMPLE_RETENTION_DAYS', '10')
    assert service.retention_days(package_service.KIND_FULL) == 7
    assert service.retention_days(package_service.KIND_EVENT) == 4
    assert service.retention_days(package_service.KIND_SAMPLE) == 10


def test_env_invalid_falls_back_to_default(monkeypatch):
    monkeypatch.setenv('SNAP_FULL_RETENTION_DAYS', 'abc')
    assert service.retention_days(package_service.KIND_FULL) == 3


def test_apply_creates_rules_when_missing():
    client = FakeMinio(existing=None)
    result = service.apply_snap_lifecycle(client=client)
    assert result['applied'] is True
    assert len(client.set_calls) == 1
    current = service.get_snap_lifecycle(client)
    assert {rule['Filter']['Prefix']: rule['Expiration']['Days'] for rule in current} == {
        'snap-full/': 3, 'snap-event/': 4, 'snap-sample/': 5}


def test_apply_is_idempotent():
    client = FakeMinio(existing=None)
    service.apply_snap_lifecycle(client=client)
    result = service.apply_snap_lifecycle(client=client)
    assert result['applied'] is False
    assert len(client.set_calls) == 1


def test_apply_force_rewrites():
    client = FakeMinio(existing=None)
    service.apply_snap_lifecycle(client=client)
    result = service.apply_snap_lifecycle(client=client, force=True)
    assert result['applied'] is True
    assert len(client.set_calls) == 2


def test_apply_updates_when_days_changed(monkeypatch):
    client = FakeMinio(existing=None)
    service.apply_snap_lifecycle(client=client)
    monkeypatch.setenv('SNAP_EVENT_RETENTION_DAYS', '6')
    result = service.apply_snap_lifecycle(client=client)
    assert result['applied'] is True
    days = {rule['Filter']['Prefix']: rule['Expiration']['Days']
            for rule in service.get_snap_lifecycle(client)}
    assert days['snap-event/'] == 6


def test_apply_skipped_when_disabled(monkeypatch):
    monkeypatch.setenv('SNAP_LIFECYCLE_ENABLED', 'false')
    client = FakeMinio(existing=None)
    result = service.apply_snap_lifecycle(client=client)
    assert result['enabled'] is False
    assert client.set_calls == []

@pytest.mark.parametrize('bucket', ['snap-space', 'snap-archive', ' snap-space '])
def test_lifecycle_rejects_gallery_and_archive_even_when_forced(monkeypatch, bucket):
    monkeypatch.setenv('SNAP_CAPTURE_BUCKET', bucket)
    client = FakeMinio()
    with pytest.raises(ValueError, match='独立桶'):
        service.apply_snap_lifecycle(client=client, force=True)
    assert not client.set_calls


def test_lifecycle_does_not_replace_unmanaged_rules():
    existing = {'Rules': [{'ID': 'old-retention', 'Filter': {'Prefix': 'old/'},
                           'Expiration': {'Days': 90}}]}
    client = FakeMinio(existing=existing)
    with pytest.raises(ValueError, match='其他生命周期规则'):
        service.apply_snap_lifecycle(client=client, force=True)
    assert client.config is existing
    assert not client.set_calls


def test_lifecycle_read_error_never_replaces_existing_rules(monkeypatch):
    def unavailable(bucket):
        raise RuntimeError('access denied')

    client = FakeMinio()
    monkeypatch.setattr(client, 'get_bucket_lifecycle', unavailable)
    with pytest.raises(RuntimeError, match='access denied'):
        service.apply_snap_lifecycle(client=client)
    assert not client.set_calls


def test_dedicated_capture_bucket_supports_custom_name(monkeypatch):
    monkeypatch.setenv('SNAP_CAPTURE_BUCKET', 'camera-capture')
    client = FakeMinio()
    assert service.apply_snap_lifecycle(client=client)['bucket'] == 'camera-capture'
    assert len(client.set_calls) == 1
