"""Device snap/record space backfill regression tests."""

import os
from pathlib import Path
import unittest
from unittest.mock import patch

from flask import Flask, has_app_context

from app.services import device_space_backfill
from app.services.record_space_service import create_record_space_for_device
from app.services.snap_space_service import create_snap_space_for_device
from models import Device, RecordSpace, SnapSpace, db


class DeviceSpaceBackfillTest(unittest.TestCase):
    def setUp(self):
        self.app = Flask(__name__)
        self.app.config.update(
            SQLALCHEMY_DATABASE_URI='sqlite://',
            SQLALCHEMY_TRACK_MODIFICATIONS=False,
            MINIO_ENDPOINT='unreachable.invalid:9000',
            MINIO_ACCESS_KEY='test',
            MINIO_SECRET_KEY='test',
            MINIO_SECURE=False,
        )
        db.init_app(self.app)
        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    @staticmethod
    def _device(device_id):
        return Device(
            id=device_id,
            name=f'camera-{device_id}',
            source=f'rtsp://127.0.0.1/{device_id}',
            rtmp_stream=f'rtmp://127.0.0.1/live/{device_id}',
            http_stream=f'http://127.0.0.1/live/{device_id}.flv',
            manufacturer='test',
            model='test',
        )

    def test_backfill_repairs_only_missing_rows_and_is_idempotent(self):
        with self.app.app_context(), patch.dict(
            os.environ, {'MINIO_ENABLED': 'false'}, clear=False
        ):
            first = self._device('dev-1')
            second = self._device('dev-2')
            db.session.add_all([first, second])
            db.session.commit()
            create_snap_space_for_device(second.id, second.name)

            self.assertEqual(
                device_space_backfill.find_device_ids_missing_spaces(),
                ['dev-1', 'dev-2'],
            )
            stats = device_space_backfill.backfill_missing_device_spaces()

            self.assertEqual(stats['missing_devices'], 2)
            self.assertEqual(stats['snap_created'], 1)
            self.assertEqual(stats['record_created'], 2)
            self.assertEqual(stats['failed_devices'], 0)
            self.assertEqual(SnapSpace.query.count(), 2)
            self.assertEqual(RecordSpace.query.count(), 2)

            second_run = device_space_backfill.backfill_missing_device_spaces()
            self.assertEqual(second_run['missing_devices'], 0)
            self.assertEqual(SnapSpace.query.count(), 2)
            self.assertEqual(RecordSpace.query.count(), 2)

    def test_minio_failure_keeps_database_space_rows(self):
        with self.app.app_context(), patch.dict(
            os.environ, {'MINIO_ENABLED': 'true'}, clear=False
        ):
            device = self._device('dev-minio-down')
            db.session.add(device)
            db.session.commit()

            with patch(
                'app.services.snap_space_service.get_minio_client',
                side_effect=OSError('storage unavailable'),
            ), patch(
                'app.services.record_space_service.get_minio_client',
                side_effect=OSError('storage unavailable'),
            ):
                create_snap_space_for_device(device.id, device.name)
                create_record_space_for_device(device.id, device.name)

            self.assertIsNotNone(SnapSpace.query.filter_by(device_id=device.id).first())
            self.assertIsNotNone(RecordSpace.query.filter_by(device_id=device.id).first())

    def test_disable_switch_skips_automatic_backfill(self):
        with self.app.app_context(), patch.dict(
            os.environ, {'DEVICE_SPACES_BACKFILL': 'off', 'MINIO_ENABLED': 'false'}, clear=False
        ):
            db.session.add(self._device('dev-disabled'))
            db.session.commit()

            stats = device_space_backfill.backfill_missing_device_spaces()

            self.assertFalse(stats['enabled'])
            self.assertEqual(SnapSpace.query.count(), 0)
            self.assertEqual(RecordSpace.query.count(), 0)

    def test_list_trigger_only_runs_for_unfiltered_root(self):
        expected = {'enabled': True, 'missing_devices': 0}
        with patch.object(
            device_space_backfill,
            'backfill_missing_device_spaces',
            return_value=expected,
        ) as backfill:
            self.assertEqual(
                device_space_backfill.maybe_backfill_device_spaces_sync(
                    parent_key='root', search=None
                ),
                expected,
            )
            backfill.assert_called_once_with()

            device_space_backfill.maybe_backfill_device_spaces_sync(
                parent_key='device:1', search=None
            )
            device_space_backfill.maybe_backfill_device_spaces_sync(
                parent_key='root', search='camera'
            )
            backfill.assert_called_once_with()

    def test_startup_schedule_runs_backfill_inside_app_context(self):
        app_context_seen = []

        def fake_backfill():
            app_context_seen.append(has_app_context())
            return {'enabled': True, 'missing_devices': 0}

        with patch.dict(
            os.environ, {'DEVICE_SPACES_BACKFILL': 'true'}, clear=False
        ), patch.object(
            device_space_backfill,
            'backfill_missing_device_spaces',
            side_effect=fake_backfill,
        ) as backfill:
            thread = device_space_backfill.schedule_startup_device_spaces_backfill(
                self.app, delay_seconds=0
            )
            thread.join(timeout=2)

        self.assertFalse(thread.is_alive())
        backfill.assert_called_once_with()
        self.assertEqual(app_context_seen, [True])

    def test_camera_read_paths_do_not_ensure_spaces(self):
        service_source = (
            Path(__file__).resolve().parent / 'app' / 'services' / 'camera_service.py'
        ).read_text(encoding='utf-8')
        for function_name in ('get_camera_info', 'get_camera_list', 'get_device_list'):
            start = service_source.index(f'def {function_name}(')
            next_function = service_source.find('\ndef ', start + 1)
            body = service_source[start:next_function if next_function != -1 else None]
            self.assertNotIn('ensure_device_spaces(', body)

        blueprint_source = (
            Path(__file__).resolve().parent / 'app' / 'blueprints' / 'camera.py'
        ).read_text(encoding='utf-8')
        self.assertNotIn(
            '确保当前页的设备都有对应的抓拍空间和录像空间',
            blueprint_source,
        )


class SpaceListBackfillHookTest(unittest.TestCase):
    def test_snap_and_record_lists_trigger_root_backfill(self):
        blueprint_dir = Path(__file__).resolve().parent / 'app' / 'blueprints'
        expected_call = (
            'maybe_backfill_device_spaces_sync(parent_key=parent_key, search=search)'
        )
        for filename in ('snap.py', 'record.py'):
            source = (blueprint_dir / filename).read_text(encoding='utf-8')
            self.assertIn(expected_call, source)

if __name__ == '__main__':
    unittest.main()
