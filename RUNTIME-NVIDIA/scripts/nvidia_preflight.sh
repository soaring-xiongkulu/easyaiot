#!/usr/bin/env bash
set -euo pipefail

MODE="${1:---runtime}"
fail() { echo "[NVIDIA 预检失败] $*" >&2; exit 1; }
ok() { echo "[NVIDIA 预检] $*"; }

[[ "$(uname -s)" == "Linux" ]] || fail "仅支持 Linux NVIDIA 盒子"

is_jetson=0
if [[ -r /etc/nv_tegra_release ]] ||
   { [[ -r /proc/device-tree/compatible ]] && grep -ai 'nvidia,tegra' /proc/device-tree/compatible >/dev/null; }; then
  is_jetson=1
fi
if [[ "$is_jetson" == "0" ]]; then
  command -v nvidia-smi >/dev/null 2>&1 || fail "未发现 Jetson 设备树或 nvidia-smi"
  nvidia-smi -L 2>/dev/null | grep -qi 'GPU' || fail "NVIDIA 驱动没有可用 GPU"
else
  [[ -e /dev/nvhost-ctrl-gpu || -e /dev/nvmap ]] || fail "Jetson GPU 设备节点不可用"
fi
ok "NVIDIA GPU 识别通过"

find_library() {
  local pattern="$1" glob="$2"
  local dir file
  local -a paths
  IFS=: read -ra paths <<< "${LD_LIBRARY_PATH:-}"
  if [[ -n "${TENSORRT_ROOT:-}" && "$glob" == 'libnvinfer.so*' ]]; then
    paths+=("$TENSORRT_ROOT/lib" "$TENSORRT_ROOT/lib64")
  fi
  for dir in "${paths[@]}"; do
    [[ -n "$dir" ]] || continue
    for file in "$dir"/$glob; do
      [[ -f "$file" && -r "$file" ]] && return 0
    done
  done
  ldconfig -p 2>/dev/null | grep -E "$pattern" >/dev/null ||
    find /usr /opt -name "$glob" -print -quit 2>/dev/null | grep . >/dev/null
}
find_library 'libcuda\.so' 'libcuda.so*' || fail "缺少 NVIDIA Driver libcuda"
find_library 'libcudart\.so' 'libcudart.so*' || fail "缺少 CUDA Runtime libcudart"
find_library 'libnvinfer\.so' 'libnvinfer.so*' || fail "缺少 TensorRT libnvinfer"
ok "CUDA / TensorRT 动态库通过"

if [[ "$is_jetson" == 1 ]]; then
  [[ -e /dev/v4l2-nvdec || -e /dev/nvhost-nvdec ]] || fail "缺少 Jetson NVDEC 设备节点"
  find_library 'libnvbufsurface\.so' 'libnvbufsurface.so*' || fail "缺少 JetPack NvBufSurface"
  command -v gst-inspect-1.0 >/dev/null || fail "缺少 gstreamer1.0-tools"
  for plugin in rtspsrc parsebin rtph264depay rtph265depay h264parse h265parse nvv4l2decoder nvvidconv appsink; do
    gst-inspect-1.0 "$plugin" >/dev/null || fail "缺少 GStreamer 插件: $plugin"
  done
  ok "Jetson NVDEC / NVMM / EGL 依赖通过"
else
  command -v ffmpeg >/dev/null 2>&1 || fail "缺少 FFmpeg"
  # Do not use grep -q in these pipefail-enabled pipelines: grep may exit after
  # the first match, causing FFmpeg to receive SIGPIPE and making a valid probe
  # fail with status 141. Redirect normal grep output instead so it consumes EOF.
  ffmpeg -hide_banner -hwaccels 2>/dev/null | grep -x 'cuda' >/dev/null \
    || fail "FFmpeg 未暴露 CUDA hwdevice，无法生成 CUDA surface"
  ffmpeg -hide_banner -decoders 2>/dev/null | grep -E 'cuvid|nvdec' >/dev/null \
    || fail "FFmpeg 未暴露 NVDEC/CUVID 解码器；不会回退软件解码"
  ok "NVDEC → CUDA surface 能力通过"
fi

if [[ "$MODE" == "--build" ]]; then
  export PATH="$PATH:/usr/local/cuda/bin"
  for command in cmake c++ pkg-config nvcc; do
    command -v "$command" >/dev/null 2>&1 || fail "缺少编译工具: $command"
  done
  if [[ "$is_jetson" == 1 ]]; then
    pkg-config --exists gstreamer-app-1.0 || fail "缺少 GStreamer appsink 开发包"
    [[ -r /usr/src/jetson_multimedia_api/include/nvbufsurface.h || -r /usr/include/nvbufsurface.h ]] \
      || fail "缺少 Jetson Multimedia API nvbufsurface.h"
  fi
  [[ ( -n "${TENSORRT_ROOT:-}" && -r "$TENSORRT_ROOT/include/NvInferVersion.h" ) || \
     -r /usr/include/NvInferVersion.h || -r /usr/include/x86_64-linux-gnu/NvInferVersion.h || \
     -r /usr/include/aarch64-linux-gnu/NvInferVersion.h || -r /usr/local/include/NvInferVersion.h ]] \
    || fail "缺少 TensorRT C++ 头文件"
fi
