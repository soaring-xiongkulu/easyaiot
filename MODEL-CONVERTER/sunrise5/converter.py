from protocol import main, require_file


def probe(tools):
    return tools.run("/bin/bash", "-ec", """
command -v hb_mapper >/dev/null || { echo "RDK X5 OpenExplorer hb_mapper is missing; enter the X5 toolchain environment in env.sh" >&2; exit 1; }
command -v hb_model_modifier >/dev/null || { echo "RDK X5 OpenExplorer hb_model_modifier is missing; enter the X5 toolchain environment in env.sh" >&2; exit 1; }
if ! version=$(hb_mapper --version 2>&1); then
  printf '%s\n' "$version" >&2
  exit 1
fi
printf '%s\n' "$version" | head -n 3
python3 - <<'PY'
import onnx
import numpy
from horizon_tc_ui.hbdtort import runtime_pb2
try:
    import cv2
    backend = "opencv"
except ImportError:
    from PIL import Image
    backend = "pillow"
print(f"python onnx={onnx.__version__} numpy={numpy.__version__} image={backend} runtime_pb2={runtime_pb2.__name__}")
PY
""")


def convert(tools, source, output, metadata):
    job = source.parent
    prepared = job / "sunrise5_prepared.onnx"
    calibration_output = job / "calibration_rgbchw"
    config = job / "config.yaml"
    working_dir = job / "bpu_model_output"
    prefix = "model"
    args = [
        "python3", tools.asset("prepare_sunrise5.py"),
        "--source", source,
        "--prepared", prepared,
        "--calibration", job / "calibration",
        "--calibration-output", calibration_output,
        "--config", config,
        "--working-dir", working_dir,
        "--prefix", prefix,
    ]
    if metadata.get("input_name"):
        args += ["--input-name", str(metadata["input_name"])]
    if metadata.get("width") is not None:
        args += ["--width", str(metadata["width"])]
    if metadata.get("height") is not None:
        args += ["--height", str(metadata["height"])]
    tools.run(*args)
    tools.run("hb_mapper", "makertbin", "--config", str(config), "--model-type", "onnx")
    generated = working_dir / f"{prefix}.bin"
    if generated.is_symlink() or not generated.is_file() or generated.stat().st_size == 0:
        raise RuntimeError(
            f"hb_mapper 未生成预期模型文件 {generated.name}（目录: {working_dir}）")
    finalized = working_dir / f"{prefix}_finalized.bin"
    tools.run(
        "python3", tools.asset("finalize_sunrise5.py"),
        "--model", generated, "--output", finalized, "--working-dir", working_dir)
    finalized.replace(output)
    require_file(output)


if __name__ == "__main__":
    main("sunrise5", ".bin", probe, convert)
