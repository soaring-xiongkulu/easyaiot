"""回归中心算法任务 API 与节点运行时编排的联动。"""
import json
import os
import sys
import unittest
from types import ModuleType, SimpleNamespace
from unittest.mock import patch

from flask import Flask

from app.blueprints.algorithm_task import algorithm_task_bp
from app.services import runtime_config_service as config
from app.services import runtime_placement_service as placement
from models import AlgorithmTask, Device, db


class RuntimePlacementApiTest(unittest.TestCase):
    def setUp(self):
        self.app = Flask(__name__)
        self.app.config.update(SQLALCHEMY_DATABASE_URI='sqlite://', TESTING=True)
        db.init_app(self.app)
        self.app.register_blueprint(algorithm_task_bp, url_prefix='/video/algorithm')
        self.context = self.app.app_context()
        self.context.push()
        self.addCleanup(self.context.pop)
        db.create_all()
        self.addCleanup(self.close_database)
        shard_config = patch.dict(os.environ, {
            'ALGORITHM_DEVICE_LEVEL_SCHEDULE': 'true',
            'ALGORITHM_DEVICES_PER_SHARD': '1',
        })
        shard_config.start()
        self.addCleanup(shard_config.stop)
        for camera_id in ('cam-a', 'cam-b'):
            db.session.add(Device(
                id=camera_id, name=camera_id,
                source=f'rtsp://192.0.2.20/{camera_id}',
                rtmp_stream=f'rtmp://192.0.2.20/live/{camera_id}',
                ai_rtmp_stream=f'rtmp://192.0.2.20/ai/{camera_id}',
                http_stream=f'http://192.0.2.20/live/{camera_id}.flv',
                manufacturer='test', model='test',
            ))
        db.session.commit()
        self.client = self.app.test_client()
        self.model_record = {'name': '吸烟模型', 'version': '1.0.0', 'model_path': 'models/smoking.pt'}
        self.mock_patch('requests.get', return_value=SimpleNamespace(
            status_code=200, json=lambda: {'code': 0, 'data': self.model_record},
        ))
        self.mock_patch('requests.post', side_effect=AssertionError('unexpected outbound HTTP request'))
        self.probe = self.mock_patch(
            'app.utils.node_client.check_runtime_cpp_ready', side_effect=self.runtime_probe,
        )
        self.allocation = self.mock_patch(
            'app.utils.node_client.allocate_node', return_value={'nodeId': 8, 'host': '192.0.2.8'},
        )
        self.workload = self.mock_patch('app.utils.node_client.deploy_workload', return_value={'pid': 2233})
        self.mock_patch('app.utils.node_client.is_remote_deploy_enabled', return_value=True)
        self.mock_patch('app.utils.node_client.release_workload')
        self.mock_patch('app.utils.node_client.stop_workload')
        self.mock_patch('app.services.algorithm_task_launcher_service._resolve_control_plane_host', return_value='192.0.2.1')
        self.mock_patch('app.services.algorithm_task_launcher_service._start_post_process_cluster', return_value=(True, ''))
        self.mock_patch('app.services.algorithm_task_launcher_service._push_post_template')
        self.mock_patch('app.services.algorithm_task_service._serialize_matching_business_tags', return_value=None)
        for module_name, method in (
            ('gb28181_sync_service', 'backfill_gb28181_ai_stream_urls'),
            ('stream_forward_service', 'refresh_stream_forward_rtsp_for_devices'),
        ):
            module = ModuleType(f'app.services.{module_name}')
            setattr(module, method, lambda *args: None)
            original = sys.modules.get(module.__name__)
            if original is None:
                self.addCleanup(sys.modules.pop, module.__name__, None)
            else:
                self.addCleanup(sys.modules.__setitem__, module.__name__, original)
            sys.modules[module.__name__] = module

    def close_database(self):
        db.session.remove()
        db.drop_all()
        db.engine.dispose()

    def mock_patch(self, name, **options):
        patched = patch(name, **options)
        self.addCleanup(patched.stop)
        return patched.start()

    def runtime_probe(self, node_id, target='generic', model_ids=()):
        models = {}
        if target == 'rk3588' and 8 in model_ids:
            models['8'] = {'weight': '/opt/easyaiot/VIDEO/data/models/8/model.rknn',
                           'labels': '/opt/easyaiot/VIDEO/data/models/8/model.names'}
        return {
            'runtimeTarget': target, 'runtimeReady': True, 'modelCacheChecked': True,
            'runtimePath': config.remote_runtime_bin(target), 'version': '1.2.3', 'models': models,
        }

    def create_task(self, target, devices=('cam-a',), **overrides):
        return self.client.post('/video/algorithm/task', json={
            'task_name': f'task-{target}', 'task_type': 'realtime', 'executor': 'cpp',
            'runtime_target': target, 'schedule_policy': 'node', 'target_node_id': 8,
            'device_ids': devices, 'model_ids': [8], **overrides,
        })

    def test_legacy_cache_round_trip_keeps_pinned_node_and_starts(self):
        created = self.create_task('rk3588')
        self.assertEqual(created.status_code, 200, created.get_json())
        task_id = created.get_json()['data']['id']
        detail_path = f'/video/algorithm/task/{task_id}'
        edit = self.client.put(detail_path, json={
            'task_name': '改名后的历史任务', 'schedule_policy': 'node', 'target_node_id': 8,
            'runtime_target': 'rk3588', 'model_ids': [8],
        })
        self.assertEqual(edit.status_code, 200, edit.get_json())
        status = self.client.get('/video/algorithm/runtime/info', query_string={
            'runtime_target': 'rk3588', 'schedule_policy': 'node', 'target_node_id': 8, 'model_ids': '8',
        }).get_json()['data']
        self.assertEqual((status['nodeId'], status['models']['8'], status['ready']), (8, 'cached', True))

        started = self.client.post(f'{detail_path}/start')
        self.assertEqual(started.status_code, 200, started.get_json())
        data = started.get_json()['data']
        self.assertEqual((data['runtime_target'], data['schedule_policy'], data['target_node_id'], data['node_id']),
                         ('rk3588', 'node', 8, 8))
        payload = self.workload.call_args.kwargs
        self.assertEqual(payload['node_id'], 8)
        self.assertNotIn('RUNTIME_MODEL_ARTIFACTS', payload['env'])
        self.assertIn('model_path=/opt/easyaiot/VIDEO/data/models/8/model.rknn', payload['files'][0]['content'])

    def test_registered_weights_are_sent_to_pinned_node_for_all_chip_families(self):
        for target, profile in placement.HARDWARE_MODELS.items():
            with self.subTest(target=target):
                self.workload.reset_mock()
                suffix = profile.suffixes[-1]
                self.model_record = {'name': '测试模型', 'class_names': ['smoking'],
                                     profile.fields[0]: f'models/registered{suffix}'}
                self.probe.side_effect = lambda node_id, target='generic', model_ids=(): {
                    **self.runtime_probe(node_id, target, model_ids), 'models': {},
                }
                created = self.create_task(target, devices=('cam-a', 'cam-b'))
                self.assertEqual(created.status_code, 200, created.get_json())
                task_id = created.get_json()['data']['id']
                started = self.client.post(f'/video/algorithm/task/{task_id}/start')
                self.assertEqual(started.status_code, 200, started.get_json())
                self.assertEqual(self.workload.call_count, 2)
                for call in self.workload.call_args_list:
                    payload = call.kwargs
                    artifact, = json.loads(payload['env']['RUNTIME_MODEL_ARTIFACTS'])
                    self.assertEqual(payload['node_id'], 8)
                    self.assertEqual(payload['env']['EASYAIOT_RUNTIME_TARGET'], target)
                    self.assertEqual(artifact['objects'], [['models', f'registered{suffix}']])
                    self.assertIn(f'model_path={artifact["path"]}', payload['files'][0]['content'])
                    self.assertIn(config.runtime_module_name(target), ' '.join(payload['command']))

    def test_shard_probe_failure_reports_target_and_keeps_task_stopped(self):
        created = self.create_task('rk3588', devices=('cam-a', 'cam-b'))
        self.assertEqual(created.status_code, 200, created.get_json())
        task_id = created.get_json()['data']['id']
        self.probe.side_effect = None
        self.probe.return_value = {'runtimeTarget': 'rk3588', 'success': True, 'runtimeReady': False}
        response = self.client.post(f'/video/algorithm/task/{task_id}/start')
        self.assertEqual(response.status_code, 400, response.get_json())
        self.assertIn('RUNTIME-RK3588 未就绪', response.get_json()['msg'])
        task = db.session.get(AlgorithmTask, task_id)
        self.assertFalse(task.is_enabled)
        self.assertEqual(task.target_node_id, 8)
        self.assertEqual(task.run_status, 'stopped')
        self.workload.assert_not_called()


if __name__ == '__main__':
    unittest.main()
