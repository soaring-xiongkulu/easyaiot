#!/usr/bin/env bash
# 准备 RUNTIME-AMD-NPU 所需依赖：
#   1. XRT 2.26（XDNA NPU 驱动插件与基础运行时，来自 RAI_1.9_Linux_NPU_XRT 下的 deb）
#   2. Ryzen AI 1.9 C++ runtime（onnxruntime + VitisAI EP + VOE 配置，来自 ryzen-ai-runtime deb）
# 仅解包到 deps/ryzenai，不改动 Python 环境。
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DEPS_DIR="${EASYAIOT_AMD_NPU_DEPS_DIR:-${ROOT}/deps}"
RYZENAI_ROOT="${EASYAIOT_AMD_NPU_RYZENAI_ROOT:-${DEPS_DIR}/ryzenai}"
XRT_DEB_DIR="${EASYAIOT_AMD_NPU_XRT_DEBS:-${ROOT}/../shuai/RAI_1.9_Linux_NPU_XRT}"
RUNTIME_DEB="${EASYAIOT_AMD_NPU_RUNTIME_DEB:-}"

log() { echo "[AMD-NPU-DEPS] $*"; }
fail() { echo "[AMD-NPU-DEPS] FAIL: $*" >&2; exit 1; }

[[ "$(uname -s)" == "Linux" ]] || fail "仅支持 Linux"
[[ "$(uname -m)" == "x86_64" ]] || fail "仅支持 x86_64"

as_root() {
    if [[ "$EUID" -eq 0 ]]; then "$@"
    elif command -v sudo >/dev/null 2>&1; then sudo "$@"
    else return 1
    fi
}

# 1. XRT + XDNA 驱动插件
if command -v xrt-smi >/dev/null 2>&1 || [[ -x /opt/xilinx/xrt/bin/xrt-smi ]]; then
    log "XRT 已安装，跳过 deb 安装"
elif [[ -d "$XRT_DEB_DIR" ]]; then
    shopt -s nullglob
    xrt_debs=("$XRT_DEB_DIR"/xrt_*base*.deb "$XRT_DEB_DIR"/xrt_*npu*.deb "$XRT_DEB_DIR"/xrt_plugin*.deb)
    shopt -u nullglob
    [[ "${#xrt_debs[@]}" -gt 0 ]] || fail "未在 $XRT_DEB_DIR 找到 XRT deb"
    log "安装 XRT deb: ${#xrt_debs[@]} 个"
    if command -v apt-get >/dev/null 2>&1; then
        as_root apt-get install -y --no-install-recommends "${xrt_debs[@]}" \
            || fail "XRT deb 安装失败；请手工执行: sudo apt-get install -y ${XRT_DEB_DIR}/*.deb"
    else
        as_root dpkg -i "${xrt_debs[@]}" \
            || fail "XRT deb 安装失败；请手工执行: sudo dpkg -i ${XRT_DEB_DIR}/*.deb"
    fi
else
    log "警告: 未找到 XRT deb 目录 $XRT_DEB_DIR，且系统未安装 xrt-smi；如目标机尚未安装 XRT 请手动安装"
fi

# 2. 定位 ryzen-ai-runtime deb
if [[ -z "$RUNTIME_DEB" ]]; then
    for candidate in \
        "${ROOT}/../shuai/ryzen-ai-runtime_1.9.0-1_amd64.deb" \
        "${ROOT}/../shuai"/ryzen-ai-runtime*.deb; do
        if [[ -f "$candidate" ]]; then
            RUNTIME_DEB="$candidate"
            break
        fi
    done
fi
[[ -n "$RUNTIME_DEB" && -f "$RUNTIME_DEB" ]] \
    || fail "未找到 ryzen-ai-runtime deb；请放置 ryzen-ai-runtime_1.9.0-1_amd64.deb 到 ${ROOT}/../shuai/ 或设置 EASYAIOT_AMD_NPU_RUNTIME_DEB"

mkdir -p "$RYZENAI_ROOT"
if [[ ! -d "$RYZENAI_ROOT/deployment/lib" && ! -d "$RYZENAI_ROOT/deployment/lib64" ]]; then
    stage="${DEPS_DIR}/.extract-ryzenai"
    rm -rf "$stage"
    mkdir -p "$stage"
    log "解包 $(basename "$RUNTIME_DEB") -> $RYZENAI_ROOT"
    dpkg-deb -x "$RUNTIME_DEB" "$stage"
    deployment_dir="$(find "$stage" -type d -name deployment | head -n1 || true)"
    [[ -n "$deployment_dir" ]] || { rm -rf "$stage"; fail "deb 内未找到 deployment 目录"; }
    rm -rf "$RYZENAI_ROOT"
    mkdir -p "$RYZENAI_ROOT"
    cp -a "$(dirname "$deployment_dir")/." "$RYZENAI_ROOT/"
    rm -rf "$stage"
fi

ORT_ROOT="$RYZENAI_ROOT/deployment"
[[ -f "$ORT_ROOT/lib/libonnxruntime.so" ]] || \
    ORT_ROOT="$(find "$RYZENAI_ROOT" -maxdepth 4 -type f -name 'libonnxruntime.so*' -printf '%h\n' 2>/dev/null | head -n1 || true)"
[[ -n "$ORT_ROOT" ]] || fail "解包后未找到 libonnxruntime.so"
[[ -n "$(find "$RYZENAI_ROOT" -maxdepth 6 -type f -name 'libonnxruntime_providers_vitisai.so*' 2>/dev/null | head -n1 || true)" ]] \
    || fail "解包后未找到 libonnxruntime_providers_vitisai.so"

if [[ ! -e "${ORT_ROOT}/lib/libpython3.12.so.1.0" && ! -e /usr/lib/x86_64-linux-gnu/libpython3.12.so.1.0 ]]; then
    PY312="${EASYAIOT_AMD_NPU_LIBPYTHON312:-}"
    if [[ -n "$PY312" && -f "$PY312" ]]; then
        cp -L "$PY312" "${ORT_ROOT}/lib/libpython3.12.so.1.0"
        ln -sfn libpython3.12.so.1.0 "${ORT_ROOT}/lib/libpython3.12.so.1"
        log "已复制 libpython3.12: $PY312"
    else
        log "警告: 未找到 libpython3.12.so.1.0；Ubuntu 24.04 系统自带，Ubuntu 26.04 需设置 EASYAIOT_AMD_NPU_LIBPYTHON312 或手工复制到 ${ORT_ROOT}/lib/"
    fi
fi

VAIP_CONFIG="${EASYAIOT_AMD_NPU_VAIP_CONFIG:-}"
if [[ -z "$VAIP_CONFIG" ]]; then
    if [[ -f "$ROOT/config/vaiml_config.json" ]]; then
        VAIP_CONFIG="$ROOT/config/vaiml_config.json"
    else
        VAIP_CONFIG="$(find "$RYZENAI_ROOT" /opt/amd -maxdepth 7 -type f \
            \( -name 'vaiml_config.json' -o -name 'vaip_config.json' -o -name 'vitisai_config.json' \) 2>/dev/null | head -n1 || true)"
    fi
fi
[[ -n "$VAIP_CONFIG" && -f "$VAIP_CONFIG" ]] \
    || fail "未找到 vaiml_config.json/vaip_config.json；请确认 ryzen-ai-runtime/VOE 已安装并设置 EASYAIOT_AMD_NPU_VAIP_CONFIG"

# 3. 生成 env.sh
mapfile -t lib_dirs < <(find "$ORT_ROOT" "$RYZENAI_ROOT" -type f -name '*.so*' -printf '%h\n' 2>/dev/null | sort -u)
parts=("${lib_dirs[@]}")
ROCM_FALLBACK="${ROOT}/../RUNTIME-AMD-GPU/deps/rocm/lib"
[[ -d "$ROCM_FALLBACK" ]] && parts+=("$ROCM_FALLBACK")
[[ -d /opt/xilinx/xrt/lib ]] && parts+=("/opt/xilinx/xrt/lib")
if [[ -d "${DEPS_DIR}/rocm/lib" ]]; then parts+=("${DEPS_DIR}/rocm/lib"); fi
joined="$(IFS=:; echo "${parts[*]}")"
[[ -n "${LD_LIBRARY_PATH:-}" ]] && joined="${joined}:${LD_LIBRARY_PATH}"

ENV_FILE="${DEPS_DIR}/env.sh"
cat > "$ENV_FILE" <<EOF
export EASYAIOT_AMD_NPU_DEPS_DIR="${DEPS_DIR}"
export EASYAIOT_AMD_NPU_RYZENAI_ROOT="${RYZENAI_ROOT}"
export EASYAIOT_AMD_NPU_ORT_ROOT="${ORT_ROOT}"
export EASYAIOT_AMD_NPU_VAIP_CONFIG="${VAIP_CONFIG}"
export RYZEN_AI_INSTALLATION_PATH="${RYZENAI_ROOT}"
export XILINX_XRT="${XILINX_XRT:-/opt/xilinx/xrt}"
export LD_LIBRARY_PATH="${joined}"
EOF
log "运行时环境已生成: $ENV_FILE"
log "使用: source ${ENV_FILE} && ${ROOT}/build/RUNTIME <config.ini>"
log "依赖准备完成 (ort=$ORT_ROOT, vaip_config=$VAIP_CONFIG)"
