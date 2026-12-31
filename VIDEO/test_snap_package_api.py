"""阶段②③云端接口单测：snap_package 表 + 抓拍接口 + 包查看/策略配置（SQLite 内存库 + Fake MinIO）。

覆盖：策略默认/节点覆盖/槽位排名/相机清单、事件窗口过滤、上传凭证校验、
上传完成的大小校验与保留期计算、内部令牌鉴权、包列表筛选分页、包详情（manifest 与
zip 中央目录兜底）、包内成员与缩略图、整包下载地址、成员导出、策略配置读写与预算拦截。
"""
from __future__ import annotations

import base64
import io
import json
import types
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from flask import Flask

from models import (Alert, db, Device, DeviceDirectory, EdgeComputeNode, Nvr,
                    SnapCapturePolicy, SnapImage, SnapPackage, SnapSampleAnalysis,
                    SnapSpace)
from app.services import snap_package_service as service
from app.services import snap_image_service as gallery

TOKEN = 'test-internal-token'
NODE_ID = 7

# 1x1 白色 JPEG，用于构造可解压的包内成员
TINY_JPEG = base64.b64decode(
    '/9j/4AAQSkZJRgABAQEAYABgAAD/2wBDAAgGBgcGBQgHBwcJCQgKDBQNDAsLDBkSEw8UHRofHh0a'
    'HBwgJC4nICIsIxwcKDcpLDAxNDQ0Hyc5PTgyPC4zNDL/wAALCAABAAEBAREA/8QAFAABAAAAAAAA'
    'AAAAAAAAAAAACf/EABQQAQAAAAAAAAAAAAAAAAAAAAD/2gAIAQEAAD8AKp//2Q=='
)


class _FakeObjectResponse:
    def __init__(self, data):
        self._buffer = io.BytesIO(data)

    def read(self, size=-1):
        return self._buffer.read(size)

    def close(self):
        pass

    def release_conn(self):
        pass


class FakeMinio:
    def __init__(self):
        self.buckets = set()
        self.objects = {}

    def bucket_exists(self, bucket):
        return bucket in self.buckets

    def make_bucket(self, bucket):
        self.buckets.add(bucket)

    def presigned_put_object(self, bucket, key, expires=None):
        return 'http://fake-minio/%s/%s' % (bucket, key)

    def presigned_get_object(self, bucket, key, expires=None):
        return 'http://fake-minio/get/%s/%s' % (bucket, key)

    def stat_object(self, bucket, key):
        if (bucket, key) not in self.objects:
            raise ValueError('not found')
        raw = self.objects[(bucket, key)]
        size = raw if isinstance(raw, int) else len(raw)
        return types.SimpleNamespace(size=size, etag='"etag-1"')

    def get_object(self, bucket, key, offset=0, length=None):
        raw = self.objects.get((bucket, key))
        if raw is None:
            raise ValueError('not found')
        if isinstance(raw, int):
            raw = b'\x00' * raw
        data = raw[offset:] if length is None else raw[offset:offset + length]
        return _FakeObjectResponse(data)

    def remove_object(self, bucket, key):
        # S3 删除不存在的对象也会成功，不能用返回码判断是否选对桶。
        self.objects.pop((bucket, key), None)

    def list_objects(self, bucket, prefix='', recursive=False):
        for (name, key), raw in list(self.objects.items()):
            if name != bucket or not key.startswith(prefix):
                continue
            size = raw if isinstance(raw, int) else len(raw)
            yield types.SimpleNamespace(
                object_name=key, size=size, etag='"etag-1"',
                last_modified=datetime.now(timezone.utc),
            )


@pytest.fixture()
def fake_minio(monkeypatch, tmp_path):
    client = FakeMinio()
    monkeypatch.setattr(service, 'minio_client', lambda: client)
    monkeypatch.setattr(gallery, 'get_minio_client', lambda: client)
    monkeypatch.setenv('MINIO_ENABLED', 'true')
    monkeypatch.setenv('MEDIA_INTERNAL_TOKEN', TOKEN)
    monkeypatch.setenv('SNAP_CAPTURE_BUCKET', 'snap-capture')
    monkeypatch.setattr(service, 'MEMBER_CACHE_DIR', str(tmp_path / 'member-cache'))
    return client


@pytest.fixture()
def app(fake_minio):
    application = Flask(__name__)
    application.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite://'
    application.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    db.init_app(application)
    from app.blueprints import snap_package
    application.register_blueprint(snap_package.snap_package_bp, url_prefix='/video')
    with application.app_context():
        Alert.__table__.c.time.server_default = None  # SQLite 无 NOW()
        tables = [DeviceDirectory.__table__, Nvr.__table__, Device.__table__,
                  EdgeComputeNode.__table__, SnapCapturePolicy.__table__,
                  SnapPackage.__table__, SnapSpace.__table__, SnapImage.__table__,
                  SnapSampleAnalysis.__table__, Alert.__table__]
        db.metadata.create_all(bind=db.engine, tables=tables)
        _seed_node(5, 'node-5')
        _seed_node(NODE_ID, 'node-7')
        _seed_device('cam_76')
        _seed_device('cam_78', node_id=8)
        yield application
        db.session.remove()


def _seed_node(node_id, fingerprint):
    db.session.add(EdgeComputeNode(
        id=node_id, fingerprint=fingerprint, name=fingerprint, status='online',
        mqtt_username='mqtt-%s' % fingerprint, mqtt_client_id='client-%s' % fingerprint,
        agent_token='token-%s' % fingerprint,
    ))
    db.session.commit()


def _seed_device(device_id, node_id=NODE_ID, ingress=None):
    db.session.add(Device(
        id=device_id, name=device_id, source='rtsp://admin:pw@192.168.1.76/live',
        rtmp_stream='', http_stream='', manufacturer='Hikvision', model='DS-2CD',
        username='admin', password='pw',
        ingress_node_id=node_id if ingress is None else ingress,
    ))
    db.session.commit()


def _headers(node_id=NODE_ID, token=TOKEN):
    return {'X-Media-Internal-Token': token, 'X-Node-Id': str(node_id)}


def _epoch(value):
    return int(value.replace(tzinfo=timezone.utc).timestamp())


def test_capture_policy_defaults_and_slot_rank(app):
    client = app.test_client()
    response = client.get('/video/snap/capture-policy?node_id=7', headers=_headers())
    assert response.status_code == 200
    data = response.get_json()['data']
    assert data['node_id'] == NODE_ID
    assert data['slot_index'] == 1, '节点 7 在升序排名中位于第 2 位'
    assert data['slot_count'] == 100
    assert data['full']['capture_interval_sec'] == 10
    assert data['full']['resolution_tier'] == '1080p'
    assert data['upload_rate_limit_kbps'] == 700
    cameras = {item['device_id']: item for item in data['cameras']}
    assert cameras['cam_76']['rtsp_main'].startswith('rtsp://')
    assert cameras['cam_76']['onvif'] is False
    assert data['budget']['package_bytes'] == 60 * 300 * 1024


def test_capture_policy_node_override(app):
    payload = {
        'full': {'capture_interval_sec': 5, 'resolution_tier': '720p'},
        'camera_overrides': {'cam_76': {'onvif': True,
                                        'snapshot_url': 'http://192.168.1.76/snapshot'}},
    }
    service.upsert_policy('node', NODE_ID, payload)
    client = app.test_client()
    data = client.get('/video/snap/capture-policy', headers=_headers()).get_json()['data']
    assert data['full']['capture_interval_sec'] == 5
    assert data['full']['resolution_tier'] == '720p'
    assert data['policy_version'] == 1, '首次保存节点策略即产生新版本，盒子会热加载'
    cameras = {item['device_id']: item for item in data['cameras']}
    assert cameras['cam_76']['onvif'] is True
    assert cameras['cam_76']['snapshot_url'].endswith('/snapshot')
    assert 'cam_78' not in cameras, 'cam_78 属于其它节点，不应下发给节点 7'


def test_capture_node_identity_uses_edge_id(app):
    """抓拍节点身份解析：未单独登记计算节点 ID 时回退 EdgeComputeNode 主键。"""
    _seed_node(1, 'box-nano-170')
    _seed_device('cam_103', node_id=1)

    node = EdgeComputeNode.query.get(1)
    assert service.capture_node_id(node) == 1
    assert service.resolve_capture_node(1).id == 1
    assert service.compute_slot_index(1, 100) == 0, 'edge id 升序第 1 位'

    client = app.test_client()
    config = client.get('/video/snap/capture-policy/config',
                        query_string={'node_id': 1}).get_json()['data']
    assert config['node_id'] == 1
    assert config['node']['name'] == 'box-nano-170'
    assert config['camera_count'] == 1

    policy = client.get('/video/snap/capture-policy',
                        query_string={'node_id': 1},
                        headers=_headers(node_id=1)).get_json()['data']
    assert policy['node_id'] == 1
    assert {item['device_id'] for item in policy['cameras']} == {'cam_103'}


def test_policy_requires_internal_token(app):
    client = app.test_client()
    assert client.get('/video/snap/capture-policy', headers={'X-Node-Id': '7'}).status_code == 403
    bad = client.get('/video/snap/capture-policy', headers=_headers(token='wrong'))
    assert bad.status_code == 403


def test_event_active_filters_node_and_window(app):
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    db.session.add_all([
        Alert(object='person', event='intrusion', time=now - timedelta(seconds=10),
              device_id='cam_76', device_name='cam_76', node_id=NODE_ID),
        Alert(object='person', event='intrusion', time=now - timedelta(seconds=30),
              device_id='cam_76', device_name='cam_76', edge_node_id=NODE_ID),
        Alert(object='person', event='intrusion', time=now - timedelta(seconds=600),
              device_id='cam_78', device_name='cam_78', node_id=NODE_ID),
        Alert(object='person', event='intrusion', time=now - timedelta(seconds=10),
              device_id='cam_78', device_name='cam_78', node_id=999),
    ])
    db.session.commit()
    data = app.test_client().get('/video/snap/event/active', headers=_headers()).get_json()['data']
    device_ids = [item['device_id'] for item in data['events']]
    assert device_ids == ['cam_76'], '只返回本节点且窗口内的活跃事件'


def test_upload_ticket_issues_presigned_urls(app, fake_minio):
    client = app.test_client()
    key = 'snap-full/box7/cam_76/20261221/2350.zip'
    manifest = key[:-4] + '.manifest.json'
    response = client.post('/video/snap/upload-ticket', headers=_headers(), json={
        'kind': 'full', 'device_id': 'cam_76',
        'objects': [
            {'object_key': key, 'bytes': 4096, 'content_type': 'application/zip'},
            {'object_key': manifest, 'bytes': 200, 'content_type': 'application/json'},
        ],
    })
    assert response.status_code == 200
    urls = response.get_json()['data']['urls']
    assert set(urls) == {key, manifest}
    row = SnapPackage.query.filter_by(object_key=key).first()
    assert row is not None and row.status == 'uploading'
    assert row.manifest_key == manifest
    assert row.space_code == 'snap-full'


def test_upload_ticket_rejects_foreign_prefix_and_oversize(app):
    client = app.test_client()
    bad_prefix = client.post('/video/snap/upload-ticket', headers=_headers(), json={
        'kind': 'full', 'device_id': 'cam_76',
        'objects': [{'object_key': 'snap-full/box9/cam_99/20261221/2350.zip', 'bytes': 100}],
    })
    assert bad_prefix.status_code == 400
    oversize = client.post('/video/snap/upload-ticket', headers=_headers(), json={
        'kind': 'full', 'device_id': 'cam_76',
        'objects': [{'object_key': 'snap-full/box7/cam_76/20261221/2350.zip',
                     'bytes': 53 * 1024 * 1024}],
    })
    assert oversize.status_code == 400
    wrong_device = client.post('/video/snap/upload-ticket', headers=_headers(), json={
        'kind': 'event', 'device_id': 'cam_78',
        'objects': [{'object_key': 'snap-event/box7/cam_78/20261221/235001.jpg', 'bytes': 100}],
    })
    assert wrong_device.status_code == 400, 'cam_78 不属于节点 7'


def test_upload_complete_full_package(app, fake_minio):
    client = app.test_client()
    key = 'snap-full/box7/cam_76/20261221/2350.zip'
    manifest = key[:-4] + '.manifest.json'
    window_end = datetime(2026, 12, 21, 16, 0, 0)  # UTC（= 东八区 00:00）
    window_start = window_end - timedelta(seconds=600)
    fake_minio.objects[('snap-capture', key)] = 3072
    ticket = client.post('/video/snap/upload-ticket', headers=_headers(), json={
        'kind': 'full', 'device_id': 'cam_76',
        'objects': [{'object_key': key, 'bytes': 3072},
                    {'object_key': manifest, 'bytes': 100}],
    })
    assert ticket.status_code == 200

    response = client.post('/video/snap/upload-complete', headers=_headers(), json={
        'kind': 'full', 'device_id': 'cam_76', 'object_key': key, 'manifest_key': manifest,
        'bytes': 3072, 'expected': 60, 'actual': 58,
        'window_start': _epoch(window_start), 'window_end': _epoch(window_end),
        'sha256': 'a' * 64,
    })
    assert response.status_code == 200, response.get_json()
    row = SnapPackage.query.filter_by(object_key=key).first()
    assert row.status == 'ready'
    assert row.missing_count == 2
    assert row.etag == 'etag-1'
    assert row.expires_at == window_end + timedelta(days=3)
    assert row.sha256 == 'a' * 64


def test_upload_complete_event_image_uses_policy_retention(app, fake_minio):
    service.upsert_policy('node', NODE_ID, {'event': {'retention_days': 4}})
    client = app.test_client()
    key = 'snap-event/box7/cam_76/20261221/235005_001.jpg'
    fake_minio.objects[('snap-capture', key)] = 512
    client.post('/video/snap/upload-ticket', headers=_headers(), json={
        'kind': 'event', 'device_id': 'cam_76',
        'objects': [{'object_key': key, 'bytes': 512}],
    })
    response = client.post('/video/snap/upload-complete', headers=_headers(), json={
        'kind': 'event', 'device_id': 'cam_76', 'object_key': key, 'bytes': 512,
        'captured_at': '2026-12-21T23:50:05+0800', 'sha256': 'b' * 64,
    })
    assert response.status_code == 200, response.get_json()
    row = SnapPackage.query.filter_by(object_key=key).first()
    assert row.status == 'ready'
    assert row.expected_count == 1 and row.actual_count == 1
    assert row.window_end == datetime(2026, 12, 21, 15, 50, 5)
    assert row.expires_at == row.window_end + timedelta(days=4)


def test_upload_complete_rejects_size_mismatch(app, fake_minio):
    client = app.test_client()
    key = 'snap-sample/box7/cam_76/20261221/235000.jpg'
    fake_minio.objects[('snap-capture', key)] = 700
    client.post('/video/snap/upload-ticket', headers=_headers(), json={
        'kind': 'sample', 'device_id': 'cam_76',
        'objects': [{'object_key': key, 'bytes': 700}],
    })
    response = client.post('/video/snap/upload-complete', headers=_headers(), json={
        'kind': 'sample', 'device_id': 'cam_76', 'object_key': key, 'bytes': 900,
        'captured_at': 1766332200,
    })
    assert response.status_code == 400


def test_expire_packages_marks_ready_rows(app, fake_minio):
    client = app.test_client()
    key = 'snap-sample/box7/cam_76/20261220/120000.jpg'
    fake_minio.objects[('snap-capture', key)] = 300
    client.post('/video/snap/upload-ticket', headers=_headers(), json={
        'kind': 'sample', 'device_id': 'cam_76',
        'objects': [{'object_key': key, 'bytes': 300}],
    })
    client.post('/video/snap/upload-complete', headers=_headers(), json={
        'kind': 'sample', 'device_id': 'cam_76', 'object_key': key, 'bytes': 300,
        'captured_at': '2026-12-01T00:00:00+0800',
    })
    expired = service.expire_packages()
    assert expired >= 1
    row = SnapPackage.query.filter_by(object_key=key).first()
    assert row.status == 'expired'


# --------------------------------------------------------------------------- 阶段③：包查看

def _build_zip(names):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_STORED) as archive:
        for name in names:
            archive.writestr(name, TINY_JPEG)
    return buffer.getvalue()


def _ready_full_package(app, fake_minio, names=('20261221234000.jpg', '20261221234010.jpg'),
                        manifest=None, stamp='2350', day='20261221',
                        node_id=NODE_ID, device_id='cam_76'):
    client = app.test_client()
    key = 'snap-full/box%d/%s/%s/%s.zip' % (node_id, device_id, day, stamp)
    manifest_key = key[:-4] + '.manifest.json'
    data = _build_zip(names)
    fake_minio.objects[('snap-capture', key)] = data
    blob = json.dumps(manifest).encode('utf-8') if manifest is not None else b'{}'
    fake_minio.objects[('snap-capture', manifest_key)] = blob
    headers = {'X-Media-Internal-Token': TOKEN, 'X-Node-Id': str(node_id)}
    ticket = client.post('/video/snap/upload-ticket', headers=headers, json={
        'kind': 'full', 'device_id': device_id,
        'objects': [{'object_key': key, 'bytes': len(data)},
                    {'object_key': manifest_key, 'bytes': len(blob)}],
    })
    assert ticket.status_code == 200, ticket.get_json()
    window_end = datetime(2026, 12, 21, 15, 50, 0)
    window_start = window_end - timedelta(seconds=600)
    response = client.post('/video/snap/upload-complete', headers=headers, json={
        'kind': 'full', 'device_id': device_id, 'object_key': key,
        'manifest_key': manifest_key, 'bytes': len(data),
        'expected': 2, 'actual': len(names),
        'window_start': _epoch(window_start), 'window_end': _epoch(window_end),
    })
    assert response.status_code == 200, response.get_json()
    row = SnapPackage.query.filter_by(object_key=key).first()
    return row, key, manifest_key


def test_package_list_filters_and_pagination(app, fake_minio):
    _ready_full_package(app, fake_minio)
    _ready_full_package(app, fake_minio, stamp='2351', names=('20261221235000.jpg',))
    client = app.test_client()

    data = client.get('/video/snap/package/list',
                      query_string={'kind': 'full', 'device_id': 'cam_76'}).get_json()
    assert data['total'] == 2 and len(data['data']) == 2

    paged = client.get('/video/snap/package/list',
                       query_string={'device_id': 'cam_76', 'pageSize': 1,
                                     'pageNo': 2}).get_json()
    assert paged['total'] == 2 and len(paged['data']) == 1

    other = client.get('/video/snap/package/list',
                       query_string={'device_id': 'cam_78'}).get_json()
    assert other['total'] == 0

    windowed = client.get('/video/snap/package/list', query_string={
        'device_id': 'cam_76', 'startTime': '2026-12-21T00:00:00',
        'endTime': '2026-12-21T23:59:59',
    }).get_json()
    assert windowed['total'] == 2, '窗口东八区 23:40~23:50 落在 12-21 当天'

    next_day = client.get('/video/snap/package/list', query_string={
        'device_id': 'cam_76', 'startTime': '2026-12-22T00:00:00',
        'endTime': '2026-12-22T23:59:59',
    }).get_json()
    assert next_day['total'] == 0


def test_package_detail_prefers_manifest(app, fake_minio):
    manifest = {
        'schema': 'snap_package.v1',
        'expected': 2, 'actual': 2,
        'entries': [
            {'name': '20261221234000.jpg', 'slot_ts': '2026-12-21T23:40:00+08:00',
             'actual_ts': '2026-12-21T23:40:00.312+08:00', 'fetch_ms': 312,
             'bytes': 184320, 'sha256': 'c' * 64, 'missing': False},
            {'name': '20261221234010.jpg', 'slot_ts': '2026-12-21T23:40:10+08:00',
             'bytes': 180000, 'sha256': 'd' * 64, 'missing': False},
        ],
        'missing_slots': [],
    }
    row, _, _ = _ready_full_package(app, fake_minio, manifest=manifest)
    data = app.test_client().get('/video/snap/package/detail',
                                 query_string={'package_id': row.id}).get_json()['data']
    assert data['source'] == 'manifest'
    assert len(data['entries']) == 2
    assert data['entries'][0]['fetch_ms'] == 312
    assert data['manifest']['schema'] == 'snap_package.v1'


def test_package_detail_falls_back_to_zip(app, fake_minio):
    row, key, manifest_key = _ready_full_package(app, fake_minio)
    fake_minio.objects.pop(('snap-capture', manifest_key), None)
    data = app.test_client().get('/video/snap/package/detail',
                                 query_string={'package_id': row.id}).get_json()['data']
    assert data['source'] == 'zip'
    names = [item['name'] for item in data['entries']]
    assert names == ['20261221234000.jpg', '20261221234010.jpg']
    assert data['entries'][0]['slot_ts'] == '2026-12-21T23:40:00+08:00'
    assert data['entries'][0]['bytes'] == len(TINY_JPEG)


def test_package_member_returns_jpeg(app, fake_minio):
    row, _, _ = _ready_full_package(app, fake_minio)
    client = app.test_client()
    response = client.get('/video/snap/package/member', query_string={
        'package_id': row.id, 'member': '20261221234000.jpg'})
    assert response.status_code == 200
    assert response.mimetype == 'image/jpeg'
    assert response.data == TINY_JPEG

    bad = client.get('/video/snap/package/member', query_string={
        'package_id': row.id, 'member': '../evil.jpg'})
    assert bad.status_code == 400


def test_package_member_thumbnail(app, fake_minio):
    pytest.importorskip('PIL')
    row, _, _ = _ready_full_package(app, fake_minio)
    response = app.test_client().get('/video/snap/package/member', query_string={
        'package_id': row.id, 'member': '20261221234000.jpg', 'thumb': '1'})
    assert response.status_code == 200
    assert response.mimetype == 'image/jpeg'
    assert response.data.startswith(b'\xff\xd8')


def test_package_download_url(app, fake_minio):
    row, key, _ = _ready_full_package(app, fake_minio)
    data = app.test_client().get('/video/snap/package/download-url',
                                 query_string={'package_id': row.id}).get_json()['data']
    assert data['url'].endswith(key)
    assert data['expires_in'] == 1800
    assert data['filename'] == '2350.zip'


def test_package_export_members(app, fake_minio):
    row, _, _ = _ready_full_package(app, fake_minio)
    client = app.test_client()
    response = client.post('/video/snap/package/export', json={
        'package_id': row.id,
        'members': ['20261221234010.jpg', '20261221234000.jpg'],
    })
    assert response.status_code == 200
    assert response.mimetype == 'application/zip'
    with zipfile.ZipFile(io.BytesIO(response.data)) as archive:
        assert sorted(archive.namelist()) == ['20261221234000.jpg', '20261221234010.jpg']

    unknown = client.post('/video/snap/package/export', json={
        'package_id': row.id, 'members': ['20261221239999.jpg']})
    assert unknown.status_code == 400

    too_many = client.post('/video/snap/package/export', json={
        'package_id': row.id,
        'members': ['20261221234000.jpg'] * (service.MAX_EXPORT_MEMBERS + 1)})
    assert too_many.status_code == 400


# --------------------------------------------------------------------------- 阶段③：策略配置

def test_policy_config_read(app):
    client = app.test_client()
    data = client.get('/video/snap/capture-policy/config').get_json()['data']
    assert data['defaults']['full']['capture_interval_sec'] == 10
    assert data['tiers']['1080p'] == 300 * 1024
    assert data['tiers']['720p'] == 132 * 1024
    assert data['tiers']['640p'] == 35 * 1024
    assert [item['id'] for item in data['nodes']] == [5, NODE_ID]

    node_data = client.get('/video/snap/capture-policy/config',
                           query_string={'node_id': NODE_ID}).get_json()['data']
    assert node_data['node']['id'] == NODE_ID
    assert node_data['camera_count'] == 1
    assert node_data['effective']['full']['upload_interval_sec'] == 600
    assert node_data['budget']['budget_ratio'] < 0.9


def test_policy_config_rejects_over_budget(app):
    """预算基数 = 业务承载 10Mbps × 70% ≈ 7Mbps（75.6GB/天）：4 路 × 1 秒 × 1080p = 140% > 90%，服务端兜底必须拒绝。"""
    payload = service._merge(dict(service.DEFAULT_POLICY),
                             {'full': {'capture_interval_sec': 1}})
    with pytest.raises(ValueError) as exc:
        service._assert_policy_budget(payload, 4)
    assert '90%' in str(exc.value)


def test_policy_config_saves_node_and_bumps_version(app):
    client = app.test_client()
    response = client.put('/video/snap/capture-policy/config', json={
        'scope': 'node', 'node_id': NODE_ID,
        'payload': {'full': {'capture_interval_sec': 5, 'resolution_tier': '720p'}},
    })
    assert response.status_code == 200, response.get_json()
    data = response.get_json()['data']
    assert data['saved']['policy_version'] == 1
    assert data['effective']['full']['capture_interval_sec'] == 5
    assert data['effective']['full']['resolution_tier'] == '720p'
    assert data['budget']['budget_ratio'] == pytest.approx(0.0309, abs=0.005)
    assert data['budget']['tier_bytes'] == 132 * 1024

    row = SnapCapturePolicy.query.filter_by(scope='node', node_id=NODE_ID).first()
    assert row is not None and row.policy_version == 1


def test_policy_config_global_interval_must_divide(app):
    client = app.test_client()
    bad = client.put('/video/snap/capture-policy/config', json={
        'scope': 'global',
        'payload': {'full': {'capture_interval_sec': 7, 'upload_interval_sec': 600}},
    })
    assert bad.status_code == 400

    ok = client.put('/video/snap/capture-policy/config', json={
        'scope': 'global',
        'payload': {'full': {'capture_interval_sec': 20, 'upload_interval_sec': 600}},
    })
    assert ok.status_code == 200, ok.get_json()
    assert ok.get_json()['data']['effective_global']['full']['capture_interval_sec'] == 20


def test_policy_budget_uses_measured_snapshot_bytes(app):
    """720p 实测 132KB/张：4 路 × 5 秒按实测值算出 12.4% 预算（旧 90KB 估算为 8.4%）。"""
    payload = service._merge(dict(service.DEFAULT_POLICY),
                             {'full': {'capture_interval_sec': 5, 'resolution_tier': '720p'}})
    budget = service.policy_budget(payload, 4)
    assert budget['tier_bytes'] == 132 * 1024
    assert budget['daily_bytes'] == 4 * 17280 * 132 * 1024
    assert budget['budget_ratio'] == pytest.approx(0.1236, abs=0.005)
    assert budget['package_upload_seconds'] == int(
        budget['package_bytes'] * 8 / (700 * 1000))


# --------------------------------------------------------------------------- 阶段③补齐：图库/统计/批量/抽样分析

def test_event_image_indexed_in_gallery_and_member(app, fake_minio):
    key = 'snap-event/box7/cam_76/20261221/235005_001.jpg'
    fake_minio.objects[('snap-capture', key)] = TINY_JPEG
    client = app.test_client()
    ticket = client.post('/video/snap/upload-ticket', headers=_headers(), json={
        'kind': 'event', 'device_id': 'cam_76',
        'objects': [{'object_key': key, 'bytes': len(TINY_JPEG)}],
    })
    assert ticket.status_code == 200
    response = client.post('/video/snap/upload-complete', headers=_headers(), json={
        'kind': 'event', 'device_id': 'cam_76', 'object_key': key,
        'bytes': len(TINY_JPEG), 'captured_at': '2026-12-21T23:50:05+0800',
    })
    assert response.status_code == 200, response.get_json()

    row = SnapPackage.query.filter_by(object_key=key).first()
    image = SnapImage.query.filter_by(object_name=key).first()
    assert image is not None, '事件帧应接入图库'
    assert image.source == 'event'
    assert image.bucket_name == 'snap-capture'
    assert image.captured_at == datetime(2026, 12, 21, 23, 50, 5), '图库沿用东八区墙钟口径'
    assert 'package_id=%d' % row.id in image.url
    assert SnapSpace.query.filter_by(device_id='cam_76').one().bucket_name == 'snap-space'

    ok = client.get('/video/snap/package/member',
                    query_string={'package_id': row.id, 'member': '235005_001.jpg'})
    assert ok.status_code == 200 and ok.data == TINY_JPEG
    bad = client.get('/video/snap/package/member',
                     query_string={'package_id': row.id, 'member': 'other.jpg'})
    assert bad.status_code == 400

    detailed = client.get('/video/snap/package/detail',
                          query_string={'package_id': row.id}).get_json()['data']
    assert detailed['source'] == 'single'


def test_package_stats_aggregates_day_and_node(app, fake_minio):
    _ready_full_package(app, fake_minio)
    _ready_full_package(app, fake_minio, stamp='2351', names=('20261221235000.jpg',))
    data = app.test_client().get('/video/snap/package/stats',
                                 query_string={'device_id': 'cam_76'}).get_json()['data']
    assert data['totals']['package_count'] == 2
    assert data['totals']['expected'] == 4
    assert data['totals']['actual'] == 3
    assert data['totals']['missing'] == 1
    assert data['by_kind']['full']['package_count'] == 2
    day = data['by_day'][0]
    assert day['date'] == '2026-12-21', '窗口 15:50 UTC 应折算到东八区 12-21 23:50'
    assert day['package_count'] == 2
    node = data['by_node'][0]
    assert node['node_id'] == NODE_ID and node['bytes'] == data['totals']['bytes']


def test_policy_preview_and_batch_apply(app):
    client = app.test_client()
    preview = client.get('/video/snap/capture-policy/preview',
                         query_string={'node_ids': '5,7'}).get_json()['data']
    nodes = {item['node_id']: item for item in preview['items']}
    assert nodes[5]['camera_count'] == 0
    assert nodes[7]['camera_count'] == 1
    assert nodes[7]['budget']['budget_ratio'] == pytest.approx(0.0351, abs=0.005)

    payload = {'full': {'capture_interval_sec': 5, 'resolution_tier': '720p'}}
    dry = client.post('/video/snap/capture-policy/batch', json={
        'node_ids': [7], 'payload': payload, 'dry_run': True}).get_json()['data']
    assert dry['dry_run'] is True and dry['saved_count'] == 0
    assert dry['results'][0]['ok'] is True
    assert SnapCapturePolicy.query.filter_by(scope='node', node_id=NODE_ID).first() is None

    applied = client.post('/video/snap/capture-policy/batch', json={
        'node_ids': '7', 'payload': payload}).get_json()['data']
    assert applied['saved_count'] == 1
    assert applied['results'][0]['policy_version'] == 1
    row = SnapCapturePolicy.query.filter_by(scope='node', node_id=NODE_ID).first()
    assert row is not None and row.policy_version == 1

    blocked = client.post('/video/snap/capture-policy/batch', json={
        'node_ids': [5, 7],
        'payload': {'full': {'capture_interval_sec': 1, 'upload_interval_sec': 60}}}).get_json()['data']
    assert blocked['rejected_count'] == 2
    assert '上行限速' in blocked['results'][0]['msg'], \
        '1 秒采集被拒的原因是 700kbps 通道产能不足，而不是预算超限'
    budget = service.policy_budget(
        service._merge(dict(service.DEFAULT_POLICY), {'full': {'capture_interval_sec': 1}}), 1)
    assert budget['budget_ratio'] == pytest.approx(0.351, abs=0.01), \
        '新基线（业务承载 10Mbps × 70%）下 1 路 × 1 秒 × 1080p 只占 35% 预算'


def test_sample_scan_indexes_objects_and_skips_duplicates(app, fake_minio):
    key = 'snap-sample/box7/cam_76/20261221/235000.jpg'
    fake_minio.objects[('snap-capture', key)] = TINY_JPEG
    client = app.test_client()
    first = client.post('/video/snap/sample/scan', json={'analyze': False}).get_json()['data']
    assert first['created'] == 1 and first['skipped'] == 0

    row = SnapPackage.query.filter_by(object_key=key).first()
    assert row.kind == 'sample' and row.status == 'ready'
    assert row.window_end == datetime(2026, 12, 21, 15, 50, 0)
    assert row.expected_count == 1 and row.actual_count == 1
    image = SnapImage.query.filter_by(object_name=key).first()
    assert image is not None and image.source == 'sample'

    second = client.post('/video/snap/sample/scan', json={'analyze': False}).get_json()['data']
    assert second['created'] == 0 and second['skipped'] == 1


def test_sample_auto_analyze_submits_and_retries(app, fake_minio, monkeypatch):
    service.upsert_policy('node', NODE_ID, {
        'sample': {'auto_analyze': True, 'analysis_model_id': 5}})
    calls = []

    def fake_request(path, payload):
        calls.append((path, payload))
        return {'code': 0, 'data': {'record_id': 4321}}

    monkeypatch.setattr(service, '_ai_request', fake_request)
    key = 'snap-sample/box7/cam_76/20261221/235500.jpg'
    fake_minio.objects[('snap-capture', key)] = TINY_JPEG
    client = app.test_client()

    result = client.post('/video/snap/sample/scan', json={}).get_json()['data']
    assert result['created'] == 1 and result['submitted'] == 1
    record = SnapSampleAnalysis.query.first()
    assert record.status == 'submitted'
    assert record.task_id == '4321' and record.model_id == 5
    assert calls[0][0] == '/inference/5/inference/run'
    assert calls[0][1]['inference_type'] == 'image'
    assert key in calls[0][1]['input_source']

    again = client.post('/video/snap/sample/scan', json={}).get_json()['data']
    assert again['created'] == 0 and again['submitted'] == 0
    assert len(calls) == 1, '已 ready 的包不重复提交分析'

    listed = client.get('/video/snap/sample/analysis/list',
                        query_string={'node_id': NODE_ID}).get_json()
    assert listed['total'] == 1
    assert listed['data'][0]['task_id'] == '4321'

    def fake_retry(path, payload):
        calls.append((path, payload))
        return {'code': 0, 'data': {'record_id': 9999}}

    monkeypatch.setattr(service, '_ai_request', fake_retry)
    retried = client.post('/video/snap/sample/analysis/retry',
                          json={'package_id': record.package_id}).get_json()['data']
    assert retried['task_id'] == '9999'
    assert SnapSampleAnalysis.query.count() == 1, '重试原地更新，不产生重复记录'

@pytest.fixture()
def mixed_gallery(app, fake_minio):
    from app.blueprints.snap import snap_bp
    app.register_blueprint(snap_bp, url_prefix='/video/snap')
    space = SnapSpace(space_name='旧图库', space_code='OLD', device_id='cam_76',
                      bucket_name='snap-space')
    db.session.add(space)
    db.session.flush()
    fake_minio.buckets.update(('snap-space', 'snap-capture'))
    key = 'cam_76/old.jpg'
    fake_minio.objects[('snap-space', key)] = TINY_JPEG
    old = SnapImage(space_id=space.id, device_id='cam_76', object_name=key,
                    bucket_name='snap-space', filename='old.jpg', url='/api/old.jpg',
                    captured_at=datetime(2020, 1, 1), source='snap')
    db.session.add(old)
    db.session.commit()
    sample_key = 'snap-sample/box7/cam_76/20261221/235000.jpg'
    fake_minio.objects[('snap-capture', sample_key)] = TINY_JPEG
    service.scan_sample_objects(analyze=False)
    sample = SnapImage.query.filter_by(source='sample').one()
    assert old.space_id == sample.space_id == space.id
    return space, old, sample


def test_mixed_gallery_delete_by_name_and_id(app, mixed_gallery, fake_minio):
    space, old, sample = mixed_gallery
    client = app.test_client()
    url = f'/video/snap/space/{space.id}/images'
    package = SnapPackage.query.filter_by(kind='sample').one()
    key = sample.object_name
    fake_minio.objects['snap-space', key] = b'untouched'
    response = client.delete(url, json={'object_names': [key, key]})
    assert response.get_json()['data'] == {'deleted_count': 1, 'failed_count': 0, 'failed_objects': []}
    assert ('snap-capture', key) not in fake_minio.objects
    assert fake_minio.objects['snap-space', key] == b'untouched'
    assert package.status == 'expired'
    assert SnapImage.query.one() == old
    old_key = old.object_name
    response = client.delete(url, json={'image_ids': [old.id]})
    assert response.get_json()['data']['deleted_count'] == 1
    assert ('snap-space', old_key) not in fake_minio.objects
    assert SnapImage.query.count() == 0


def test_mixed_gallery_partial_failure_and_space_boundary(app, mixed_gallery, fake_minio, monkeypatch):
    space, old, sample = mixed_gallery
    other = service.ensure_device_snap_space('cam_78')
    db.session.commit()
    key = sample.object_name
    old_key = old.object_name
    assert gallery.delete_snap_images(other.id, [old_key])['failed_count'] == 1
    assert gallery.delete_snap_images(other.id, image_ids=[sample.id])['failed_count'] == 1
    assert ('snap-space', old_key) in fake_minio.objects
    assert ('snap-capture', key) in fake_minio.objects

    remove = fake_minio.remove_object

    def fail_capture(bucket, name):
        if bucket == 'snap-capture':
            raise OSError('storage unavailable')
        remove(bucket, name)

    monkeypatch.setattr(fake_minio, 'remove_object', fail_capture)
    url = f'/video/snap/space/{space.id}/images'
    result = app.test_client().delete(url, json={'image_ids': [old.id, sample.id]}).get_json()['data']
    assert result == {'deleted_count': 1, 'failed_count': 1, 'failed_objects': [key]}
    assert ('snap-space', old_key) not in fake_minio.objects
    assert ('snap-capture', key) in fake_minio.objects
    assert SnapImage.query.one() == sample
    assert SnapPackage.query.one().status == 'ready'


def test_same_key_different_buckets_requires_image_id(app, mixed_gallery, fake_minio):
    space, old, sample = mixed_gallery
    key = sample.object_name
    old.object_name = key
    fake_minio.objects['snap-space', key] = b'legacy'
    db.session.commit()
    assert gallery.delete_snap_images(space.id, [key])['failed_count'] == 1
    assert SnapImage.query.count() == 2
    assert gallery.delete_snap_images(space.id, image_ids=[sample.id])['deleted_count'] == 1
    assert fake_minio.objects['snap-space', key] == b'legacy'
    assert ('snap-capture', key) not in fake_minio.objects
    assert SnapImage.query.one() == old


def test_gallery_cleanup_and_capture_expiry_are_independent(app, mixed_gallery, fake_minio):
    space, old, sample = mixed_gallery
    sample.captured_at = old.captured_at
    db.session.commit()
    result = gallery.cleanup_old_images_by_save_time(space.id, 1)
    assert result['deleted_count'] == 1
    assert SnapImage.query.one() == sample
    assert ('snap-capture', sample.object_name) in fake_minio.objects
    assert service.expire_packages(datetime(2030, 1, 1)) == 1
    assert SnapImage.query.count() == 0
    assert service.scan_sample_objects(analyze=False)['created'] == 0


def test_local_gallery_delete_only_indexed_files(app, mixed_gallery, monkeypatch, tmp_path):
    space, old, sample = mixed_gallery
    monkeypatch.setenv('MINIO_ENABLED', 'false')
    monkeypatch.setattr(gallery, 'get_snap_staging_dir', lambda: str(tmp_path))
    path = tmp_path / old.object_name
    path.parent.mkdir()
    path.write_bytes(TINY_JPEG)
    result = gallery.delete_snap_images(space.id, [old.object_name, sample.object_name, 'unknown.jpg'])
    assert result['deleted_count'] == 1 and result['failed_count'] == 2
    assert not path.exists()
    assert SnapImage.query.one() == sample


@pytest.mark.parametrize('bucket', ['snap-space', 'snap-archive', 'legacy-custom'])
def test_capture_rejects_shared_bucket_before_storage_access(app, fake_minio, monkeypatch, bucket):
    db.session.add(SnapSpace(space_name='旧图库', space_code='OLD', bucket_name='legacy-custom'))
    db.session.commit()
    monkeypatch.setenv('SNAP_CAPTURE_BUCKET', ' ' + bucket + ' ')
    with pytest.raises(ValueError, match='独立桶'):
        service.scan_sample_objects()
    from app.services.snap_lifecycle_service import apply_snap_lifecycle
    with pytest.raises(ValueError, match='独立桶'):
        apply_snap_lifecycle(client=fake_minio)
    response = app.test_client().post('/video/snap/upload-ticket', headers=_headers(), json={
        'kind': 'event', 'device_id': 'cam_76',
        'objects': [{'object_key': 'snap-event/box7/cam_76/20261221/235005_001.jpg', 'bytes': 100}],
    })
    assert response.status_code == 400
    assert not fake_minio.buckets
    assert SnapPackage.query.count() == 0


def test_box_first_then_legacy_upload_uses_two_buckets(app, fake_minio, monkeypatch, tmp_path):
    from app.services import record_space_service, snap_upload_service

    key = 'snap-sample/box7/cam_76/20261221/235000.jpg'
    fake_minio.objects['snap-capture', key] = TINY_JPEG
    service.scan_sample_objects(analyze=False)
    space = SnapSpace.query.filter_by(device_id='cam_76').one()
    assert space.bucket_name == 'snap-space'
    assert SnapImage.query.one().bucket_name == 'snap-capture'

    # 老任务沿用空间的默认桶，即使空间最初由盒子的样本创建。
    path = tmp_path / 'legacy.jpg'
    path.write_bytes(TINY_JPEG)

    def upload(bucket, name, filename, content_type):
        fake_minio.objects[bucket, name] = Path(filename).read_bytes()

    monkeypatch.setattr(record_space_service, 'get_minio_client', lambda: fake_minio)
    monkeypatch.setattr(fake_minio, 'fput_object', upload, raising=False)
    monkeypatch.setattr(snap_upload_service, 'ensure_bucket_public_read_write_policy', lambda *_: None)
    monkeypatch.setattr(snap_upload_service, 'resolve_playback_absolute_path', lambda name: name)
    monkeypatch.setattr(snap_upload_service, '_wait_snap_file_stable', lambda name: len(TINY_JPEG))
    monkeypatch.setattr(snap_upload_service, 'remove_playback_file', lambda *args, **kwargs: None)
    assert snap_upload_service.process_snap_event({'device_id': 'cam_76', 'file_path': str(path)})
    assert ('snap-space', 'cam_76/legacy.jpg') in fake_minio.objects
    assert ('snap-capture', 'cam_76/legacy.jpg') not in fake_minio.objects
    assert SnapImage.query.filter_by(space_id=space.id).count() == 2
    assert service.snap_bucket() == 'snap-capture'
