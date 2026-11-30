"""推理任务进度迁移与历史文件清理测试。"""
import os
import sys
import tempfile
import types
import unittest
from unittest.mock import patch

from flask import Flask
from sqlalchemy import create_engine, inspect, text

from db_models import InferenceTask, db, ensure_inference_task_progress_columns
from app.services.minio_service import ModelService

# 历史清理逻辑本身不依赖推理框架；测试环境无需安装 torch/ultralytics。
fake_inference_service = types.ModuleType('app.services.inference_service')
fake_inference_service.InferenceCancelled = type('InferenceCancelled', (Exception,), {})


class _FakeInferenceService:
    @staticmethod
    def stop_rtsp_inference(**_kwargs):
        return None


fake_inference_service.InferenceService = _FakeInferenceService
with patch.dict(sys.modules, {'app.services.inference_service': fake_inference_service}):
    from app.blueprints.inference import delete_inference_tasks, inference_task_bp
sys.modules.pop('app.blueprints.inference', None)


class TestInferenceTaskProgressMigration(unittest.TestCase):
    def test_existing_table_gets_nullable_progress_columns(self):
        engine = create_engine('sqlite://')
        with engine.begin() as conn:
            conn.execute(text(
                'CREATE TABLE inference_task ('
                'id INTEGER PRIMARY KEY, processed_frames INTEGER)'
            ))

        ensure_inference_task_progress_columns(engine)

        columns = {column['name'] for column in inspect(engine).get_columns('inference_task')}
        self.assertTrue({'total_frames', 'progress_stage', 'client_token'} <= columns)


class TestInferenceTaskFileCleanup(unittest.TestCase):
    def setUp(self):
        self.app = Flask(__name__)
        self.app.config.update(
            SQLALCHEMY_DATABASE_URI='sqlite://',
            SQLALCHEMY_TRACK_MODIFICATIONS=False,
        )
        db.init_app(self.app)
        self.app.register_blueprint(inference_task_bp, url_prefix='/model/inference_task')
        self.ctx = self.app.app_context()
        self.ctx.push()
        self.addCleanup(self.ctx.pop)
        InferenceTask.__table__.create(db.engine)

    def _task(self, input_source, output_path=None):
        task = InferenceTask(
            inference_type='image',
            input_source=input_source,
            output_path=output_path,
            status='COMPLETED',
        )
        db.session.add(task)
        db.session.commit()
        return task

    def test_single_delete_preserves_shared_input(self):
        shared = '/api/v1/buckets/inference-inputs/objects/download?prefix=inputs/shared.jpg'
        output = '/api/v1/buckets/inference-results/objects/download?prefix=images/result.jpg'
        first = self._task(shared, output)
        second = self._task(shared)

        with patch.object(ModelService, 'delete_from_minio', return_value=True) as delete:
            delete_inference_tasks([first])
            db.session.commit()

        delete.assert_called_once_with('inference-results', 'images/result.jpg')
        self.assertIsNotNone(db.session.get(InferenceTask, second.id))

    def test_batch_delete_removes_each_unreferenced_file_once(self):
        shared = '/api/v1/buckets/inference-inputs/objects/download?prefix=inputs/shared.mp4'
        first = self._task(shared)
        second = self._task(shared)

        with patch.object(ModelService, 'delete_from_minio', return_value=True) as delete:
            deleted = delete_inference_tasks([first, second])
            db.session.commit()

        self.assertEqual(deleted, 2)
        delete.assert_called_once_with('inference-inputs', 'inputs/shared.mp4')
        self.assertEqual(InferenceTask.query.count(), 0)

    def test_mini_storage_delete_removes_local_object(self):
        with tempfile.TemporaryDirectory() as root:
            path = os.path.join(root, 'inference-results', 'images', 'result.jpg')
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, 'wb') as handle:
                handle.write(b'result')

            with patch.dict(os.environ, {
                'EASYAIOT_DEPLOY_PROFILE': 'mini',
                'MINIO_ENABLED': 'false',
                'LOCAL_STORAGE_ROOT': root,
            }, clear=False):
                self.assertTrue(ModelService.delete_from_minio(
                    'inference-results', 'images/result.jpg'
                ))

            self.assertFalse(os.path.exists(path))

    def test_cancel_by_client_token_marks_task_stopped(self):
        task = InferenceTask(
            inference_type='video',
            input_source='/api/v1/buckets/inference-inputs/objects/download?prefix=inputs/demo.mp4',
            status='PROCESSING',
            progress_stage='inferring',
            processed_frames=12,
            total_frames=100,
            client_token='client-token-1234',
        )
        db.session.add(task)
        db.session.commit()

        response = self.app.test_client().post(
            '/model/inference_task/cancel',
            json={'client_token': 'client-token-1234'},
        )

        self.assertEqual(response.status_code, 200)
        db.session.expire_all()
        stopped = db.session.get(InferenceTask, task.id)
        self.assertEqual(stopped.status, 'STOPPED')
        self.assertEqual(stopped.progress_stage, 'stopped')
        self.assertIsNotNone(stopped.end_time)

        listing = self.app.test_client().get(
            '/model/inference_task/list?client_token=client-token-1234'
        ).get_json()
        self.assertEqual(listing['data'][0]['processed_frames'], 12)
        self.assertEqual(listing['data'][0]['total_frames'], 100)
        self.assertEqual(listing['data'][0]['progress_stage'], 'stopped')


if __name__ == '__main__':
    unittest.main()
