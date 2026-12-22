#!/usr/bin/env bash
set -euo pipefail

MODE="${1:---runtime}"
fail() { echo "[BM1688 预检失败] $*" >&2; exit 1; }
ok() { echo "[BM1688 预检] $*"; }

media_root="${SOPHON_MEDIA_ROOT:-/opt/sophon}"
sdk_root="${SOPHON_SDK_ROOT:-/opt/sophon/libsophon-current}"
sdk_library_path="$sdk_root/lib:$sdk_root/lib64:$media_root/sophon-opencv-latest/lib:$media_root/sophon-ffmpeg-latest/lib:$media_root/lib:$media_root/lib64"
if [[ "$MODE" == --library-path ]]; then
  printf '%s\n' "$sdk_library_path"
  exit
fi

[[ "$(uname -s)" == "Linux" ]] || fail "仅支持 Linux"
case "$(uname -m)" in aarch64|arm64) ;; *) fail "仅支持 BM1688 aarch64 SoC" ;; esac

chip_text=""
for probe in \
  /proc/device-tree/compatible \
  /sys/firmware/devicetree/base/compatible \
  /proc/device-tree/model \
  /sys/firmware/devicetree/base/model; do
  [[ -r "$probe" ]] || continue
  chip_text+="$(tr '\0' ' ' < "$probe" 2>/dev/null || true) "
done
if command -v bm-smi >/dev/null 2>&1; then
  chip_text+="$(bm-smi 2>/dev/null || true)"
fi
printf '%s' "$chip_text" | grep -Ei 'bm1688|cv186|sophon' >/dev/null \
  || fail "未识别到 BM1688/CV186X；本模块不会在普通 ARM 主机上运行"
ok "芯片识别通过"

for lib in bmlib bmrt bmcv; do
  ldconfig -p 2>/dev/null | grep "lib${lib}\.so" >/dev/null \
    || find -H "$sdk_root" "$media_root" /usr/local /usr -name "lib${lib}.so*" -print -quit 2>/dev/null | grep . >/dev/null \
    || fail "缺少 lib${lib}，请安装 BM1688 SOPHONSDK"
done
ok "BMLib / BMRuntime / BMCV 已安装"

if [[ "$MODE" == "--build" ]]; then
  for command in cmake c++ make pkg-config; do
    command -v "$command" >/dev/null 2>&1 || fail "缺少编译工具: $command"
  done
  exit 0
fi

export LD_LIBRARY_PATH="$sdk_library_path${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
ffmpeg="${SOPHON_FFMPEG:-$media_root/sophon-ffmpeg-latest/bin/ffmpeg}"
if [[ ! -x "$ffmpeg" ]]; then
  ffmpeg="$(command -v ffmpeg)" || fail "缺少 Sophon FFmpeg"
fi
decoders="$("$ffmpeg" -hide_banner -decoders 2>/dev/null)" || fail "无法读取 Sophon FFmpeg 解码器"
for decoder in h264_bm hevc_bm; do
  grep -qw "$decoder" <<< "$decoders" || fail "缺少 $decoder 硬件解码器"
done
ok "SOPHON VPU 编解码能力通过"
