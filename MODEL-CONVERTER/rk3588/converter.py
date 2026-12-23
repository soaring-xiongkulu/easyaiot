from protocol import main, require_file


def probe(tools):
    return tools.run("python3", "-c", "import onnx; from rknn.api import RKNN")


def convert(tools, source, output, metadata):
    images = sorted((source.parent / "calibration").iterdir())
    if not images:
        raise ValueError("RK3588 INT8 requires calibration images")
    for image in images:
        require_file(image)
    calibration = source.with_name("calibration.txt")
    calibration.write_text("".join(f"{image}\n" for image in images), encoding="utf-8")
    optimized = source.with_name("optimized.onnx")
    tools.run("python3", tools.asset("optimize_yolo_onnx.py"), source, optimized)
    tools.run("python3", tools.asset("convert_rknn_model.py"), optimized, output, "--dataset", calibration)
    require_file(output)


if __name__ == "__main__":
    main("rk3588", ".rknn", probe, convert)
