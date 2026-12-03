"""Regression tests for desktop preview timeout fixes."""

import os
from pathlib import Path
import unittest
from unittest.mock import patch

from flask import Flask

from app.utils import video_env
from app.utils.minio_client_factory import create_minio_client


VIDEO_ROOT = Path(__file__).resolve().parent


class VideoEnvironmentPreservationTest(unittest.TestCase):
    def test_launcher_minio_endpoint_survives_env_file_load(self):
        def fake_load_video_env(*, override):
            self.assertFalse(override)
            os.environ['MINIO_ENDPOINT'] = 'localhost:9000'
            return '/tmp/.env.docker'

        with patch.dict(
            os.environ,
            {'MINIO_ENDPOINT': 'rustfs-server:9000'},
            clear=True,
        ), patch.object(
            video_env,
            'load_video_env',
            side_effect=fake_load_video_env,
        ):
            loaded = video_env.load_video_env_preserving_launcher()

            self.assertEqual(loaded, '/tmp/.env.docker')
            self.assertEqual(os.environ['MINIO_ENDPOINT'], 'rustfs-server:9000')

    def test_main_process_uses_preserving_loader_outside_prod(self):
        source = (VIDEO_ROOT / 'run.py').read_text(encoding='utf-8')
        self.assertIn('loaded = load_video_env_preserving_launcher()', source)
        self.assertIn("is_prod = env_name.strip().lower() == 'prod'", source)
        self.assertIn("MINIO_ENDPOINT: {os.environ.get('MINIO_ENDPOINT'", source)


class MinioClientFactoryTest(unittest.TestCase):
    def test_factory_sets_bounded_timeouts_and_disables_retries(self):
        app = Flask(__name__)
        app.config.update(
            MINIO_ENDPOINT='rustfs-server:9000',
            MINIO_ACCESS_KEY='test-access',
            MINIO_SECRET_KEY='test-secret',
            MINIO_SECURE=False,
        )

        with app.app_context(), patch.dict(
            os.environ,
            {
                'MINIO_CONNECT_TIMEOUT_SECONDS': '2.5',
                'MINIO_READ_TIMEOUT_SECONDS': '4.5',
            },
            clear=False,
        ), patch('app.utils.minio_client_factory.Minio') as minio:
            create_minio_client()

        args, kwargs = minio.call_args
        self.assertEqual(args, ('rustfs-server:9000',))
        self.assertFalse(kwargs['secure'])
        pool_options = kwargs['http_client'].connection_pool_kw
        self.assertEqual(pool_options['timeout'].connect_timeout, 2.5)
        self.assertEqual(pool_options['timeout'].read_timeout, 4.5)
        self.assertEqual(pool_options['retries'].total, 0)


class DesktopInstallerConfigurationTest(unittest.TestCase):
    def test_desktop_compose_uses_rustfs_network_name(self):
        compose = (VIDEO_ROOT / 'docker-compose.desktop.yaml').read_text(
            encoding='utf-8'
        )
        self.assertIn('MINIO_ENDPOINT=rustfs-server:9000', compose)
        self.assertNotIn('MINIO_ENDPOINT=localhost:9000', compose)

    def test_linux_desktop_branch_uses_rustfs_network_name(self):
        source = (VIDEO_ROOT / 'install_linux.sh').read_text(encoding='utf-8')
        desktop_branch = source[source.index('create_env_file()'):]
        self.assertIn(
            '_set_env_docker_kv .env.docker MINIO_ENDPOINT "rustfs-server:9000"',
            desktop_branch,
        )


if __name__ == '__main__':
    unittest.main()
