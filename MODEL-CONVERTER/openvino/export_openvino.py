"""Export an OpenVINO directory in the format used by EasyAIoT's model library."""

import ast
import os
from pathlib import Path
import sys

import openvino as ov


def export(source, output):
    if source.suffix == ".pt":
        os.environ.setdefault("YOLO_AUTOINSTALL", "false")
        from ultralytics import YOLO

        exported = Path(YOLO(source).export(format="openvino", imgsz=640, device="cpu", half=False))
        exported.rename(output)
        for suffix in (".xml", ".bin"):
            (output / f"{source.stem}{suffix}").rename(output / f"model{suffix}")
        return

    import onnx
    import yaml

    output.mkdir()
    ov.save_model(ov.convert_model(source), output / "model.xml", compress_to_fp16=False)
    graph = onnx.load(source, load_external_data=False)
    metadata = {field.key: field.value for field in graph.metadata_props}
    for field in ("names", "imgsz", "batch", "stride", "args"):
        if field in metadata:
            try:
                metadata[field] = ast.literal_eval(metadata[field])
            except (SyntaxError, ValueError):
                metadata.pop(field)
    (output / "metadata.yaml").write_text(yaml.safe_dump(metadata), encoding="utf-8")


if __name__ == "__main__":
    export(Path(sys.argv[1]), Path(sys.argv[2]))
