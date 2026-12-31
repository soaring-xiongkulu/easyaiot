"""芯片算法运行时选择（generic / RK3568 / RK3576 / RK3588 / BM1688 / NVIDIA）回归测试。"""
import configparser
import itertools
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from app.services import runtime_config_service as rcs


VIDEO_DIR = Path(__file__).resolve().parent
REPO_ROOT = VIDEO_DIR.parent


def _runtime_repo_file(module: str, relative: str) -> Path | None:
    candidate = REPO_ROOT / module / relative
    return candidate if candidate.is_file() else None


def _write_executable(path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text('#!/bin/sh\nexit 0\n', encoding='utf-8')
    path.chmod(0o755)
    return path


class RuntimeTargetParsingTest(unittest.TestCase):
    def test_parse_supported_targets_and_aliases(self):
        self.assertEqual(rcs.parse_runtime_target('auto'), 'auto')
        self.assertEqual(rcs.parse_runtime_target(''), 'auto')
        self.assertEqual(rcs.parse_runtime_target('rk3588'), 'rk3588')
        self.assertEqual(rcs.parse_runtime_target('RKnN-RK3588'), 'rk3588')
        self.assertEqual(rcs.parse_runtime_target('runtime-rk3588'), 'rk3588')
        self.assertEqual(rcs.parse_runtime_target('SOPHON-BM1684'), 'bm1684')
        with self.assertRaises(ValueError):
            rcs.parse_runtime_target('bm1684x')
        self.assertEqual(rcs.parse_runtime_target('bm1688'), 'bm1688')
        self.assertEqual(rcs.parse_runtime_target('SOPHON-BM1688'), 'bm1688')
        self.assertEqual(rcs.parse_runtime_target('runtime-nvidia'), 'nvidia')
        self.assertEqual(rcs.parse_runtime_target('TensorRT'), 'nvidia')
        self.assertEqual(rcs.parse_runtime_target('generic'), 'generic')
        self.assertEqual(rcs.parse_runtime_target('onnx'), 'generic')
        self.assertEqual(rcs.parse_runtime_target('amd'), 'amd')
        self.assertEqual(rcs.parse_runtime_target('runtime-amd'), 'amd')
        self.assertEqual(rcs.parse_runtime_target('amd-gpu'), 'amd')
        self.assertEqual(rcs.parse_runtime_target('ROCm'), 'amd')
        self.assertEqual(rcs.parse_runtime_target('migraphx'), 'amd')
        self.assertEqual(rcs.parse_runtime_target('amd-npu'), 'amd-npu')
        self.assertEqual(rcs.parse_runtime_target('runtime-amd-npu'), 'amd-npu')
        self.assertEqual(rcs.parse_runtime_target('RyzenAI'), 'amd-npu')
        self.assertEqual(rcs.parse_runtime_target('vitisai'), 'amd-npu')
        self.assertEqual(rcs.parse_runtime_target('hi3519dv500'), 'hi3519dv500')
        self.assertEqual(rcs.parse_runtime_target('HI3519DV500'), 'hi3519dv500')
        self.assertEqual(rcs.parse_runtime_target('runtime-hi3519dv500'), 'hi3519dv500')
        self.assertEqual(rcs.parse_runtime_target('hisi-hi3519dv500'), 'hi3519dv500')
        self.assertEqual(rcs.parse_runtime_target('hi3516dv500'), 'hi3516dv500')
        self.assertEqual(rcs.parse_runtime_target('hi3516'), 'hi3516dv500')
        self.assertEqual(rcs.parse_runtime_target('hisilicon-hi3516dv500'), 'hi3516dv500')
        for alias in ('sunrise5', 'runtime-sunrise5', 'rdk-x5', 'rdkx5', 'rdk_x5', 'sunrise-5', 'd-robotics-x5'):
            self.assertEqual(rcs.parse_runtime_target(alias), 'sunrise5')

    def test_parse_unknown_target_fails_loudly(self):
        with self.assertRaises(ValueError):
            rcs.parse_runtime_target('nvidia-orin')

    def test_normalize_is_lenient_for_legacy_db_values(self):
        self.assertEqual(rcs.normalize_runtime_target('nvidia-orin'), 'auto')
        self.assertEqual(rcs.normalize_runtime_target(None), 'auto')

    def test_module_and_env_keys_are_target_specific(self):
        self.assertEqual(rcs.runtime_module_name('rk3588'), 'RUNTIME-RK3588')
        self.assertEqual(rcs.runtime_module_name('bm1684'), 'RUNTIME-BM1684')
        self.assertEqual(rcs.runtime_bin_env_key('bm1684'), 'RUNTIME_BM1684_BIN')
        self.assertEqual(rcs.runtime_module_name('bm1688'), 'RUNTIME-BM1688')
        self.assertEqual(rcs.runtime_module_name('nvidia'), 'RUNTIME-NVIDIA')
        self.assertEqual(rcs.runtime_module_name('generic'), 'RUNTIME')
        self.assertEqual(rcs.runtime_bin_env_key('rk3588'), 'RUNTIME_RK3588_BIN')
        self.assertEqual(rcs.runtime_bin_env_key('bm1688'), 'RUNTIME_BM1688_BIN')
        self.assertEqual(rcs.runtime_bin_env_key('nvidia'), 'RUNTIME_NVIDIA_BIN')
        self.assertEqual(rcs.runtime_module_name('amd'), 'RUNTIME-AMD-GPU')
        self.assertEqual(rcs.runtime_module_name('amd-npu'), 'RUNTIME-AMD-NPU')
        self.assertEqual(rcs.runtime_bin_env_key('amd'), 'RUNTIME_AMD_BIN')
        self.assertEqual(rcs.runtime_bin_env_key('amd-npu'), 'RUNTIME_AMD_NPU_BIN')
        self.assertEqual(rcs.runtime_bin_env_key('generic'), 'RUNTIME_BIN')
        for target, prefix, module in (
            ('hi3519dv500', 'RUNTIME_HI3519DV500', 'RUNTIME-HI3519DV500'),
            ('hi3516dv500', 'RUNTIME_HI3516DV500', 'RUNTIME-HI3516DV500'),
        ):
            self.assertEqual(rcs.runtime_module_name(target), module)
            self.assertEqual(rcs.runtime_bin_env_key(target), f'{prefix}_BIN')
        self.assertEqual(rcs.runtime_module_name('sunrise5'), 'RUNTIME-SUNRISE5')
        self.assertEqual(rcs.runtime_bin_env_key('sunrise5'), 'RUNTIME_SUNRISE5_BIN')


class RuntimeTargetResolutionTest(unittest.TestCase):
    def test_explicit_task_target_wins_over_host(self):
        task = SimpleNamespace(runtime_target='rk3588')
        with patch.object(rcs, '_host_is_rk3588', return_value=False):
            self.assertEqual(rcs.resolve_runtime_target(task), 'rk3588')

    def test_requested_target_wins_over_task_and_env(self):
        task = SimpleNamespace(runtime_target='rk3588')
        with patch.dict(os.environ, {'EASYAIOT_RUNTIME_TARGET': 'rk3588'}, clear=True):
            self.assertEqual(rcs.resolve_runtime_target(task, 'generic'), 'generic')

    def test_auto_uses_env_target_before_chip_detection(self):
        with patch.dict(os.environ, {'EASYAIOT_RUNTIME_TARGET': 'rk3588'}, clear=True), patch.object(
            rcs, '_host_is_rk3588', return_value=False
        ):
            self.assertEqual(rcs.resolve_runtime_target(None, 'auto'), 'rk3588')

    def test_auto_detects_rk3588_from_device_tree(self):
        with tempfile.NamedTemporaryFile('w', delete=False) as fh:
            fh.write('rockchip,rk3588-evb7-v11\0rockchip,rk3588\0')
            probe_path = fh.name
        try:
            with patch.dict(os.environ, {}, clear=True), patch.object(
                rcs, '_HOST_CHIP_PROBE_PATHS', (probe_path,)
            ):
                self.assertTrue(rcs._host_is_rk3588())
                self.assertEqual(rcs.resolve_runtime_target(None, 'auto'), 'rk3588')
        finally:
            os.unlink(probe_path)

    def test_auto_detects_bm1688_from_device_tree(self):
        with tempfile.NamedTemporaryFile('w', delete=False) as fh:
            fh.write('sophgo,bm1688\0sophon,cv186ah\0')
            probe_path = fh.name
        try:
            with patch.dict(os.environ, {}, clear=True), patch.object(
                rcs, '_HOST_CHIP_PROBE_PATHS', (probe_path,)
            ):
                self.assertTrue(rcs._host_is_bm1688())
                self.assertEqual(rcs.resolve_runtime_target(None, 'auto'), 'bm1688')
        finally:
            os.unlink(probe_path)

    def test_device_tree_detects_bm1684_but_not_bm1684x(self):
        with tempfile.TemporaryDirectory() as tmp:
            probe = Path(tmp) / 'compatible'
            with patch.object(rcs, '_HOST_CHIP_PROBE_PATHS', (str(probe),)), patch.dict(
                os.environ, {}, clear=True
            ):
                probe.write_bytes(b'bitmain,bm1684x\0')
                self.assertFalse(rcs._host_is_bm1684())
                probe.write_bytes(b'bitmain,bm1684\0')
                self.assertEqual(rcs.resolve_runtime_target(requested='auto'), 'bm1684')

    def test_pinned_placement_supports_every_chip(self):
        for target in rcs.HARDWARE_RUNTIME_TARGETS:
            with self.subTest(target=target):
                task = SimpleNamespace(runtime_target=target, task_type='realtime', schedule_policy='node')
                self.assertEqual(rcs.resolve_remote_runtime_target(task), target)
                task.schedule_policy = 'auto'
                with self.assertRaisesRegex(ValueError, '指定节点'):
                    rcs.resolve_remote_runtime_target(task)

    def test_auto_runtime_uses_chip_only_for_local_placement(self):
        with patch.dict(os.environ, {'EASYAIOT_RUNTIME_TARGET': 'rk3588'}):
            self.assertEqual(rcs.resolve_placement_runtime_target('auto', 'local'), 'rk3588')
            self.assertEqual(rcs.resolve_placement_runtime_target('auto', 'node'), 'generic')
            self.assertEqual(rcs.resolve_placement_runtime_target('auto', 'auto'), 'generic')

    def test_bm1684_placement_still_requires_realtime(self):
        for policy in ('local', 'node'):
            with self.assertRaisesRegex(ValueError, '只开放实时'):
                rcs.validate_runtime_task_policy('bm1684', 'snap', policy)

    def test_auto_detects_amd_gpu_from_kfd_and_render_node(self):
        with tempfile.TemporaryDirectory() as tmp:
            kfd = Path(tmp) / 'kfd'
            dri = Path(tmp) / 'dri'
            dri.mkdir()
            (dri / 'renderD128').write_text('', encoding='utf-8')
            with patch.dict(os.environ, {}, clear=True), patch.object(rcs, '_host_is_nvidia', return_value=False), \
                    patch.object(rcs, '_AMD_KFD_DEVICE', kfd), \
                    patch.object(rcs, '_AMD_DRI_DIR', dri), patch.object(rcs, '_AMD_DRM_ROOT', Path(tmp) / 'drm'), \
                    patch.object(rcs, '_AMD_PCI_ROOT', Path(tmp) / 'pci'):
                self.assertFalse(rcs._host_is_amd())
                kfd.write_text('', encoding='utf-8')
                self.assertTrue(rcs._host_is_amd())
                self.assertEqual(rcs.resolve_runtime_target(None, 'auto'), 'amd')

    def test_auto_detects_amd_gpu_from_pci_vendor(self):
        with tempfile.TemporaryDirectory() as tmp:
            card = Path(tmp) / 'drm' / 'card0' / 'device'
            card.mkdir(parents=True)
            (card / 'vendor').write_text('0x1002\n', encoding='ascii')
            with patch.dict(os.environ, {}, clear=True), patch.object(rcs, '_AMD_KFD_DEVICE', Path(tmp) / 'kfd'), \
                    patch.object(rcs, '_AMD_DRI_DIR', Path(tmp) / 'dri'), \
                    patch.object(rcs, '_AMD_DRM_ROOT', Path(tmp) / 'drm'), \
                    patch.object(rcs, '_AMD_PCI_ROOT', Path(tmp) / 'pci'):
                self.assertTrue(rcs._host_is_amd())

    def test_amd_placement_still_requires_realtime(self):
        for target in ('amd', 'amd-npu'):
            for policy in ('local', 'node'):
                with self.assertRaisesRegex(ValueError, '只开放实时'):
                    rcs.validate_runtime_task_policy(target, 'snap', policy)

    def test_auto_detects_hisi_soc_from_device_tree(self):
        for chip in ('hi3519dv500', 'hi3516dv500'):
            with self.subTest(chip=chip), tempfile.NamedTemporaryFile('wb', delete=False) as fh:
                fh.write(f'hisilicon,{chip}\0{chip}\0'.encode('ascii'))
                probe_path = fh.name
            try:
                with patch.dict(os.environ, {}, clear=True), patch.object(
                    rcs, '_HOST_CHIP_PROBE_PATHS', (probe_path,)
                ), patch.object(rcs, '_host_is_rk3588', return_value=False), \
                        patch.object(rcs, '_host_is_bm1684', return_value=False), \
                        patch.object(rcs, '_host_is_bm1688', return_value=False), \
                        patch.object(rcs, '_host_is_nvidia', return_value=False), \
                        patch.object(rcs, '_host_is_amd', return_value=False), \
                        patch.object(rcs, '_host_ascend_targets', return_value=frozenset()):
                    self.assertEqual(rcs._host_hisi_targets(), frozenset({chip}))
                    self.assertEqual(rcs.resolve_runtime_target(None, 'auto'), chip)
            finally:
                os.unlink(probe_path)

    def test_auto_detects_sunrise5_from_device_tree(self):
        for signature in (
            b'D-Robotics X5 MD V1.2\x00',
            b'model\x00Horizon Sunrise X5\x00',
            b'Sunrise 5\x00',
            b'rdk_x5\x00',
        ):
            with self.subTest(signature=signature), tempfile.NamedTemporaryFile('wb', delete=False) as fh:
                fh.write(signature)
                probe_path = fh.name
            try:
                with patch.dict(os.environ, {}, clear=True), patch.object(
                    rcs, '_HOST_CHIP_PROBE_PATHS', (probe_path,)
                ), patch.object(rcs, '_host_is_rockchip', return_value=False), \
                        patch.object(rcs, '_host_is_rk3588', return_value=False), \
                        patch.object(rcs, '_host_is_bm1684', return_value=False), \
                        patch.object(rcs, '_host_is_bm1688', return_value=False), \
                        patch.object(rcs, '_host_is_nvidia', return_value=False), \
                        patch.object(rcs, '_host_is_amd', return_value=False):
                    self.assertTrue(rcs._host_is_sunrise5())
                    self.assertEqual(rcs.resolve_runtime_target(None, 'auto'), 'sunrise5')
            finally:
                os.unlink(probe_path)

    def test_generic_arm64_and_other_sunrise_versions_are_not_sunrise5(self):
        with tempfile.NamedTemporaryFile('wb', delete=False) as fh:
            fh.write(b'aarch64\x00sunrise4\x00sunrise50\x00')
            probe_path = fh.name
        try:
            with patch.object(rcs, '_HOST_CHIP_PROBE_PATHS', (probe_path,)):
                self.assertFalse(rcs._host_is_sunrise5())
        finally:
            os.unlink(probe_path)

    def test_legacy_hisi_requires_an_unambiguous_chip(self):
        task = SimpleNamespace(runtime_target='hisi')
        with patch.dict(os.environ, {}, clear=True), patch.object(
            rcs, '_host_hisi_targets', return_value={'hi3519dv500', 'hi3516dv500'}
        ):
            with self.assertRaisesRegex(ValueError, '明确选择'):
                rcs.resolve_runtime_target(task)
            with patch.object(rcs, '_host_hisi_targets', return_value={'hi3516dv500'}):
                self.assertEqual(rcs.resolve_runtime_target(task), 'hi3516dv500')
            with patch.dict(os.environ, {'EASYAIOT_RUNTIME_TARGET': 'hi3519dv500'}):
                self.assertEqual(rcs.resolve_runtime_target(task), 'hi3519dv500')
        with self.assertRaisesRegex(ValueError, '明确选择'):
            rcs.resolve_remote_runtime_target(task)

    def test_hisi_placement_is_realtime_only_and_supports_both_chips(self):
        for target in ('hi3519dv500', 'hi3516dv500'):
            self.assertEqual(
                rcs.resolve_remote_runtime_target(
                    SimpleNamespace(runtime_target=target, schedule_policy='node')
                ),
                target,
            )
            with self.assertRaisesRegex(ValueError, '只开放实时'):
                rcs.validate_runtime_task_policy(target, 'snap', 'local')


class RuntimePlacementTest(unittest.TestCase):
    def test_remote_cache_supports_a_model_registered_only_as_pt(self):
        from app.services import runtime_placement_service as placement

        probe = {
            'runtimeTarget': 'rk3588', 'runtimeReady': True,
            'runtimePath': '/opt/easyaiot/RUNTIME-RK3588/build/RUNTIME',
            'models': {'8': {'weight': '/opt/easyaiot/VIDEO/data/models/8/model.rknn',
                             'labels': '/opt/easyaiot/VIDEO/data/models/8/model.names'}},
        }
        with patch.object(placement.node_client, 'check_runtime_cpp_ready', return_value=probe) as check, \
                patch.object(rcs, '_fetch_model_record', return_value={'model_path': 'models/smoking.pt'}), \
                patch.object(rcs, 'read_runtime_version_info') as local_status:
            status = placement.runtime_status('rk3588', 'node', 8, [8])
            placement.validate_task_runtime('rk3588', 'realtime', 'node', 8, [8])
            runtime_bin, models, artifacts = placement.prepare_remote_runtime(
                SimpleNamespace(model_ids='[8]'), 'rk3588', 8, 'rk-box',
            )

        self.assertEqual(status['models'], {8: 'cached'})
        self.assertEqual(status['scope'], 'node')
        self.assertTrue(status['ready'])
        self.assertEqual(runtime_bin, probe['runtimePath'])
        self.assertEqual(models, [(8, probe['models']['8']['weight'], probe['models']['8']['labels'])])
        self.assertEqual(artifacts, [])
        check.assert_called_with(8, 'rk3588', [8])
        local_status.assert_not_called()

    def test_remote_artifacts_keep_chip_and_weight_formats_separate(self):
        from app.services import runtime_placement_service as placement

        for target, profile in placement.HARDWARE_MODELS.items():
            if target in ('amd', 'amd-npu'):
                # AMD GPU/NPU 复用通用 ONNX 模型解析与自动导出，不走芯片专用权重登记
                continue
            with self.subTest(target=target):
                suffix = profile.suffixes[-1]
                model = {profile.fields[0]: '/api/v1/buckets/models/objects/download?prefix=a' + suffix,
                         'class_names': ['smoking']}
                with patch.object(rcs, '_fetch_model_record', return_value=model):
                    available = placement.model_availability(target, [12], node_id=8, check={'runtimeTarget': target})
                    models, artifacts = placement._remote_models(target, [12], {})
                self.assertEqual(available, {12: 'registered'})
                self.assertEqual(artifacts[0]['objects'], [('models', 'a' + suffix)])
                self.assertIn(f'/12/{target}/', models[0][1])
                self.assertTrue(models[0][1].endswith(suffix))

    def test_remote_ignores_generic_success_for_chip_readiness(self):
        from app.services import runtime_placement_service as placement

        task = SimpleNamespace(model_ids='[-2]')
        for response in ({'success': True, 'runtimeReady': True},
                         {'runtimeTarget': 'rk3588', 'runtimeReady': False, 'success': True}):
            with patch.object(placement.node_client, 'check_runtime_cpp_ready', return_value=response):
                with self.assertRaisesRegex(RuntimeError, '未就绪'):
                    placement.prepare_remote_runtime(task, 'rk3588', 8, 'rk-box')

    def test_remote_ascend_ini_points_model_heartbeat_and_alarm_at_deployment(self):
        task = RknnRuntimeIniTest()._task()
        task.task_type = 'realtime'
        task.runtime_target = 'ascend310b'
        task.model_ids = [8]
        task.alert_event_enabled = True
        heartbeat = 'http://192.0.2.10:6000/video/algorithm/heartbeat/realtime'
        artifacts = [(8, '/remote/model.om', '/remote/model.names')]
        with patch.dict(os.environ, {'ALGO_BUS_TRANSPORT': 'mqtt'}):
            _, ini = rcs.generate_runtime_ini_content(
                task, '/remote/logs', runtime_target='ascend310b', heartbeat_url=heartbeat,
                resolved_models=artifacts,
            )
        self.assertIn('model_path=/remote/model.om', ini)
        self.assertIn('classes_path=/remote/model.names', ini)
        self.assertIn(f'heartbeat_url={heartbeat}', ini)
        self.assertIn('alert_hook_url=http://192.0.2.10:6000/video/alert/hook', ini)

    def test_failing_pinned_shard_stays_on_selected_node(self):
        from app.services import algorithm_task_cluster_service as cluster

        task = SimpleNamespace(schedule_policy='node', target_node_id=8)
        with patch.object(cluster, 'deploy_shard_with_workload_id', side_effect=RuntimeError('板端未就绪')), \
                patch.object(cluster, '_deploy_shard_locally') as local:
            with self.assertRaisesRegex(RuntimeError, '板端未就绪'):
                cluster._deploy_shard_for_schedule(4, task, 0, ['camera-a'], 1)
        local.assert_not_called()


class RuntimeModelContractTest(unittest.TestCase):
    def test_rk3588_requires_models(self):
        with self.assertRaises(ValueError):
            rcs.validate_runtime_model_contract('rk3588', [])
        with self.assertRaises(ValueError):
            rcs.validate_runtime_model_contract('rk3588', None)

    def test_rk3588_rejects_incompatible_builtin_models(self):
        for model_id in (-1, -3):
            with self.assertRaises(ValueError):
                rcs.validate_runtime_model_contract('rk3588', [model_id])

    def test_rk3588_accepts_yolov8n_builtin_and_business_models(self):
        self.assertEqual(rcs.validate_runtime_model_contract('rk3588', [-2]), 'rk3588')
        self.assertEqual(rcs.validate_runtime_model_contract('rk3588', '[12, "13"]'), 'rk3588')

    def test_generic_does_not_apply_rknn_contract(self):
        self.assertEqual(rcs.validate_runtime_model_contract('generic', [-1]), 'generic')
        self.assertEqual(rcs.validate_runtime_model_contract('generic', []), 'generic')

    def test_bm1688_uses_same_strict_builtin_contract(self):
        self.assertEqual(rcs.validate_runtime_model_contract('bm1688', [-2]), 'bm1688')
        with self.assertRaises(ValueError):
            rcs.validate_runtime_model_contract('bm1688', [-1])

    def test_sunrise5_uses_strict_builtin_contract_and_rejects_duplicate_business_ids(self):
        self.assertEqual(rcs.validate_runtime_model_contract('sunrise5', [-2]), 'sunrise5')
        self.assertEqual(rcs.validate_runtime_model_contract('sunrise5', '[12, "13"]'), 'sunrise5')
        for model_ids in (None, [], [-1], [-3], [0], [12, 12], [-2, -2]):
            with self.subTest(model_ids=model_ids):
                with self.assertRaises(ValueError):
                    rcs.validate_runtime_model_contract('sunrise5', model_ids)

    def test_nvidia_uses_same_strict_builtin_contract(self):
        self.assertEqual(rcs.validate_runtime_model_contract('nvidia', [-2]), 'nvidia')
        with self.assertRaises(ValueError):
            rcs.validate_runtime_model_contract('nvidia', [-1])


class RuntimeTargetPathsTest(unittest.TestCase):
    def test_npu_runtime_disables_cpu_ep_fallback(self):
        source_path = _runtime_repo_file('RUNTIME-AMD-NPU', 'src/OnnxEngine.cpp')
        if source_path is None:
            self.skipTest('NPU runtime source is not mounted in this environment')
        source = source_path.read_text(encoding='utf-8')
        self.assertIn('kOrtSessionOptionsDisableCPUEPFallback', source)
        self.assertIn('options.AppendExecutionProvider_VitisAI', source)
        self.assertNotIn('AppendExecutionProvider_CPU', source)

    def test_amd_models_resolve_with_only_the_selected_module(self):
        for target in ('amd', 'amd-npu'):
            with self.subTest(target=target), tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {}, clear=True):
                root = Path(tmp)
                models = root / rcs.runtime_module_name(target) / 'models'
                models.mkdir(parents=True)
                (models / 'yolov8n.onnx').touch()
                (models / 'coco.names').touch()
                with patch.object(rcs, '_repo_root', return_value=root):
                    resolved = rcs._resolve_amd_models_with_ids(
                        SimpleNamespace(model_ids='[-2]'), runtime_target=target,
                    )
                    self.assertTrue(rcs._ensure_onnx_script().is_file())
                self.assertEqual(resolved, [(-2, str(models / 'yolov8n.onnx'), str(models / 'coco.names'))])

    def test_amd_runtime_path_and_launch_env_stay_with_the_selected_module(self):
        for target, other in (('amd', 'amd-npu'), ('amd-npu', 'amd')):
            with self.subTest(target=target), tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {}, clear=True):
                root = Path(tmp)
                module = root / rcs.runtime_module_name(target)
                binary = _write_executable(module / 'bin/RUNTIME')
                wrong = _write_executable(root / rcs.runtime_module_name(other) / 'build/RUNTIME')
                (module / 'env.sh').write_text('export LD_LIBRARY_PATH=/isolated/lib\n')
                binary.write_text('#!/bin/sh\necho "$LD_LIBRARY_PATH"\n')
                os.environ[rcs.runtime_bin_env_key(target)] = str(wrong)
                with patch.object(rcs, '_repo_root', return_value=root), patch.object(
                    rcs, '_running_in_docker', return_value=False,
                ):
                    resolved = rcs.resolve_runtime_bin(SimpleNamespace(runtime_bin_path=str(wrong)), runtime_target=target)
                    self.assertEqual(resolved, str(binary))
                    command = rcs.runtime_launch_command(resolved, 'test.ini', target)
                    self.assertEqual(subprocess.check_output(command, text=True).strip(), '/isolated/lib')

    def test_amd_runtimes_build_from_module_local_sources(self):
        for module in ('RUNTIME-AMD-GPU', 'RUNTIME-AMD-NPU'):
            with self.subTest(module=module):
                root = REPO_ROOT / module
                if not root.is_dir():
                    self.skipTest(f'{module} is not mounted in this environment')
                cmake = (root / 'CMakeLists.txt').read_text(encoding='utf-8')
                for name in (
                    'BoundedRing.h', 'EventBus.cpp', 'EventBus.h', 'HipPreprocess.h',
                    'HipPreprocess.hip', 'Pipeline.h', 'RtmpEncoder.cpp', 'RtmpEncoder.h',
                    'VaapiDecoder.cpp', 'VaapiDecoder.h',
                ):
                    source = root / 'src' / name
                    self.assertTrue(source.is_file(), source)
                    self.assertFalse(source.is_symlink(), source)
                    if source.suffix in ('.cpp', '.hip'):
                        self.assertIn(f'src/{name}', cmake)

    def test_stream_forward_uses_shared_amd_target_set(self):
        source = (
            VIDEO_DIR / 'app' / 'services' / 'stream_forward_launcher_service.py'
        ).read_text(encoding='utf-8')
        self.assertIn('AMD_RUNTIME_TARGETS', source)
        self.assertNotIn("'amd', 'amd-npu'", source)

    def test_remote_amd_commands_source_installed_runtime_env(self):
        from app.services import runtime_placement_service as rps

        gpu_cmd = rps.remote_runtime_command(
            '/opt/easyaiot/RUNTIME-AMD-GPU/build/RUNTIME', ['/tmp/gpu.ini'], 'amd'
        )
        npu_cmd = rps.remote_runtime_command(
            '/opt/easyaiot/RUNTIME-AMD-NPU/build/RUNTIME', ['/tmp/npu.ini'], 'amd-npu'
        )
        self.assertIn('/etc/easyaiot/runtime-amd/runtime.env', gpu_cmd[2])
        self.assertIn('/etc/easyaiot/runtime-amd-npu/runtime.env', npu_cmd[2])

    def test_rk3588_env_does_not_poison_generic_runtime_bin(self):
        rk_bin = '/opt/easyaiot/RUNTIME-RK3588/build/RUNTIME'
        with patch.dict(os.environ, {'RUNTIME_BIN': '/opt/easyaiot/RUNTIME/build/RUNTIME'}, clear=True):
            rcs._remember_runtime_bin('rk3588', rk_bin)
            self.assertEqual(os.environ.get('RUNTIME_RK3588_BIN'), rk_bin)
            self.assertEqual(
                os.environ.get('RUNTIME_BIN'), '/opt/easyaiot/RUNTIME/build/RUNTIME'
            )

    def test_resolve_runtime_bin_never_falls_back_to_generic_binary(self):
        with tempfile.TemporaryDirectory() as tmp:
            generic_bin = _write_executable(Path(tmp) / 'generic' / 'RUNTIME')
            rk_bin = _write_executable(Path(tmp) / 'rk3588' / 'RUNTIME')
            with patch.dict(os.environ, {'RUNTIME_BIN': str(generic_bin)}, clear=True):
                resolved = rcs.resolve_runtime_bin(None, runtime_target='rk3588')
                self.assertNotEqual(resolved, str(generic_bin))
            with patch.dict(
                os.environ,
                {'RUNTIME_BIN': str(generic_bin), 'RUNTIME_RK3588_BIN': str(rk_bin)},
                clear=True,
            ):
                self.assertEqual(
                    rcs.resolve_runtime_bin(None, runtime_target='rk3588'), str(rk_bin)
                )

    def test_config_dir_is_target_specific(self):
        with tempfile.TemporaryDirectory() as generic_dir, tempfile.TemporaryDirectory() as rk_dir, tempfile.TemporaryDirectory() as bm_dir, tempfile.TemporaryDirectory() as nvidia_dir:
            with patch.dict(
                os.environ,
                {
                    'RUNTIME_CONFIG_DIR': generic_dir,
                    'RUNTIME_RK3588_CONFIG_DIR': rk_dir,
                    'RUNTIME_BM1688_CONFIG_DIR': bm_dir,
                    'RUNTIME_NVIDIA_CONFIG_DIR': nvidia_dir,
                },
                clear=True,
            ):
                self.assertEqual(rcs.runtime_config_dir('generic'), Path(generic_dir))
                self.assertEqual(rcs.runtime_config_dir('rk3588'), Path(rk_dir))
                self.assertEqual(rcs.runtime_config_dir('bm1688'), Path(bm_dir))
                self.assertEqual(rcs.runtime_config_dir('nvidia'), Path(nvidia_dir))

    def test_amd_config_dir_and_library_path_use_container_deps(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            deps = root / 'rtamd-deps'
            for relative in ('ort/lib', 'rocm/lib', 'rocm/lib/migraphx/lib', 'miopen/lib'):
                (deps / relative).mkdir(parents=True)
            gufo = root / 'gufo'
            (gufo / 'rln8-hipblaslt-gfx1150-gfx1151' / 'lib').mkdir(parents=True)
            with patch.dict(
                os.environ,
                {
                    'RUNTIME_AMD_CONFIG_DIR': str(root),
                    'EASYAIOT_AMD_DEPS_DIR': str(deps),
                    'EASYAIOT_AMD_GUFO_RUNTIME': str(gufo),
                    'LD_LIBRARY_PATH': '/opt/easyaiot/ort-lib:/opt/mesa/lib',
                },
                clear=True,
            ):
                self.assertEqual(rcs.runtime_config_dir('amd'), root)
                lib_path = rcs.runtime_library_path_env('amd')
        self.assertIn(str(deps / 'ort/lib'), lib_path)
        self.assertIn(str(deps / 'rocm/lib/migraphx/lib'), lib_path)
        self.assertIn(str(deps / 'miopen/lib'), lib_path)
        self.assertIn(str(gufo / 'rln8-hipblaslt-gfx1150-gfx1151' / 'lib'), lib_path)
        self.assertNotIn('/opt/easyaiot/ort-lib', lib_path)
        self.assertIn('/opt/mesa/lib', lib_path)
        self.assertNotIn('ryzenai-deps', lib_path)

    def test_amd_npu_config_dir_and_library_path_use_npu_deps(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            npu_deps = root / 'deps'
            ryzenai_root = npu_deps / 'ryzenai'
            (npu_deps / 'rocm/lib').mkdir(parents=True)
            (ryzenai_root / 'deployment' / 'lib').mkdir(parents=True)
            deps = root / 'rtamd-deps'
            for relative in ('ort/lib', 'rocm/lib', 'rocm/lib/migraphx/lib', 'miopen/lib'):
                (deps / relative).mkdir(parents=True)
            gufo = root / 'gufo'
            (gufo / 'rln8-hipblaslt-gfx1150-gfx1151' / 'lib').mkdir(parents=True)
            with patch.dict(
                os.environ,
                {
                    'RUNTIME_AMD_NPU_CONFIG_DIR': str(root),
                    'EASYAIOT_AMD_NPU_DEPS_DIR': str(npu_deps),
                    'EASYAIOT_AMD_DEPS_DIR': str(deps),
                    'LD_LIBRARY_PATH': f'{deps}/ort/lib:{deps}/rocm/lib/migraphx/lib',
                    'EASYAIOT_AMD_GUFO_RUNTIME': str(gufo),
                },
                clear=True,
            ):
                self.assertEqual(rcs.runtime_config_dir('amd-npu'), root)
                lib_path = rcs.runtime_library_path_env('amd-npu')
            with patch.dict(
                os.environ,
                {
                    'EASYAIOT_AMD_NPU_DEPS_DIR': str(root / 'unused-deps'),
                    'EASYAIOT_AMD_NPU_RYZENAI_ROOT': str(ryzenai_root),
                    'EASYAIOT_AMD_DEPS_DIR': str(deps),
                    'LD_LIBRARY_PATH': f'{deps}/ort/lib:{deps}/rocm/lib/migraphx/lib',
                    'EASYAIOT_AMD_GUFO_RUNTIME': str(gufo),
                },
                clear=True,
            ):
                explicit_lib_path = rcs.runtime_library_path_env('amd-npu')
        self.assertIn(str(ryzenai_root / 'deployment/lib'), lib_path)
        self.assertIn(str(npu_deps / 'rocm/lib'), lib_path)
        for paths in (lib_path, explicit_lib_path, rcs.remote_runtime_library_path('amd-npu')):
            self.assertNotIn(str(deps), paths)
            self.assertNotIn(str(gufo), paths)
            self.assertNotIn('migraphx', paths)
            self.assertNotIn('rtamd-deps', paths)
        self.assertIn(str(ryzenai_root / 'deployment/lib'), explicit_lib_path)
        self.assertNotIn(str(root / 'unused-deps'), explicit_lib_path)

    def test_remote_amd_library_path_includes_gufo_libs(self):
        with tempfile.TemporaryDirectory() as tmp:
            gufo = Path(tmp) / 'gufo'
            (gufo / 'rln8-hipblaslt-gfx1150-gfx1151' / 'lib').mkdir(parents=True)
            with patch.dict(
                os.environ,
                {'EASYAIOT_AMD_GUFO_RUNTIME': str(gufo)},
                clear=True,
            ):
                lib_path = rcs.remote_runtime_library_path('amd')
        self.assertIn('/opt/easyaiot/RUNTIME-AMD-GPU/lib', lib_path)
        self.assertIn(str(gufo / 'rln8-hipblaslt-gfx1150-gfx1151' / 'lib'), lib_path)

    def test_rk3588_library_path_excludes_generic_ort_cuda_paths(self):
        with patch.dict(
            os.environ,
            {'LD_LIBRARY_PATH': '/opt/easyaiot/RUNTIME/lib:/opt/easyaiot/ort-lib'},
            clear=True,
        ):
            lib_path = rcs.runtime_library_path_env('rk3588')
        self.assertNotIn('/RUNTIME/lib', lib_path)
        self.assertNotIn('ort-lib', lib_path)
        self.assertNotIn('runtime-conda-lib', lib_path)
        self.assertNotIn('cuda-lib', lib_path)

    def test_version_info_reports_hardware_only_for_rk3588(self):
        with tempfile.TemporaryDirectory() as tmp:
            rk_bin = _write_executable(Path(tmp) / 'RUNTIME-RK3588' / 'RUNTIME')
            with patch.dict(os.environ, {'RUNTIME_RK3588_BIN': str(rk_bin)}, clear=True):
                info = rcs.read_runtime_version_info(runtime_target='rk3588')
        self.assertEqual(info['target'], 'rk3588')
        self.assertEqual(info['module'], 'RUNTIME-RK3588')
        self.assertTrue(info['hardwareOnly'])
        self.assertTrue(info['ready'])
        self.assertEqual(info['binPath'], str(rk_bin))


class RknnRuntimeIniTest(unittest.TestCase):
    def _task(self):
        return SimpleNamespace(
            id=901,
            task_type='snap',
            model_ids='[-2]',
            model_names='rk',
            runtime_target='rk3588',
            alert_event_enabled=False,
            alert_class_names=None,
            detect_conf=0.5,
            alert_event_suppress_time=0,
            extract_interval=8,
            cron_expression='* * * * *',
            patrol_mode='pool',
            patrol_interval_sec=10,
            patrol_pool_size=4,
            devices=[SimpleNamespace(
                id='cam-rk',
                name='cam-rk',
                source='rtsp://127.0.0.1/live',
                ai_rtmp_stream='rtmp://media.example/ai/cam-rk',
            )],
        )

    def test_rk3568_detects_board_and_uses_its_own_model_and_one_core(self):
        task = self._task()
        task.runtime_target = 'rknn-rk3568'
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {}, clear=True):
            probe = Path(tmp) / 'compatible'
            probe.write_bytes(b'rockchip,rk3568-kickpi-k1a\0rockchip,rk3568\0')
            with patch.object(rcs, '_HOST_CHIP_PROBE_PATHS', (str(probe),)):
                self.assertEqual(rcs.resolve_runtime_target(None, 'auto'), 'rk3568')
            self.assertEqual(rcs.runtime_bin_env_key('rk3568'), 'RUNTIME_RK3568_BIN')
            os.environ['RUNTIME_RK3568_CONFIG_DIR'] = tmp
            os.environ['RUNTIME_RK3588_MODEL_PATH'] = str(probe)
            paths = rcs.generate_runtime_inis(task, log_path=tmp, write_local=True)
            ini = configparser.ConfigParser()
            ini.read(paths[0], encoding='utf-8')
            self.assertEqual(ini['rk3568']['npu_workers'], '1')
            self.assertEqual(ini['ai']['threads'], '1')
            self.assertTrue(ini['ai']['model_path'].endswith('/RUNTIME-RK3568/models/yolov8n-rk3568-int8.rknn'))
            self.assertNotIn('rk3588', ini)

    def test_rk3576_detects_board_and_uses_its_own_model_and_two_cores(self):
        task = self._task()
        task.runtime_target = 'rknn-rk3576'
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {}, clear=True):
            probe = Path(tmp) / 'compatible'
            probe.write_bytes(b'rockchip,rk3576-evb1-v10\0rockchip,rk3576\0')
            with patch.object(rcs, '_HOST_CHIP_PROBE_PATHS', (str(probe),)):
                self.assertEqual(rcs.resolve_runtime_target(None, 'auto'), 'rk3576')
            self.assertEqual(rcs.runtime_bin_env_key('rk3576'), 'RUNTIME_RK3576_BIN')
            os.environ['RUNTIME_RK3576_CONFIG_DIR'] = tmp
            os.environ['RUNTIME_RK3588_MODEL_PATH'] = str(probe)
            paths = rcs.generate_runtime_inis(task, log_path=tmp, write_local=True)
            ini = configparser.ConfigParser()
            ini.read(paths[0], encoding='utf-8')
            self.assertEqual(ini['rk3576']['npu_workers'], '2')
            self.assertEqual(ini['ai']['threads'], '2')
            self.assertTrue(ini['ai']['model_path'].endswith('/RUNTIME-RK3576/models/yolov8n-rk3576-int8.rknn'))
            self.assertNotIn('rk3588', ini)

    def test_rk3588_ini_uses_rknn_and_npu_profile(self):
        with tempfile.TemporaryDirectory() as tmp:
            model_path = Path(tmp) / 'models' / 'yolov8n-rk3588-int8.rknn'
            model_path.parent.mkdir()
            model_path.write_bytes(b'rknn')
            names_path = model_path.parent / 'coco.names'
            names_path.write_text('person\n', encoding='utf-8')
            with patch.dict(
                os.environ, {'RUNTIME_RK3588_CONFIG_DIR': tmp}, clear=True
            ), patch.object(
                rcs,
                '_resolve_rknn_models_with_ids',
                return_value=[(-2, str(model_path), str(names_path))],
            ):
                paths = rcs.generate_runtime_inis(
                    self._task(), log_path=os.path.join(tmp, 'log'), write_local=True
                )
                content = Path(paths[0]).read_text(encoding='utf-8')
        self.assertIn('target=rk3588', content)
        self.assertIn(f'model_path={model_path}', content)
        self.assertIn('threads=3', content)
        self.assertIn('[rk3588]', content)
        self.assertIn('npu_workers=3', content)
        self.assertNotIn('prefer_gpu=', content)


class BModelRuntimeIniTest(unittest.TestCase):
    def test_exported_bmodels_use_separate_objects_and_cache_paths(self):
        from app.services.runtime_placement_service import model_availability, resolve_local_native_model

        refs = {chip: f'exports/model_7/{chip}/test/model.bmodel' for chip in ('bm1684', 'bm1688')}
        record = {'runtime_artifacts': refs, 'class_names': ['cat', 'dog']}

        def download(bucket, key, destination):
            self.assertEqual(bucket, 'export-bucket')
            Path(destination).write_text(key, encoding='utf-8')
            return True, None

        with tempfile.TemporaryDirectory() as directory, patch(
            'app.services.minio_service.ModelService.download_from_minio', side_effect=download,
        ) as storage, patch.object(rcs, '_fetch_model_record', return_value=record) as lookup:
            model_dir = Path(directory)
            (Path(directory) / 'model.bmodel').write_bytes(b'legacy')
            for chip in refs:
                weight, labels = resolve_local_native_model(7, chip, model_dir)
                self.assertEqual(Path(weight).parent.parent.name, chip)
                self.assertEqual(Path(weight).read_text(), refs[chip])
                self.assertEqual(Path(labels).read_text(), 'cat\ndog\n')
                resolve_local_native_model(7, chip, model_dir)
            lookup.return_value = None
            for chip in refs:
                weight, labels = resolve_local_native_model(7, chip, model_dir)
                self.assertEqual(Path(weight).read_text(), refs[chip])
                self.assertEqual(Path(labels).read_text(), 'cat\ndog\n')
            with patch.object(rcs, '_resolve_custom_model_dir', return_value=model_dir):
                self.assertEqual(model_availability('bm1688', [7]), {7: 'cached'})
            lookup.return_value = {'runtime_artifacts': {'bm1684': refs['bm1684']}}
            weight, _ = resolve_local_native_model(7, 'bm1688', model_dir, default_labels=model_dir / 'coco.names')
            self.assertEqual(Path(weight).read_bytes(), b'legacy')
            lookup.return_value = None
            self.assertIsNone(resolve_local_native_model(7, 'bm1688', model_dir))
            self.assertIsNotNone(resolve_local_native_model(7, 'bm1684', model_dir))
            self.assertEqual(storage.call_count, 2)

    def test_bm1684_uses_own_builtin_and_generates_single_lane_ini(self):
        task = RknnRuntimeIniTest()._task()
        task.runtime_target = 'bm1684'
        task.task_type = 'realtime'
        task.model_ids = '[-2]'
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            models = root / 'RUNTIME-BM1684' / 'models'
            models.mkdir(parents=True)
            model = models / 'yolov8n-bm1684.bmodel'
            model.write_bytes(b'bmodel')
            (models / 'coco.names').write_text('person\n', encoding='utf-8')
            env = {
                'RUNTIME_BM1684_CONFIG_DIR': str(root / 'config'),
                'RUNTIME_BM1684_DEVICE_ID': '2',
                'RUNTIME_BM1688_MODEL_PATH': str(root / 'wrong.bmodel'),
            }
            with patch.object(rcs, '_repo_root', return_value=root), patch.dict(os.environ, env, clear=True):
                paths = rcs.generate_runtime_inis(task, log_path=str(root / 'log'), write_local=True)
                ini = configparser.ConfigParser()
                ini.read(paths[0], encoding='utf-8')
            self.assertEqual(ini['task']['target'], 'bm1684')
            self.assertEqual(ini['ai']['model_path'], str(model))
            self.assertEqual(ini['bm1684']['device_id'], '2')
            self.assertEqual(ini['bm1684']['core_ids'], '0')
            self.assertNotIn('bm1688', ini)

    def test_bm1688_ini_uses_bmodel_vpp_and_two_tpu_cores(self):
        task = RknnRuntimeIniTest()._task()
        task.runtime_target = 'bm1688'
        task.task_type = 'realtime'
        task.model_names = 'bm'
        task.devices[0].id = 'cam-bm'
        with tempfile.TemporaryDirectory() as tmp:
            model_path = Path(tmp) / 'models' / 'yolov8n-bm1688-int8-4b.bmodel'
            model_path.parent.mkdir()
            model_path.write_bytes(b'bmodel')
            names_path = model_path.parent / 'coco.names'
            names_path.write_text('person\n', encoding='utf-8')
            with patch.dict(
                os.environ, {'RUNTIME_BM1688_CONFIG_DIR': tmp}, clear=True
            ), patch.object(
                rcs,
                '_resolve_bmodel_models_with_ids',
                return_value=[(-2, str(model_path), str(names_path))],
            ):
                paths = rcs.generate_runtime_inis(
                    task, log_path=os.path.join(tmp, 'log'), write_local=True
                )
                content = Path(paths[0]).read_text(encoding='utf-8')
        self.assertIn('target=bm1688', content)
        self.assertIn(f'model_path={model_path}', content)
        self.assertIn('[bm1688]', content)
        self.assertIn('core_ids=0,1', content)
        self.assertIn('zero_copy=true', content)
        self.assertNotIn('prefer_gpu=', content)

    def test_bm1688_rejects_snapshot_contract_instead_of_running_it_as_realtime(self):
        task = RknnRuntimeIniTest()._task()
        task.runtime_target = 'bm1688'
        with self.assertRaisesRegex(ValueError, 'realtime'):
            rcs.generate_runtime_inis(task, log_path='', write_local=False)


class NvidiaRuntimeIniTest(unittest.TestCase):
    def test_nvidia_ini_uses_tensorrt_nvdec_and_bounded_gpu_profile(self):
        task = RknnRuntimeIniTest()._task()
        task.runtime_target = 'nvidia'
        task.task_type = 'realtime'
        task.model_names = 'nv'
        task.devices[0].id = 'cam-nvidia'
        with tempfile.TemporaryDirectory() as tmp:
            model_path = Path(tmp) / 'models' / 'yolov8n-nvidia-fp16.engine'
            model_path.parent.mkdir()
            model_path.write_bytes(b'tensorrt-engine')
            names_path = model_path.parent / 'coco.names'
            names_path.write_text('person\n', encoding='utf-8')
            with patch.dict(
                os.environ,
                {
                    'RUNTIME_NVIDIA_CONFIG_DIR': tmp,
                    'RUNTIME_NVIDIA_INFER_STREAMS': '3',
                },
                clear=True,
            ), patch.object(
                rcs,
                '_resolve_tensorrt_models_with_ids',
                return_value=[(-2, str(model_path), str(names_path))],
            ):
                paths = rcs.generate_runtime_inis(
                    task, log_path=os.path.join(tmp, 'log'), write_local=True
                )
                content = Path(paths[0]).read_text(encoding='utf-8')
        self.assertIn('target=nvidia', content)
        self.assertIn(f'model_path={model_path}', content)
        self.assertIn('[nvidia]', content)
        self.assertIn('infer_streams=3', content)
        self.assertIn('zero_copy=true', content)
        self.assertIn('preallocate=true', content)
        self.assertIn('cuda_graph=true', content)
        self.assertIn('require_nvdec=true', content)
        self.assertIn('require_nvenc=false', content)
        self.assertIn('enable_rtmp=false', content)
        self.assertNotIn('prefer_gpu=', content)

    def test_nvidia_rejects_snapshot_contract_instead_of_falling_back(self):
        task = RknnRuntimeIniTest()._task()
        task.runtime_target = 'nvidia'
        with self.assertRaisesRegex(ValueError, 'realtime'):
            rcs.generate_runtime_inis(task, log_path='', write_local=False)


class AmdRuntimeIniTest(unittest.TestCase):
    def test_amd_ini_uses_vaapi_hip_migraphx_and_rtmp(self):
        task = RknnRuntimeIniTest()._task()
        task.runtime_target = 'amd'
        task.task_type = 'realtime'
        task.model_names = 'amd'
        task.devices[0].id = 'cam-amd'
        with tempfile.TemporaryDirectory() as tmp:
            model_path = Path(tmp) / 'models' / 'yolov8n.onnx'
            model_path.parent.mkdir()
            model_path.write_bytes(b'onnx')
            names_path = model_path.parent / 'coco.names'
            names_path.write_text('person\n', encoding='utf-8')
            with patch.dict(
                os.environ,
                {
                    'RUNTIME_AMD_CONFIG_DIR': tmp,
                    'RUNTIME_AMD_INFER_STREAMS': '1',
                    'RUNTIME_AMD_GOP': '50',
                },
                clear=True,
            ), patch.object(
                rcs,
                '_resolve_amd_models_with_ids',
                return_value=[(-2, str(model_path), str(names_path))],
            ):
                paths = rcs.generate_runtime_inis(
                    task, log_path=os.path.join(tmp, 'log'), write_local=True
                )
                content = Path(paths[0]).read_text(encoding='utf-8')
        self.assertIn('target=amd', content)
        self.assertIn(f'model_path={model_path}', content)
        self.assertIn('[amd]', content)
        self.assertIn('infer_streams=1', content)
        self.assertIn('require_vaapi=true', content)
        self.assertIn('require_rocm=true', content)
        self.assertNotIn('[npu]', content)
        self.assertNotIn('require_npu=', content)
        self.assertIn('require_vaapi_encode=true', content)
        self.assertIn('encoder=h264_vaapi', content)
        self.assertNotIn('output_width=', content)
        self.assertNotIn('output_height=', content)
        self.assertNotIn('bitrate_kbps=', content)
        self.assertNotIn('width=1920', content)
        self.assertNotIn('height=1080', content)
        self.assertNotIn('fps=25', content)
        self.assertIn('gop=50', content)
        self.assertIn('enable_rtmp=true', content)
        self.assertNotIn('prefer_gpu=', content)

    def test_amd_npu_ini_uses_vitisai_config_and_npu_section(self):
        task = RknnRuntimeIniTest()._task()
        task.runtime_target = 'amd-npu'
        task.task_type = 'realtime'
        task.model_names = 'amd-npu'
        task.devices[0].id = 'cam-amd-npu'
        with tempfile.TemporaryDirectory() as tmp:
            model_path = Path(tmp) / 'models' / 'yolov8n.onnx'
            model_path.parent.mkdir()
            model_path.write_bytes(b'onnx')
            names_path = model_path.parent / 'coco.names'
            names_path.write_text('person\n', encoding='utf-8')
            with patch.dict(
                os.environ,
                {
                    'RUNTIME_AMD_NPU_CONFIG_DIR': tmp,
                    'RUNTIME_AMD_INFER_STREAMS': '1',
                },
                clear=True,
            ), patch.object(
                rcs,
                '_resolve_amd_models_with_ids',
                return_value=[(-2, str(model_path), str(names_path))],
            ):
                paths = rcs.generate_runtime_inis(
                    task, log_path=os.path.join(tmp, 'log'), write_local=True
                )
                content = Path(paths[0]).read_text(encoding='utf-8')
        self.assertIn('target=amd-npu', content)
        self.assertIn('[npu]', content)
        self.assertIn('require_npu=true', content)
        self.assertIn('config_file=', content)
        self.assertIn('cache_dir=', content)
        self.assertIn('device=/dev/accel/accel0', content)
        self.assertIn('[amd]', content)
        self.assertIn('require_vaapi=true', content)
        self.assertIn('require_rocm=true', content)
        self.assertIn('encoder=h264_vaapi', content)
        self.assertNotIn('output_width=', content)
        self.assertNotIn('output_height=', content)
        self.assertNotIn('bitrate_kbps=', content)

    def test_amd_rejects_snapshot_contract_instead_of_falling_back(self):
        task = RknnRuntimeIniTest()._task()
        task.runtime_target = 'amd'
        with self.assertRaisesRegex(ValueError, 'realtime'):
            rcs.generate_runtime_inis(task, log_path='', write_local=False)

    def test_amd_model_contract_accepts_generic_onnx_resolution(self):
        from app.services import runtime_placement_service as placement

        with patch.dict(os.environ, {'RUNTIME_AMD_CONFIG_DIR': '/tmp', 'RUNTIME_AMD_NPU_CONFIG_DIR': '/tmp'}, clear=True):
            for target in ('amd', 'amd-npu'):
                self.assertEqual(placement.model_availability(target, [12]), {})
                placement.validate_task_runtime(target, 'realtime', 'local', None, [12])


class HisiRuntimeIniTest(unittest.TestCase):
    def test_hisi_ini_uses_per_chip_module_and_target_env(self):
        task = RknnRuntimeIniTest()._task()
        task.runtime_target = 'hi3519dv500'
        task.task_type = 'realtime'
        task.model_names = 'hisi'
        task.devices[0].id = 'cam-hisi'
        with tempfile.TemporaryDirectory() as tmp:
            model_path = Path(tmp) / 'models' / 'yolov8n.om'
            model_path.parent.mkdir()
            model_path.write_bytes(b'om')
            names_path = model_path.parent / 'coco.names'
            names_path.write_text('person\n', encoding='utf-8')
            with patch.dict(
                os.environ,
                {
                    'RUNTIME_HI3519DV500_CONFIG_DIR': tmp,
                    'RUNTIME_HI3519DV500_MODEL_PATH': str(model_path),
                    'RUNTIME_HI3519DV500_CLASSES_PATH': str(names_path),
                    'RUNTIME_GPU_DEVICE_ID': '1',
                    'RUNTIME_HI3516DV500_MODEL_PATH': str(Path(tmp) / 'wrong-chip.om'),
                    'RUNTIME_HISI_INFER_STREAMS': '2',
                    'RUNTIME_HISI_OUTPUT_WIDTH': '1280',
                    'RUNTIME_HISI_OUTPUT_HEIGHT': '721',
                    'RUNTIME_HISI_BITRATE_KBPS': '3500',
                    'RUNTIME_HISI_GOP': '50',
                },
                clear=True,
            ):
                paths = rcs.generate_runtime_inis(
                    task, log_path=os.path.join(tmp, 'log'), write_local=True
                )
                content = Path(paths[0]).read_text(encoding='utf-8')
        self.assertIn('target=hi3519dv500', content)
        self.assertIn(f'model_path={model_path}', content)
        self.assertIn('threads=2', content)
        self.assertIn('[hisi]', content)
        self.assertIn('device_id=1', content)
        self.assertIn('infer_streams=2', content)
        self.assertIn('require_vdec=true', content)
        self.assertIn('require_svp=true', content)
        self.assertIn('require_venc=true', content)
        self.assertIn('encoder=h264_venc', content)
        self.assertIn('output_width=1280', content)
        self.assertIn('output_height=720', content)
        self.assertIn('bitrate_kbps=3500', content)
        self.assertIn('gop=50', content)
        self.assertIn('enable_rtmp=true', content)
        self.assertNotIn('[npu]', content)
        self.assertNotIn('prefer_gpu=', content)

    def test_hisi_uses_its_own_config_dir_library_path_and_env_keys(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.dict(
                os.environ,
                {
                    'RUNTIME_HI3519DV500_CONFIG_DIR': tmp,
                    'RUNTIME_HI3516DV500_CONFIG_DIR': str(Path(tmp) / 'other'),
                },
                clear=True,
            ):
                self.assertEqual(rcs.runtime_config_dir('hi3519dv500'), Path(tmp))
                self.assertEqual(rcs.runtime_config_dir('hi3516dv500'), Path(tmp) / 'other')
            with patch.object(
                rcs.os.path, 'isdir',
                side_effect=lambda path: str(path).startswith(
                    (
                        '/opt/easyaiot/RUNTIME-HI3519DV500',
                        '/opt/easyaiot/RUNTIME-HI3516DV500',
                        '/opt/easyaiot/hisi-deps',
                    )
                ),
            ):
                lib_path = rcs.runtime_library_path_env('hi3519dv500')
            self.assertIn('/opt/easyaiot/RUNTIME-HI3519DV500/lib', lib_path)
            self.assertIn('/opt/easyaiot/hisi-deps', lib_path)
            self.assertIn('/opt/easyaiot/hisi-deps/lib', lib_path)
            remote = rcs.remote_runtime_library_path('hi3519dv500')
            self.assertIn('/opt/easyaiot/RUNTIME-HI3519DV500/lib:/opt/easyaiot/hisi-deps', remote)

    def test_hisi_rejects_snapshot_contract_instead_of_falling_back(self):
        task = RknnRuntimeIniTest()._task()
        task.runtime_target = 'hi3519dv500'
        with self.assertRaisesRegex(ValueError, 'realtime'):
            rcs.generate_runtime_inis(task, log_path='', write_local=False)


class Sunrise5RuntimeTest(unittest.TestCase):
    def _task(self):
        task = RknnRuntimeIniTest()._task()
        task.runtime_target = 'sunrise5'
        task.task_type = 'realtime'
        task.model_ids = '[-2]'
        task.model_names = 'x5'
        task.extract_interval = 2
        task.alert_event_enabled = True
        task.alert_class_names = '["person"]'
        task.devices[0].id = 'cam-x5'
        task.devices[0].ai_rtmp_stream = None
        return task

    def test_placement_is_realtime_only_and_supports_local_and_node(self):
        for policy in ('local', 'node'):
            rcs.validate_runtime_task_policy('sunrise5', 'realtime', policy)
        self.assertEqual(rcs.resolve_remote_runtime_target(
            SimpleNamespace(runtime_target='sunrise5', schedule_policy='node')
        ), 'sunrise5')
        for task_type in ('snap', 'patrol'):
            for policy in ('local', 'node'):
                with self.subTest(task_type=task_type, policy=policy):
                    with self.assertRaisesRegex(ValueError, '只开放实时'):
                        rcs.validate_runtime_task_policy('sunrise5', task_type, policy)
        with self.assertRaisesRegex(ValueError, '本机部署或指定节点'):
            rcs.validate_runtime_task_policy('sunrise5', 'realtime', 'auto')

    def test_ini_uses_sunrise5_target_bpu_bin_http_and_optional_rtmp(self):
        task = self._task()
        with tempfile.TemporaryDirectory() as tmp:
            model_path = Path(tmp) / 'yolov8_640x640_nv12.bin'
            model_path.write_bytes(b'\x08\x01\x10\x01' + b'\x00' * 64)
            names_path = Path(tmp) / 'coco.names'
            names_path.write_text('person\ncar\n', encoding='utf-8')
            env = {
                'RUNTIME_SUNRISE5_CONFIG_DIR': str(Path(tmp) / 'config'),
                'RUNTIME_SUNRISE5_MODEL_PATH': str(model_path),
                'RUNTIME_SUNRISE5_CLASSES_PATH': str(names_path),
                'ALGO_BUS_TRANSPORT': 'mqtt',
            }
            with patch.dict(os.environ, env, clear=True), \
                    patch('app.utils.service_urls.resolve_alert_hook_url', return_value='http://video/alert/hook'):
                paths = rcs.generate_runtime_inis(
                    task, log_path=str(Path(tmp) / 'log'),
                    heartbeat_url='http://video:6000/video/algorithm/heartbeat/realtime',
                )
                config = configparser.ConfigParser()
                config.read(paths[0], encoding='utf-8')
                content = Path(paths[0]).read_text(encoding='utf-8')

                task.devices[0].ai_rtmp_stream = 'rtmp://media.example/ai/cam-x5'
                rtmp_paths = rcs.generate_runtime_inis(
                    task, log_path=str(Path(tmp) / 'log'),
                    heartbeat_url='http://video:6000/video/algorithm/heartbeat/realtime',
                )
                rtmp_config = configparser.ConfigParser()
                rtmp_config.read(rtmp_paths[0], encoding='utf-8')

            self.assertEqual(config['task']['target'], 'sunrise5')
            self.assertEqual(config['ai']['model_path'], str(model_path))
            self.assertEqual(config['ai']['classes_path'], str(names_path))
            self.assertEqual(config['ai']['model_id'], '-2')
            self.assertEqual(config['ai']['frame_skip'], '2')
            self.assertEqual(config['video_task']['algo_bus_transport'], 'http',)
            self.assertEqual(config['mqtt']['transport'], 'http')
            self.assertEqual(
                config['alarm']['alert_hook_url'],
                'http://video:6000/video/alert/hook',
            )
            self.assertEqual(
                config['video_task']['heartbeat_url'],
                'http://video:6000/video/algorithm/heartbeat/realtime',
            )
            self.assertFalse(config['features'].getboolean('enable_rtmp'))
            self.assertEqual(config['video'].get('rtmp_url', ''), '')
            self.assertNotIn('[hisi]', content)
            self.assertNotIn('[rk3588]', content)
            self.assertNotIn('prefer_gpu=', content)
            self.assertEqual(rtmp_config['video']['rtmp_url'], 'rtmp://media.example/ai/t901_cam-x5')
            self.assertTrue(rtmp_config['features'].getboolean('enable_rtmp'))

    def test_remote_runtime_paths_and_command_check_sunrise5_env_and_models(self):
        from app.services import runtime_placement_service as placement

        self.assertEqual(
            rcs.remote_runtime_bin('sunrise5'),
            '/opt/easyaiot/RUNTIME-SUNRISE5/bin/RUNTIME',
        )
        self.assertEqual(
            rcs.remote_runtime_library_path('sunrise5'),
            '/opt/easyaiot/RUNTIME-SUNRISE5/lib:/usr/hobot/lib:/usr/lib/aarch64-linux-gnu',
        )
        command = placement.remote_runtime_command(
            '/opt/easyaiot/RUNTIME-SUNRISE5/bin/RUNTIME',
            ['/opt/easyaiot/RUNTIME-SUNRISE5/config/task.ini'],
            'sunrise5',
            models=[(7, '/opt/easyaiot/VIDEO/data/models/7/model.bin',
                     '/opt/easyaiot/VIDEO/data/models/7/model.names')],
        )
        shell = command[-1]
        self.assertIn('/etc/easyaiot/runtime-sunrise5/runtime.env', shell)
        self.assertIn('/opt/easyaiot/RUNTIME-SUNRISE5/env.sh', shell)
        self.assertIn('test -r /opt/easyaiot/VIDEO/data/models/7/model.bin', shell)
        self.assertIn('test -r /opt/easyaiot/VIDEO/data/models/7/model.names', shell)
        self.assertIn('exec /opt/easyaiot/RUNTIME-SUNRISE5/bin/RUNTIME', shell)


class AscendRuntimeTaskTest(unittest.TestCase):
    def test_detects_supported_socs_and_rejects_other_ascend_devices(self):
        for name, expected in (
            ('310B4', {'ascend310b'}),
            ('Ascend310P3', {'ascend310p'}),
            ('Ascend910B', set()),
            ('310B4 | 310P3', {'ascend310b', 'ascend310p'}),
        ):
            with self.subTest(name=name), patch.object(rcs.shutil, 'which', return_value='/bin/npu-smi'), \
                    patch.object(Path, 'glob', return_value=[Path('/dev/davinci0')]), \
                    patch.object(rcs.subprocess, 'run', return_value=SimpleNamespace(stdout=f'| {name} |')):
                self.assertEqual(rcs._host_ascend_targets.__wrapped__(), expected)
        with patch.dict(os.environ, {}, clear=True), patch.object(rcs, '_host_is_rk3588', return_value=False), \
                patch.object(rcs, '_host_is_bm1684', return_value=False), \
                patch.object(rcs, '_host_is_bm1688', return_value=False), \
                patch.object(rcs, '_host_is_nvidia', return_value=False), \
                patch.object(rcs, '_host_is_amd', return_value=False), \
                patch.object(rcs, '_host_ascend_targets', return_value={'ascend310p'}):
            self.assertEqual(rcs.resolve_runtime_target(requested='auto'), 'ascend310p')
            self.assertEqual(rcs.resolve_runtime_target(requested='ascend'), 'ascend310p')

    def test_detects_atlas_300v_product_with_nonzero_npu_id(self):
        def reply(args, **kwargs):
            command = tuple(args[1:])
            outputs = {
                ('info',): '| Ascend310P4 |',
                ('info', '-l'): 'NPU ID                         : 24',
                ('info', '-t', 'product', '-i', '24'): 'Product Type : Atlas 300V',
            }
            return SimpleNamespace(stdout=outputs[command])

        with patch.object(rcs.shutil, 'which', return_value='/bin/npu-smi'), \
                patch.object(Path, 'glob', return_value=[Path('/dev/davinci24')]), \
                patch.object(rcs.subprocess, 'run', side_effect=reply):
            self.assertEqual(rcs._host_ascend_targets.__wrapped__(), {'ascend300v'})

    def test_detects_atlas_300i_duo_product_with_nonzero_npu_id(self):
        def reply(args, **kwargs):
            command = tuple(args[1:])
            outputs = {
                ('info',): '| Ascend310P3 |',
                ('info', '-l'): 'NPU ID                         : 1',
                ('info', '-t', 'product', '-i', '1'): 'Product Type : Atlas 300I Duo',
            }
            return SimpleNamespace(stdout=outputs[command])

        with patch.object(rcs.shutil, 'which', return_value='/bin/npu-smi'), \
                patch.object(Path, 'glob', return_value=[Path('/dev/davinci0')]), \
                patch.object(rcs.subprocess, 'run', side_effect=reply):
            self.assertEqual(rcs._host_ascend_targets.__wrapped__(), {'ascend300iduo'})

    def test_legacy_ascend_requires_an_unambiguous_family(self):
        task = SimpleNamespace(runtime_target='ascend')
        with patch.dict(os.environ, {}, clear=True), patch.object(
            rcs, '_host_ascend_targets', return_value={'ascend310b', 'ascend310p'}
        ):
            with self.assertRaisesRegex(ValueError, '明确选择'):
                rcs.resolve_runtime_target(task)
            with patch.dict(os.environ, {'EASYAIOT_RUNTIME_TARGET': 'ascend310b'}):
                self.assertEqual(rcs.resolve_runtime_target(task), 'ascend310b')
        with self.assertRaisesRegex(ValueError, '明确选择'):
            rcs.resolve_remote_runtime_target(task)

    def test_task_scope_and_model_limit(self):
        for alias, target, module_family, env_family in (
            ('ascend-310b', 'ascend310b', '310B', '310B'),
            ('Ascend310P3', 'ascend310p', '310P', '310P'),
            ('ascend-300v', 'ascend300v', '310P', '310P'),
            ('atlas-300v', 'ascend300v', '310P', '310P'),
            ('ascend-300i-duo', 'ascend300iduo', '300I-DUO', '300I_DUO'),
            ('atlas300i', 'ascend300iduo', '300I-DUO', '300I_DUO'),
        ):
            with self.subTest(alias=alias):
                self.assertEqual(rcs.parse_runtime_target(alias), target)
                self.assertEqual(rcs.runtime_module_name(target), f'RUNTIME-ASCEND-{module_family}')
                self.assertEqual(rcs.runtime_bin_env_key(target), f'RUNTIME_ASCEND_{env_family}_BIN')
                self.assertEqual(rcs.resolve_remote_runtime_target(
                    SimpleNamespace(runtime_target=target, schedule_policy='node')
                ), target)
                with self.assertRaisesRegex(ValueError, '只开放实时'):
                    rcs.validate_runtime_task_policy(target, 'snap', 'local')
                with self.assertRaisesRegex(ValueError, '16'):
                    rcs.validate_runtime_model_contract(target, range(1, 18))

    def test_local_ini_uses_om_and_http_without_an_rtmp_output(self):
        task = RknnRuntimeIniTest()._task()
        task.runtime_target = 'ascend310p'
        task.task_type = 'realtime'
        task.alert_event_enabled = True
        task.alert_class_names = '["person"]'
        task.model_ids = '[-2]'
        task.devices[0].ai_rtmp_stream = None
        with tempfile.TemporaryDirectory() as tmp:
            model_path = Path(tmp) / 'yolov8n.om'
            model_path.write_bytes(b'om')
            names = Path(tmp) / 'coco.names'
            names.write_text('person\n', encoding='utf-8')
            with patch.dict(os.environ, {
                'RUNTIME_ASCEND_310P_CONFIG_DIR': tmp,
                'RUNTIME_ASCEND_310P_MODEL_PATH': str(model_path),
                'RUNTIME_ASCEND_310P_CLASSES_PATH': str(names),
                'RUNTIME_ASCEND_310P_DEVICE_ID': '1',
                'RUNTIME_ASCEND_310B_MODEL_PATH': str(Path(tmp) / 'wrong-chip.om'),
                'ALGO_BUS_TRANSPORT': 'mqtt',
            }, clear=True), patch('app.utils.service_urls.resolve_alert_hook_url', return_value='http://video/alert'):
                paths = rcs.generate_runtime_inis(task, log_path=tmp, heartbeat_url='http://video/heartbeat')
                config = configparser.ConfigParser()
                config.read(paths[0], encoding='utf-8')
            self.assertEqual(config['ai']['model_path'], str(model_path))
            self.assertEqual(config['task']['target'], 'ascend310p')
            self.assertEqual(config['ascend']['device_id'], '1')
            self.assertEqual(config['ascend']['vdec_channel'], 'auto')
            self.assertEqual(config['alarm']['alert_hook_url'], 'http://video/alert')
            self.assertEqual(config['alarm']['alert_class_names'], '["person"]')
            self.assertEqual(config['video_task']['heartbeat_url'], 'http://video/heartbeat')
            self.assertFalse(config['features'].getboolean('enable_rtmp'))
            self.assertEqual(config['video'].get('rtmp_url', ''), '')
            self.assertNotIn('mqtt', config)

    def test_local_300v_ini_shares_310p_env_and_keeps_target(self):
        task = RknnRuntimeIniTest()._task()
        task.runtime_target = 'ascend300v'
        task.task_type = 'realtime'
        task.model_ids = '[-2]'
        task.devices[0].ai_rtmp_stream = None
        with tempfile.TemporaryDirectory() as tmp:
            model_path = Path(tmp) / 'yolov8n.om'
            model_path.write_bytes(b'om')
            names = Path(tmp) / 'coco.names'
            names.write_text('person\n', encoding='utf-8')
            with patch.dict(os.environ, {
                'RUNTIME_ASCEND_310P_CONFIG_DIR': tmp,
                'RUNTIME_ASCEND_310P_MODEL_PATH': str(model_path),
                'RUNTIME_ASCEND_310P_CLASSES_PATH': str(names),
                'RUNTIME_ASCEND_310P_DEVICE_ID': '2',
                'RUNTIME_ASCEND_300V_MODEL_PATH': str(Path(tmp) / 'legacy-300v.om'),
                'RUNTIME_ASCEND_310B_MODEL_PATH': str(Path(tmp) / 'wrong-chip.om'),
            }, clear=True):
                paths = rcs.generate_runtime_inis(task, log_path=tmp)
                config = configparser.ConfigParser()
                config.read(paths[0], encoding='utf-8')
            self.assertEqual(config['ai']['model_path'], str(model_path))
            self.assertEqual(config['task']['target'], 'ascend300v')
            self.assertEqual(config['ascend']['device_id'], '2')

    def test_local_300i_duo_ini_uses_its_own_env_and_target(self):
        task = RknnRuntimeIniTest()._task()
        task.runtime_target = 'ascend300iduo'
        task.task_type = 'realtime'
        task.model_ids = '[-2]'
        task.devices[0].ai_rtmp_stream = None
        with tempfile.TemporaryDirectory() as tmp:
            model_path = Path(tmp) / 'yolov8n.om'
            model_path.write_bytes(b'om')
            names = Path(tmp) / 'coco.names'
            names.write_text('person\n', encoding='utf-8')
            with patch.dict(os.environ, {
                'RUNTIME_ASCEND_300I_DUO_CONFIG_DIR': tmp,
                'RUNTIME_ASCEND_300I_DUO_MODEL_PATH': str(model_path),
                'RUNTIME_ASCEND_300I_DUO_CLASSES_PATH': str(names),
                'RUNTIME_ASCEND_300I_DUO_DEVICE_ID': '1',
                'RUNTIME_ASCEND_310P_MODEL_PATH': str(Path(tmp) / 'wrong-chip.om'),
            }, clear=True):
                paths = rcs.generate_runtime_inis(task, log_path=tmp)
                config = configparser.ConfigParser()
                config.read(paths[0], encoding='utf-8')
            self.assertEqual(config['ai']['model_path'], str(model_path))
            self.assertEqual(config['task']['target'], 'ascend300iduo')
            self.assertEqual(config['ascend']['device_id'], '1')

    def _generate_300i_duo_inis(self, tmp, camera_count, env_extra=None):
        from types import SimpleNamespace
        task = RknnRuntimeIniTest()._task()
        task.runtime_target = 'ascend300iduo'
        task.task_type = 'realtime'
        task.model_ids = '[-2]'
        task.devices = [SimpleNamespace(
            id=f'cam-{index}',
            name=f'cam-{index}',
            source=f'rtsp://127.0.0.1/live{index}',
            ai_rtmp_stream=None,
        ) for index in range(camera_count)]
        model_path = Path(tmp) / 'yolov8n.om'
        model_path.write_bytes(b'om')
        names = Path(tmp) / 'coco.names'
        names.write_text('person\n', encoding='utf-8')
        env = {
            'RUNTIME_ASCEND_300I_DUO_CONFIG_DIR': tmp,
            'RUNTIME_ASCEND_300I_DUO_MODEL_PATH': str(model_path),
            'RUNTIME_ASCEND_300I_DUO_CLASSES_PATH': str(names),
        }
        env.update(env_extra or {})
        with patch.dict(os.environ, env, clear=True):
            paths = rcs.generate_runtime_inis(task, log_path=tmp)
        configs = []
        for path in paths:
            config = configparser.ConfigParser()
            config.read(path, encoding='utf-8')
            configs.append(config)
        return configs

    def test_300i_duo_default_distributes_streams_across_both_chips(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(rcs, '_ascend_device_counter', itertools.count()):
                configs = self._generate_300i_duo_inis(tmp, 2)
        self.assertEqual([config['ascend']['device_id'] for config in configs], ['0', '1'])
        self.assertEqual(len({config['task']['control_port'] for config in configs}), 2)

    def test_300i_duo_explicit_device_id_pins_every_stream(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(rcs, '_ascend_device_counter', itertools.count()):
                configs = self._generate_300i_duo_inis(
                    tmp, 2, {'RUNTIME_ASCEND_300I_DUO_DEVICE_ID': '1'}
                )
        self.assertEqual([config['ascend']['device_id'] for config in configs], ['1', '1'])

    def test_300i_duo_device_count_override_and_validation(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(rcs, '_ascend_device_counter', itertools.count()):
                configs = self._generate_300i_duo_inis(
                    tmp, 3, {'RUNTIME_ASCEND_300I_DUO_DEVICE_COUNT': '3'}
                )
        self.assertEqual(
            [config['ascend']['device_id'] for config in configs], ['0', '1', '2']
        )
        with patch.dict(os.environ, {'RUNTIME_ASCEND_300I_DUO_DEVICE_COUNT': '0'}, clear=True):
            with self.assertRaisesRegex(ValueError, '1–16'):
                rcs._ascend_device_count('ascend300iduo')
        with patch.dict(os.environ, {'RUNTIME_ASCEND_300I_DUO_DEVICE_COUNT': 'two'}, clear=True):
            with self.assertRaisesRegex(ValueError, '正整数'):
                rcs._ascend_device_count('ascend300iduo')

    def test_cached_om_has_ordered_labels_when_model_service_is_unavailable(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            model, names = directory / 'model.om', directory / 'model.names'
            model.write_bytes(b'om')
            names.write_text('person\ncar\n', encoding='utf-8')
            with patch.object(rcs, '_fetch_model_record', return_value=None):
                self.assertEqual(rcs._resolve_ascend_model(7, directory), (str(model), str(names)))

    def test_launch_sources_cann_from_the_selected_module(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for module_chip, value, target in (
                ('310B', '310B', 'ascend310b'),
                ('310P', '310P', 'ascend310p'),
                ('310P', '310P', 'ascend300v'),
                ('300I-DUO', '300I_DUO', 'ascend300iduo'),
            ):
                module = root / f'RUNTIME-ASCEND-{module_chip}'
                script = module / 'scripts' / 'cann_env.sh'
                script.parent.mkdir(parents=True, exist_ok=True)
                script.write_text(f'load_cann_env() {{ export ASCEND_TEST_VALUE={value}; }}\n', encoding='utf-8')
                binary = _write_executable(module / 'build' / 'RUNTIME')
                binary.write_text(
                    '#!/bin/sh\nprintf "%s\\n%s\\n" "$ASCEND_TEST_VALUE" "$1"\n',
                    encoding='utf-8',
                )
                ini = module / 'local task.ini'
                with patch.object(rcs, '_repo_root', return_value=root):
                    cmd = rcs.runtime_launch_command(str(binary), str(ini), target)
                result = subprocess.run(cmd, capture_output=True, check=True, text=True)
                self.assertEqual(result.stdout.splitlines(), [value, str(ini)])


if __name__ == '__main__':
    unittest.main()
