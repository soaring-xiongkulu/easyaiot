#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BUILD_DIR="${EASYAIOT_AMD_BUILD_DIR:-${ROOT}/build}"
BUILD_TYPE="${CMAKE_BUILD_TYPE:-Release}"
JOBS="${EASYAIOT_BUILD_JOBS:-$(nproc)}"
VERSION="${RUNTIME_AMD_VERSION:-$(git -C "$ROOT" describe --always --dirty 2>/dev/null || echo dev)}"
DEPS_DIR="${EASYAIOT_AMD_DEPS_DIR:-${ROOT}/deps}"
ORT_ROOT="${EASYAIOT_AMD_ORT_ROOT:-${DEPS_DIR}/ort}"
if [[ ! -f "${ORT_ROOT}/lib/libonnxruntime.so" && -d "${ROOT}/3rdparty/onnxruntime-migraphx/lib" ]]; then
    ORT_ROOT="${ROOT}/3rdparty/onnxruntime-migraphx"
fi

export EASYAIOT_AMD_DEPS_DIR="$DEPS_DIR"
if [[ -f "$DEPS_DIR/env.sh" ]]; then
    # shellcheck disable=SC1091
    source "$DEPS_DIR/env.sh"
fi
bash "$ROOT/scripts/amd_preflight.sh" --build

gfx_arch="${EASYAIOT_AMD_GFX_ARCH:-}"
if [[ -z "$gfx_arch" ]]; then
    gfx_arch="$(rocminfo 2>/dev/null | grep -oE 'gfx[0-9a-z]+' | head -n1 || true)"
fi
gfx_arch="${gfx_arch:-gfx1151}"

cmake -S "$ROOT" -B "$BUILD_DIR" \
    -UORT_LIBRARY \
    -DCMAKE_BUILD_TYPE="$BUILD_TYPE" \
    -DCMAKE_HIP_ARCHITECTURES="$gfx_arch" \
    -DORT_MIGRAPHX_ROOT="$ORT_ROOT" \
    -DRUNTIME_VERSION_STR="$VERSION" \
    -DAMD_HOST_TESTS_ONLY=OFF \
    -DBUILD_TESTING=ON
cmake --build "$BUILD_DIR" --parallel "$JOBS"
ctest --test-dir "$BUILD_DIR" --output-on-failure

{
    echo "version=$VERSION"
    echo "arch=$(uname -m)"
    echo "build_mode=$BUILD_TYPE"
    echo "gfx_arch=$gfx_arch"
    echo "source=RUNTIME-AMD-GPU"
    echo "built_at=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
    echo "sdk=vaapi-hip-migraphx-onnxruntime-h264vaapi"
    echo "deps_dir=$DEPS_DIR"
} > "$BUILD_DIR/VERSION"

LD_VALUE="${LD_LIBRARY_PATH:-}"
{
    echo "EASYAIOT_RUNTIME_TARGET=amd"
    echo "RUNTIME_AMD_BIN=$BUILD_DIR/RUNTIME"
    echo "RUNTIME_AMD_CONFIG_DIR=$ROOT/config"
    echo "RUNTIME_AMD_CLASSES_PATH=$ROOT/models/coco.names"
    echo "EASYAIOT_AMD_DEPS_DIR=$DEPS_DIR"
    echo "LD_LIBRARY_PATH=$LD_VALUE"
} > "$ROOT/deploy.env"
echo "[AMD] 构建完成: $BUILD_DIR/RUNTIME (gfx=$gfx_arch)"
