"""Hardware-runtime deployment script regression tests."""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


VIDEO_DIR = Path(__file__).resolve().parent
REPO_ROOT = VIDEO_DIR.parent


def _write_executable(path: Path, content: str = "#!/bin/sh\nexit 0\n") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    path.chmod(0o755)
    return path


class RuntimeComposeMountTest(unittest.TestCase):
    def test_ascend_targets_wire_distinct_binaries_and_cann(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            script = root / 'VIDEO' / 'scripts' / 'ensure_runtime_cpp.sh'
            script.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(VIDEO_DIR / 'scripts' / script.name, script)
            cann_env = _write_executable(root / 'cann' / 'set_env.sh')
            for env_chip, module_chip, target, alias in (
                ('310B', '310B', 'ascend310b', 'ascend-310b'),
                ('310P', '310P', 'ascend310p', 'Ascend310P3'),
                ('310P', '310P', 'ascend300v', 'ascend300v'),
                ('300I_DUO', '300I-DUO', 'ascend300iduo', 'ascend300iduo'),
            ):
                with self.subTest(chip=env_chip):
                    module = root / f'RUNTIME-ASCEND-{module_chip}'
                    helper = module / 'scripts' / 'cann_env.sh'
                    helper.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(REPO_ROOT / module.name / 'scripts' / helper.name, helper)
                    build_dir = root / f'custom {env_chip} build'
                    _write_executable(build_dir / 'RUNTIME')
                    env = {
                        **os.environ,
                        'EASYAIOT_ROOT': str(root),
                        'EASYAIOT_RUNTIME_TARGET': alias,
                        'ASCEND_CANN_ENV': str(cann_env),
                        f'ASCEND_{env_chip}_BUILD_DIR': str(build_dir),
                        f'RUNTIME_ASCEND_{env_chip}_DEVICE_ID': '1',
                        'ASCEND_VISIBLE_DEVICES': '3',
                    }
                    subprocess.run(['bash', str(script), 'wire'], check=True, env=env, capture_output=True, text=True)
                    override = (root / 'VIDEO' / '.docker-compose.runtime.override.yaml').read_text(encoding='utf-8')
                    self.assertTrue((module / 'config').is_dir())
                    self.assertIn('runtime: ascend', override)
                    self.assertIn('ASCEND_VISIBLE_DEVICES=3', override)
                    self.assertIn('ASCEND_ALLOW_LINK=True', override)
                    self.assertIn(f'{cann_env.parent}:{cann_env.parent}:ro', override)
                    self.assertIn(f'"{build_dir}:/opt/easyaiot/{module.name}/build:ro"', override)
                    self.assertIn(f'"{module}:/opt/easyaiot/{module.name}:ro"', override)
                    parent_mounts = [line for line in override.splitlines() if ':/opt/easyaiot/' in line]
                    self.assertEqual(len(parent_mounts), 3)
                    self.assertIn(f'EASYAIOT_RUNTIME_TARGET={target}', override)
                    self.assertIn(f'RUNTIME_ASCEND_{env_chip}_DEVICE_ID=1', override)
                    self.assertIn(f'RUNTIME_ASCEND_{env_chip}_BIN=/opt/easyaiot/{module.name}/build/RUNTIME', override)
                    self.assertNotIn('RUNTIME_ASCEND_BIN=', override)

    def test_300i_duo_default_wires_both_chips_without_pinning_one_device(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            script = root / 'VIDEO' / 'scripts' / 'ensure_runtime_cpp.sh'
            script.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(VIDEO_DIR / 'scripts' / script.name, script)
            cann_env = _write_executable(root / 'cann' / 'set_env.sh')
            module = root / 'RUNTIME-ASCEND-300I-DUO'
            helper = module / 'scripts' / 'cann_env.sh'
            helper.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(REPO_ROOT / module.name / 'scripts' / helper.name, helper)
            _write_executable(module / 'build' / 'RUNTIME')
            env = {
                key: value for key, value in os.environ.items()
                if not key.startswith('RUNTIME_ASCEND_') and key != 'ASCEND_VISIBLE_DEVICES'
            }
            env.update({
                'EASYAIOT_ROOT': str(root),
                'EASYAIOT_RUNTIME_TARGET': 'ascend300iduo',
                'ASCEND_CANN_ENV': str(cann_env),
            })
            subprocess.run(['bash', str(script), 'wire'], check=True, env=env, capture_output=True)
            override = (root / 'VIDEO' / '.docker-compose.runtime.override.yaml').read_text(encoding='utf-8')
            self.assertIn('ASCEND_VISIBLE_DEVICES=0,1', override)
            self.assertNotIn('RUNTIME_ASCEND_300I_DUO_DEVICE_ID=', override)
            env['RUNTIME_ASCEND_300I_DUO_DEVICE_COUNT'] = '2'
            subprocess.run(['bash', str(script), 'wire'], check=True, env=env, capture_output=True)
            override = (root / 'VIDEO' / '.docker-compose.runtime.override.yaml').read_text(encoding='utf-8')
            self.assertIn('RUNTIME_ASCEND_300I_DUO_DEVICE_COUNT=2', override)

    def test_rockchip_wire_selects_the_target_module_and_builtin_model(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            script = root / 'VIDEO' / 'scripts' / 'ensure_runtime_cpp.sh'
            script.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(VIDEO_DIR / 'scripts' / script.name, script)
            for chip in ('RK3568', 'RK3576', 'RK3588'):
                module = root / f'RUNTIME-{chip}'
                _write_executable(module / 'build' / 'RUNTIME')
                (module / 'models').mkdir()
                model = f'yolov8n-{chip.lower()}-int8.rknn'
                (module / 'models' / model).write_bytes(b'rknn')
                env = {**os.environ, 'EASYAIOT_ROOT': str(root), 'EASYAIOT_RUNTIME_TARGET': chip.lower()}
                subprocess.run(['bash', str(script), 'wire'], check=True, env=env, capture_output=True)
                override = root / 'VIDEO' / '.docker-compose.runtime.override.yaml'
                rendered = override.read_text(encoding='utf-8')
                prefix = f'/opt/easyaiot/RUNTIME-{chip}'
                self.assertIn(f'RUNTIME_{chip}_BIN={prefix}/build/RUNTIME', rendered)
                self.assertIn(f'RUNTIME_{chip}_MODEL_PATH={prefix}/models/{model}', rendered)

    def test_rockchip_wire_clears_stale_hardware_env_keys(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            script = root / 'VIDEO' / 'scripts' / 'ensure_runtime_cpp.sh'
            script.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(VIDEO_DIR / 'scripts' / script.name, script)
            module = root / 'RUNTIME-RK3576'
            _write_executable(module / 'build' / 'RUNTIME')
            (module / 'models').mkdir()
            (module / 'models' / 'yolov8n-rk3576-int8.rknn').write_bytes(b'rknn')
            env_file = root / 'VIDEO' / '.env.docker'
            env_file.write_text(
                '\n'.join(
                    [
                        'EASYAIOT_RUNTIME_TARGET=bm1688',
                        'RUNTIME_RK3568_BIN=/stale/rk3568',
                        'RUNTIME_RK3568_MODEL_PATH=/stale/rk3568.rknn',
                        'RUNTIME_RK3588_CLASSES_PATH=/stale/coco.names',
                        'RUNTIME_BM1684_BIN=/stale/bm1684',
                        'RUNTIME_BM1684_MODEL_PATH=/stale/bm1684.bmodel',
                        'RUNTIME_BM1688_BIN=/stale/bm1688',
                        'RUNTIME_BM1688_CLASSES_PATH=/stale/coco.names',
                        'RUNTIME_NVIDIA_BIN=/stale/nvidia',
                        'RUNTIME_NVIDIA_MODEL_PATH=/stale/yolov8n.engine',
                        'RUNTIME_ASCEND_310B_BIN=/stale/ascend',
                        'RUNTIME_ASCEND_310P_MODEL_PATH=/stale/ascend.om',
                        'RUNTIME_ASCEND_300V_BIN=/stale/ascend300v',
                        'RUNTIME_ASCEND_300V_MODEL_PATH=/stale/ascend300v.om',
                        'RUNTIME_ASCEND_300I_DUO_BIN=/stale/ascend300iduo',
                        'RUNTIME_ASCEND_300I_DUO_MODEL_PATH=/stale/ascend300iduo.om',
                        'RUNTIME_BIN=/stale/generic',
                    ]
                )
                + '\n',
                encoding='utf-8',
            )
            env = {**os.environ, 'EASYAIOT_ROOT': str(root), 'EASYAIOT_RUNTIME_TARGET': 'rk3576'}
            subprocess.run(['bash', str(script), 'wire'], check=True, env=env, capture_output=True)
            values = dict(
                line.split('=', 1) for line in env_file.read_text(encoding='utf-8').splitlines() if '=' in line
            )
            self.assertEqual(values['EASYAIOT_RUNTIME_TARGET'], 'rk3576')
            self.assertEqual(values['RUNTIME_RK3576_BIN'], f'{module}/build/RUNTIME')
            self.assertEqual(
                values['RUNTIME_RK3576_MODEL_PATH'],
                '/opt/easyaiot/RUNTIME-RK3576/models/yolov8n-rk3576-int8.rknn',
            )
            for key in (
                'RUNTIME_RK3568_BIN',
                'RUNTIME_RK3568_MODEL_PATH',
                'RUNTIME_RK3588_CLASSES_PATH',
                'RUNTIME_BM1684_BIN',
                'RUNTIME_BM1684_MODEL_PATH',
                'RUNTIME_BM1688_BIN',
                'RUNTIME_BM1688_CLASSES_PATH',
                'RUNTIME_NVIDIA_BIN',
                'RUNTIME_NVIDIA_MODEL_PATH',
                'RUNTIME_ASCEND_310B_BIN',
                'RUNTIME_ASCEND_310P_MODEL_PATH',
                'RUNTIME_ASCEND_300V_BIN',
                'RUNTIME_ASCEND_300V_MODEL_PATH',
                'RUNTIME_ASCEND_300I_DUO_BIN',
                'RUNTIME_ASCEND_300I_DUO_MODEL_PATH',
                'RUNTIME_BIN',
            ):
                self.assertEqual(values.get(key), '', key)

    def test_bm1684_and_bm1688_wire_separate_builds_and_models(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            script = root / 'VIDEO' / 'scripts' / 'ensure_runtime_cpp.sh'
            script.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(VIDEO_DIR / 'scripts' / script.name, script)
            classes = root / 'RUNTIME-BM1688' / 'models' / 'coco.names'
            classes.parent.mkdir(parents=True)
            classes.write_text('person\n', encoding='utf-8')
            for chip, model_file in (
                ('BM1684', 'yolov8n-bm1684.bmodel'),
                ('BM1688', 'yolov8n-bm1688-int8-4b.bmodel'),
            ):
                with self.subTest(chip=chip):
                    module = root / f'RUNTIME-{chip}'
                    helper = module / 'scripts' / f'{chip.lower()}_preflight.sh'
                    helper.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(REPO_ROOT / module.name / 'scripts' / helper.name, helper)
                    _write_executable(module / 'build' / 'RUNTIME')
                    (module / 'models').mkdir(exist_ok=True)
                    (module / 'models' / model_file).write_bytes(b'bmodel')
                    env = {**os.environ, 'EASYAIOT_ROOT': str(root), 'EASYAIOT_RUNTIME_TARGET': chip.lower()}
                    subprocess.run(['bash', str(script), 'wire'], check=True, env=env, capture_output=True)
                    override = root / 'VIDEO' / '.docker-compose.runtime.override.yaml'
                    rendered = override.read_text(encoding='utf-8')
                    container = f'/opt/easyaiot/RUNTIME-{chip}'
                    self.assertIn(f'RUNTIME_{chip}_BIN={container}/build/RUNTIME', rendered)
                    self.assertIn(f'RUNTIME_{chip}_MODEL_PATH={container}/models/{model_file}', rendered)
                    self.assertIn('/opt/sophon/sophon-ffmpeg-latest/lib', rendered)
                    self.assertIn(f'{module}/config:{container}/config:rw', rendered)
                    self.assertNotIn('[WARNING]', rendered)
                    self.assertEqual((module / 'models' / 'coco.names').read_text(), 'person\n')

    def test_nvidia_nested_mountpoints_exist_before_readonly_parent_mount(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "easyaiot"
            script = root / "VIDEO" / "scripts" / "ensure_runtime_cpp.sh"
            script.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(VIDEO_DIR / "scripts" / "ensure_runtime_cpp.sh", script)
            _write_executable(root / "RUNTIME-NVIDIA" / "build" / "RUNTIME")

            env = os.environ.copy()
            env.update(
                {
                    "EASYAIOT_ROOT": str(root),
                    "EASYAIOT_RUNTIME_TARGET": "nvidia",
                }
            )
            subprocess.run(
                ["bash", str(script), "wire"],
                check=True,
                env=env,
                capture_output=True,
                text=True,
            )

            module_dir = root / "RUNTIME-NVIDIA"
            self.assertTrue((module_dir / "config").is_dir())
            self.assertTrue((module_dir / "lib").is_dir())
            override = root / "VIDEO" / ".docker-compose.runtime.override.yaml"
            self.assertIn(
                f"{module_dir}:/opt/easyaiot/RUNTIME-NVIDIA:ro",
                override.read_text(encoding="utf-8"),
            )


class AmdComposeMountTest(unittest.TestCase):
    def _prepare_tree(self, root: Path):
        script = root / 'VIDEO' / 'scripts' / 'ensure_runtime_cpp.sh'
        script.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(VIDEO_DIR / 'scripts' / script.name, script)
        gpu_module = root / 'RUNTIME-AMD-GPU'
        _write_executable(gpu_module / 'build' / 'RUNTIME')
        (gpu_module / 'models').mkdir(parents=True)
        (gpu_module / 'models' / 'coco.names').write_text('person\n', encoding='utf-8')
        npu_module = root / 'RUNTIME-AMD-NPU'
        _write_executable(npu_module / 'build' / 'RUNTIME')
        (npu_module / 'models').mkdir(parents=True)
        (npu_module / 'models' / 'coco.names').write_text('person\n', encoding='utf-8')
        runtime_repo = root / 'RUNTIME'
        (runtime_repo / 'scripts').mkdir(parents=True)
        (runtime_repo / 'scripts' / 'ensure_onnx_model.py').write_text('', encoding='utf-8')
        deps = root / 'rtamd-deps'
        for relative in ('ort/lib', 'rocm/lib', 'rocm/lib/migraphx/lib', 'miopen/lib'):
            (deps / relative).mkdir(parents=True)
        npu_deps = npu_module / 'deps' / 'ryzenai'
        (npu_deps / 'deployment' / 'lib').mkdir(parents=True)
        (npu_deps / 'voe-4.0-linux_x86_64').mkdir(parents=True)
        gufo = root / 'gufo-runtime'
        (gufo / 'rln8-hipblaslt-gfx1150-gfx1151' / 'lib').mkdir(parents=True)
        return script, gpu_module, npu_module, runtime_repo, deps, npu_deps, gufo

    def test_amd_install_stages_an_independent_service(self):
        for chip, prefix in (('GPU', 'EASYAIOT_AMD'), ('NPU', 'EASYAIOT_AMD_NPU')):
            module = REPO_ROOT / f'RUNTIME-AMD-{chip}'
            if not module.is_dir():
                continue
            with self.subTest(chip=chip), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                source = root / 'source' / module.name
                for directory in ('config', 'systemd', 'models'):
                    shutil.copytree(module / directory, source / directory)
                shutil.copy2(module / 'install_linux.sh', source)
                # 安装路径测试不访问真实设备、服务管理器或系统安装目录。
                _write_executable(source / 'scripts' / ('amd_preflight.sh' if chip == 'GPU' else 'amd_npu_preflight.sh'))
                _write_executable(source / 'output/RUNTIME')
                libs = source / ('deps/ort/lib' if chip == 'GPU' else 'deps/ryzenai/deployment/lib')
                libs.mkdir(parents=True)
                (libs / 'libonnxruntime.so').touch()
                (source / 'deps/env.sh').write_text(f'export LD_LIBRARY_PATH="{libs}"\n')
                prefix_dir = root / 'installed' / module.name
                env = {
                    **os.environ,
                    f'{prefix}_INSTALL_DIR': str(prefix_dir),
                    f'{prefix}_CONFIG_DIR': str(root / 'tasks'),
                    f'{prefix}_ENV_FILE': str(root / 'tasks/runtime.env'),
                    f'{prefix}_BUILD_DIR': str(source / 'output'),
                    f'{prefix}_SYSTEMD_DIR': str(root / 'units'),
                    f'{prefix}_DEPS_DIR': str(source / 'deps'),
                }
                example = (source / 'config/config.example.ini').read_text()
                ini = root / 'camera.ini'
                ini.write_text(example)
                subprocess.run(['bash', str(source / 'install_linux.sh'), 'install', str(ini), 'cam'],
                               env=env, capture_output=True, check=True)
                shutil.rmtree(source)
                self.assertTrue(os.access(prefix_dir / 'bin/RUNTIME', os.X_OK))
                self.assertTrue((prefix_dir / 'models/coco.names').is_file())
                self.assertIn(f'{prefix_dir}/models/', (root / 'tasks/cam.ini').read_text())
                installed_libs = prefix_dir / libs.relative_to(source)
                self.assertTrue((installed_libs / 'libonnxruntime.so').is_file())
                env_text = (root / 'tasks/runtime.env').read_text()
                self.assertIn(str(installed_libs), env_text)
                self.assertNotIn(str(source), env_text)
                self.assertNotIn('export ', env_text)
                unit = next((root / 'units').glob('*.service')).read_text()
                self.assertIn(f'ExecStart={prefix_dir}/bin/RUNTIME', unit)
                self.assertIn(f'EnvironmentFile={root}/tasks/runtime.env', unit)
                if chip == 'NPU':
                    self.assertTrue((prefix_dir / 'config/vaiml_config.json').is_file())

    def test_amd_single_module_deployment(self):
        for target, module, other, env_prefix in (
            ('amd', 'RUNTIME-AMD-GPU', 'RUNTIME-AMD-NPU', 'RUNTIME_AMD'),
            ('amd-npu', 'RUNTIME-AMD-NPU', 'RUNTIME-AMD-GPU', 'RUNTIME_AMD_NPU'),
        ):
            with self.subTest(target=target), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                script = root / 'VIDEO/scripts/ensure_runtime_cpp.sh'
                script.parent.mkdir(parents=True)
                shutil.copy2(VIDEO_DIR / 'scripts' / script.name, script)
                module_dir = root / module
                _write_executable(module_dir / 'bin/RUNTIME')
                (module_dir / 'deps/ryzenai/deployment/lib').mkdir(parents=True)
                (module_dir / 'deps/rocm/lib').mkdir(parents=True)
                env = {**os.environ, 'HOME': tmp, 'EASYAIOT_ROOT': tmp, 'EASYAIOT_RUNTIME_TARGET': target}
                subprocess.run(['bash', str(script)], check=True, env=env, capture_output=True)
                override = (root / 'VIDEO/.docker-compose.runtime.override.yaml').read_text()
                self.assertIn(f'{env_prefix}_BIN=/opt/easyaiot/{module}/bin/RUNTIME', override)
                self.assertNotIn(other, override)
                self.assertNotIn('/opt/easyaiot/RUNTIME:', override)
                self.assertNotIn('WARNING', override)
                if target == 'amd-npu':
                    self.assertNotIn('rtamd-deps', override)
                    self.assertIn(f'{module}/deps/rocm/lib:ro', override)
                else:
                    self.assertNotIn('ryzenai-deps', override)
                env['EASYAIOT_RUNTIME_TARGET'] = 'amd' if target == 'amd-npu' else 'amd-npu'
                result = subprocess.run(['bash', str(script), 'wire'], env=env, capture_output=True)
                self.assertNotEqual(result.returncode, 0)

    def test_amd_wire_mounts_gpu_and_npu_runtime_deps_and_devices(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            script, gpu_module, npu_module, runtime_repo, deps, npu_deps, gufo = self._prepare_tree(root)
            env = {
                **os.environ,
                'EASYAIOT_ROOT': str(root),
                'EASYAIOT_RUNTIME_TARGET': 'amd-npu',
                'EASYAIOT_AMD_DEPS_DIR': str(deps),
                'EASYAIOT_AMD_NPU_DEPS_DIR_HOST': str(npu_deps),
                'EASYAIOT_AMD_GUFO_RUNTIME': str(gufo),
            }
            subprocess.run(['bash', str(script), 'wire'], check=True, env=env, capture_output=True, text=True)
            override = (root / 'VIDEO' / '.docker-compose.runtime.override.yaml').read_text(encoding='utf-8')
            env_docker = (root / 'VIDEO' / '.env.docker').read_text(encoding='utf-8')
            self.assertIn(f'{gpu_module}:/opt/easyaiot/RUNTIME-AMD-GPU:ro', override)
            self.assertIn(f'{gpu_module}/config:/opt/easyaiot/RUNTIME-AMD-GPU/config:rw', override)
            self.assertIn(f'{npu_module}:/opt/easyaiot/RUNTIME-AMD-NPU:ro', override)
            self.assertIn(f'{npu_module}/config:/opt/easyaiot/RUNTIME-AMD-NPU/config:rw', override)
            self.assertIn(f'{npu_deps}:/opt/easyaiot/ryzenai-deps:ro', override)
            self.assertIn(f'{deps}:/opt/easyaiot/rtamd-deps:ro', override)
            self.assertIn(f'{gufo}:/opt/easyaiot/gufo-runtime:ro', override)
            self.assertNotIn(f'{runtime_repo}:/opt/easyaiot/RUNTIME:ro', override)
            self.assertIn('EASYAIOT_RUNTIME_TARGET=amd-npu', override)
            self.assertIn('RUNTIME_AMD_BIN=/opt/easyaiot/RUNTIME-AMD-GPU/build/RUNTIME', override)
            self.assertIn('RUNTIME_AMD_CONFIG_DIR=/opt/easyaiot/RUNTIME-AMD-GPU/config', override)
            self.assertIn('RUNTIME_AMD_CLASSES_PATH=/opt/easyaiot/RUNTIME-AMD-GPU/models/coco.names', override)
            self.assertIn('RUNTIME_AMD_NPU_BIN=/opt/easyaiot/RUNTIME-AMD-NPU/build/RUNTIME', override)
            self.assertIn('RUNTIME_AMD_NPU_CONFIG_DIR=/opt/easyaiot/RUNTIME-AMD-NPU/config', override)
            self.assertIn('RUNTIME_AMD_NPU_CLASSES_PATH=/opt/easyaiot/RUNTIME-AMD-NPU/models/coco.names', override)
            self.assertIn('EASYAIOT_AMD_DEPS_DIR=/opt/easyaiot/rtamd-deps', override)
            self.assertIn('EASYAIOT_AMD_NPU_DEPS_DIR=/opt/easyaiot/RUNTIME-AMD-NPU/deps', override)
            self.assertIn('RUNTIME_AMD_NPU_CONFIG_FILE=/opt/easyaiot/RUNTIME-AMD-NPU/config/vaiml_config.json', override)
            self.assertIn('RYZEN_AI_INSTALLATION_PATH=/opt/easyaiot/ryzenai-deps', override)
            self.assertIn('EASYAIOT_AMD_NPU_RYZENAI_ROOT=/opt/easyaiot/ryzenai-deps', override)
            self.assertIn('XILINX_XRT=/opt/xilinx/xrt', override)
            self.assertIn('IPC_LOCK', override)
            self.assertIn('EASYAIOT_AMD_GUFO_RUNTIME=/opt/easyaiot/gufo-runtime', override)
            # ROCm/MIGraphX 库由 VIDEO 仅为目标子进程注入 LD_LIBRARY_PATH，
            # 不写入容器全局环境，避免覆盖 PyTorch ROCm wheel 自带库。
            self.assertNotIn('LD_LIBRARY_PATH', override)
            self.assertIn('LIBVA_DRIVER_NAME=radeonsi', override)
            self.assertIn('EASYAIOT_RUNTIME_TARGET=amd-npu', env_docker)
            self.assertIn('RUNTIME_AMD_NPU_BIN=/opt/easyaiot/RUNTIME-AMD-NPU/build/RUNTIME', env_docker)

    def test_amd_gpu_wire_uses_gpu_runtime_as_default_target(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            script, gpu_module, _npu_module, _runtime_repo, deps, npu_deps, gufo = self._prepare_tree(root)
            env = {
                **os.environ,
                'EASYAIOT_ROOT': str(root),
                'EASYAIOT_RUNTIME_TARGET': 'amd',
                'EASYAIOT_AMD_DEPS_DIR': str(deps),
                'EASYAIOT_AMD_NPU_DEPS_DIR_HOST': str(npu_deps),
                'EASYAIOT_AMD_GUFO_RUNTIME': str(gufo),
            }
            subprocess.run(['bash', str(script), 'wire'], check=True, env=env, capture_output=True, text=True)
            override = (root / 'VIDEO' / '.docker-compose.runtime.override.yaml').read_text(encoding='utf-8')
            self.assertIn('EASYAIOT_RUNTIME_TARGET=amd\n', override)
            self.assertIn(f'{gpu_module}:/opt/easyaiot/RUNTIME-AMD-GPU:ro', override)
            self.assertIn('RUNTIME_AMD_BIN=/opt/easyaiot/RUNTIME-AMD-GPU/build/RUNTIME', override)
            self.assertIn('RUNTIME_AMD_NPU_BIN=/opt/easyaiot/RUNTIME-AMD-NPU/build/RUNTIME', override)

    def test_amd_wire_defaults_to_module_deps_and_home_gufo(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            script, gpu_module, _npu_module, _runtime_repo, deps, _npu_deps, gufo = self._prepare_tree(root)
            home = root / 'home'
            for relative in ('ort/lib', 'rocm/lib', 'miopen/lib'):
                (gpu_module / 'deps' / relative).mkdir(parents=True, exist_ok=True)
            default_gufo = home / 'gufo' / 'runtime'
            (default_gufo / 'rln8-hipblaslt-gfx1150-gfx1151' / 'lib').mkdir(parents=True)
            env = {
                key: value for key, value in os.environ.items()
                if key not in ('EASYAIOT_AMD_DEPS_DIR', 'EASYAIOT_AMD_GUFO_RUNTIME')
            }
            env.update({
                'HOME': str(home),
                'EASYAIOT_ROOT': str(root),
                'EASYAIOT_RUNTIME_TARGET': 'amd',
            })
            subprocess.run(['bash', str(script), 'wire'], check=True, env=env, capture_output=True, text=True)
            override = (root / 'VIDEO' / '.docker-compose.runtime.override.yaml').read_text(encoding='utf-8')
            self.assertIn(f'{gpu_module}/deps:/opt/easyaiot/rtamd-deps:ro', override)
            self.assertIn(f'{default_gufo}:/opt/easyaiot/gufo-runtime:ro', override)
            self.assertNotIn('/home/AI600', override)

    def test_switching_away_from_amd_clears_npu_and_dependency_env(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            script, _gpu_module, _npu_module, _runtime_repo, deps, npu_deps, gufo = self._prepare_tree(root)
            env = {
                **os.environ,
                'EASYAIOT_ROOT': str(root),
                'EASYAIOT_RUNTIME_TARGET': 'amd-npu',
                'EASYAIOT_AMD_DEPS_DIR': str(deps),
                'EASYAIOT_AMD_NPU_DEPS_DIR_HOST': str(npu_deps),
                'EASYAIOT_AMD_GUFO_RUNTIME': str(gufo),
            }
            subprocess.run(['bash', str(script), 'wire'], check=True, env=env, capture_output=True, text=True)
            _write_executable(root / 'RUNTIME-NVIDIA' / 'build' / 'RUNTIME')
            env['EASYAIOT_RUNTIME_TARGET'] = 'nvidia'
            subprocess.run(['bash', str(script), 'wire'], check=True, env=env, capture_output=True, text=True)
            values = dict(
                line.split('=', 1)
                for line in (root / 'VIDEO' / '.env.docker').read_text(encoding='utf-8').splitlines()
                if '=' in line
            )
            for key in (
                'RUNTIME_AMD_NPU_BIN',
                'RUNTIME_AMD_NPU_CONFIG_DIR',
                'RUNTIME_AMD_NPU_CLASSES_PATH',
                'RUNTIME_AMD_NPU_CONFIG_FILE',
                'RUNTIME_AMD_NPU_CACHE_DIR',
                'RUNTIME_AMD_NPU_DEVICE',
                'RYZEN_AI_INSTALLATION_PATH',
                'EASYAIOT_AMD_NPU_RYZENAI_ROOT',
                'XILINX_XRT',
                'EASYAIOT_AMD_DEPS_DIR',
                'EASYAIOT_AMD_NPU_DEPS_DIR',
                'EASYAIOT_AMD_GUFO_RUNTIME',
                'GPU_MAX_HW_QUEUES',
            ):
                self.assertEqual(values.get(key), '', key)


class HisiComposeMountTest(unittest.TestCase):
    def _prepare_tree(self, root: Path):
        script = root / 'VIDEO' / 'scripts' / 'ensure_runtime_cpp.sh'
        script.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(VIDEO_DIR / 'scripts' / script.name, script)
        for module_name in ('RUNTIME-HI3519DV500', 'RUNTIME-HI3516DV500'):
            module = root / module_name
            _write_executable(module / 'build' / 'RUNTIME')
            (module / 'models').mkdir(parents=True)
            (module / 'models' / 'coco.names').write_text('person\n', encoding='utf-8')
        deps = root / 'hisi-deps'
        (deps / 'lib').mkdir(parents=True)
        return script, deps

    def test_hisi_wire_mounts_per_chip_module(self):
        for target, prefix, module_name in (
            ('hi3519dv500', 'RUNTIME_HI3519DV500', 'RUNTIME-HI3519DV500'),
            ('hi3516dv500', 'RUNTIME_HI3516DV500', 'RUNTIME-HI3516DV500'),
        ):
            with self.subTest(target=target), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                script, deps = self._prepare_tree(root)
                module = root / module_name
                env = {
                    **os.environ,
                    'EASYAIOT_ROOT': str(root),
                    'EASYAIOT_RUNTIME_TARGET': target,
                    'EASYAIOT_HISI_DEPS_DIR': str(deps),
                }
                subprocess.run(['bash', str(script), 'wire'], check=True, env=env, capture_output=True, text=True)
                override = (root / 'VIDEO' / '.docker-compose.runtime.override.yaml').read_text(encoding='utf-8')
                env_docker = (root / 'VIDEO' / '.env.docker').read_text(encoding='utf-8')
                self.assertIn(f'{module}:/opt/easyaiot/{module_name}:ro', override)
                self.assertIn(f'{module}/config:/opt/easyaiot/{module_name}/config:rw', override)
                self.assertIn(f'{deps}:/opt/easyaiot/hisi-deps:ro', override)
                self.assertNotIn('/opt/easyaiot/RUNTIME:ro', override)
                self.assertIn(f'EASYAIOT_RUNTIME_TARGET={target}', override)
                self.assertIn(f'{prefix}_BIN=/opt/easyaiot/{module_name}/build/RUNTIME', override)
                self.assertIn(f'{prefix}_CONFIG_DIR=/opt/easyaiot/{module_name}/config', override)
                self.assertIn(
                    f'{prefix}_CLASSES_PATH=/opt/easyaiot/{module_name}/models/coco.names', override,
                )
                self.assertIn('EASYAIOT_HISI_DEPS_DIR=/opt/easyaiot/hisi-deps', override)
                self.assertIn('RUNTIME_BIN=\n', override)
                self.assertIn('USE_GPU=false', override)
                self.assertNotIn('LD_LIBRARY_PATH', override)
                self.assertIn(f'EASYAIOT_RUNTIME_TARGET={target}', env_docker)
                self.assertIn(
                    f'{prefix}_BIN=/opt/easyaiot/{module_name}/build/RUNTIME', env_docker,
                )

    def test_switching_to_hisi_clears_other_hardware_env(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            script, deps = self._prepare_tree(root)
            env_file = root / 'VIDEO' / '.env.docker'
            env_file.write_text(
                '\n'.join(
                    [
                        'EASYAIOT_RUNTIME_TARGET=amd-npu',
                        'RUNTIME_AMD_BIN=/stale/amd',
                        'RUNTIME_AMD_NPU_BIN=/stale/amd-npu',
                        'EASYAIOT_AMD_DEPS_DIR=/stale/rtamd-deps',
                        'RUNTIME_ASCEND_310B_BIN=/stale/ascend',
                        'RUNTIME_RK3588_BIN=/stale/rk3588',
                        'RUNTIME_BIN=/stale/generic',
                        'RUNTIME_CONFIG_DIR=/stale/config',
                    ]
                )
                + '\n',
                encoding='utf-8',
            )
            env = {
                **os.environ,
                'EASYAIOT_ROOT': str(root),
                'EASYAIOT_RUNTIME_TARGET': 'hi3519dv500',
                'EASYAIOT_HISI_DEPS_DIR': str(deps),
            }
            subprocess.run(['bash', str(script), 'wire'], check=True, env=env, capture_output=True, text=True)
            values = dict(
                line.split('=', 1) for line in env_file.read_text(encoding='utf-8').splitlines() if '=' in line
            )
            self.assertEqual(values['EASYAIOT_RUNTIME_TARGET'], 'hi3519dv500')
            self.assertEqual(
                values['RUNTIME_HI3519DV500_BIN'], '/opt/easyaiot/RUNTIME-HI3519DV500/build/RUNTIME',
            )
            for key in (
                'RUNTIME_AMD_BIN',
                'RUNTIME_AMD_NPU_BIN',
                'EASYAIOT_AMD_DEPS_DIR',
                'RUNTIME_ASCEND_310B_BIN',
                'RUNTIME_RK3588_BIN',
                'RUNTIME_BIN',
                'RUNTIME_CONFIG_DIR',
            ):
                self.assertEqual(values.get(key), '', key)

    def test_switching_away_from_hisi_clears_hisi_env(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            script, deps = self._prepare_tree(root)
            env = {
                **os.environ,
                'EASYAIOT_ROOT': str(root),
                'EASYAIOT_RUNTIME_TARGET': 'hi3516dv500',
                'EASYAIOT_HISI_DEPS_DIR': str(deps),
            }
            subprocess.run(['bash', str(script), 'wire'], check=True, env=env, capture_output=True, text=True)
            _write_executable(root / 'RUNTIME-NVIDIA' / 'build' / 'RUNTIME')
            env['EASYAIOT_RUNTIME_TARGET'] = 'nvidia'
            subprocess.run(['bash', str(script), 'wire'], check=True, env=env, capture_output=True, text=True)
            values = dict(
                line.split('=', 1)
                for line in (root / 'VIDEO' / '.env.docker').read_text(encoding='utf-8').splitlines()
                if '=' in line
            )
            for key in (
                'RUNTIME_HI3519DV500_BIN',
                'RUNTIME_HI3519DV500_CONFIG_DIR',
                'RUNTIME_HI3519DV500_CLASSES_PATH',
                'RUNTIME_HI3516DV500_BIN',
                'RUNTIME_HI3516DV500_CONFIG_DIR',
                'RUNTIME_HI3516DV500_CLASSES_PATH',
                'EASYAIOT_HISI_DEPS_DIR',
            ):
                self.assertEqual(values.get(key), '', key)


class Sunrise5ComposeMountTest(unittest.TestCase):
    def _prepare_tree(self, root: Path):
        script = root / 'VIDEO' / 'scripts' / 'ensure_runtime_cpp.sh'
        script.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(VIDEO_DIR / 'scripts' / script.name, script)
        module = root / 'RUNTIME-SUNRISE5'
        _write_executable(module / 'build' / 'RUNTIME')
        (module / 'models').mkdir(parents=True)
        (module / 'models' / 'coco.names').write_text('person\n', encoding='utf-8')
        (module / 'models' / 'yolov8_640x640_nv12.bin').write_bytes(b'bin')
        return script, module

    def _fake_ldd(self, root: Path):
        fake_bin = root / 'fake-bin'
        lib_dir = root / 'host-libs'
        lib_dir.mkdir(parents=True)
        for name in ('libmultimedia.so.1', 'libdnn.so', 'libc.so.6'):
            (lib_dir / name).write_bytes(name.encode())
        _write_executable(
            fake_bin / 'ldd',
            '#!/bin/sh\n'
            f'printf "\\tlibmultimedia.so.1 => {lib_dir}/libmultimedia.so.1\\n"\n'
            f'printf "\\tlibdnn.so => {lib_dir}/libdnn.so\\n"\n'
            f'printf "\\tlibc.so.6 => {lib_dir}/libc.so.6\\n"\n',
        )
        return fake_bin

    def test_sunrise5_aliases_wire_runtime_module_and_libs(self):
        for alias in ('sunrise5', 'runtime-sunrise5', 'rdk-x5', 'rdkx5', 'rdk_x5'):
            with self.subTest(alias=alias), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                script, module = self._prepare_tree(root)
                fake_bin = self._fake_ldd(root)
                env = {
                    **os.environ,
                    'PATH': f'{fake_bin}{os.pathsep}{os.environ.get("PATH", "")}',
                    'EASYAIOT_ROOT': str(root),
                    'EASYAIOT_RUNTIME_TARGET': alias,
                }
                subprocess.run(['bash', str(script), 'wire'], check=True, env=env, capture_output=True, text=True)
                override = (root / 'VIDEO' / '.docker-compose.runtime.override.yaml').read_text(encoding='utf-8')
                env_docker = (root / 'VIDEO' / '.env.docker').read_text(encoding='utf-8')
                libs = root / 'VIDEO' / '.runtime-sunrise5-libs'
                self.assertIn(f'{module}:/opt/easyaiot/RUNTIME-SUNRISE5:ro', override)
                self.assertIn(f'{module}/config:/opt/easyaiot/RUNTIME-SUNRISE5/config:rw', override)
                self.assertIn(f'{libs}:/opt/easyaiot/RUNTIME-SUNRISE5/lib:ro', override)
                self.assertIn('EASYAIOT_RUNTIME_TARGET=sunrise5', override)
                self.assertIn(
                    'RUNTIME_SUNRISE5_BIN=/opt/easyaiot/RUNTIME-SUNRISE5/build/RUNTIME', override,
                )
                self.assertIn(
                    'RUNTIME_SUNRISE5_CONFIG_DIR=/opt/easyaiot/RUNTIME-SUNRISE5/config', override,
                )
                self.assertIn(
                    'RUNTIME_SUNRISE5_CLASSES_PATH=/opt/easyaiot/RUNTIME-SUNRISE5/models/coco.names',
                    override,
                )
                self.assertIn(
                    'RUNTIME_SUNRISE5_MODEL_PATH=/opt/easyaiot/RUNTIME-SUNRISE5/models/yolov8_640x640_nv12.bin',
                    override,
                )
                self.assertIn('LD_LIBRARY_PATH=/opt/easyaiot/RUNTIME-SUNRISE5/lib:/usr/hobot/lib:/usr/lib/aarch64-linux-gnu', override)
                self.assertIn('RUNTIME_BIN=\n', override)
                self.assertIn('USE_GPU=false', override)
                self.assertTrue((libs / 'libmultimedia.so.1').is_file())
                self.assertTrue((libs / 'libdnn.so').is_file())
                self.assertFalse((libs / 'libc.so.6').exists())
                self.assertIn('EASYAIOT_RUNTIME_TARGET=sunrise5', env_docker)
                self.assertIn(
                    'RUNTIME_SUNRISE5_BIN=/opt/easyaiot/RUNTIME-SUNRISE5/build/RUNTIME', env_docker,
                )

    def test_sunrise5_mounts_model_dir_when_present(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            script, module = self._prepare_tree(root)
            (module / 'models' / 'yolov8_640x640_nv12.bin').unlink()
            model_dir = root / 'hobot-model'
            model_dir.mkdir()
            (model_dir / 'yolov8_640x640_nv12.bin').write_bytes(b'bin')
            env = {
                **os.environ,
                'EASYAIOT_ROOT': str(root),
                'EASYAIOT_RUNTIME_TARGET': 'sunrise5',
                'EASYAIOT_SUNRISE5_MODEL_DIR': str(model_dir),
            }
            subprocess.run(['bash', str(script), 'wire'], check=True, env=env, capture_output=True, text=True)
            override = (root / 'VIDEO' / '.docker-compose.runtime.override.yaml').read_text(encoding='utf-8')
            self.assertIn(f'{model_dir}:/opt/hobot/model/x5/basic:ro', override)
            self.assertIn(
                'RUNTIME_SUNRISE5_MODEL_PATH=/opt/hobot/model/x5/basic/yolov8_640x640_nv12.bin',
                override,
            )

    def test_switching_to_and_from_sunrise5_clears_other_hardware_env(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            script, module = self._prepare_tree(root)
            env_file = root / 'VIDEO' / '.env.docker'
            env_file.write_text(
                '\n'.join([
                    'EASYAIOT_RUNTIME_TARGET=hi3519dv500',
                    'RUNTIME_HI3519DV500_BIN=/stale/hisi',
                    'RUNTIME_HI3516DV500_MODEL_PATH=/stale/hisi.om',
                    'EASYAIOT_HISI_DEPS_DIR=/stale/hisi-deps',
                    'RUNTIME_RK3588_BIN=/stale/rk3588',
                    'RUNTIME_BIN=/stale/generic',
                    'RUNTIME_CONFIG_DIR=/stale/config',
                    'RUNTIME_SUNRISE5_BIN=/stale/sunrise5',
                    'RUNTIME_SUNRISE5_MODEL_PATH=/stale/x5.bin',
                ]) + '\n',
                encoding='utf-8',
            )
            env = {**os.environ, 'EASYAIOT_ROOT': str(root), 'EASYAIOT_RUNTIME_TARGET': 'sunrise5'}
            subprocess.run(['bash', str(script), 'wire'], check=True, env=env, capture_output=True, text=True)
            values = dict(
                line.split('=', 1) for line in env_file.read_text(encoding='utf-8').splitlines() if '=' in line
            )
            self.assertEqual(values['EASYAIOT_RUNTIME_TARGET'], 'sunrise5')
            self.assertEqual(
                values['RUNTIME_SUNRISE5_BIN'], '/opt/easyaiot/RUNTIME-SUNRISE5/build/RUNTIME',
            )
            for key in (
                'RUNTIME_HI3519DV500_BIN',
                'RUNTIME_HI3516DV500_MODEL_PATH',
                'EASYAIOT_HISI_DEPS_DIR',
                'RUNTIME_RK3588_BIN',
                'RUNTIME_BIN',
                'RUNTIME_CONFIG_DIR',
            ):
                self.assertEqual(values.get(key), '', key)

            _write_executable(root / 'RUNTIME-NVIDIA' / 'build' / 'RUNTIME')
            env['EASYAIOT_RUNTIME_TARGET'] = 'nvidia'
            subprocess.run(['bash', str(script), 'wire'], check=True, env=env, capture_output=True, text=True)
            values = dict(
                line.split('=', 1) for line in env_file.read_text(encoding='utf-8').splitlines() if '=' in line
            )
            for key in (
                'RUNTIME_SUNRISE5_BIN',
                'RUNTIME_SUNRISE5_CONFIG_DIR',
                'RUNTIME_SUNRISE5_CLASSES_PATH',
                'RUNTIME_SUNRISE5_MODEL_PATH',
            ):
                self.assertEqual(values.get(key), '', key)

    def test_sunrise5_warns_when_runtime_needs_newer_glibc(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            script, _ = self._prepare_tree(root)
            fake_bin = root / 'fake-bin'
            _write_executable(
                fake_bin / 'readelf',
                '#!/bin/sh\necho "0x0001 Name: GLIBC_2.35"\n',
            )
            env = {
                **os.environ,
                'PATH': f'{fake_bin}{os.pathsep}{os.environ.get("PATH", "")}',
                'EASYAIOT_ROOT': str(root),
                'EASYAIOT_RUNTIME_TARGET': 'sunrise5',
            }
            result = subprocess.run(
                ['bash', str(script), 'wire'], check=True, env=env,
                capture_output=True, text=True,
            )
            output = result.stdout + result.stderr
            self.assertIn('GLIBC_2.35', output)
            self.assertIn('glibc >= 2.34', output)


class AscendTargetDetectTest(unittest.TestCase):
    def _detect(self, npu_smi_script: str) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as tmp:
            fake_bin = Path(tmp) / 'bin'
            _write_executable(fake_bin / 'npu-smi', npu_smi_script)
            env = {**os.environ, 'PATH': f'{fake_bin}{os.pathsep}{os.environ.get("PATH", "")}'}
            script = VIDEO_DIR / 'scripts' / 'detect_ascend_target.sh'
            return subprocess.run(
                ['bash', '-c', 'source "$1"; detect_ascend_target', '--', str(script)],
                env=env, capture_output=True, text=True,
            )

    def test_atlas_300v_product_is_separated_from_generic_310p(self):
        script = """#!/bin/bash
case "$*" in
  "info") printf '%s\n' '| Ascend310P4 |' ;;
  "info -l") printf '%s\n' 'NPU ID : 24' ;;
  "info -t product -i 24") printf '%s\n' 'Product Type : Atlas 300V' ;;
  *) exit 1 ;;
esac
"""
        result = self._detect(script)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), 'ascend300v')

    def test_atlas_300i_duo_product_is_separated_from_generic_310p(self):
        script = """#!/bin/bash
case "$*" in
  "info") printf '%s\n' '| Ascend310P3 |' ;;
  "info -l") printf '%s\n' 'NPU ID : 1' ;;
  "info -t product -i 1") printf '%s\n' 'Product Type : Atlas 300I Duo' ;;
  *) exit 1 ;;
esac
"""
        result = self._detect(script)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), 'ascend300iduo')

    def test_plain_310p_is_not_detected_as_300v(self):
        script = """#!/bin/bash
case "$*" in
  "info") printf '%s\n' '| Ascend310P3 |' ;;
  "info -l") printf '%s\n' 'NPU ID : 24' ;;
  "info -t product -i 24") printf '%s\n' 'Product Type : Ascend 310P' ;;
  *) exit 1 ;;
esac
"""
        result = self._detect(script)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), 'ascend310p')


class NvidiaPreflightTest(unittest.TestCase):
    def test_ffmpeg_probe_consumes_full_output_under_pipefail(self):
        with tempfile.TemporaryDirectory() as tmp:
            fake_bin = Path(tmp) / "bin"
            _write_executable(
                fake_bin / "nvidia-smi",
                "#!/bin/sh\nprintf '%s\\n' 'GPU 0: test GPU'\n",
            )
            _write_executable(
                fake_bin / "ldconfig",
                "#!/bin/sh\n"
                "printf '%s\\n' 'libcuda.so.1 => /fake/libcuda.so.1' "
                "'libcudart.so.12 => /fake/libcudart.so.12' "
                "'libnvinfer.so.10 => /fake/libnvinfer.so.10'\n",
            )
            _write_executable(
                fake_bin / "ffmpeg",
                """#!/bin/bash
if [[ " $* " == *" -hwaccels "* ]]; then
  printf '%s\n' 'Hardware acceleration methods:' 'cuda'
else
  printf '%s\n' ' V..... h264_cuvid Nvidia CUVID H264 decoder'
fi
for ((i = 0; i < 20000; i++)); do
  printf 'capability-line-%s-padding-padding-padding\n' "$i"
done
""",
            )

            env = os.environ.copy()
            env["PATH"] = f"{fake_bin}{os.pathsep}{env['PATH']}"
            result = subprocess.run(
                ["bash", str(REPO_ROOT / "RUNTIME-NVIDIA" / "scripts" / "nvidia_preflight.sh")],
                env=env,
                capture_output=True,
                text=True,
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("NVDEC → CUDA surface 能力通过", result.stdout)


class UnifiedInstallerSunrise5DispatchTest(unittest.TestCase):
    def test_aliases_dispatch_to_runtime_sunrise5_installer_with_args(self):
        source_files = (
            '.scripts/docker/install_linux.sh',
            '.scripts/docker/deploy_profile.sh',
            '.scripts/docker/edge_deploy_common.sh',
            '.scripts/docker/runtime_image_common.sh',
            '.scripts/docker/diagnose_tools.sh',
            '.scripts/node/ensure_platform_agent_invoke.sh',
            '.scripts/docker/module_update_helpers.sh',
            '.scripts/docker/runtime_cpp_bundle_common.sh',
            '.scripts/docker/docker_compose_bundled.sh',
        )
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for relative in source_files:
                target = root / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(REPO_ROOT / relative, target)
            captured = root / 'captured-args.txt'
            stub = root / 'RUNTIME-SUNRISE5' / 'install_linux.sh'
            stub.parent.mkdir()
            stub.write_text(
                '#!/bin/bash\nprintf "%s\\n" "$@" > "$CAPTURE_FILE"\n',
                encoding='utf-8',
            )
            stub.chmod(0o755)
            env = {**os.environ, 'CAPTURE_FILE': str(captured)}
            for alias in (
                'sunrise5', 'runtime-sunrise5', 'rdk-x5', 'rdkx5', 'rdk_x5',
                'sunrise-5', 'd-robotics-x5',
            ):
                with self.subTest(alias=alias):
                    if captured.exists():
                        captured.unlink()
                    result = subprocess.run(
                        [
                            'bash', str(root / '.scripts/docker/install_linux.sh'),
                            alias, 'config-check', 'x5.tasks.json',
                        ],
                        env=env, capture_output=True, text=True,
                    )
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(
                        captured.read_text(encoding='utf-8').splitlines(),
                        ['config-check', 'x5.tasks.json'],
                    )


if __name__ == "__main__":
    unittest.main()
