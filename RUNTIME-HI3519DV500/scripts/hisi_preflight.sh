#!/usr/bin/env bash
set -euo pipefail

MODE="${1:-runtime}"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BUILD_DIR="${EASYAIOT_HI3519DV500_BUILD_DIR:-${EASYAIOT_HISI_BUILD_DIR:-$ROOT/build}}"
DEPS_DIR="${EASYAIOT_HISI_DEPS_DIR:-/opt/easyaiot/hisi-deps}"
SDK_DIR="${EASYAIOT_HISI_SDK_DIR:-}"
THIRDPART_DIR="${EASYAIOT_HISI_THIRDPART_DIR:-}"

fail() { echo "[HISI-PREFLIGHT] FAIL: $*" >&2; exit 1; }
ok() { echo "[HISI-PREFLIGHT] OK: $*"; }
warn() { echo "[HISI-PREFLIGHT] WARN: $*" >&2; }

find_lib() {
    local name="$1"
    shift
    local dir
    for dir in "$@"; do
        [[ -n "$dir" && -d "$dir" ]] || continue
        compgen -G "$dir/$name" >/dev/null && return 0
    done
    return 1
}

[[ "$(uname -s)" == "Linux" ]] || fail "RUNTIME-HI3519DV500 仅支持 Linux"

if [[ "$MODE" == "--build" ]]; then
    for tool in cmake ctest; do
        command -v "$tool" >/dev/null 2>&1 || fail "缺少构建工具 $tool"
    done
    [[ -n "$SDK_DIR" && -f "$SDK_DIR/include/ot_common.h" ]] \
        || fail "缺少海思 SDK（设置 EASYAIOT_HISI_SDK_DIR）"
    [[ -n "$THIRDPART_DIR" && -d "$THIRDPART_DIR/ffmpeg/include" ]] \
        || fail "缺少 NVR thirdpart（设置 EASYAIOT_HISI_THIRDPART_DIR）"
    find_lib 'libss_mpi.so*' "$SDK_DIR/lib" || fail "SDK 缺少 libss_mpi.so"
    find_lib 'libsvp_acl.so*' "$SDK_DIR/lib" || fail "SDK 缺少 libsvp_acl.so"
    find_lib 'libavformat.so*' "$THIRDPART_DIR/ffmpeg/lib" || fail "thirdpart 缺少 libavformat.so"
    find_lib 'libcurl.so*' "$THIRDPART_DIR/curl/lib" || fail "thirdpart 缺少 libcurl.so"
    ok "构建依赖完整"
else
    [[ -x "$BUILD_DIR/RUNTIME" ]] || fail "未找到 $BUILD_DIR/RUNTIME，请先构建"
    find_lib 'libss_mpi.so*' "$DEPS_DIR/lib" "$DEPS_DIR" "$SDK_DIR/lib" \
        || fail "缺少 libss_mpi.so，请先安装依赖或检查 EASYAIOT_HISI_DEPS_DIR"
    find_lib 'libsvp_acl.so*' "$DEPS_DIR/lib" "$DEPS_DIR" "$SDK_DIR/lib" \
        || fail "缺少 libsvp_acl.so"
    if [[ -e /proc/device-tree/compatible || -e /sys/firmware/devicetree/base/compatible ]]; then
        compatible="$(tr '\0' ' ' < /proc/device-tree/compatible 2>/dev/null || true)"
        if [[ -n "$compatible" ]]; then
            grep -qiE 'hi3519dv500' <<<"$compatible" \
                && ok "设备树匹配海思目标: ${compatible:0:80}" \
                || warn "设备树未匹配 hi3519dv500: ${compatible:0:80}"
        fi
    fi
    if [[ ! -e /dev/svp_npu && ! -e /dev/hi_mpi && ! -e /dev/hi_sys ]]; then
        warn "未发现 /dev/svp_npu、/dev/hi_mpi 或 /dev/hi_sys；请确认已执行 load3519dv500 加载 MPP/SVP 驱动"
    else
        ok "MPP/SVP 设备节点存在"
    fi
    ok "RUNTIME 二进制就绪"
fi

echo "[HISI-PREFLIGHT] PASS ($MODE)"
