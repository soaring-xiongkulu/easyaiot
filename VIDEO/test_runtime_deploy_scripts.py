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
  "info") printf '%s\n' '| Ascend310P3 |' ;;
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


if __name__ == "__main__":
    unittest.main()
