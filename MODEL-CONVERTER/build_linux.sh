#!/usr/bin/env bash
set -euo pipefail

root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
case "${1:-}" in
  all) targets=(rk3568 rk3576 rk3588 bm1684 bm1688 ascend310b ascend310p ascend300v ascend300iduo hi3519dv500 hi3516dv500 sunrise5 nvidia openvino) ;;
  rk3568|rk3576|rk3588|bm1684|bm1688|ascend310b|ascend310p|ascend300v|ascend300iduo|hi3519dv500|hi3516dv500|sunrise5|nvidia|openvino) targets=("$1") ;;
  *) echo "Usage: $0 <all|rk3568|rk3576|rk3588|bm1684|bm1688|ascend310b|ascend310p|ascend300v|ascend300iduo|hi3519dv500|hi3516dv500|sunrise5|nvidia|openvino> [install-root]" >&2; exit 2 ;;
esac
prefix="${2:-$root/build}"
staging="$(mktemp -d)"
trap 'rm -rf -- "$staging"' EXIT
for target in "${targets[@]}"; do
  module="$prefix/$target"
  install -d "$module/libexec"
  install -m 0644 "$root/protocol.py" "$staging/protocol.py"
  install -m 0644 "$root/$target/converter.py" "$staging/__main__.py"
  case "$target" in
    rk3568|rk3576|rk3588)
      install -m 0644 "$root/../RUNTIME-${target^^}/scripts/"{optimize_yolo_onnx,convert_rknn_model}.py "$module/libexec/"
      ;;
    ascend310b|ascend310p)
      chip="${target^^}"
      install -m 0644 "$root/../RUNTIME-ASCEND-310${chip: -1}/scripts/"{cann_env,convert_om}.sh "$module/libexec/"
      ;;
    ascend300v)
      install -m 0644 "$root/../RUNTIME-ASCEND-310P/scripts/"{cann_env,convert_om}.sh "$module/libexec/"
      ;;
    ascend300iduo)
      install -m 0644 "$root/../RUNTIME-ASCEND-300I-DUO/scripts/"{cann_env,convert_om}.sh "$module/libexec/"
      ;;
    hi3519dv500|hi3516dv500)
      runtime_module="RUNTIME-HI3519DV500"
      [[ "$target" == "hi3516dv500" ]] && runtime_module="RUNTIME-HI3516DV500"
      install -m 0644 "$root/../$runtime_module/scripts/"{svp_env,convert_svp}.sh \
        "$root/../$runtime_module/scripts/"{svp_export_rpn,svp_prepare_calib}.py \
        "$root/../$runtime_module/scripts/svp_aipp.cfg" "$module/libexec/"
      ;;
    sunrise5)
      install -m 0644 "$root/sunrise5/"{prepare_sunrise5,finalize_sunrise5}.py "$module/libexec/"
      ;;
    nvidia)
      install -m 0644 "$root/../RUNTIME-NVIDIA/scripts/build_engine.sh" "$module/libexec/"
      ;;
    openvino)
      install -m 0644 "$root/openvino/export_openvino.py" "$module/libexec/"
      ;;
  esac
  python3 -m zipapp "$staging" --python '/usr/bin/env python3' --output "$module/CONVERTER.new"
  mv -f -- "$module/CONVERTER.new" "$module/CONVERTER"
done
