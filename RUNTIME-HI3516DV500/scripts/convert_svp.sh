#!/usr/bin/env bash
set -euo pipefail

if (( $# < 6 || $# > 8 )); then
    echo "Usage: RUNTIME-HI3516DV500/scripts/convert_svp.sh <model.onnx> <output.om> <Hi3519DV500|Hi3516DV500> <input_name> <width> <height> [int8|a16w8] [YUV420SP|RGB_PLANAR]" >&2
    exit 2
fi
model=$1 output=$2 soc=$3 input=$4 width=$5 height=$6 precision=${7:-int8} input_format=${8:-YUV420SP}
[[ "$soc" == "Hi3519DV500" || "$soc" == "Hi3516DV500" ]] || { echo "Unsupported HiSilicon SVP SoC: $soc" >&2; exit 2; }
[[ "$precision" == "int8" || "$precision" == "a16w8" ]] || { echo "Unsupported SVP precision: $precision" >&2; exit 2; }
[[ "$input_format" == "YUV420SP" || "$input_format" == "RGB_PLANAR" ]] || { echo "Unsupported SVP input format: $input_format" >&2; exit 2; }
if [[ "$input_format" == "RGB_PLANAR" && "$soc" != "Hi3519DV500" ]]; then
    echo "RGB_PLANAR AIPP is only verified on Hi3519DV500" >&2
    exit 2
fi
[[ -f "$model" && "$model" == *.onnx && "$output" == *.om &&
   -n "$input" && "$input" != *:* && "$input" != *';'* &&
   "$width" =~ ^[0-9]+$ && "$height" =~ ^[0-9]+$ ]] || exit 2
if [[ "$width" != "640" || "$height" != "640" ]]; then
    echo "SVP RPN requires a 640x640 input, got ${width}x${height}" >&2
    exit 2
fi

script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
python="${SVP_PYTHON:-python3}"
source "$script_dir/svp_env.sh"
load_svp_env
command -v atc >/dev/null || { echo "SVP ATC is required. Set SVP_ATC_ROOT in the module env.sh" >&2; exit 1; }
"$python" -c "import onnx, numpy, PIL" 2>/dev/null || {
    echo "SVP conversion needs python3 with onnx, numpy and Pillow (set SVP_PYTHON or PATH in env.sh)" >&2
    exit 1
}

work="$(mktemp -d "$(dirname -- "$output")/.svp-XXXXXX")"
trap 'rm -rf -- "$work"' EXIT

"$python" "$script_dir/svp_export_rpn.py" "$model" "$work/rpn.onnx" --imgsz "$width" --input-name "$input" >&2

aipp="$work/aipp.cfg"
cp -- "$script_dir/svp_aipp.cfg" "$aipp"
if [[ "$input_format" == "RGB_PLANAR" ]]; then
    sed -i -e 's/^input_format : .*/input_format : RGB_PLANAR/' -e 's/^csc_switch : .*/csc_switch : false/' -e '/swap_switch/d' "$aipp"
fi

calibration="${model%/*}/calibration"
[[ -d "$calibration" ]] || { echo "SVP INT8 requires calibration images in $calibration" >&2; exit 1; }
"$python" "$script_dir/svp_prepare_calib.py" "$calibration" "$work/calib" --imgsz "$width" >&2
images="$work/calib/images.txt"

compile_mode=0
[[ "$precision" == "a16w8" ]] && compile_mode=1
atc --soc_version="$soc" --framework=5 --model="$work/rpn.onnx" --output="$work/model" \
    --image_list="$images" --compile_mode="$compile_mode" \
    --input_format=NCHW --input_shape="$input:1,3,$height,$width" \
    --insert_op_conf="$aipp"
test -s "$work/model.om"
mv -f -- "$work/model.om" "$output"
echo "SVP ATC ${soc} ${precision} ${input_format} ${width}x${height} -> ${output}"
