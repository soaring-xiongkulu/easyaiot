"""批量图片分析（二期）接口与 Worker 单元测试。

覆盖：图库多选建批次、按设备+时间范围展开、张数上限拒绝、失败重试置 dead、
失败子项重跑、取消批次。推理调用用假的 AI 响应替换，不依赖真实模型服务。
"""
import time
from datetime import datetime, timedelta

import pytest
import werkzeug
from flask import Flask

if not hasattr(werkzeug, '__version__'):
    # 新版 werkzeug 移除了 __version__，Flask 测试客户端的 UA 拼接仍会读取它
    werkzeug.__version__ = '3.0.0'

from models import (Alert, Device, DeviceDirectory, EdgeComputeNode, ImageAnalysisBatch,
                    ImageAnalysisItem, Nvr, SnapCapturePolicy, SnapImage, SnapPackage,
                    SnapSampleAnalysis, SnapSpace, db)
from app.blueprints import image_analysis_batch as bp_module
from app.services import image_analysis_batch_service as service

DEVICE_ID = 'cam-batch'


class _FakeResponse:
    def __init__(self, payload, status=200):
        self._payload = payload
        self.status_code = status

    def json(self):
        return self._payload


@pytest.fixture()
def fake_ai(monkeypatch):
    state = {'calls': 0, 'fail_first': 0, 'always_fail': False}

    def _post(url, json=None, timeout=None):
        state['calls'] += 1
        if state['always_fail'] or state['fail_first'] > 0:
            if state['fail_first'] > 0:
                state['fail_first'] -= 1
            return _FakeResponse({'code': 500, 'msg': '模型服务不可用'}, status=500)
        return _FakeResponse({'code': 0, 'data': {'record_id': 9, 'result': {
            'image_url': '/api/v1/buckets/alert-images/objects/download?prefix=in.jpg',
            'result_url': '/api/v1/buckets/inference-results/objects/download?prefix=out.jpg',
            'json_url': '/api/v1/buckets/inference-results/objects/download?prefix=out.json',
            'detections': [{'class_name': 'person', 'confidence': 0.91}],
            'detection_count': 1,
        }}})

    monkeypatch.setattr(service.requests, 'post', _post)
    monkeypatch.setattr(service, 'RATE_PER_MINUTE', 0)
    monkeypatch.setattr(service, 'RETRY_BACKOFF_SEC', 0.01)
    return state


def _seed_images(count=3, device_id=DEVICE_ID):
    space = SnapSpace(space_name='批量分析测试空间', space_code='snap-batch-test',
                      bucket_name='alert-images')
    db.session.add(space)
    db.session.commit()
    base = datetime(2026, 12, 19, 10, 0, 0)
    for index in range(count):
        db.session.add(SnapImage(
            space_id=space.id, device_id=device_id,
            object_name='2026/12/19/alert_%s.jpg' % index,
            bucket_name='alert-images', filename='alert_%s.jpg' % index,
            file_size=120 * 1024, content_type='image/jpeg',
            url='/api/v1/buckets/alert-images/objects/download?prefix=alert_%s.jpg' % index,
            captured_at=base + timedelta(minutes=index), source='snap',
        ))
    db.session.commit()
    return space


@pytest.fixture()
def app(tmp_path, fake_ai):
    application = Flask(__name__)
    database = (tmp_path / 'batch.db').as_posix()
    application.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///%s' % database
    application.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    application.config['SQLALCHEMY_ENGINE_OPTIONS'] = {'connect_args': {'check_same_thread': False}}
    db.init_app(application)
    application.register_blueprint(bp_module.image_analysis_batch_bp, url_prefix='/video')
    with application.app_context():
        Alert.__table__.c.time.server_default = None  # SQLite 无 NOW()
        tables = [DeviceDirectory.__table__, Nvr.__table__, Device.__table__,
                  EdgeComputeNode.__table__, SnapSpace.__table__, SnapImage.__table__,
                  SnapPackage.__table__, SnapCapturePolicy.__table__,
                  SnapSampleAnalysis.__table__, ImageAnalysisBatch.__table__,
                  ImageAnalysisItem.__table__, Alert.__table__]
        db.metadata.create_all(bind=db.engine, tables=tables)
        _seed_images()
        yield application
        db.session.remove()
        db.engine.dispose()


def _wait_batch(app, batch_id, timeout=15):
    deadline = time.time() + timeout
    while time.time() < deadline:
        with app.app_context():
            batch = db.session.get(ImageAnalysisBatch, batch_id)
            status = batch.status if batch else None
        if status in ('completed', 'failed', 'cancelled'):
            with app.app_context():
                return db.session.get(ImageAnalysisBatch, batch_id)
        time.sleep(0.05)
    raise AssertionError('批次超时未结束: %s' % batch_id)


def test_object_selection_batch_completes(app, fake_ai):
    client = app.test_client()
    response = client.post('/video/snap/analysis/batch', json={
        'model_id': 1, 'model_service_id': 30, 'service_name': 'model_1_pytorch_1.0.0',
        'concurrency': 2,
        'objects': [
            {'object_name': '2026/12/19/alert_0.jpg', 'bucket_name': 'alert-images'},
            {'object_name': '2026/12/19/alert_1.jpg', 'bucket_name': 'alert-images'},
        ],
    })
    body = response.get_json()
    assert body['code'] == 0, body
    batch_id = body['data']['id']
    assert body['data']['total'] == 2

    batch = _wait_batch(app, batch_id)
    assert batch.status == 'completed'
    assert batch.succeeded == 2 and batch.dead == 0 and batch.failed == 0
    assert fake_ai['calls'] == 2

    items = client.get('/video/snap/analysis/item/list?batch_id=%s' % batch_id).get_json()
    assert items['total'] == 2
    for item in items['data']:
        assert item['status'] == 'done'
        assert item['detection_count'] == 1
        assert item['result_json_url'].endswith('out.json')
        assert item['annotated_url'].endswith('out.jpg')

    detail = client.get('/video/snap/analysis/batch/detail?batch_id=%s' % batch_id).get_json()
    assert detail['data']['status_counts']['done'] == 2
    assert detail['data']['progress'] == 100


def test_device_range_expands_snap_images(app):
    client = app.test_client()
    response = client.post('/video/snap/analysis/batch', json={
        'model_id': 1,
        'device_id': DEVICE_ID,
        'start_time': '2026-12-19T00:00:00',
        'end_time': '2026-12-19T23:59:59',
    })
    body = response.get_json()
    assert body['code'] == 0, body
    assert body['data']['total'] == 3
    assert body['data']['input_mode'] == 'device_range'
    _wait_batch(app, body['data']['id'])


def test_device_range_rejects_over_limit(app, monkeypatch):
    monkeypatch.setattr(service, 'MAX_BATCH_ITEMS', 2)
    client = app.test_client()
    response = client.post('/video/snap/analysis/batch', json={
        'model_id': 1,
        'device_id': DEVICE_ID,
        'start_time': '2026-12-19T00:00:00',
        'end_time': '2026-12-19T23:59:59',
    })
    assert response.status_code == 400
    assert '超过单批上限' in response.get_json()['msg']


def test_failed_item_retries_then_dead(app, fake_ai):
    fake_ai['always_fail'] = True
    client = app.test_client()
    body = client.post('/video/snap/analysis/batch', json={
        'model_id': 1,
        'objects': [{'object_name': '2026/12/19/alert_0.jpg', 'bucket_name': 'alert-images'}],
    }).get_json()
    batch = _wait_batch(app, body['data']['id'])
    assert batch.status == 'failed'
    assert batch.dead == 1 and batch.failed == 1
    assert fake_ai['calls'] == service.MAX_ATTEMPTS

    items = client.get('/video/snap/analysis/item/list?batch_id=%s' % body['data']['id']).get_json()
    assert items['data'][0]['status'] == 'dead'
    assert items['data'][0]['attempts'] == service.MAX_ATTEMPTS

    fake_ai['always_fail'] = False
    retry = client.post('/video/snap/analysis/item/retry',
                        json={'batch_id': body['data']['id']}).get_json()
    assert retry['code'] == 0 and retry['data']['reset'] == 1
    batch = _wait_batch(app, body['data']['id'])
    assert batch.status == 'completed'
    assert batch.succeeded == 1 and batch.dead == 0


def test_cancel_batch_marks_pending_items(app):
    with app.app_context():
        batch = ImageAnalysisBatch(status='pending', model_id=1, total=2, concurrency=1)
        db.session.add(batch)
        db.session.flush()
        for index in range(2):
            db.session.add(ImageAnalysisItem(
                batch_id=batch.id, bucket_name='alert-images',
                object_name='2026/12/19/alert_%s.jpg' % index, status='pending'))
        db.session.commit()
        batch_id = batch.id

    client = app.test_client()
    body = client.post('/video/snap/analysis/batch/cancel', json={'batch_id': batch_id}).get_json()
    assert body['code'] == 0
    assert body['data']['status'] == 'cancelled'

    with app.app_context():
        statuses = {row.status for row in
                    ImageAnalysisItem.query.filter_by(batch_id=batch_id).all()}
    assert statuses == {'cancelled'}


def test_limits_endpoint(app):
    client = app.test_client()
    data = client.get('/video/snap/analysis/limits').get_json()['data']
    assert data['max_items'] >= 1
    assert data['max_concurrency'] >= data['default_concurrency']
    assert data['max_attempts'] >= 2