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
    def test_nvidia_nested_mountpoints_exist_before_readonly_parent_mount(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "easyaiot"
            script = root / "VIDEO" / "scripts" / "ensure_runtime_cpp.sh"
            script.parent.mkdir(parents=True)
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
