from protocol import main, require_file


def probe(tools):
    return tools.run("/bin/bash", "-ec", """
[[ "${MODEL_CONVERTER_SOC:-}" =~ ^Ascend310P[0-9]+$ ]] ||
    { echo "Set the exact Ascend310P SoC for Atlas 300I Duo (for example Ascend310P3) in the module env.sh" >&2; exit 1; }
source "$1"
load_cann_env >&2
command -v atc >/dev/null || { echo "CANN ATC is missing" >&2; exit 1; }
printf '%s\n' "$MODEL_CONVERTER_SOC"
""", "probe", tools.asset("cann_env.sh"))


def convert(tools, source, output, metadata):
    tools.run("/bin/bash", "-ec", """
script=$1
shift
exec /bin/bash "$script" "$1" "$2" "${MODEL_CONVERTER_SOC:?Set the exact Ascend 300I DUO SoC}" "$3" "$4" "$5"
""", "atc", tools.asset("convert_om.sh"), source, output, metadata["input_name"],
              str(metadata["width"]), str(metadata["height"]))
    require_file(output)


if __name__ == "__main__":
    main("ascend300iduo", ".om", probe, convert)
