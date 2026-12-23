from protocol import main, require_file


def probe(tools):
    return tools.run("python3", "-c", "import openvino; print(openvino.__version__)")


def convert(tools, source, output, metadata):
    tools.run("python3", tools.asset("export_openvino.py"), source, output)
    require_file(output / "model.xml")
    require_file(output / "model.bin")


if __name__ == "__main__":
    main("openvino", "_openvino_model", probe, convert, source_formats=("onnx", "pt"))
