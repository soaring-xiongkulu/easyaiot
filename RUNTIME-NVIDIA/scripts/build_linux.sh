#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BUILD_DIR="${EASYAIOT_NVIDIA_BUILD_DIR:-${ROOT}/build}"
BUILD_TYPE="${CMAKE_BUILD_TYPE:-Release}"
JOBS="${EASYAIOT_BUILD_JOBS:-$(nproc)}"
VERSION="${RUNTIME_NVIDIA_VERSION:-$(git -C "$ROOT" describe --always --dirty 2>/dev/null || echo dev)}"

bash "$ROOT/scripts/nvidia_preflight.sh" --build

cuda_arch="${EASYAIOT_NVIDIA_CUDA_ARCH:-}"
export PATH="$PATH:/usr/local/cuda/bin"
jetson=OFF
if [[ -r /etc/nv_tegra_release ]] || grep -ai 'nvidia,tegra' /proc/device-tree/compatible &>/dev/null; then
  jetson=ON
  if [[ -z "$cuda_arch" ]] && grep -ai 'tegra234' /proc/device-tree/compatible &>/dev/null; then cuda_arch=87; fi
  if [[ -z "$cuda_arch" ]] && grep -ai 'tegra194' /proc/device-tree/compatible &>/dev/null; then cuda_arch=72; fi
elif [[ -z "$cuda_arch" ]] && command -v nvidia-smi >/dev/null 2>&1; then
  cuda_arch="$(nvidia-smi --query-gpu=compute_cap --format=csv,noheader 2>/dev/null | sed -n '1p' | tr -d '.[:space:]' || true)"
fi

cmake_args=(
  -DNVIDIA_JETSON="$jetson"
  -DCMAKE_BUILD_TYPE="$BUILD_TYPE"
  -DTENSORRT_ROOT="${TENSORRT_ROOT:-}"
  -DRUNTIME_VERSION_STR="$VERSION"
  -DBUILD_TESTING=ON
)
if [[ -n "$cuda_arch" ]]; then cmake_args+=("-DCMAKE_CUDA_ARCHITECTURES=$cuda_arch"); fi
cmake -S "$ROOT" -B "$BUILD_DIR" "${cmake_args[@]}"
cmake --build "$BUILD_DIR" --parallel "$JOBS"
ctest --test-dir "$BUILD_DIR" --output-on-failure

{
  echo "version=$VERSION"
  echo "arch=$(uname -m)"
  echo "build_mode=$BUILD_TYPE"
  echo "cuda_arch=${cuda_arch:-cmake-default}"
  echo "source=RUNTIME-NVIDIA"
  echo "built_at=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "sdk=cuda-tensorrt-nvcodec"
  echo "jetson=$jetson"
} > "$BUILD_DIR/VERSION"

{
  echo "EASYAIOT_RUNTIME_TARGET=nvidia"
  echo "RUNTIME_NVIDIA_BIN=$BUILD_DIR/RUNTIME"
  echo "RUNTIME_NVIDIA_CONFIG_DIR=$ROOT/config"
  echo "RUNTIME_NVIDIA_CLASSES_PATH=$ROOT/models/coco.names"
  echo "LD_LIBRARY_PATH=/usr/local/cuda/lib64:/usr/lib/$(uname -m)-linux-gnu"
} > "$ROOT/deploy.env"
echo "[NVIDIA] 构建完成: $BUILD_DIR/RUNTIME"
