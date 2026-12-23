import importlib.util
from pathlib import Path
from types import SimpleNamespace
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "optimize_yolo_onnx.py"
spec = importlib.util.spec_from_file_location("optimize_yolo_onnx", SCRIPT)
optimizer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(optimizer)


class DetectionHeadTest(unittest.TestCase):
    def test_dynamo_head_uses_final_convolution_parameters_when_tensors_are_renamed(self):
        nodes = []
        shapes = {}
        expected = []
        for branch, size in enumerate((80, 40, 20)):
            box = f"conv2d_{10 * branch}"
            score = f"conv2d_{10 * branch + 1}"
            for tensor, layer, channels in ((box, "cv2", 64), (score, "cv3", 80)):
                nodes.append(SimpleNamespace(
                    op_type="Conv", output=[tensor],
                    input=["feature", f"model.22.{layer}.{branch}.2.weight"],
                ))
                shapes[tensor] = [1, channels, size, size]
            expected.append((box, score, shapes[box], shapes[score]))
        model = SimpleNamespace(graph=SimpleNamespace(node=nodes))
        self.assertEqual(optimizer._find_head_outputs(model, shapes, 80), expected)
