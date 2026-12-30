#!/usr/bin/env bash
set -euo pipefail

MODE="${1:-runtime}"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BUILD_DIR="${EASYAIOT_AMD_BUILD_DIR:-$ROOT/build}"
VAAPI_DEVICE="${EASYAIOT_AMD_VAAPI_DEVICE:-/dev/dri/renderD128}"
DEPS_DIR="${EASYAIOT_AMD_DEPS_DIR:-$ROOT/deps}"
if [[ -f "$DEPS_DIR/env.sh" ]]; then
    # shellcheck disable=SC1091
    source "$DEPS_DIR/env.sh"
fi
ORT_ROOT="${EASYAIOT_AMD_ORT_ROOT:-$DEPS_DIR/ort}"
if [[ ! -f "$ORT_ROOT/lib/libonnxruntime.so" && -d "$ROOT/3rdparty/onnxruntime-migraphx/lib" ]]; then
    ORT_ROOT="$ROOT/3rdparty/onnxruntime-migraphx"
fi
GUFO_RUNTIME="${EASYAIOT_AMD_GUFO_RUNTIME:-${HOME}/gufo/runtime}"

fail() {
    echo "[AMD-PREFLIGHT] FAIL: $*" >&2
    exit 1
}
ok() { echo "[AMD-PREFLIGHT] OK: $*"; }

find_in_paths() {
    local glob="$1"
    shift
    local dir file
    for dir in "$@"; do
        [[ -n "$dir" && -d "$dir" ]] || continue
        for file in "$dir"/$glob; do
            [[ -f "$file" ]] && return 0
        done
    done
    return 1
}

[[ "$(uname -s)" == "Linux" ]] || fail "RUNTIME-AMD 仅支持 Linux"
[[ "$(uname -m)" == "x86_64" ]] || fail "RUNTIME-AMD 需要 x86_64 主机（AMD 边缘设备）"
[[ -c /dev/kfd ]] || fail "缺少 /dev/kfd，请确认 amdgpu/amdkfd 驱动已加载"
[[ -c "$VAAPI_DEVICE" ]] || fail "缺少 VAAPI 渲染节点 $VAAPI_DEVICE"
if ! command -v rocminfo >/dev/null 2>&1; then
    fail "缺少 rocminfo（sudo apt-get install rocminfo）"
fi
if ! command -v hipcc >/dev/null 2>&1; then
    fail "缺少 hipcc（sudo apt-get install hipcc libamdhip64-dev）"
fi
if ! command -v ffmpeg >/dev/null 2>&1; then
    fail "缺少 ffmpeg 工具"
fi

GPU_INFO="$(rocminfo 2>&1 | grep -m1 -E 'Marketing Name:|Name:[[:space:]]+gfx' || true)"
[[ -n "$GPU_INFO" ]] || fail "rocminfo 未识别到 AMD GPU"
GFX_ARCH="${EASYAIOT_AMD_GFX_ARCH:-$(rocminfo 2>&1 | grep -oE 'gfx[0-9a-z]+' | head -n1 || true)}"
[[ -n "$GFX_ARCH" ]] || fail "无法确定 AMD GPU 架构"
ok "AMD GPU: $GPU_INFO (arch=$GFX_ARCH)"
if [[ -c /dev/accel/accel0 ]]; then
    ok "检测到 XDNA NPU 设备 (/dev/accel/accel0)；当前 GPU 路径不依赖 NPU"
fi

if ! command -v vainfo >/dev/null 2>&1; then
    fail "缺少 vainfo（sudo apt-get install vainfo）"
fi
if ! vainfo --display drm --device "$VAAPI_DEVICE" 2>&1 | grep -qiE 'VAProfileH264.*VAEntrypointVLD'; then
    fail "VAAPI 未提供 H.264 硬解能力"
fi
ok "VAAPI 硬解 H.264: $VAAPI_DEVICE"

if ! vainfo --display drm --device "$VAAPI_DEVICE" 2>&1 | grep -qiE 'VAProfileH264.*VAEntrypointEncSlice'; then
    fail "VAAPI 未提供 H.264 硬编码能力"
fi
ok "VAAPI 硬编码 H.264: $VAAPI_DEVICE"

ffmpeg -hide_banner -hwaccels 2>/dev/null | grep -x 'vaapi' >/dev/null \
    || fail "FFmpeg 未暴露 vaapi hwdevice"
ffmpeg -hide_banner -encoders 2>/dev/null | grep -E 'h264_vaapi' >/dev/null \
    || fail "FFmpeg 未暴露 h264_vaapi 硬件编码器；不会回退软件编码"
ok "FFmpeg VAAPI 硬解/硬编码能力通过"

ORT_LIB_DIR="$ORT_ROOT/lib"
if [[ ! -f "$ORT_LIB_DIR/libonnxruntime.so" ||
      ! -f "$ORT_LIB_DIR/libonnxruntime_providers_migraphx.so" ]]; then
    fail "缺少 onnxruntime-migraphx 运行时库，请先执行 scripts/setup_ort_migraphx.sh"
fi
ok "onnxruntime-migraphx runtime: $ORT_LIB_DIR"

MIGRAPHX_LIB_DIR="$DEPS_DIR/rocm/lib"
if [[ ! -f "$MIGRAPHX_LIB_DIR/libmigraphx_c.so.3" ]]; then
    if [[ -f "$DEPS_DIR/rocm/lib/migraphx/lib/libmigraphx_c.so.3" ]]; then
        MIGRAPHX_LIB_DIR="$DEPS_DIR/rocm/lib/migraphx/lib"
    elif ! ldconfig -p 2>/dev/null | grep -q 'libmigraphx_c\.so\.3'; then
        fail "缺少 MIGraphX 运行时库 (libmigraphx_c.so.3)，请执行 scripts/setup_ort_migraphx.sh"
    fi
fi
ok "MIGraphX 运行时库通过"

LDPATH_PARTS=("$ORT_ROOT/lib" "/opt/rocm/lib" "$DEPS_DIR/rocm/lib" "$MIGRAPHX_LIB_DIR"
              "$DEPS_DIR/miopen/lib" "${LD_LIBRARY_PATH:-}")
if [[ -d "$GUFO_RUNTIME" ]]; then
    while IFS= read -r extra; do
        [[ -n "$extra" ]] && LDPATH_PARTS+=("$extra/lib")
    done < <(ls -d "$GUFO_RUNTIME"/*hipblaslt-gfx1150-gfx1151* "$GUFO_RUNTIME"/*yaml-cpp* \
                    "$GUFO_RUNTIME"/*openmp-24.0.0-rocm* "$GUFO_RUNTIME"/*fmt-* \
                    "$GUFO_RUNTIME"/*gflags-* "$GUFO_RUNTIME"/*gcc-16.2.0-lib 2>/dev/null || true)
fi
IFS=: read -ra EXTRA_PATH <<< "${LD_LIBRARY_PATH:-}"
LDPATH_PARTS+=("${EXTRA_PATH[@]}")
find_in_paths 'libhipblaslt.so.1' "${LDPATH_PARTS[@]}" \
    || ldconfig -p 2>/dev/null | grep -F 'libhipblaslt.so.1 ' >/dev/null \
    || fail "缺少 libhipblaslt.so.1（MIGraphX GPU 库依赖；可安装 ROCm 7.2.4 hipBLASLt 或指定 EASYAIOT_AMD_GUFO_RUNTIME）"
find_in_paths 'libMIOpen.so.1' "${LDPATH_PARTS[@]}" \
    || fail "缺少 libMIOpen.so.1，请执行 scripts/setup_ort_migraphx.sh"
ok "MIGraphX 依赖动态库 (hipBLASLt/MIOpen) 通过"

if [[ "$MODE" == "--build" ]]; then
    for tool in g++ cmake ctest pkg-config gcc; do
        command -v "$tool" >/dev/null 2>&1 || fail "缺少构建工具 $tool"
    done
    pkg-config --exists libavcodec libavformat libavutil \
        || fail "缺少 FFmpeg 开发包 (libavcodec-dev libavformat-dev libavutil-dev)"
    [[ -f /usr/include/jsoncpp/json/json.h || -f /usr/include/json/json.h ]] \
        || fail "缺少 libjsoncpp-dev"
    [[ -f /usr/include/curl/curl.h || -f /usr/include/x86_64-linux-gnu/curl/curl.h ]] \
        || fail "缺少 libcurl4-openssl-dev"
    [[ -f /usr/include/va/va.h ]] || fail "缺少 libva-dev"
    [[ -f "$ROOT/3rdparty/onnxruntime/include/onnxruntime_cxx_api.h" ]] \
        || fail "缺少 vendored onnxruntime C++ 头文件"
    ok "构建依赖完整"
else
    [[ -x "$BUILD_DIR/RUNTIME" ]] || fail "未找到 $BUILD_DIR/RUNTIME，请先构建"
    ok "RUNTIME 二进制就绪"
fi

echo "[AMD-PREFLIGHT] PASS ($MODE)"
