#!/usr/bin/env bash
set -euo pipefail

chip="${1:-}"
case "$chip" in 310B|310P) ;; *) exit 2 ;; esac
shift

if (( $# < 6 || $# > 7 )); then
    echo "Usage: RUNTIME-ASCEND-$chip/scripts/convert_om.sh <model.onnx> <output.om> <Ascend${chip}*> <input_name> <width> <height> [bt709-limited|bt601-limited|bt709-full|bt601-full]" >&2
    exit 2
fi
model=$1 output=$2 soc=$3 input=$4 width=$5 height=$6 colorspace=${7:-bt709-limited}
[[ "$soc" =~ ^Ascend${chip}[0-9]+$ ]] || { echo "Specify the exact Ascend $chip target SoC" >&2; exit 2; }
[[ -f "$model" && "$model" == *.onnx && "$output" == *.om &&
   -n "$input" && "$input" != *:* && "$input" != *';'* &&
   "$width" =~ ^[1-9][0-9]{0,3}$ && "$height" =~ ^[1-9][0-9]{0,3}$ ]] || exit 2
(( width >= 16 && width <= 4096 && height >= 16 && height <= 4096 && width % 2 == 0 && height % 2 == 0 )) || exit 2
if [[ "$soc" == Ascend310P* ]] && (( width % 16 != 0 )); then
    echo "The 310P AIPP input width must be a multiple of 16 for direct DVPP writes" >&2
    exit 2
fi

# Coefficients for YUV420SP to RGB from the ATC CSC reference.
case "$colorspace" in
    bt709-limited) scale=298; red=459; green_u=-55; green_v=-136; blue=541; bias=16 ;;
    bt601-limited) scale=298; red=409; green_u=-100; green_v=-208; blue=516; bias=16 ;;
    bt709-full)    scale=256; red=403; green_u=-48; green_v=-120; blue=475; bias=0 ;;
    bt601-full)    scale=256; red=359; green_u=-88; green_v=-183; blue=454; bias=0 ;;
    *) echo "Unsupported AIPP colorspace: $colorspace" >&2; exit 2 ;;
esac
source "$(dirname -- "${BASH_SOURCE[0]}")/cann_env.sh"
load_cann_env
command -v atc >/dev/null || { echo "ATC is required from the CANN Toolkit" >&2; exit 1; }
mkdir -p -- "$(dirname -- "$output")"
aipp="$(mktemp)"
trap 'rm -f -- "$aipp"' EXIT
cat > "$aipp" <<AIPP
aipp_op {
    aipp_mode: static
    input_format: YUV420SP_U8
    src_image_size_w: $width
    src_image_size_h: $height
    csc_switch: true
    rbuv_swap_switch: false
    matrix_r0c0: $scale
    matrix_r0c1: 0
    matrix_r0c2: $red
    matrix_r1c0: $scale
    matrix_r1c1: $green_u
    matrix_r1c2: $green_v
    matrix_r2c0: $scale
    matrix_r2c1: $blue
    matrix_r2c2: 0
    input_bias_0: $bias
    input_bias_1: 128
    input_bias_2: 128
    var_reci_chn_0: 0.00392156862745098
    var_reci_chn_1: 0.00392156862745098
    var_reci_chn_2: 0.00392156862745098
}
AIPP
atc --framework=5 --model="$model" --output="${output%.om}" --soc_version="$soc" \
    --input_format=NCHW --input_shape="$input:1,3,$height,$width" \
    --output_type=FP32 --insert_op_conf="$aipp" --log=error
test -s "$output"
