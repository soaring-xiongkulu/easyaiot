"""Rewrite a generic Ultralytics YOLO detection ONNX into the HiSilicon SVP RPN graph.

The SVP ATC compiler does not accept the standard YOLO head. The runtime pipeline
for Hi3519DV500/Hi3516DV500 expects a single FP32 input and a [1,1,6,300] output
produced by the custom_ops DecBBox -> Filter -> Sort -> NMS nodes.
"""

import argparse
import json

import numpy as np
import onnx
from onnx import TensorProto, helper as oh, numpy_helper

IMGSZ = 640
ANCHORS = 8400
TOPK = 300


def _const(graph, name, value, dtype=np.int64):
    graph.initializer.append(numpy_helper.from_array(np.asarray(value, dtype=dtype), name))
    return name


def _slice_channel(graph, source, name, index):
    starts = _const(graph, f"svp_{name}_start", [index])
    ends = _const(graph, f"svp_{name}_end", [index + 1])
    axes = _const(graph, f"svp_{name}_axis", [1])
    graph.node.append(oh.make_node("Slice", [source, starts, ends, axes], [name]))
    return name


def rewrite(source, output, *, imgsz=IMGSZ, nc=None, input_name=None):
    if imgsz != IMGSZ:
        raise ValueError("SVP 需要 640 输入")
    model = onnx.load(source)
    main_opset = next((opset.version for opset in model.opset_import if opset.domain in ("", "ai.onnx")), 0)
    if main_opset < 13:
        model = onnx.version_converter.convert_version(model, 13)
    graph = model.graph
    if len(graph.input) != 1 or len(graph.output) != 1:
        raise ValueError("SVP 需要一个输入和一个输出的 YOLO 检测模型")
    tensor = graph.input[0]
    dims = [dim.dim_value for dim in tensor.type.tensor_type.shape.dim]
    if dims != [1, 3, imgsz, imgsz] or tensor.type.tensor_type.elem_type != TensorProto.FLOAT:
        raise ValueError(f"SVP 需要静态 [1,3,{imgsz},{imgsz}] FP32 输入，实际 {dims}")
    if input_name and tensor.name != input_name:
        raise ValueError(f"SVP 输入名应为 {tensor.name}，与任务元数据 {input_name} 不一致")
    out_tensor = graph.output[0]
    out_dims = [dim.dim_value for dim in out_tensor.type.tensor_type.shape.dim]
    if len(out_dims) != 3 or out_dims[0] != 1 or out_dims[2] != ANCHORS:
        raise ValueError(f"SVP 需要未融合 NMS 的 YOLO 输出 [1,4+nc,{ANCHORS}]，实际 {out_dims}")
    channels = out_dims[1]
    if nc is not None and channels != 4 + nc:
        raise ValueError(f"SVP 输出通道 {channels} 与类别数 {nc} 不一致")
    nc = channels - 4
    if nc <= 0:
        raise ValueError("SVP 需要至少一个类别")
    raw = out_tensor.name
    for node in graph.node:
        if raw in node.output:
            node.output[list(node.output).index(raw)] = "svp_raw"
    del graph.output[:]
    del graph.value_info[:]

    cx, cy, w, h = (_slice_channel(graph, "svp_raw", name, index) for index, name in enumerate(("cx", "cy", "w", "h")))
    half = _const(graph, "svp_half", [0.5], np.float32)
    graph.node.append(oh.make_node("Mul", [w, half], ["svp_half_w"]))
    graph.node.append(oh.make_node("Mul", [h, half], ["svp_half_h"]))
    graph.node.append(oh.make_node("Sub", [cx, "svp_half_w"], ["svp_x1"]))
    graph.node.append(oh.make_node("Sub", [cy, "svp_half_h"], ["svp_y1"]))
    graph.node.append(oh.make_node("Add", [cx, "svp_half_w"], ["svp_x2"]))
    graph.node.append(oh.make_node("Add", [cy, "svp_half_h"], ["svp_y2"]))
    graph.node.append(oh.make_node("Concat", ["svp_x1", "svp_y1", "svp_x2", "svp_y2"], ["svp_boxes"], axis=1))
    score_start = _const(graph, "svp_score_start", [4])
    score_end = _const(graph, "svp_score_end", [4 + nc])
    score_axis = _const(graph, "svp_score_axis", [1])
    graph.node.append(oh.make_node("Slice", ["svp_raw", score_start, score_end, score_axis], ["svp_scores"]))
    graph.node.append(oh.make_node("Concat", ["svp_boxes", "svp_scores"], ["svp_rpn"], axis=1))
    shape = _const(graph, "svp_rpn_shape", [1, 1, 4 + nc, ANCHORS])
    graph.node.append(oh.make_node("Reshape", ["svp_rpn", shape], ["pre_rpn"]))
    graph.initializer.append(numpy_helper.from_array(np.zeros(1, np.float32), "rpn_bias"))

    def custom(kind, inputs, out, **attrs):
        graph.node.append(oh.make_node(kind, inputs, [out], domain="custom_ops", **attrs))

    custom("DecBBox", ["pre_rpn", "rpn_bias"], "decoded", calc_mode=8, clip_bbox=1, gridH=20, gridW=20,
           imgH=imgsz, imgW=imgsz, multi_label=0, num_anchors=400, num_classes=nc,
           num_coords=4, share_loc=1, useClassId=1)
    custom("Filter", ["decoded"], "filtered", low_score_thresh=0.25, topK=TOPK)
    custom("Sort", ["filtered"], "sorted", class_num=1, multi_sort=0, topK=TOPK)
    custom("NMS", ["sorted"], "output0", nms_thresh=0.45, topK=TOPK)
    graph.output.append(oh.make_tensor_value_info("output0", TensorProto.FLOAT, [1, 1, 6, TOPK]))
    if not any(opset.domain == "custom_ops" for opset in model.opset_import):
        model.opset_import.append(oh.make_opsetid("custom_ops", 1))
    onnx.checker.check_model(model)
    onnx.save(model, output)
    return {"opset": 13, "ir": model.ir_version, "classes": nc,
            "outputs": {"output0": [1, 1, 6, TOPK]}, "pt_ort_checked": False}


def main():
    parser = argparse.ArgumentParser(description="Export HiSilicon SVP RPN ONNX")
    parser.add_argument("source")
    parser.add_argument("output")
    parser.add_argument("--imgsz", type=int, default=IMGSZ)
    parser.add_argument("--nc", type=int)
    parser.add_argument("--input-name")
    args = parser.parse_args()
    info = rewrite(args.source, args.output, imgsz=args.imgsz, nc=args.nc, input_name=args.input_name)
    print(json.dumps(info, ensure_ascii=False))


if __name__ == "__main__":
    main()
