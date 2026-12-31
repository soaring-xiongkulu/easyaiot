#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BUILD_DIR="${EASYAIOT_HI3519DV500_BUILD_DIR:-${EASYAIOT_HISI_BUILD_DIR:-${ROOT}/build}}"
BUILD_TYPE="${CMAKE_BUILD_TYPE:-Release}"
JOBS="${EASYAIOT_BUILD_JOBS:-$(nproc)}"
VERSION="${RUNTIME_HI3519DV500_VERSION:-${RUNTIME_HISI_VERSION:-$(git -C "$ROOT" describe --always --dirty 2>/dev/null || echo dev)}}"
DEPS_DIR="${EASYAIOT_HISI_DEPS_DIR:-/opt/easyaiot/hisi-deps}"
SOC="Hi3519DV500"

fail() { echo "[HISI 失败] $*" >&2; exit 1; }
if [[ -n "${EASYAIOT_HISI_SOC:-}" && "${EASYAIOT_HISI_SOC}" != "$SOC" ]]; then
    fail "RUNTIME-HI3519DV500 只能构建 ${SOC}，收到 EASYAIOT_HISI_SOC=${EASYAIOT_HISI_SOC}"
fi

first_existing_dir() {
    local candidate
    for candidate in "$@"; do
        [[ -n "$candidate" && -d "$candidate" ]] && { printf '%s\n' "$candidate"; return 0; }
    done
    return 1
}

SDK_DIR="${EASYAIOT_HISI_SDK_DIR:-}"
if [[ -z "$SDK_DIR" ]]; then
    SDK_DIR="$(first_existing_dir \
        "${ROOT}/deps/hisi-sdk" \
        "/opt/easyaiot/hisi-sdk" \
        "${HISI_NVR_DIR:-}/edge-nvr/platforms/hi3519/app/hi19dv500sdk" \
        || true)"
fi
[[ -n "$SDK_DIR" && -f "$SDK_DIR/include/ot_common.h" ]] \
    || fail "未找到海思 SDK（需包含 include/ot_common.h 与 lib/）；请设置 EASYAIOT_HISI_SDK_DIR"

THIRDPART_DIR="${EASYAIOT_HISI_THIRDPART_DIR:-}"
if [[ -z "$THIRDPART_DIR" ]]; then
    THIRDPART_DIR="$(first_existing_dir \
        "${ROOT}/deps/hisi-thirdpart" \
        "${HISI_NVR_DIR:-}/edge-nvr/platforms/hi3519/app/thirdpart" \
        || true)"
fi
[[ -n "$THIRDPART_DIR" && -d "$THIRDPART_DIR/ffmpeg/include" ]] \
    || fail "未找到 NVR thirdpart（需包含 ffmpeg/ curl/ json/）；请设置 EASYAIOT_HISI_THIRDPART_DIR"

CROSS_PREFIX="${EASYAIOT_HISI_CROSS_COMPILE:-}"
if [[ "$(uname -m)" != "aarch64" && -z "$CROSS_PREFIX" ]]; then
    for candidate in aarch64-linux-gnu- aarch64-v01c01-linux-gnu-; do
        if command -v "${candidate}g++" >/dev/null 2>&1; then
            CROSS_PREFIX="$candidate"
            break
        fi
    done
fi

CMAKE_ARGS=(
    -S "$ROOT" -B "$BUILD_DIR"
    -DCMAKE_BUILD_TYPE="$BUILD_TYPE"
    -DHISI_SDK_DIR="$SDK_DIR"
    -DHISI_THIRDPART_DIR="$THIRDPART_DIR"
    -DEASYAIOT_HISI_SOC="$SOC"
    -DRUNTIME_VERSION_STR="$VERSION"
    -DHISI_HOST_TESTS_ONLY=OFF
    -DBUILD_TESTING=ON
)
if [[ -n "$CROSS_PREFIX" ]]; then
    command -v "${CROSS_PREFIX}g++" >/dev/null 2>&1 \
        || fail "未找到交叉编译器 ${CROSS_PREFIX}g++"
    CMAKE_ARGS+=(
        -DCMAKE_C_COMPILER="${CROSS_PREFIX}gcc"
        -DCMAKE_CXX_COMPILER="${CROSS_PREFIX}g++"
        -DCMAKE_SYSTEM_NAME=Linux
        -DCMAKE_SYSTEM_PROCESSOR=aarch64
    )
fi

cmake "${CMAKE_ARGS[@]}"
cmake --build "$BUILD_DIR" --parallel "$JOBS"

if [[ -z "$CROSS_PREFIX" ]]; then
    ctest --test-dir "$BUILD_DIR" --output-on-failure
else
    HOST_BUILD="${BUILD_DIR}/host-tests"
    cmake -S "$ROOT" -B "$HOST_BUILD" -DCMAKE_BUILD_TYPE=Release -DHISI_HOST_TESTS_ONLY=ON
    cmake --build "$HOST_BUILD" --parallel "$JOBS"
    ctest --test-dir "$HOST_BUILD" --output-on-failure
fi

{
    echo "version=$VERSION"
    echo "arch=$([[ -n "$CROSS_PREFIX" ]] && echo aarch64 || uname -m)"
    echo "build_mode=$BUILD_TYPE"
    echo "soc=$SOC"
    echo "source=RUNTIME-HI3519DV500"
    echo "built_at=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
    echo "sdk=mpp-vdec-vpss-svp-acl-mpp-venc-rtmp"
    echo "sdk_dir=$SDK_DIR"
    echo "thirdpart_dir=$THIRDPART_DIR"
    echo "deps_dir=$DEPS_DIR"
} > "$BUILD_DIR/VERSION"

SDK_LIB="$SDK_DIR/lib"
FFMPEG_LIB="$THIRDPART_DIR/ffmpeg/lib"
CURL_LIB="$THIRDPART_DIR/curl/lib"
LD_VALUE="${DEPS_DIR}/lib:${DEPS_DIR}:${SDK_LIB}:${FFMPEG_LIB}:${CURL_LIB}${LD_LIBRARY_PATH:+:${LD_LIBRARY_PATH}}"
{
    echo "EASYAIOT_RUNTIME_TARGET=${SOC,,}"
    echo "RUNTIME_HI3519DV500_BIN=$BUILD_DIR/RUNTIME"
    echo "RUNTIME_HI3519DV500_CONFIG_DIR=$ROOT/config"
    echo "RUNTIME_HI3519DV500_CLASSES_PATH=$ROOT/models/coco.names"
    echo "EASYAIOT_HISI_DEPS_DIR=$DEPS_DIR"
    echo "EASYAIOT_HISI_SDK_DIR=$SDK_DIR"
    echo "EASYAIOT_HISI_THIRDPART_DIR=$THIRDPART_DIR"
    echo "LD_LIBRARY_PATH=$LD_VALUE"
} > "$ROOT/deploy.env"

echo "[HISI] 构建完成: $BUILD_DIR/RUNTIME (soc=$SOC)"
