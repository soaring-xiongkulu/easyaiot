"""VIDEO edge 模型注册表 RKNN 上传与登记回归测试。"""
import io
import os
import tempfile
import unittest
from unittest.mock import patch

from flask import Flask

from app.blueprints.model import ModelService, model_bp
from app.utils.rknn_validator import validate_rknn_model
from app.utils.sunrise5_validator import validate_sunrise5_model
from models import AiModel as Model, db


class RknnValidatorTest(unittest.TestCase):
    def _write_rknn(self, content: bytes) -> str:
        handle = tempfile.NamedTemporaryFile(delete=False, suffix='.rknn')
        handle.write(content)
        handle.close()
        self.addCleanup(os.unlink, handle.name)
        return handle.name

    def test_accepts_current_and_legacy_magic(self):
        current = self._write_rknn(b'RKNN' + b'\x00' * 64)
        legacy = self._write_rknn(b'RKN1' + b'\x00' * 64)

        self.assertEqual(validate_rknn_model(current)['magic'], 'RKNN')
        self.assertEqual(validate_rknn_model(legacy)['magic'], 'RKN1')

    def test_rejects_invalid_magic(self):
        path = self._write_rknn(b'ONNX' + b'\x00' * 64)

        with self.assertRaisesRegex(ValueError, 'RKNN/RKN1'):
            validate_rknn_model(path)

    def test_rejects_too_small_file(self):
        path = self._write_rknn(b'RKNN')

        with self.assertRaisesRegex(ValueError, '过小'):
            validate_rknn_model(path)



class Sunrise5ValidatorTest(unittest.TestCase):
    def _write_bin(self, content: bytes) -> str:
        handle = tempfile.NamedTemporaryFile(delete=False, suffix='.bin')
        handle.write(content)
        handle.close()
        self.addCleanup(os.unlink, handle.name)
        return handle.name

    def test_accepts_header_magic_within_first_64_bytes(self):
        path = self._write_bin(b'BPU' * 4 + b'\x08\x01\x10\x01' + b'\x00' * 48)

        result = validate_sunrise5_model(path)

        self.assertEqual(result['format'], 'bin')
        self.assertEqual(result['magic'], '08011001')
        self.assertEqual(result['size'], 64)

    def test_rejects_missing_magic_too_small_or_magic_past_header(self):
        invalid = self._write_bin(b'NOT_SUNRISE5' + b'\x00' * 64)
        too_small = self._write_bin(b'\x08\x01\x10\x01')
        late_magic = self._write_bin(b'\x00' * 64 + b'\x08\x01\x10\x01')

        for path, pattern in (
            (invalid, '08 01 10 01'),
            (too_small, '过小'),
            (late_magic, '08 01 10 01'),
        ):
            with self.subTest(path=path):
                with self.assertRaisesRegex(ValueError, pattern):
                    validate_sunrise5_model(path)


class RknnModelUploadTest(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.old_cwd = os.getcwd()
        os.chdir(self.temp_dir.name)

        self.app = Flask(__name__)
        self.app.config.update(
            SQLALCHEMY_DATABASE_URI='sqlite://',
            SQLALCHEMY_TRACK_MODIFICATIONS=False,
        )
        db.init_app(self.app)
        self.app.register_blueprint(model_bp, url_prefix='/model')
        with self.app.app_context():
            db.create_all()
        self.client = self.app.test_client()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()
        os.chdir(self.old_cwd)
        self.temp_dir.cleanup()

    def _upload(self, content: bytes, filename: str, **form):
        data = {
            'file': (io.BytesIO(content), filename),
            'save_to_db': 'true',
            **form,
        }
        return self.client.post(
            '/model/upload',
            data=data,
            content_type='multipart/form-data',
        )

    def test_upload_rknn_saves_to_dedicated_column(self):
        with patch.object(ModelService, 'upload_to_minio', return_value=(True, '')), \
                patch('app.blueprints.model.download_default_model_image', return_value=False):
            response = self._upload(
                b'RKNN' + b'\x00' * 64,
                'yolov8n-rk3588.rknn',
                name='rknn-detector',
                classNames='["person","car"]',
            )

        payload = response.get_json()
        self.assertEqual(payload['code'], 0)
        self.assertEqual(payload['data']['model_format'], 'rknn')
        self.assertEqual(payload['data']['class_names'], ['person', 'car'])

        with self.app.app_context():
            model = Model.query.filter_by(name='rknn-detector').one()
            self.assertEqual(model.rknn_model_path, payload['data']['url'])
            self.assertIsNone(model.model_path)
            self.assertIsNone(model.onnx_model_path)

    def test_upload_om_registers_compiled_weights_and_ordered_labels(self):
        with patch.object(ModelService, 'upload_to_minio', return_value=(True, '')) as upload, \
                patch('app.blueprints.model.download_default_model_image', return_value=False):
            response = self._upload(
                b'om-test-data', 'yolov8n-310p.om', name='ascend-detector',
                classNames='["car","person"]',
            )
        self.assertEqual(response.status_code, 200)
        payload = response.get_json()['data']
        self.assertEqual(payload['model_format'], 'om')
        self.assertEqual(payload['class_names'], ['car', 'person'])
        self.assertTrue(upload.call_args.args[1].startswith('om/'))
        with self.app.app_context():
            model = Model.query.filter_by(name='ascend-detector').one()
            self.assertEqual(model.model_path, payload['url'])
            self.assertIsNone(model.onnx_model_path)

    def test_tensorrt_upload_preserves_format_and_label_order(self):
        with patch.object(ModelService, 'upload_to_minio', return_value=(True, '')), \
                patch('app.blueprints.model.download_default_model_image', return_value=False):
            for extension in ('engine', 'plan'):
                with self.subTest(extension=extension):
                    name = f'tensorrt-{extension}'
                    response = self._upload(
                        b'serialized-tensorrt-model', f'yolov8n.{extension}', name=name,
                        classNames='["smoking","person"]',
                    )
                    self.assertEqual(response.status_code, 200, response.get_json())
                    payload = response.get_json()['data']
                    self.assertEqual(payload['model_format'], extension)
                    self.assertEqual(payload['class_names'], ['smoking', 'person'])
                    with self.app.app_context():
                        model = Model.query.filter_by(name=name).one()
                        self.assertEqual(model.tensorrt_model_path, payload['url'])
                        self.assertIsNone(model.model_path)

    def test_upload_rejects_fake_rknn_file(self):
        with patch.object(ModelService, 'upload_to_minio', return_value=(True, '')):
            response = self._upload(b'ONNX' + b'\x00' * 64, 'fake.rknn')

        self.assertEqual(response.status_code, 400)
        self.assertIn('RKNN/RKN1', response.get_json()['msg'])
        with self.app.app_context():
            self.assertEqual(Model.query.count(), 0)

    def test_create_model_registers_rknn_path(self):
        # 前端上传接口返回的是 MinIO 下载 URL，扩展名藏在 prefix 查询参数中
        rknn_url = '/api/v1/buckets/models/objects/download?prefix=rknn/created.rknn'
        response = self.client.post('/model/create', json={
            'name': 'rknn-created',
            'version': '1.0.0',
            'filePath': rknn_url,
            'classNames': ['person'],
        })

        payload = response.get_json()
        self.assertEqual(payload['code'], 0)
        self.assertEqual(payload['data']['filePath'], rknn_url)
        with self.app.app_context():
            model = Model.query.filter_by(name='rknn-created').one()
            self.assertEqual(model.rknn_model_path, rknn_url)
            self.assertIsNone(model.model_path)

    def test_create_model_keeps_pt_in_model_path(self):
        pt_url = '/api/v1/buckets/models/objects/download?prefix=yolo/yolov8/best.pt'
        response = self.client.post('/model/create', json={
            'name': 'pt-created',
            'version': '1.0.0',
            'filePath': pt_url,
        })

        payload = response.get_json()
        self.assertEqual(payload['code'], 0)
        with self.app.app_context():
            model = Model.query.filter_by(name='pt-created').one()
            self.assertEqual(model.model_path, pt_url)
            self.assertIsNone(model.rknn_model_path)

    def test_update_model_registers_rknn_path(self):
        rknn_url = '/api/v1/buckets/models/objects/download?prefix=rknn/updated.rknn'
        with self.app.app_context():
            model = Model(name='rknn-updated', version='1.0.0')
            db.session.add(model)
            db.session.commit()
            model_id = model.id

        response = self.client.put(f'/model/{model_id}/update', json={
            'filePath': rknn_url,
        })

        payload = response.get_json()
        self.assertEqual(payload['code'], 0)
        self.assertEqual(payload['data']['filePath'], rknn_url)
        self.assertEqual(payload['data']['rknn_model_path'], rknn_url)
        with self.app.app_context():
            model = db.session.get(Model, model_id)
            self.assertEqual(model.rknn_model_path, rknn_url)
            self.assertIsNone(model.model_path)

    def test_download_rknn_uses_rknn_filename(self):
        rknn_url = '/api/v1/buckets/models/objects/download?prefix=rknn/download.rknn'
        with self.app.app_context():
            model = Model(name='rknn-download', version='2.0.0', rknn_model_path=rknn_url)
            db.session.add(model)
            db.session.commit()
            model_id = model.id

        def fake_download(bucket_name, object_key, target_path):
            with open(target_path, 'wb') as file_obj:
                file_obj.write(b'RKNN' + b'\x00' * 64)
            return True, ''

        with patch.object(ModelService, 'download_from_minio', side_effect=fake_download):
            response = self.client.get(f'/model/{model_id}/download')

        self.assertEqual(response.status_code, 200)
        disposition = response.headers.get('Content-Disposition', '')
        self.assertIn('.rknn', disposition)

    def test_list_and_detail_expose_rknn_path(self):
        rknn_url = '/api/v1/buckets/models/objects/download?prefix=rknn/listed.rknn'
        with self.app.app_context():
            model = Model(name='rknn-listed', version='1.0.0', rknn_model_path=rknn_url)
            db.session.add(model)
            db.session.commit()
            model_id = model.id

        list_payload = self.client.get('/model/list?has_weights=true').get_json()
        self.assertEqual(list_payload['code'], 0)
        self.assertEqual(list_payload['total'], 1)
        self.assertEqual(list_payload['data'][0]['rknn_model_path'], rknn_url)

        detail_payload = self.client.get(f'/model/{model_id}').get_json()
        self.assertEqual(detail_payload['code'], 0)
        self.assertEqual(detail_payload['data']['rknn_model_path'], rknn_url)


    def test_upload_sunrise5_bin_saves_to_model_path_and_bin_object(self):
        with patch.object(ModelService, 'upload_to_minio', return_value=(True, '')) as upload, \
                patch('app.blueprints.model.download_default_model_image', return_value=False):
            response = self._upload(
                b'\x00' * 8 + b'\x08\x01\x10\x01' + b'\x00' * 56,
                'yolov8-x5.bin',
                name='sunrise5-detector',
                classNames='["person","car"]',
            )

        self.assertEqual(response.status_code, 200, response.get_json())
        payload = response.get_json()['data']
        self.assertEqual(payload['model_format'], 'bin')
        self.assertEqual(payload['detection_method'], 'sunrise5_bpu_header')
        self.assertEqual(payload['class_names'], ['person', 'car'])
        self.assertTrue(upload.call_args.args[1].startswith('bin/'))
        self.assertTrue(upload.call_args.args[1].endswith('.bin'))
        with self.app.app_context():
            model = Model.query.filter_by(name='sunrise5-detector').one()
            self.assertEqual(model.model_path, payload['url'])
            self.assertIsNone(model.onnx_model_path)
            self.assertIsNone(model.rknn_model_path)
            self.assertIsNone(model.tensorrt_model_path)

    def test_upload_sunrise5_bin_accepts_class_file_and_defers_labels_for_create(self):
        with patch.object(ModelService, 'upload_to_minio', return_value=(True, '')), \
                patch('app.blueprints.model.download_default_model_image', return_value=False):
            response = self.client.post(
                '/model/upload',
                data={
                    'file': (io.BytesIO(b'\x08\x01\x10\x01' + b'\x00' * 64), 'x5.bin'),
                    'classesFile': (io.BytesIO(b'person\ncar\n\n'), 'classes.txt'),
                    'save_to_db': 'true',
                    'name': 'sunrise5-labels-file',
                },
                content_type='multipart/form-data',
            )
            self.assertEqual(response.status_code, 200, response.get_json())
            self.assertEqual(response.get_json()['data']['class_names'], ['person', 'car'])

            deferred = self._upload(
                b'\x08\x01\x10\x01' + b'\x00' * 64,
                'x5-deferred.bin',
                save_to_db='false',
            )
            self.assertEqual(deferred.status_code, 200, deferred.get_json())
            self.assertEqual(deferred.get_json()['data']['class_names'], [])

    def test_upload_sunrise5_bin_requires_labels_before_uploading(self):
        with patch.object(ModelService, 'upload_to_minio', return_value=(True, '')) as upload:
            response = self._upload(
                b'\x08\x01\x10\x01' + b'\x00' * 64,
                'yolov8-x5.bin',
                name='sunrise5-no-labels',
            )

        self.assertEqual(response.status_code, 400)
        self.assertIn('类别文件', response.get_json()['msg'])
        upload.assert_not_called()
        with self.app.app_context():
            self.assertEqual(Model.query.count(), 0)

    def test_upload_sunrise5_bin_rejects_invalid_header_without_uploading(self):
        with patch.object(ModelService, 'upload_to_minio', return_value=(True, '')) as upload:
            response = self._upload(
                b'NOT_BPU_HEADER' + b'\x00' * 64,
                'fake.bin',
                name='sunrise5-invalid',
                classNames='["person"]',
            )

        self.assertEqual(response.status_code, 400)
        self.assertIn('08 01 10 01', response.get_json()['msg'])
        upload.assert_not_called()
        with self.app.app_context():
            self.assertEqual(Model.query.count(), 0)

    def test_create_and_update_sunrise5_bin_require_labels_and_normalize_prefix(self):
        missing = self.client.post('/model/create', json={
            'name': 'sunrise5-create-missing',
            'version': '1.0.0',
            'filePath': 'bin/created.bin',
        })
        self.assertEqual(missing.status_code, 400)
        self.assertIn('类别文件', missing.get_json()['msg'])

        created = self.client.post('/model/create', json={
            'name': 'sunrise5-created',
            'version': '1.0.0',
            'filePath': 'bin/created.bin',
            'classNames': ['person', 'car'],
        })
        self.assertEqual(created.status_code, 200, created.get_json())
        self.assertEqual(created.get_json()['data']['filePath'], 'models/bin/created.bin')
        with self.app.app_context():
            model = Model.query.filter_by(name='sunrise5-created').one()
            model_id = model.id
            self.assertEqual(model.model_path, 'models/bin/created.bin')
            self.assertIsNone(model.rknn_model_path)

        pt_update = self.client.put(f'/model/{model_id}/update', json={
            'filePath': '/api/v1/buckets/models/objects/download?prefix=yolo/best.pt',
            'classNames': [],
        })
        self.assertEqual(pt_update.status_code, 200, pt_update.get_json())

        missing_update = self.client.put(f'/model/{model_id}/update', json={
            'filePath': 'bin/updated.bin',
            'classNames': [],
        })
        self.assertEqual(missing_update.status_code, 400)
        self.assertIn('类别文件', missing_update.get_json()['msg'])

        updated = self.client.put(f'/model/{model_id}/update', json={
            'filePath': 'bin/updated.bin',
            'classNames': ['dog'],
        })
        self.assertEqual(updated.status_code, 200, updated.get_json())
        with self.app.app_context():
            model = db.session.get(Model, model_id)
            self.assertEqual(model.model_path, 'models/bin/updated.bin')
            self.assertEqual(model.class_names, '["dog"]')


if __name__ == '__main__':
    unittest.main()
