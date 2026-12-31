#!/usr/bin/env bash
# 准备 gfx1151（Radeon 8060S 等）可用的 GPU 推理依赖：
#   onnxruntime-migraphx 1.27.1 + MIGraphX 7.2.4 + ROCm 7.2.4 最小 HIP 运行时 + MIOpen 7.1
# 目标机已有 gufo ROCm 10.1 运行时的 hipBLASLt/yaml/openmp/fmt/gflags/gcc16 库时可复用。
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DEPS_DIR="${EASYAIOT_AMD_DEPS_DIR:-${ROOT}/deps}"
CACHE_DIR="${EASYAIOT_AMD_DEPS_CACHE:-${DEPS_DIR}/cache}"
GUFO_RUNTIME="${EASYAIOT_AMD_GUFO_RUNTIME:-${HOME}/gufo/runtime}"
ROCm_REPO="https://repo.radeon.com/rocm/apt/7.2.4/pool/main"
MIOPEN_URL="https://repo.radeon.com/rocm/apt/7.1/pool/main/m/miopen-hip/miopen-hip_3.5.1.70100-20~24.04_amd64.deb"
ORT_VERSION="${EASYAIOT_AMD_ORT_VERSION:-1.27.1}"
PIP_INDEX_URL="${PIP_INDEX_URL:-https://pypi.tuna.tsinghua.edu.cn/simple}"

log() { echo "[AMD-DEPS] $*"; }
fail() { echo "[AMD-DEPS] FAIL: $*" >&2; exit 1; }

mkdir -p "$CACHE_DIR" "$DEPS_DIR/ort/lib" "$DEPS_DIR/rocm/lib" "$DEPS_DIR/miopen/lib"

download() {
    local url="$1" output="$2"
    if [[ -s "$output" ]]; then return 0; fi
    log "下载 $(basename "$output")"
    curl -fL --retry 3 --connect-timeout 20 -o "${output}.part" "$url"
    mv -f "${output}.part" "$output"
}

extract_deb() {
    local package="$1" url="$2"
    local deb="${CACHE_DIR}/${package}.deb"
    download "$url" "$deb"
    local stage="${DEPS_DIR}/.extract-${package}"
    rm -rf "$stage"
    mkdir -p "$stage"
    dpkg-deb -x "$deb" "$stage"
    local libdir
    libdir="$(find "$stage/opt" -maxdepth 3 -type d -name lib 2>/dev/null | head -n1 || true)"
    if [[ -n "$libdir" ]]; then
        cp -a "$libdir/." "$DEPS_DIR/rocm/lib/"
    fi
    # 部分包把库放在 opt/rocm-*/lib64 或子目录
    while IFS= read -r sofile; do
        rel="${sofile#*\/opt\/}"
        rel="rocm-relative/${rel#*/}"
        target="${DEPS_DIR}/rocm/lib/$(basename "$sofile")"
        [[ -e "$target" ]] || cp -a "$sofile" "$target"
    done < <(find "$stage/opt" -type f -name '*.so*' 2>/dev/null || true)
    rm -rf "$stage"
}

# 1. ROCm 7.2.4 最小 HIP 运行时与 MIGraphX（官方仓库，noble/24.04 deb 在 26.04 上可直接取共享库）
declare -a ROCM_PACKAGES=(
    "c/comgr7.2.4/comgr7.2.4_3.0.0.70204-93~24.04_amd64.deb"
    "h/half7.2.4/half7.2.4_1.12.0.70204-93~24.04_amd64.deb"
    "h/hip-runtime-amd7.2.4/hip-runtime-amd7.2.4_7.2.53211.70204-93~24.04_amd64.deb"
    "h/hsa-rocr7.2.4/hsa-rocr7.2.4_1.18.0.70204-93~24.04_amd64.deb"
    "m/migraphx7.2.4/migraphx7.2.4_2.15.0.70204-93~24.04_amd64.deb"
    "r/rocm-core7.2.4/rocm-core7.2.4_7.2.4.70204-93~24.04_amd64.deb"
    "r/rocminfo7.2.4/rocminfo7.2.4_1.0.0.70204-93~24.04_amd64.deb"
    "r/rocm-smi-lib7.2.4/rocm-smi-lib7.2.4_7.8.0.70204-93~24.04_amd64.deb"
    "r/rocprofiler-register7.2.4/rocprofiler-register7.2.4_0.6.0.70204-93~24.04_amd64.deb"
    "r/roctracer7.2.4/roctracer7.2.4_4.1.70204.70204-93~24.04_amd64.deb"
)
if { [[ -f "${DEPS_DIR}/rocm/lib/migraphx/lib/libmigraphx_c.so.3" ]] ||
     [[ -f "${DEPS_DIR}/rocm/lib/libmigraphx_c.so.3" ]]; } &&
   [[ -f "${DEPS_DIR}/rocm/lib/libamdhip64.so.7" ]] &&
   [[ -f "${DEPS_DIR}/rocm/lib/libamd_comgr.so.3" ]]; then
    log "复用已有 ROCm/MIGraphX 库: ${DEPS_DIR}/rocm/lib"
else
    for relative in "${ROCM_PACKAGES[@]}"; do
        package="$(basename "$relative" | cut -d_ -f1)"
        extract_deb "$package" "${ROCm_REPO}/${relative}"
    done
fi
[[ -f "${DEPS_DIR}/rocm/lib/libamdhip64.so.7" ]] || fail "ROCm HIP 运行时库缺失"
if [[ ! -f "${DEPS_DIR}/rocm/lib/migraphx/lib/libmigraphx_c.so.3" &&
      ! -f "${DEPS_DIR}/rocm/lib/libmigraphx_c.so.3" ]]; then
    fail "MIGraphX 库缺失"
fi

# 2. MIOpen 7.1（MIGraphX GPU 卷积支持）
if [[ ! -f "${DEPS_DIR}/miopen/lib/libMIOpen.so.1" ]]; then
    deb="${CACHE_DIR}/miopen-hip.deb"
    download "$MIOPEN_URL" "$deb"
    stage="${DEPS_DIR}/.extract-miopen"
    rm -rf "$stage"
    mkdir -p "$stage"
    dpkg-deb -x "$deb" "$stage"
    miopen_so="$(find "$stage/opt" -type f -name 'libMIOpen.so.1*' | head -n1 || true)"
    [[ -n "$miopen_so" ]] || fail "MIOpen 共享库未在包内找到"
    cp -a "$miopen_so" "${DEPS_DIR}/miopen/lib/"
    ln -sf "$(basename "$miopen_so")" "${DEPS_DIR}/miopen/lib/libMIOpen.so.1"
    rm -rf "$stage"
fi

# 3. onnxruntime-migraphx（wheel 仅作为 C++ 共享库载体，不依赖 Python 运行时）
ORT_SO="${DEPS_DIR}/ort/lib/libonnxruntime.so.${ORT_VERSION}"
if [[ ! -f "$ORT_SO" || ! -f "${DEPS_DIR}/ort/lib/libonnxruntime_providers_migraphx.so" ]]; then
    if ! command -v python3 >/dev/null 2>&1; then fail "需要 python3 解包 ORT wheel"; fi
    python3 -m pip download --no-deps --only-binary=:all: \
        --platform manylinux_2_34_x86_64 --python-version 3.14 --implementation cp --abi cp314 \
        -i "$PIP_INDEX_URL" "onnxruntime-migraphx==${ORT_VERSION}" -d "$CACHE_DIR" \
        || fail "下载 onnxruntime-migraphx==${ORT_VERSION} 失败；可手工放置 wheel 到 $CACHE_DIR"
    wheel="$(ls -1 "$CACHE_DIR"/onnxruntime_migraphx-"${ORT_VERSION}"-*.whl 2>/dev/null | head -n1 || true)"
    [[ -n "$wheel" ]] || fail "未找到已下载的 ORT wheel"
    stage="${DEPS_DIR}/.extract-ort"
    rm -rf "$stage"
    mkdir -p "$stage"
    python3 -m zipfile -e "$wheel" "$stage"
    cp -a "$stage/onnxruntime/capi/libonnxruntime.so.${ORT_VERSION}" \
          "$stage/onnxruntime/capi/libonnxruntime_providers_migraphx.so" \
          "$stage/onnxruntime/capi/libonnxruntime_providers_shared.so" \
          "$DEPS_DIR/ort/lib/"
    rm -rf "$stage"
fi
ln -sf "libonnxruntime.so.${ORT_VERSION}" "${DEPS_DIR}/ort/lib/libonnxruntime.so"
ln -sf "libonnxruntime.so.${ORT_VERSION}" "${DEPS_DIR}/ort/lib/libonnxruntime.so.1"
ln -sf "libonnxruntime.so.${ORT_VERSION}" "${DEPS_DIR}/ort/lib/libonnxruntime.so.1.23"

# 4. 生成 env.sh（含 gufo 运行时提供的 hipBLASLt 等共享库）
ENV_FILE="${DEPS_DIR}/env.sh"
parts=(
    "${DEPS_DIR}/ort/lib"
    "${DEPS_DIR}/rocm/lib"
    "${DEPS_DIR}/miopen/lib"
)
[[ -d "${DEPS_DIR}/rocm/lib/migraphx/lib" ]] && parts+=("${DEPS_DIR}/rocm/lib/migraphx/lib")
if [[ -d /opt/rocm/lib ]]; then parts+=("/opt/rocm/lib"); fi
if [[ -d "$GUFO_RUNTIME" ]]; then
    while IFS= read -r dir; do
        [[ -n "$dir" && -d "$dir/lib" ]] && parts+=("$dir/lib")
    done < <(find "$GUFO_RUNTIME" -maxdepth 1 -type d \
        \( -name '*hipblaslt-gfx1150-gfx1151*' -o -name '*yaml-cpp*' \
           -o -name '*openmp-24.0.0-rocm*' -o -name '*fmt-*' \
           -o -name '*gflags-*' -o -name '*-gcc-16.2.0-lib' \) 2>/dev/null | sort)
fi
joined="$(IFS=:; echo "${parts[*]}")"
cat > "$ENV_FILE" <<EOF
export EASYAIOT_AMD_DEPS_DIR="${DEPS_DIR}"
export LD_LIBRARY_PATH="${joined}"
EOF
log "运行时环境已生成: $ENV_FILE"
log "使用: source ${ENV_FILE} && ${ROOT}/build/RUNTIME <config.ini>"

for required in \
    "${DEPS_DIR}/ort/lib/libonnxruntime_providers_migraphx.so" \
    "${DEPS_DIR}/rocm/lib/libamdhip64.so.7" \
    "${DEPS_DIR}/miopen/lib/libMIOpen.so.1"; do
    [[ -e "$required" ]] || fail "依赖缺失: $required"
done
if [[ ! -e "${DEPS_DIR}/rocm/lib/libmigraphx_c.so.3" &&
      ! -e "${DEPS_DIR}/rocm/lib/migraphx/lib/libmigraphx_c.so.3" ]]; then
    fail "依赖缺失: libmigraphx_c.so.3"
fi
if ! find "${parts[@]}" -maxdepth 1 -name 'libhipblaslt.so.1' 2>/dev/null | grep . >/dev/null &&
   ! ldconfig -p 2>/dev/null | grep -F 'libhipblaslt.so.1 ' >/dev/null; then
    fail "未找到 libhipblaslt.so.1；请安装 ROCm hipBLASLt（gfx1151）或设置 EASYAIOT_AMD_GUFO_RUNTIME"
fi
log "依赖准备完成"
