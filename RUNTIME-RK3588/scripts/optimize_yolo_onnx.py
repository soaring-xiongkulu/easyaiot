#!/usr/bin/env python3
"""Rewrite an Ultralytics detection ONNX into an RKNN-friendly output contract.

YOLOv8 and YOLO11 models are rewritten to the Rockchip Model Zoo contract:
three scales, each exposing DFL box logits, sigmoid class scores and a score
sum (nine outputs total). YOLO26 models expose the already decoded class
scores and boxes used by Rockchip's official YOLO26 example (two outputs).
"""

from __future__ import annotations

import argparse
import ast
import json
import re
import tempfile
from pathlib import Path


def _dims(value_info) -> list[int | str]:
    result: list[int | str] = []
    for dim in value_info.type.tensor_type.shape.dim:
        if dim.HasField("dim_value"):
            result.append(dim.dim_value)
        else:
            result.append(dim.dim_param)
    return result


def _metadata(model) -> dict[str, str]:
    return {item.key: item.value for item in model.metadata_props}


def _class_count(model, output_shape: list[int | str]) -> int:
    metadata = _metadata(model)
    raw_names = metadata.get("names")
    if raw_names:
        try:
            names = ast.literal_eval(raw_names)
            if isinstance(names, dict) and names:
                return len(names)
            if isinstance(names, (list, tuple)) and names:
                return len(names)
        except (SyntaxError, ValueError):
            pass
    if len(output_shape) == 3 and isinstance(output_shape[1], int) and output_shape[1] > 4:
        return output_shape[1] - 4
    raise ValueError("cannot determine class count from ONNX metadata or output shape")


def _set_metadata(model, key: str, value: str) -> None:
    for item in model.metadata_props:
        if item.key == key:
            item.value = value
            return
    item = model.metadata_props.add()
    item.key = key
    item.value = value


def _extract_model(onnx, model, output: Path, output_names: list[str]) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="easyaiot-onnx-", dir=output.parent) as temp_dir:
        source = Path(temp_dir) / "source.onnx"
        extracted = Path(temp_dir) / "extracted.onnx"
        onnx.save(model, source)
        onnx.utils.extract_model(
            str(source),
            str(extracted),
            [item.name for item in model.graph.input],
            output_names,
            check_model=True,
        )
        result = onnx.load(str(extracted))
        del result.metadata_props[:]
        for item in model.metadata_props:
            copied = result.metadata_props.add()
            copied.key = item.key
            copied.value = item.value
        result = onnx.shape_inference.infer_shapes(result)
        onnx.checker.check_model(result)
        onnx.save(result, str(output))


def _find_head_outputs(model, shapes: dict[str, list[int | str]], class_count: int):
    branches = []
    for branch in range(3):
        box_candidates = []
        score_candidates = []
        marker_box = f"/cv2.{branch}/"
        marker_score = f"/cv3.{branch}/"
        box_weight = ["cv2", str(branch), "2", "weight"]
        score_weight = ["cv3", str(branch), "2", "weight"]
        for index, node in enumerate(model.graph.node):
            if node.op_type != "Conv" or not node.output:
                continue
            name = node.output[0]
            # PyTorch's Dynamo exporter can rename tensors to conv2d_N while
            # retaining the original parameter names on the final head layers.
            weight = node.input[1].split(".")[-4:] if len(node.input) > 1 else []
            shape = shapes.get(name, [])
            if (
                len(shape) == 4
                and shape[0] == 1
                and isinstance(shape[1], int)
                and isinstance(shape[2], int)
                and isinstance(shape[3], int)
                and shape[2] == shape[3]
            ):
                if (marker_box in name or weight == box_weight) and shape[1] % 4 == 0:
                    box_candidates.append((index, name, shape))
                if (marker_score in name or weight == score_weight) and shape[1] == class_count:
                    score_candidates.append((index, name, shape))
        if not box_candidates or not score_candidates:
            raise ValueError(f"cannot find final detection Conv outputs for branch {branch}")
        box = max(box_candidates, key=lambda item: item[0])
        score = max(score_candidates, key=lambda item: item[0])
        if box[2][2:] != score[2][2:]:
            raise ValueError(f"box/class spatial shapes differ on branch {branch}")
        branches.append((box[1], score[1], box[2], score[2]))
    branches.sort(key=lambda item: int(item[2][2]), reverse=True)
    return branches


def _rewrite_dfl(onnx, model, shapes, branches, class_count: int, output: Path) -> dict:
    helper = onnx.helper
    tensor = onnx.TensorProto
    opset = max(item.version for item in model.opset_import if item.domain in ("", "ai.onnx"))
    input_shape = _dims(model.graph.input[0])
    if len(input_shape) != 4 or not isinstance(input_shape[2], int):
        raise ValueError("expected a static NCHW image input")

    del model.graph.output[:]
    output_names: list[str] = []
    details = []
    for branch_index, (box_name, raw_score_name, box_shape, score_shape) in enumerate(branches):
        channels = int(box_shape[1])
        if channels <= 4 or channels % 4:
            raise ValueError("DFL models require box channel count divisible by four and greater than four")
        stride = int(input_shape[2]) // int(box_shape[2])
        score_name = f"easyaiot_score_s{stride}"
        sum_name = f"easyaiot_score_sum_s{stride}"
        reduce_name = sum_name if class_count > 1 else f"{sum_name}_reduced"
        model.graph.node.append(
            helper.make_node(
                "Sigmoid",
                [raw_score_name],
                [score_name],
                name=f"EasyAIoT/Sigmoid/s{stride}",
            )
        )
        if opset >= 13:
            axes_name = f"easyaiot_reduce_axes_{branch_index}"
            model.graph.initializer.append(
                helper.make_tensor(axes_name, tensor.INT64, [1], [1])
            )
            reduce_inputs = [score_name, axes_name]
        else:
            reduce_inputs = [score_name]
        reduce = helper.make_node(
            "ReduceSum",
            reduce_inputs,
            [reduce_name],
            name=f"EasyAIoT/ReduceSum/s{stride}",
            keepdims=1,
        )
        if opset < 13:
            reduce.attribute.append(helper.make_attribute("axes", [1]))
        model.graph.node.append(reduce)
        if class_count == 1:
            # ReduceSum over one class is an identity. Toolkit2 2.3.2 can then
            # alias the score and score-sum graph outputs and fail its hybrid
            # precision pass with a missing-tensor KeyError. A small positive
            # bias keeps the coarse prefilter output distinct; the runtime
            # still applies the exact class-score threshold afterwards.
            bias_name = f"easyaiot_score_sum_bias_{branch_index}"
            model.graph.initializer.append(
                helper.make_tensor(bias_name, tensor.FLOAT, [1], [0.01])
            )
            model.graph.node.append(
                helper.make_node(
                    "Add",
                    [reduce_name, bias_name],
                    [sum_name],
                    name=f"EasyAIoT/ScoreSumBias/s{stride}",
                )
            )

        model.graph.output.extend(
            [
                helper.make_tensor_value_info(box_name, tensor.FLOAT, box_shape),
                helper.make_tensor_value_info(score_name, tensor.FLOAT, score_shape),
                helper.make_tensor_value_info(
                    sum_name,
                    tensor.FLOAT,
                    [int(score_shape[0]), 1, int(score_shape[2]), int(score_shape[3])],
                ),
            ]
        )
        output_names.extend([box_name, score_name, sum_name])
        details.append(
            {
                "stride": stride,
                "box": box_name,
                "score": score_name,
                "score_sum": sum_name,
                "box_shape": box_shape,
                "score_shape": score_shape,
            }
        )

    _set_metadata(model, "easyaiot_layout", "yolo-dfl-int8-9out")
    _set_metadata(model, "easyaiot_class_count", str(class_count))
    _extract_model(onnx, model, output, output_names)
    return {"layout": "yolo-dfl-int8-9out", "classes": class_count, "outputs": details}


def _rewrite_yolo26(onnx, model, shapes, class_count: int, output: Path) -> dict:
    helper = onnx.helper
    tensor = onnx.TensorProto
    scores = []
    boxes = []
    for index, node in enumerate(model.graph.node):
        if not node.output:
            continue
        name = node.output[0]
        shape = shapes.get(name, [])
        # Older PyTorch exporters can leave the decoded box batch dimension as
        # zero in ONNX value_info even though the static model batch is one.
        if len(shape) != 3 or (isinstance(shape[0], int) and shape[0] not in (0, 1)):
            continue
        if node.op_type == "Sigmoid" and shape[1] == class_count:
            scores.append((index, name, shape))
        if node.op_type == "Mul" and shape[1] == 4:
            boxes.append((index, name, shape))
    if not scores or not boxes:
        raise ValueError("cannot find YOLO26 decoded score and box outputs")
    score = max(scores, key=lambda item: item[0])
    box = max(boxes, key=lambda item: item[0])
    if score[2][2] != box[2][2]:
        raise ValueError("YOLO26 score and box candidate counts differ")

    score_shape = [1, int(score[2][1]), int(score[2][2])]
    box_shape = [1, int(box[2][1]), int(box[2][2])]
    del model.graph.output[:]
    model.graph.output.extend(
        [
            helper.make_tensor_value_info(score[1], tensor.FLOAT, score_shape),
            helper.make_tensor_value_info(box[1], tensor.FLOAT, box_shape),
        ]
    )
    _set_metadata(model, "easyaiot_layout", "yolo26-e2e-int8-2out")
    _set_metadata(model, "easyaiot_class_count", str(class_count))
    _extract_model(onnx, model, output, [score[1], box[1]])
    return {
        "layout": "yolo26-e2e-int8-2out",
        "classes": class_count,
        "outputs": [
            {"score": score[1], "shape": score_shape},
            {"box": box[1], "shape": box_shape},
        ],
    }


def _verify(original: Path, optimized: Path, result: dict) -> None:
    import numpy as np
    import onnxruntime as ort

    source = ort.InferenceSession(str(original), providers=["CPUExecutionProvider"])
    target = ort.InferenceSession(str(optimized), providers=["CPUExecutionProvider"])
    source_input = source.get_inputs()[0]
    shape = [int(value) for value in source_input.shape]
    rng = np.random.default_rng(3588)
    sample = rng.random(shape, dtype=np.float32)
    expected = source.run(None, {source_input.name: sample})[0]
    actual = target.run(None, {target.get_inputs()[0].name: sample})

    if result["layout"] == "yolo26-e2e-int8-2out":
        np.testing.assert_allclose(actual[0], expected[:, 4:, :], rtol=1e-5, atol=1e-5)
        np.testing.assert_allclose(actual[1], expected[:, :4, :], rtol=1e-5, atol=1e-5)
        return

    class_outputs = [actual[index] for index in (1, 4, 7)]
    flattened_classes = [value.reshape(1, value.shape[1], -1) for value in class_outputs]
    classes = np.concatenate(flattened_classes, axis=2)
    np.testing.assert_allclose(classes, expected[:, 4:, :], rtol=1e-5, atol=1e-5)

    decoded_branches = []
    input_height = shape[2]
    for raw in (actual[0], actual[3], actual[6]):
        _, channels, height, width = raw.shape
        bins = channels // 4
        logits = raw.reshape(1, 4, bins, height, width)
        logits = logits - logits.max(axis=2, keepdims=True)
        weights = np.exp(logits)
        distances = (weights * np.arange(bins, dtype=np.float32)[None, None, :, None, None]).sum(axis=2)
        distances /= weights.sum(axis=2)
        grid_x, grid_y = np.meshgrid(np.arange(width), np.arange(height))
        stride = input_height // height
        center_x = grid_x.astype(np.float32) + 0.5
        center_y = grid_y.astype(np.float32) + 0.5
        x1 = (center_x - distances[:, 0]) * stride
        y1 = (center_y - distances[:, 1]) * stride
        x2 = (center_x + distances[:, 2]) * stride
        y2 = (center_y + distances[:, 3]) * stride
        xywh = np.stack(((x1 + x2) / 2, (y1 + y2) / 2, x2 - x1, y2 - y1), axis=1)
        decoded_branches.append(xywh.reshape(1, 4, -1))
    boxes = np.concatenate(decoded_branches, axis=2)
    np.testing.assert_allclose(boxes, expected[:, :4, :], rtol=2e-4, atol=2e-3)


def main() -> int:
    parser = argparse.ArgumentParser(description="Ultralytics detection ONNX -> RKNN-friendly ONNX")
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--mode", choices=("auto", "dfl", "yolo26"), default="auto")
    parser.add_argument("--verify", action="store_true", help="compare optimized outputs with the source using ONNX Runtime")
    args = parser.parse_args()
    if args.input.suffix.lower() != ".onnx" or not args.input.is_file():
        parser.error("input must be an existing .onnx file")
    if args.output.suffix.lower() != ".onnx":
        parser.error("output must end in .onnx")
    if args.input.resolve() == args.output.resolve():
        parser.error("input and output must be different files")

    try:
        import onnx
    except ImportError as exc:
        raise SystemExit("onnx is required") from exc

    model = onnx.load(str(args.input), load_external_data=False)
    if len(model.graph.input) != 1 or len(model.graph.output) != 1:
        parser.error("source must have exactly one input and one decoded detection output")
    inferred = onnx.shape_inference.infer_shapes(model)
    shapes = {
        item.name: _dims(item)
        for item in list(inferred.graph.value_info) + list(inferred.graph.output)
    }
    output_shape = _dims(inferred.graph.output[0])
    class_count = _class_count(inferred, output_shape)
    branches = _find_head_outputs(inferred, shapes, class_count)
    box_channels = {int(item[2][1]) for item in branches}
    mode = args.mode
    if mode == "auto":
        mode = "yolo26" if box_channels == {4} else "dfl"
    if mode == "dfl":
        result = _rewrite_dfl(onnx, inferred, shapes, branches, class_count, args.output)
    else:
        result = _rewrite_yolo26(onnx, inferred, shapes, class_count, args.output)
    if args.verify:
        _verify(args.input, args.output, result)
        result["verified"] = True
    result["source"] = str(args.input)
    result["output"] = str(args.output)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
