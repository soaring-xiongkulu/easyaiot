from protocol import main, require_file


def probe(tools):
    return tools.run("/bin/bash", "-ec", """
source "$1"
load_svp_env >&2
command -v atc >/dev/null || { echo "HiSilicon SVP ATC is missing" >&2; exit 1; }
atc --version 2>&1 | head -n 1
""", "probe", tools.asset("svp_env.sh"))


def convert(tools, source, output, metadata):
    tools.run("/bin/bash", "-ec", """
script=$1
shift
exec /bin/bash "$script" "$@"
""", "svp", tools.asset("convert_svp.sh"), source, output, "Hi3516DV500",
              metadata["input_name"], str(metadata["width"]), str(metadata["height"]))
    require_file(output)


if __name__ == "__main__":
    main("hi3516dv500", ".om", probe, convert)
