import hashlib
import json
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path


PREFLIGHT = Path(__file__).resolve().parents[1] / "scripts" / "rk3588_preflight.sh"
INSTALLER = PREFLIGHT.parents[1] / "install_linux.sh"
SDK_INSTALLER = PREFLIGHT.with_name("ensure_rknn_sdk.sh")


class RknpuNodeTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        self.dev = root / "dev"
        self.drm_class = root / "sys" / "class" / "drm"
        (self.dev / "dri").mkdir(parents=True)
        self.drm_class.mkdir(parents=True)

    def add_render_node(self, name, driver):
        device = self.drm_class / name / "device"
        device.mkdir(parents=True)
        (device / "driver").symlink_to(f"../../../../bus/platform/drivers/{driver}")
        node = self.dev / "dri" / name
        node.symlink_to("/dev/null")
        return node

    def find_node(self):
        script = PREFLIGHT.read_text(encoding="utf-8")
        start = script.index("find_rknpu_node() {")
        end = script.index("\n}\n", start) + 2
        body = script[start:end] + '\nfind_rknpu_node "$1" "$2"'
        return subprocess.run(
            ["bash", "-c", body, "preflight", str(self.dev), str(self.drm_class)],
            capture_output=True, text=True, check=False,
        )

    def test_accepts_the_rknpu_render_node_at_a_variable_index(self):
        self.add_render_node("renderD128", "panthor")
        npu = self.add_render_node("renderD131", "RKNPU")

        result = self.find_node()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), str(npu))

    def test_rejects_a_gpu_render_node_even_when_linked_as_rknpu(self):
        gpu = self.add_render_node("renderD128", "panthor")
        (self.dev / "rknpu").symlink_to(gpu)

        result = self.find_node()
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")


class PipelineHealthTest(unittest.TestCase):
    def test_health_requires_a_decoded_frame_and_successful_inference(self):
        script = INSTALLER.read_text(encoding="utf-8")
        start = script.index("verify_one_task() {")
        end = script.index("\n}\n", start) + 2
        body = script[start:end] + r"""
EASYAIOT_RK3588_VERIFY_RETRIES=1
info() { :; }
warn() { :; }
ok() { :; }
service_logs() { :; }
sleep() { :; }
response="$1"
curl() { printf '%s\n' "$response"; }
verify_one_task smoke 8291
"""
        for frames, inferences, expected in ((0, 0, 1), (4, 0, 1), (4, 4, 0)):
            with self.subTest(frames=frames, inferences=inferences):
                health = {
                    "platform": "rk3588",
                    "infer_ep": "rknn-rk3588-3core-ring",
                    "decode_ep": "mpp-rk3588",
                    "streaming": False,
                    "metrics": {"mpp_frames": frames},
                    "npu_completed": inferences,
                }
                result = subprocess.run(
                    ["bash", "-c", body, "verify", json.dumps(health)],
                    capture_output=True, text=True, check=False,
                )
                self.assertEqual(result.returncode, expected, result.stderr)


class OfflineRknnSdkTest(unittest.TestCase):
    def test_offline_sdk_verifies_both_files_before_install_and_preserves_vendor_library(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            prefix = root / "local"
            bundle = root / "offline sdk"
            commands = root / "commands"
            bundle.mkdir()
            commands.mkdir()
            runtime = b"fixture runtime"
            header = b"fixture header"
            (bundle / "librknnrt.so").write_bytes(runtime)
            (bundle / "rknn_api.h").write_bytes(b"invalid header")

            script = SDK_INSTALLER.read_text(encoding="utf-8")
            script = re.sub(r"^LIB_SHA256=.*$", f"LIB_SHA256={hashlib.sha256(runtime).hexdigest()}",
                            script, flags=re.MULTILINE)
            script = re.sub(r"^HEADER_SHA256=.*$", f"HEADER_SHA256={hashlib.sha256(header).hexdigest()}",
                            script, flags=re.MULTILINE)
            script = script.replace('/usr/local', str(prefix))
            script = re.sub(r'^for root in .*; do$', 'for root in "$TEST_SDK_PREFIX"; do',
                            script, flags=re.MULTILINE)
            for name, body in {
                "uname": "echo aarch64",
                "sudo": 'exec "$@"',
                "curl": "exit 99",
                "ldconfig": r'''lib="$TEST_SDK_PREFIX/lib/librknnrt.so"
if [[ "${1:-}" == -p && -f "$lib" ]]; then
    printf 'librknnrt.so (libc6,AArch64) => %s\n' "$lib"
fi''',
            }.items():
                path = commands / name
                path.write_text(f"#!/bin/bash\n{body}\n", encoding="utf-8")
                path.chmod(0o755)
            env = dict(os.environ, PATH=f"{commands}{os.pathsep}{os.environ['PATH']}",
                       TEST_SDK_PREFIX=str(prefix), EASYAIOT_RK3588_RKNN_BUNDLE_DIR=str(bundle))

            def install():
                return subprocess.run(["bash", "-c", script], env=env, capture_output=True, text=True)

            lib_path = prefix / "lib/librknnrt.so"
            header_path = prefix / "include/rknn_api.h"
            result = install()
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("rknn_api.h 的 SHA-256 校验失败", result.stderr)
            self.assertFalse(lib_path.exists())

            (bundle / "rknn_api.h").write_bytes(header)
            result = install()
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(lib_path.read_bytes(), runtime)
            self.assertEqual(header_path.read_bytes(), header)

            vendor_runtime = b"vendor runtime"
            lib_path.write_bytes(vendor_runtime)
            header_path.unlink()
            result = install()
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertEqual(lib_path.read_bytes(), vendor_runtime)
            self.assertFalse(header_path.exists())
