import re

from protocol import main, require_file


def probe(tools):
    tools.run("/bin/bash", "-ec", "command -v model_transform.py")
    help_text = tools.run("model_deploy.py", "--help")
    if not re.search(r"\bbm1688\b", help_text):
        raise RuntimeError("Install a TPU-MLIR release that supports BM1688")
    return "BM1688 F32"


def convert(tools, source, output, metadata):
    width, height = metadata["width"], metadata["height"]
    help_text = tools.run("model_deploy.py", "--help", capture=True)
    chip_flag = "--processor" if "--processor" in help_text else "--chip"
    tools.run("model_transform.py", "--model_name", "easyaiot_yolo", "--model_def", source,
              "--input_shapes", f"[[1,3,{height},{width}]]", "--mlir", "model.mlir")
    cores = ("--num_core", "1") if "--num_core" in help_text else ()
    tools.run("model_deploy.py", "--mlir", "model.mlir", chip_flag, "bm1688",
              "--quantize", "F32", *cores, "--model", output)
    require_file(output)


if __name__ == "__main__":
    main("bm1688", ".bmodel", probe, convert)
