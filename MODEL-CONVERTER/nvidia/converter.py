from protocol import main, require_file


def probe(tools):
    return tools.run("/bin/bash", "-ec", """
command -v trtexec >/dev/null || { echo "TensorRT trtexec is missing" >&2; exit 1; }
nvidia-smi --query-gpu=name,compute_cap --format=csv,noheader
""")


def convert(tools, source, output, metadata):
    tools.run("/bin/bash", tools.asset("build_engine.sh"), source, output, "fp16")
    require_file(output)


if __name__ == "__main__":
    main("nvidia", ".engine", probe, convert)
