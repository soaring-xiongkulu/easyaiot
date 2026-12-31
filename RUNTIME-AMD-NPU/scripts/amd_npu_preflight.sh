#!/usr/bin/env bash
set -euo pipefail

MODE="${1:-runtime}"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BUILD_DIR="${EASYAIOT_AMD_NPU_BUILD_DIR:-$ROOT/build}"
VAAPI_DEVICE="${EASYAIOT_AMD_NPU_VAAPI_DEVICE:-/dev/dri/renderD128}"
NPU_DEVICE="${EASYAIOT_AMD_NPU_DEVICE:-/dev/accel/accel0}"
DEPS_DIR="${EASYAIOT_AMD_NPU_DEPS_DIR:-$ROOT/deps}"
if [[ -f "$DEPS_DIR/env.sh" ]]; then
    # shellcheck disable=SC1091
    source "$DEPS_DIR/env.sh"
fi
RYZENAI_ROOT="${EASYAIOT_AMD_NPU_RYZENAI_ROOT:-$DEPS_DIR/ryzenai}"
ORT_ROOT="${EASYAIOT_AMD_NPU_ORT_ROOT:-$RYZENAI_ROOT/deployment}"

fail() {
    echo "[AMD-NPU-PREFLIGHT] FAIL: $*" >&2
    exit 1
}
ok() { echo "[AMD-NPU-PREFLIGHT] OK: $*"; }

find_ort_lib_dir() {
    local dir
    for dir in "$ORT_ROOT/lib" "$ORT_ROOT/lib64" "$ORT_ROOT"; do
        if [[ -f "$dir/libonnxruntime.so" ]]; then
            echo "$dir"
            return 0
        fi
    done
    return 1
}

find_vitisai_provider() {
    local dir first
    for dir in "$ORT_ROOT/lib" "$ORT_ROOT/lib64" "$ORT_ROOT"; do
        if [[ -f "$dir/libonnxruntime_providers_vitisai.so" ]]; then
            echo "$dir"
            return 0
        fi
        if compgen -G "$dir/libonnxruntime_providers_vitisai.so*" >/dev/null; then
            echo "$dir"
            return 0
        fi
    done
    while IFS= read -r first; do
        [[ -n "$first" ]] && { dirname "$first"; return 0; }
    done < <(find "$RYZENAI_ROOT" -type f -name 'libonnxruntime_providers_vitisai.so*' 2>/dev/null || true)
    return 1
}

find_vaip_config() {
    local found
    if [[ -n "${EASYAIOT_AMD_NPU_VAIP_CONFIG:-}" ]]; then
        [[ -f "$EASYAIOT_AMD_NPU_VAIP_CONFIG" ]] && { echo "$EASYAIOT_AMD_NPU_VAIP_CONFIG"; return 0; }
        return 1
    fi
    if [[ -f "$ROOT/config/vaiml_config.json" ]]; then
        echo "$ROOT/config/vaiml_config.json"
        return 0
    fi
    found="$(find "$RYZENAI_ROOT" /opt/amd -maxdepth 6 -type f \
        \( -name 'vaiml_config.json' -o -name 'vaip_config.json' -o -name 'vitisai_config.json' \) 2>/dev/null | head -n1 || true)"
    [[ -n "$found" ]] && { echo "$found"; return 0; }
    return 1
}

[[ "$(uname -s)" == "Linux" ]] || fail "RUNTIME-AMD-NPU 仅支持 Linux"
[[ "$(uname -m)" == "x86_64" ]] || fail "RUNTIME-AMD-NPU 需要 x86_64 主机（AMD Ryzen AI 边缘设备）"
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
GFX_ARCH="${EASYAIOT_AMD_NPU_GFX_ARCH:-$(rocminfo 2>&1 | grep -oE 'gfx[0-9a-z]+' | head -n1 || true)}"
[[ -n "$GFX_ARCH" ]] || fail "无法确定 AMD GPU 架构"
ok "AMD iGPU: $GPU_INFO (arch=$GFX_ARCH)"

[[ -c "$NPU_DEVICE" ]] || fail "缺少 XDNA NPU 设备节点 $NPU_DEVICE（确认 amdxdna 驱动与 XRT 已安装）"
ok "XDNA NPU 设备: $NPU_DEVICE"
if command -v xrt-smi >/dev/null 2>&1; then
    ok "xrt-smi: $(command -v xrt-smi)"
elif [[ -x ${XILINX_XRT:-/opt/xilinx/xrt}/bin/xrt-smi ]]; then
    ok "xrt-smi: ${XILINX_XRT:-/opt/xilinx/xrt}/bin/xrt-smi"
else
    fail "未找到 xrt-smi；请先安装 RAI_1.9_Linux_NPU_XRT 中的 XRT deb 包"
fi
if ! compgen -G "${XILINX_XRT:-/opt/xilinx/xrt}/lib/libxrt_coreutil.so*" >/dev/null; then
    fail "缺少 XRT 核心库 ${XILINX_XRT:-/opt/xilinx/xrt}/lib/libxrt_coreutil.so"
fi
ok "XRT 核心库通过"
ORT_LIB_DIR="$(find_ort_lib_dir || true)"
[[ -n "$ORT_LIB_DIR" ]] || fail "缺少 Ryzen AI ONNX Runtime 库 (libonnxruntime.so)；请执行 scripts/setup_ryzenai_runtime.sh 并放置 ryzen-ai-runtime_1.9.0-1_amd64.deb"
ok "Ryzen AI ONNX Runtime: $ORT_LIB_DIR"
if [[ -f "$ORT_LIB_DIR/libflexmlrt.so" ]] && \
   LD_LIBRARY_PATH="$ORT_LIB_DIR:${XILINX_XRT:-/opt/xilinx/xrt}/lib:${LD_LIBRARY_PATH:-}" \
   ldd "$ORT_LIB_DIR/libflexmlrt.so" 2>/dev/null | grep -q 'libpython3.12.so.1.0 => not found'; then
    fail "缺少 libpython3.12.so.1.0（Ubuntu 26.04 需提供该库，可设置 EASYAIOT_AMD_NPU_LIBPYTHON312 后重跑 deps）"
fi
ok "flexmlrt 运行库依赖通过"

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

find_vitisai_provider >/dev/null \
    || fail "缺少 libonnxruntime_providers_vitisai.so（VitisAI NPU EP）；请检查 ryzen-ai-runtime deb 内容"
ok "VitisAI NPU Execution Provider 库通过"
VAIP_CONFIG="$(find_vaip_config || true)"
[[ -n "$VAIP_CONFIG" ]] || fail "缺少 VAE/VOE NPU 配置文件 (vaip_config.json/vitisai_config.json)；请安装 Ryzen AI 1.9 并设置 EASYAIOT_AMD_NPU_VAIP_CONFIG"
ok "NPU 配置文件: $VAIP_CONFIG"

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

echo "[AMD-NPU-PREFLIGHT] PASS ($MODE)"
