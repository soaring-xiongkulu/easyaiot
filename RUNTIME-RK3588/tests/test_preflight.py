import subprocess
import tempfile
import unittest
from pathlib import Path


PREFLIGHT = Path(__file__).resolve().parents[1] / "scripts" / "rk3588_preflight.sh"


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
