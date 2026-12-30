#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BUILD_DIR="${EASYAIOT_AMD_NPU_BUILD_DIR:-${ROOT}/build}"
BUILD_TYPE="${CMAKE_BUILD_TYPE:-Release}"
JOBS="${EASYAIOT_BUILD_JOBS:-$(nproc)}"
VERSION="${RUNTIME_AMD_NPU_VERSION:-$(git -C "$ROOT" describe --always --dirty 2>/dev/null || echo dev)}"
DEPS_DIR="${EASYAIOT_AMD_NPU_DEPS_DIR:-${ROOT}/deps}"
RYZENAI_ROOT="${EASYAIOT_AMD_NPU_RYZENAI_ROOT:-${DEPS_DIR}/ryzenai}"
ORT_ROOT="${EASYAIOT_AMD_NPU_ORT_ROOT:-${RYZENAI_ROOT}/deployment}"
if [[ ! -f "${ORT_ROOT}/lib/libonnxruntime.so" && -f "${ORT_ROOT}/libonnxruntime.so" ]]; then
    ORT_ROOT="${ORT_ROOT}"
elif [[ ! -f "${ORT_ROOT}/lib/libonnxruntime.so" ]]; then
    while IFS= read -r found; do
        [[ -n "$found" ]] && { ORT_ROOT="$found"; break; }
    done < <(find "${RYZENAI_ROOT}" "${DEPS_DIR}/ryzenai" /opt/amd -maxdepth 5 -type d -name deployment 2>/dev/null || true)
fi

export EASYAIOT_AMD_NPU_DEPS_DIR="$DEPS_DIR"
export EASYAIOT_AMD_NPU_RYZENAI_ROOT="$RYZENAI_ROOT"
bash "$ROOT/scripts/amd_npu_preflight.sh" --build

gfx_arch="${EASYAIOT_AMD_NPU_GFX_ARCH:-}"
if [[ -z "$gfx_arch" ]]; then
    gfx_arch="$(rocminfo 2>/dev/null | grep -oE 'gfx[0-9a-z]+' | head -n1 || true)"
fi
gfx_arch="${gfx_arch:-gfx1151}"

cmake -S "$ROOT" -B "$BUILD_DIR" \
    -DCMAKE_BUILD_TYPE="$BUILD_TYPE" \
    -DCMAKE_HIP_ARCHITECTURES="$gfx_arch" \
    -DORT_VITISAI_ROOT="$ORT_ROOT" \
    -DRUNTIME_VERSION_STR="$VERSION" \
    -DBUILD_TESTING=ON
cmake --build "$BUILD_DIR" --parallel "$JOBS"
ctest --test-dir "$BUILD_DIR" --output-on-failure

{
    echo "version=$VERSION"
    echo "arch=$(uname -m)"
    echo "build_mode=$BUILD_TYPE"
    echo "gfx_arch=$gfx_arch"
    echo "source=RUNTIME-AMD-NPU"
    echo "built_at=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
    echo "sdk=vaapi-hip-vitisai-npu-h264vaapi"
    echo "deps_dir=$DEPS_DIR"
    echo "ort_root=$ORT_ROOT"
} > "$BUILD_DIR/VERSION"

if [[ -f "$DEPS_DIR/env.sh" ]]; then
    # shellcheck disable=SC1091
    source "$DEPS_DIR/env.sh"
fi
LD_VALUE="${LD_LIBRARY_PATH:-}"
{
    echo "EASYAIOT_RUNTIME_TARGET=amd-npu"
    echo "RUNTIME_AMD_NPU_BIN=$BUILD_DIR/RUNTIME"
    echo "RUNTIME_AMD_NPU_CONFIG_DIR=$ROOT/config"
    echo "RUNTIME_AMD_NPU_CLASSES_PATH=$ROOT/models/coco.names"
    echo "EASYAIOT_AMD_NPU_DEPS_DIR=$DEPS_DIR"
    echo "EASYAIOT_AMD_NPU_RYZENAI_ROOT=$RYZENAI_ROOT"
    echo "RYZEN_AI_INSTALLATION_PATH=$RYZENAI_ROOT"
    echo "LD_LIBRARY_PATH=$LD_VALUE"
} > "$ROOT/deploy.env"
echo "[AMD-NPU] 构建完成: $BUILD_DIR/RUNTIME (gfx=$gfx_arch, ort=$ORT_ROOT)"
