#!/usr/bin/env bash
set -euo pipefail

fail() { echo "[BM1684 预检失败] $*" >&2; exit 1; }

media_root="${SOPHON_MEDIA_ROOT:-/opt/sophon}"
sdk_root="${SOPHON_SDK_ROOT:-/opt/sophon/libsophon-current}"
sdk_library_path="$sdk_root/lib:$sdk_root/lib64:$media_root/sophon-opencv-latest/lib:$media_root/sophon-ffmpeg-latest/lib:$media_root/lib:$media_root/lib64"

if [[ "${1:-}" == --library-path ]]; then
  printf '%s\n' "$sdk_library_path"
  exit
fi

[[ "$(uname -s)" == Linux ]] || fail "需要 Linux"
case "$(uname -m)" in aarch64|arm64|x86_64|amd64) ;; *) fail "不支持当前 CPU 架构";; esac

if [[ "${1:-}" == --build ]]; then
  for tool in cmake c++ make; do
    command -v "$tool" >/dev/null || fail "缺少构建工具 $tool"
  done
  exit
fi

if ! compgen -G '/dev/bm-tpu*' >/dev/null && ! compgen -G '/dev/bm-sophon[0-9]*' >/dev/null; then
  fail "未找到 Sophon 设备节点，请检查 SoC 或 PCIe 驱动"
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
echo "[BM1684 预检] Sophon 设备节点和硬件解码器已就绪"
