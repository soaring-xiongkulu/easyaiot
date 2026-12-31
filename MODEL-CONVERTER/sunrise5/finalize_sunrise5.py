#!/usr/bin/env python3
"""Keep Sunrise 5 DFL box heads as quantized INT32 outputs in the compiled bin."""

import argparse
from pathlib import Path
import subprocess
import sys

from horizon_tc_ui.hbdtort import runtime_pb2

BOX_OUTPUTS = ("sunrise5_box_s8", "sunrise5_box_s16", "sunrise5_box_s32")
CLS_OUTPUTS = ("sunrise5_cls_s8", "sunrise5_cls_s16", "sunrise5_cls_s32")
FLOAT_TYPE = 1
INT32_TYPE = 6


def _load_graph(model_path):
    model = runtime_pb2.ModelProto()
    model.ParseFromString(model_path.read_bytes())
    if len(model.graphs) != 1:
        raise ValueError("hb_mapper 输出不是单图 .bin 模型")
    return model.graphs[0]


def _outputs(graph, model_path):
    outputs = {value.name: value for value in graph.output}
    expected = set(BOX_OUTPUTS) | set(CLS_OUTPUTS)
    if set(outputs) != expected:
        raise ValueError(
            f"{model_path.name} 输出名称与 Sunrise 5 契约不一致: {sorted(outputs)}")
    return outputs


def _box_dequantize_nodes(graph, model_path):
    outputs = _outputs(graph, model_path)
    nodes = [
        node.name for node in graph.node
        if node.op_type == "Dequantize" and node.output
        and node.output[0] in BOX_OUTPUTS
    ]
    if len(nodes) != len(BOX_OUTPUTS):
        raise ValueError(
            f"{model_path.name} 中 DFL 输出反量化节点数量异常: {nodes}")
    return nodes


def _validate_finalized(graph, model_path):
    outputs = _outputs(graph, model_path)
    for name in BOX_OUTPUTS:
        if outputs[name].type.elem_type != INT32_TYPE:
            raise ValueError(f"{model_path.name} 的 {name} 未保留为 INT32 量化输出")
    for name in CLS_OUTPUTS:
        if outputs[name].type.elem_type != FLOAT_TYPE:
            raise ValueError(f"{model_path.name} 的 {name} 不是 FLOAT 输出")


def finalize(model_path, output_path, working_dir):
    if not model_path.is_file() or model_path.is_symlink():
        raise ValueError(f"缺 hb_mapper 输出模型 {model_path.name}")
    if output_path.exists() or output_path.is_symlink():
        raise ValueError(f"输出文件已存在: {output_path.name}")
    graph = _load_graph(model_path)
    outputs = _outputs(graph, model_path)
    box_types = {outputs[name].type.elem_type for name in BOX_OUTPUTS}
    cls_types = {outputs[name].type.elem_type for name in CLS_OUTPUTS}
    if box_types == {INT32_TYPE} and cls_types == {FLOAT_TYPE}:
        output_path.write_bytes(model_path.read_bytes())
        _validate_finalized(_load_graph(output_path), output_path)
        print("SUNRISE5_FINALIZED box_dequantize_removed=0")
        return
    if box_types != {FLOAT_TYPE} or cls_types != {FLOAT_TYPE}:
        raise ValueError(
            f"{model_path.name} 输出类型与预期不符: box={sorted(box_types)} cls={sorted(cls_types)}")
    nodes = _box_dequantize_nodes(graph, model_path)
    command = ["hb_model_modifier", str(model_path)]
    for node in nodes:
        command += ["-r", node]
    command += ["-o", str(output_path)]
    try:
        subprocess.run(
            command, cwd=str(working_dir), check=True,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    except FileNotFoundError as error:
        raise RuntimeError(
            "缺少 hb_model_modifier；请在 env.sh 中启用完整的 RDK X5 OpenExplorer 工具链") from error
    except subprocess.CalledProcessError as error:
        raise RuntimeError(f"hb_model_modifier 失败:\n{error.stdout.strip()}") from error
    if not output_path.is_file() or output_path.is_symlink() or output_path.stat().st_size == 0:
        raise ValueError("hb_model_modifier 未生成有效模型文件")
    _validate_finalized(_load_graph(output_path), output_path)
    print(f"SUNRISE5_FINALIZED box_dequantize_removed={len(nodes)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--working-dir", required=True, type=Path)
    args = parser.parse_args()
    try:
        finalize(args.model.resolve(strict=True), args.output.resolve(), args.working_dir.resolve(strict=True))
    except (OSError, ValueError, RuntimeError) as error:
        print(error, file=sys.stderr)
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
