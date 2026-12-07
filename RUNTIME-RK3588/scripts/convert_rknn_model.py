#!/usr/bin/env python3
"""Convert an EasyAIoT/Rockchip optimized detection ONNX to RK3588 RKNN.

Run this on the RKNN-Toolkit2 conversion host, not inside the runtime process.
The default is INT8 because it is the high-throughput RK3588 deployment path.
Accepted layouts are YOLOv8/YOLO11 DFL with nine outputs and YOLO26 with two
decoded outputs. Use optimize_yolo_onnx.py before this script.
"""

from __future__ import annotations

import argparse
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description="RKNN-friendly YOLO ONNX -> RK3588 INT8 RKNN")
    parser.add_argument("input", type=Path, help="optimized 9-output DFL or 2-output YOLO26 ONNX")
    parser.add_argument("output", type=Path, help="output .rknn")
    parser.add_argument("--dataset", type=Path, help="INT8 calibration list, one image path per line")
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()

    if args.input.suffix.lower() != ".onnx" or not args.input.is_file():
        parser.error("input must be an existing .onnx file")
    if args.output.suffix.lower() != ".rknn":
        parser.error("output must end in .rknn")
    if args.dataset is None or not args.dataset.is_file():
        parser.error("INT8 conversion requires --dataset")

    try:
        import onnx
    except ImportError as exc:
        raise SystemExit("the onnx package is required to validate the output contract") from exc
    model = onnx.load(str(args.input), load_external_data=False)
    graph = model.graph
    output_count = len(graph.output)
    metadata = {item.key: item.value for item in model.metadata_props}
    layout = metadata.get("easyaiot_layout", "")
    if len(graph.input) != 1 or output_count not in (2, 9):
        parser.error(
            f"expected an optimized model with 1 input and 9 DFL or 2 YOLO26 outputs; "
            f"got {len(graph.input)} input(s)/{output_count} output(s)"
        )
    if output_count == 9 and layout not in ("", "yolo-dfl-int8-9out"):
        parser.error(f"nine-output model has unexpected layout metadata: {layout}")
    if output_count == 2 and layout != "yolo26-e2e-int8-2out":
        parser.error("two-output models must be produced by optimize_yolo_onnx.py in YOLO26 mode")

    try:
        from rknn.api import RKNN
    except ImportError as exc:
        raise SystemExit("RKNN-Toolkit2 is required on the conversion host") from exc

    args.output.parent.mkdir(parents=True, exist_ok=True)
    rknn = RKNN(verbose=args.verbose)
    try:
        ret = rknn.config(
            mean_values=[[0, 0, 0]],
            std_values=[[255, 255, 255]],
            target_platform="rk3588",
            optimization_level=3,
        )
        if ret != 0:
            raise RuntimeError(f"rknn.config failed: {ret}")
        ret = rknn.load_onnx(model=str(args.input))
        if ret != 0:
            raise RuntimeError(f"rknn.load_onnx failed: {ret}")
        ret = rknn.build(
            do_quantization=True,
            dataset=str(args.dataset),
        )
        if ret != 0:
            raise RuntimeError(f"rknn.build failed: {ret}")
        ret = rknn.export_rknn(str(args.output))
        if ret != 0:
            raise RuntimeError(f"rknn.export_rknn failed: {ret}")
    finally:
        rknn.release()
    print(f"RKNN_OK: {args.output} layout={layout or 'yolo-dfl-int8-9out'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
