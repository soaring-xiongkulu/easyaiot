#!/usr/bin/env bash
# ============================================
# VIDEO ↔ 芯片算法运行时部署桥接
# ============================================
# 用法（在 VIDEO 目录或任意目录）:
#   bash VIDEO/scripts/ensure_runtime_cpp.sh          # 按芯片编译 RUNTIME 并写 compose 挂载
#   bash VIDEO/scripts/ensure_runtime_cpp.sh wire     # 仅根据目标运行时写挂载（不重编译）
#   bash VIDEO/scripts/ensure_runtime_cpp.sh skip-check
#
# 目标芯片:
#   EASYAIOT_RUNTIME_TARGET=auto|generic|rk3568|rk3576|rk3588|bm1684|bm1688|nvidia|amd|amd-npu|ascend310b|ascend310p|ascend300v|ascend300iduo|hi3519dv500|hi3516dv500|sunrise5
#   auto（默认）识别 RK3568 / RK3576 / RK3588 / BM1684 SoC / BM1688 / NVIDIA / AMD GPU / 昇腾 310B、310P、300V 与 300I DUO / 海思 Hi3519DV500 与 Hi3516DV500 / 地瓜 RDK X5（Sunrise 5）
#
# 依赖环境变量（可由调用方设置）:
#   EASYAIOT_ROOT          仓库根（默认由本脚本推断）
#   EASYAIOT_RUNTIME_SKIP=1
#   EASYAIOT_RUNTIME_REQUIRED=1
# ============================================
set -euo pipefail

SCRIPT_PATH="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VIDEO_DIR="$(cd "$SCRIPT_PATH/.." && pwd)"
EASYAIOT_ROOT="${EASYAIOT_ROOT:-$(cd "$VIDEO_DIR/.." && pwd)}"

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

print_info() { echo -e "${BLUE}[INFO]${NC} $1"; }
print_success() { echo -e "${GREEN}[SUCCESS]${NC} $1"; }
print_warning() { echo -e "${YELLOW}[WARNING]${NC} $1"; }
print_error() { echo -e "${RED}[ERROR]${NC} $1"; }

probe_ascend_target() {
  local helper="${SCRIPT_PATH}/detect_ascend_target.sh"
  [[ -r "$helper" ]] || return 1
  source "$helper"
  detect_ascend_target
}

probe_sunrise5_target() {
  local probe text
  for probe in \
    /proc/device-tree/compatible \
    /sys/firmware/devicetree/base/compatible \
    /proc/device-tree/model \
    /sys/firmware/devicetree/base/model; do
    [[ -r "$probe" ]] || continue
    text="$(tr '\0' ' ' < "$probe" 2>/dev/null || true)"
    if grep -Eqi '(D-Robotics|Horizon)[^[:space:]]*[[:space:]]*X5|RDK[ _-]?X5|Sunrise[ _-]?5' <<< "$text"; then
      return 0
    fi
  done
  return 1
}

probe_hisi_target() {
  local probe found=""
  for probe in \
    /proc/device-tree/compatible \
    /sys/firmware/devicetree/base/compatible \
    /proc/device-tree/model \
    /sys/firmware/devicetree/base/model \
    /proc/cpuinfo; do
    [[ -r "$probe" ]] || continue
    if tr '\0' ' ' < "$probe" 2>/dev/null | grep -qi 'hi3519dv500'; then
      found="${found:+$found }hi3519dv500"
    fi
    if tr '\0' ' ' < "$probe" 2>/dev/null | grep -qi 'hi3516dv500'; then
      found="${found:+$found }hi3516dv500"
    fi
  done
  found="$(printf '%s\n' $found | sort -u)"
  case "$found" in
    hi3519dv500) echo "hi3519dv500" ;;
    hi3516dv500) echo "hi3516dv500" ;;
    '') return 1 ;;
    *) return 2 ;;
  esac
}

hisi_runtime_soc() {
  case "$1" in
    hi3519dv500) printf 'Hi3519DV500\n' ;;
    hi3516dv500) printf 'Hi3516DV500\n' ;;
    *) return 1 ;;
  esac
}

hisi_runtime_env_suffix() {
  case "$1" in
    hi3519dv500) printf 'HI3519DV500\n' ;;
    hi3516dv500) printf 'HI3516DV500\n' ;;
    *) return 1 ;;
  esac
}

hisi_runtime_module() {
  case "$1" in
    hi3519dv500) printf 'RUNTIME-HI3519DV500\n' ;;
    hi3516dv500) printf 'RUNTIME-HI3516DV500\n' ;;
    *) return 1 ;;
  esac
}

detect_runtime_target() {
  local requested
  requested="$(printf '%s' "${EASYAIOT_RUNTIME_TARGET:-${RUNTIME_TARGET:-auto}}" | tr '[:upper:]' '[:lower:]')"
  requested="${requested//_/-}"
  if [[ "$requested" =~ ^((runtime-)?ascend-?)?(310[bp])[0-9]*$ ]]; then
    echo "ascend${BASH_REMATCH[3]}"
    return 0
  fi
  if [[ "$requested" =~ ^((runtime-)?ascend-?)?300v$ || "$requested" =~ ^atlas-?300v$ ]]; then
    echo "ascend300v"
    return 0
  fi
  if [[ "$requested" =~ ^((runtime-)?ascend-?)?300i(-?duo)?$ || "$requested" =~ ^atlas-?300i(-?duo)?$ ]]; then
    echo "ascend300iduo"
    return 0
  fi
  case "$requested" in
    rk3568|rknn-rk3568|runtime-rk3568|rockchip-rk3568) echo "rk3568"; return 0 ;;
    rk3576|rknn-rk3576|runtime-rk3576|rockchip-rk3576) echo "rk3576"; return 0 ;;
    rk3588|rknn-rk3588|runtime-rk3588|rockchip-rk3588) echo "rk3588"; return 0 ;;
    bm1684|sophon-bm1684|runtime-bm1684|sophgo-bm1684) echo "bm1684"; return 0 ;;
    bm1688|cv186x|sophon-bm1688|runtime-bm1688|sophgo-bm1688) echo "bm1688"; return 0 ;;
    nvidia|runtime-nvidia|tensorrt|nvdec) echo "nvidia"; return 0 ;;
    amd|runtime-amd|amd-gpu|runtime-amd-gpu|rocm|hip|amdgpu|migraphx) echo "amd"; return 0 ;;
    amd-npu|runtime-amd-npu|ryzenai|ryzen-ai|vitisai|xdna) echo "amd-npu"; return 0 ;;
    ascend|runtime-ascend)
      probe_ascend_target || { print_error "请明确设置 ascend310b、ascend310p、ascend300v 或 ascend300iduo" >&2; return 1; }
      return 0 ;;
    sunrise5|runtime-sunrise5|rdk-x5|rdkx5|rdk_x5|sunrise-5) echo "sunrise5"; return 0 ;;
    hi3519dv500|hi3519|runtime-hi3519dv500|hisi-hi3519dv500|hisilicon-hi3519dv500) echo "hi3519dv500"; return 0 ;;
    hi3516dv500|hi3516|runtime-hi3516dv500|hisi-hi3516dv500|hisilicon-hi3516dv500) echo "hi3516dv500"; return 0 ;;
    hisi|hisilicon|runtime-hisi|svp)
      local hisi_detected hisi_status=0
      hisi_detected="$(probe_hisi_target)" || hisi_status=$?
      if [[ "$hisi_status" == 2 ]]; then
        print_error "检测到两种海思芯片，请明确设置 hi3519dv500 或 hi3516dv500" >&2
        return 1
      fi
      if [[ "$hisi_status" != 0 ]]; then
        print_error "未检测到 Hi3519DV500/Hi3516DV500，请明确设置 hi3519dv500 或 hi3516dv500" >&2
        return 1
      fi
      echo "$hisi_detected"
      return 0 ;;
    generic|runtime|onnx|cpu|cuda) echo "generic"; return 0 ;;
  esac
  local probe
  for probe in \
    /proc/device-tree/compatible \
    /sys/firmware/devicetree/base/compatible \
    /proc/device-tree/model \
    /sys/firmware/devicetree/base/model; do
    [[ -r "$probe" ]] || continue
    if grep -qi 'rk3568' "$probe" 2>/dev/null; then
      echo "rk3568"
      return 0
    fi
    if grep -qi 'rk3576' "$probe" 2>/dev/null; then
      echo "rk3576"
      return 0
    fi
    if grep -qi 'rk3588' "$probe" 2>/dev/null; then
      echo "rk3588"
      return 0
    fi
    if tr '\0' ' ' < "$probe" 2>/dev/null | grep -Eqi '\bbm1684\b'; then
      echo "bm1684"
      return 0
    fi
    if tr '\0' ' ' < "$probe" 2>/dev/null | grep -Eqi 'bm1688|cv186|sophon.*1688'; then
      echo "bm1688"
      return 0
    fi
  done
  if command -v bm-smi >/dev/null 2>&1 && bm-smi 2>/dev/null | grep -Eqi 'bm1688|cv186'; then
    echo "bm1688"
    return 0
  fi
  if [[ -d /proc/driver/nvidia/gpus || -e /dev/nvidiactl ]] ||
     { command -v nvidia-smi >/dev/null 2>&1 && nvidia-smi -L 2>/dev/null | grep -qi GPU; }; then
    echo "nvidia"
    return 0
  fi
  if [[ -r /proc/device-tree/compatible ]] &&
     tr '\0' ' ' < /proc/device-tree/compatible 2>/dev/null | grep -Eqi 'nvidia,tegra'; then
    echo "nvidia"
    return 0
  fi
  local amd_target=amd
  if [[ ! -d "$EASYAIOT_ROOT/RUNTIME-AMD-GPU" && ! -x /opt/easyaiot/RUNTIME-AMD-GPU/bin/RUNTIME &&
        ( -d "$EASYAIOT_ROOT/RUNTIME-AMD-NPU" || -x /opt/easyaiot/RUNTIME-AMD-NPU/bin/RUNTIME ) ]]; then
    amd_target=amd-npu
  fi
  if [[ -e /dev/kfd ]] && compgen -G '/dev/dri/renderD*' >/dev/null 2>&1; then
    echo "$amd_target"
    return 0
  fi
  if compgen -G '/sys/class/drm/card*/device/vendor' >/dev/null 2>&1 &&
     grep -qis '^0x1002$' /sys/class/drm/card*/device/vendor 2>/dev/null; then
    echo "$amd_target"
    return 0
  fi
  if compgen -G '/sys/bus/pci/devices/*/vendor' >/dev/null 2>&1 &&
     grep -qis '^0x1002$' /sys/bus/pci/devices/*/vendor 2>/dev/null; then
    echo "$amd_target"
    return 0
  fi
  if probe_sunrise5_target; then
    echo "sunrise5"
    return 0
  fi
  local hisi_detected hisi_status=0
  hisi_detected="$(probe_hisi_target)" || hisi_status=$?
  if [[ "$hisi_status" == 0 ]]; then
    echo "$hisi_detected"
    return 0
  elif [[ "$hisi_status" == 2 ]]; then
    print_error "检测到两种海思芯片，请明确设置 hi3519dv500 或 hi3516dv500" >&2
    return 1
  fi
  local detected status
  if detected="$(probe_ascend_target)"; then
    echo "$detected"
    return 0
  else
    status=$?
    if [[ "$status" == 2 ]]; then
      print_error "检测到两种昇腾芯片，请明确设置 ascend310b、ascend310p、ascend300v 或 ascend300iduo" >&2
      return 1
    fi
  fi
  echo "generic"
}

# Rockchip 用户态库通常只装在宿主机；VIDEO 容器内没有。收集到独立目录后
# 只挂载这些厂商库，避免整目录挂载 /usr/lib 覆盖容器 glibc。
stage_rockchip_libs() {
  local target="$1"
  local dest="${VIDEO_DIR}/.runtime-${target}-libs"
  local name lib found=0
  rm -rf "$dest"
  mkdir -p "$dest"
  for name in rknnrt rga rockchip_mpp mpp; do
    while IFS= read -r lib; do
      [[ -n "$lib" && -e "$lib" ]] || continue
      if cp -a "$lib" "$dest/" 2>/dev/null; then
        found=1
      fi
    done < <(ldconfig -p 2>/dev/null | awk -v n="lib${name}.so" '$1 == n || index($1, n ".") == 1 {print $NF}' | sort -u)
  done
  if [[ "$found" == "1" ]]; then
    printf '%s\n' "$dest"
  else
    rmdir "$dest" 2>/dev/null || true
    return 0
  fi
}

# 收集 Sophon 二进制实际链接到的厂商库；不挂载宿主机
# glibc 目录，避免覆盖 VIDEO 容器运行时。
stage_sophon_libs() {
  local target="$1" runtime_bin="$2" sdk_path="$3"
  local dest="${VIDEO_DIR}/.runtime-${target}-libs"
  local lib found=0
  rm -rf "$dest"
  mkdir -p "$dest"
  if [[ -x "$runtime_bin" ]] && command -v ldd >/dev/null 2>&1; then
    while IFS= read -r lib; do
      [[ -f "$lib" ]] || continue
      case "$lib" in
        /opt/sophon/*|*/libbm*.so*|*/libsophon*.so*|*/libopencv_*.so*|*/libavcodec.so*|*/libavformat.so*|*/libavutil.so*|*/libswscale.so*|*/libswresample.so*|*/libvpp*.so*|*/libvpu*.so*|*/libjpu*.so*|*/libyuv*.so*)
          if cp -aL "$lib" "$dest/" 2>/dev/null; then found=1; fi
          ;;
      esac
    done < <(LD_LIBRARY_PATH="$sdk_path${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}" ldd "$runtime_bin" 2>/dev/null | awk '{for (i=1;i<=NF;i++) if ($i ~ /^\//) {print $i; break}}' | sort -u)
  fi
  if [[ "$found" == "1" ]]; then
    printf '%s\n' "$dest"
  else
    rmdir "$dest" 2>/dev/null || true
    return 0
  fi
}

# NVIDIA Container Toolkit 注入驱动库；这里只收集 TensorRT/CUDA Runtime/NVCodec
# 与 FFmpeg 用户态依赖，绝不复制 glibc 或宿主机 libcuda 驱动桩。
stage_nvidia_libs() {
  local runtime_bin="${EASYAIOT_ROOT}/RUNTIME-NVIDIA/build/RUNTIME"
  local dest="${VIDEO_DIR}/.runtime-nvidia-libs"
  local lib base found=0
  rm -rf "$dest"
  mkdir -p "$dest"
  if [[ -x "$runtime_bin" ]] && command -v ldd >/dev/null 2>&1; then
    while IFS= read -r lib; do
      [[ -f "$lib" ]] || continue
      base="$(basename "$lib")"
      case "$base" in
        libnvinfer.so*|libcudart.so*|libnvcuvid.so*|libnvidia-encode.so*|libavcodec.so*|libavformat.so*|libavutil.so*|libjsoncpp.so*|libcurl.so*)
          if cp -aL "$lib" "$dest/" 2>/dev/null; then found=1; fi
          ;;
      esac
    done < <(ldd "$runtime_bin" 2>/dev/null | awk '{for (i=1;i<=NF;i++) if ($i ~ /^\//) {print $i; break}}' | sort -u)
  fi
  if [[ "$found" == "1" ]]; then printf '%s\n' "$dest"; else rmdir "$dest" 2>/dev/null || true; fi
}

# 收集 HiSilicon RUNTIME 链接到的厂商库（SVP ACL / MPI / 编解码 / FFmpeg 依赖），
# 只挂载这些库，不挂载宿主机 glibc 目录。
stage_hisi_libs() {
  local runtime_bin="$1" sdk_path="${2:-}"
  local dest="${VIDEO_DIR}/.runtime-hisi-libs"
  local lib base found=0
  rm -rf "$dest"
  mkdir -p "$dest"
  if [[ -x "$runtime_bin" ]] && command -v ldd >/dev/null 2>&1; then
    while IFS= read -r lib; do
      [[ -f "$lib" ]] || continue
      base="$(basename "$lib")"
      case "$base" in
        libsvp_acl.so*|libsvp*.so*|libss_mpi*.so*|libhi_mpi*.so*|libmpi_*.so*|libsecurec.so*|libsns_*.so*|libisp*.so*|libae.so*|libawb.so*|libavcodec.so*|libavformat.so*|libavutil.so*|libswscale.so*|libswresample.so*|libjsoncpp.so*|libcurl.so*|libopencv_*.so*|libyuv*.so*)
          if cp -aL "$lib" "$dest/" 2>/dev/null; then found=1; fi
          ;;
      esac
    done < <(LD_LIBRARY_PATH="${sdk_path}${sdk_path:+:}${LD_LIBRARY_PATH:-}" ldd "$runtime_bin" 2>/dev/null | awk '{for (i=1;i<=NF;i++) if ($i ~ /^\//) {print $i; break}}' | sort -u)
  fi
  if [[ "$found" == "1" ]]; then
    printf '%s\n' "$dest"
  else
    rmdir "$dest" 2>/dev/null || true
    return 0
  fi
}

# 收集 RDK X5 RUNTIME 实际链接到的厂商/媒体库（libdnn、libmultimedia、
# OpenCV、FFmpeg 及其传递依赖），排除容器已有的 glibc/libstdc++ 等基础库。
stage_sunrise5_libs() {
  local runtime_bin="$1"
  local dest="${VIDEO_DIR}/.runtime-sunrise5-libs"
  local lib base found=0
  rm -rf "$dest"
  mkdir -p "$dest"
  if [[ -x "$runtime_bin" ]] && command -v ldd >/dev/null 2>&1; then
    while IFS= read -r lib; do
      [[ -f "$lib" ]] || continue
      base="$(basename "$lib")"
      case "$base" in
        libc.so*|libm.so*|libpthread.so*|libdl.so*|librt.so*|libgcc_s.so*|libstdc++.so*|ld-linux*|libresolv.so*|libutil.so*|libnsl.so*|libcrypt.so*|libanl.so*|libmvec.so*|libthread_db.so*)
          continue
          ;;
      esac
      if cp -aL "$lib" "$dest/" 2>/dev/null; then
        found=1
      fi
    done < <(LD_LIBRARY_PATH="/usr/hobot/lib:${LD_LIBRARY_PATH:-}" ldd "$runtime_bin" 2>/dev/null | awk '{for (i=1;i<=NF;i++) if ($i ~ /^\//) {print $i; break}}' | sort -u)
  fi
  if [[ "$found" == "1" ]]; then
    printf '%s\n' "$dest"
  else
    rmdir "$dest" 2>/dev/null || true
    return 0
  fi
}

# Portable KEY=VALUE updater for .env.docker (reuse deploy_profile if available)
_set_env_docker_kv_local() {
  local file="$1" key="$2" value="$3"
  if type _set_env_docker_kv >/dev/null 2>&1; then
    _set_env_docker_kv "$file" "$key" "$value"
    return 0
  fi
  mkdir -p "$(dirname "$file")"
  touch "$file"
  if grep -qE "^${key}=" "$file" 2>/dev/null; then
    # portable in-place replace
    local tmp
    tmp="$(mktemp)"
    awk -v k="$key" -v v="$value" 'BEGIN{FS=OFS="="} $1==k{$0=k"="v} {print}' "$file" > "$tmp"
    mv "$tmp" "$file"
  else
    printf '%s=%s\n' "$key" "$value" >> "$file"
  fi
}

# 切换硬件目标时清掉其他硬件运行时遗留的 .env.docker 配置，避免容器继承过期路径。
_clear_other_hardware_env() {
  local env_file="$1" keep="$2" prefix suffix key
  for prefix in RK3568 RK3576 RK3588 BM1684 BM1688 NVIDIA AMD ASCEND_310B ASCEND_310P ASCEND_300V ASCEND_300I_DUO HI3519DV500 HI3516DV500 SUNRISE5; do
    [[ "$prefix" == "$keep" ]] && continue
    for suffix in BIN CONFIG_DIR CLASSES_PATH MODEL_PATH DEVICE_ID DEVICE_COUNT \
        NPU_BIN NPU_CONFIG_DIR NPU_CLASSES_PATH NPU_CONFIG_FILE NPU_CACHE_DIR NPU_DEVICE; do
      _set_env_docker_kv_local "$env_file" "RUNTIME_${prefix}_${suffix}" ""
    done
  done
  if [[ "$keep" != "AMD" ]]; then
    for key in RYZEN_AI_INSTALLATION_PATH XILINX_XRT EASYAIOT_AMD_DEPS_DIR \
        EASYAIOT_AMD_NPU_DEPS_DIR EASYAIOT_AMD_NPU_RYZENAI_ROOT \
        EASYAIOT_AMD_GUFO_RUNTIME GPU_MAX_HW_QUEUES; do
      _set_env_docker_kv_local "$env_file" "$key" ""
    done
  fi
  if [[ "$keep" != "HISI" && "$keep" != "HI3519DV500" && "$keep" != "HI3516DV500" ]]; then
    for key in EASYAIOT_HISI_DEPS_DIR EASYAIOT_HISI_INSTALL_DIR EASYAIOT_HISI_BUILD_DIR; do
      _set_env_docker_kv_local "$env_file" "$key" ""
    done
  fi
}

wire_runtime_override() {
  local target
  target="$(detect_runtime_target)"
  if [[ "$target" == rk3568 || "$target" == rk3576 || "$target" == rk3588 ]]; then
    wire_rockchip_override "$target"
  elif [[ "$target" == bm1684 || "$target" == bm1688 ]]; then
    wire_sophon_override "$target"
  elif [[ "$target" == "nvidia" ]]; then
    wire_nvidia_override
  elif [[ "$target" == "amd" || "$target" == "amd-npu" ]]; then
    wire_amd_runtimes "$target"
  elif [[ "$target" == ascend310b || "$target" == ascend310p || "$target" == ascend300v || "$target" == ascend300iduo ]]; then
    wire_ascend_override "$target"
  elif [[ "$target" == sunrise5 ]]; then
    wire_sunrise5_override
  elif [[ "$target" == hi3519dv500 || "$target" == hi3516dv500 ]]; then
    wire_hisi_override "$target"
  else
    wire_generic_runtime_override
  fi
}

wire_rockchip_override() {
  local target="$1" chip="${1^^}"
  local module_dir="${EASYAIOT_ROOT}/RUNTIME-${chip}"
  local override_file="${VIDEO_DIR}/.docker-compose.runtime.override.yaml"
  local env_file="${VIDEO_DIR}/.env.docker"
  local runtime_bin="${module_dir}/build/RUNTIME"

  if [[ ! -x "$runtime_bin" ]]; then
    rm -f "$override_file"
    print_warning "${chip} 运行时未编译: $runtime_bin（已清理旧挂载配置）"
    return 0
  fi
  if [[ ! -f "$env_file" ]]; then
    if [[ -f "${VIDEO_DIR}/env.example" ]]; then
      cp "${VIDEO_DIR}/env.example" "$env_file"
    else
      touch "$env_file"
    fi
  fi
  # config/lib are nested mount targets below the read-only module mount.
  # runc cannot create a missing nested target after mounting module_dir :ro.
  mkdir -p "${module_dir}/config" "${module_dir}/lib"
  local libs_dir
  libs_dir="$(stage_rockchip_libs "$target")"
  if [[ -z "$libs_dir" ]]; then
    print_warning "未在宿主机找到 librknnrt/librga/librockchip_mpp；容器内 ${chip} 运行可能缺少厂商库"
  fi

  local model_path="/opt/easyaiot/RUNTIME-${chip}/models/yolov8n-${target}-int8.rknn"
  local classes_path="/opt/easyaiot/RUNTIME-${chip}/models/coco.names"
  local ld_path="/opt/easyaiot/RUNTIME-${chip}/lib:/usr/local/lib:/usr/lib/aarch64-linux-gnu"

  _set_env_docker_kv_local "$env_file" EASYAIOT_RUNTIME_TARGET "${target}"
  _set_env_docker_kv_local "$env_file" RUNTIME_${chip}_BIN "$runtime_bin"
  _set_env_docker_kv_local "$env_file" RUNTIME_${chip}_CONFIG_DIR "/opt/easyaiot/RUNTIME-${chip}/config"
  _clear_other_hardware_env "$env_file" "$chip"
  _set_env_docker_kv_local "$env_file" RUNTIME_BIN ""
  _set_env_docker_kv_local "$env_file" RUNTIME_CONFIG_DIR ""
  _set_env_docker_kv_local "$env_file" RUNTIME_${chip}_CLASSES_PATH "$classes_path"
  if [[ -f "${module_dir}/models/yolov8n-${target}-int8.rknn" ]]; then
    _set_env_docker_kv_local "$env_file" RUNTIME_${chip}_MODEL_PATH "$model_path"
  else
    _set_env_docker_kv_local "$env_file" RUNTIME_${chip}_MODEL_PATH ""
    print_warning "未找到默认 RKNN 模型；可执行 RUNTIME-${chip}/scripts/prepare_yolov8n_${target}.sh <calibration.txt> 生成"
  fi
  _set_env_docker_kv_local "$env_file" LD_LIBRARY_PATH "$ld_path"
  _set_env_docker_kv_local "$env_file" USE_GPU "false"
  _set_env_docker_kv_local "$env_file" RUNTIME_PREFER_GPU "false"

  local devices_block=""
  local dev
  for dev in /dev/rknpu /dev/rga /dev/mpp_service /dev/dma_heap /dev/dri; do
    [[ -e "$dev" ]] || continue
    devices_block+="      - ${dev}:${dev}"$'\n'
  done

  {
    echo "# Auto-generated by VIDEO/scripts/ensure_runtime_cpp.sh — RUNTIME-${chip} 芯片运行时挂载"
    echo "services:"
    echo "  video-service:"
    echo "    volumes:"
    echo "      - ${module_dir}:/opt/easyaiot/RUNTIME-${chip}:ro"
    echo "      - ${module_dir}/config:/opt/easyaiot/RUNTIME-${chip}/config:rw"
    if [[ -n "$libs_dir" ]]; then
      echo "      - ${libs_dir}:/opt/easyaiot/RUNTIME-${chip}/lib:ro"
    fi
    if [[ -n "$devices_block" ]]; then
      echo "    devices:"
      printf '%s' "$devices_block"
    else
      print_warning "未检测到 ${chip} 设备节点（/dev/rknpu、/dev/rga、/dev/mpp_service、/dev/dma_heap、/dev/dri）"
    fi
    echo "    environment:"
    echo "      - EASYAIOT_RUNTIME_TARGET=${target}"
    echo "      - RUNTIME_${chip}_BIN=/opt/easyaiot/RUNTIME-${chip}/build/RUNTIME"
    echo "      - RUNTIME_${chip}_CONFIG_DIR=/opt/easyaiot/RUNTIME-${chip}/config"
    echo "      - RUNTIME_BIN="
    echo "      - RUNTIME_CONFIG_DIR="
    echo "      - RUNTIME_${chip}_CLASSES_PATH=${classes_path}"
    if [[ -f "${module_dir}/models/yolov8n-${target}-int8.rknn" ]]; then
      echo "      - RUNTIME_${chip}_MODEL_PATH=${model_path}"
    fi
    echo "      - LD_LIBRARY_PATH=${ld_path}"
    echo "      - USE_GPU=false"
    echo "      - RUNTIME_PREFER_GPU=false"
  } > "$override_file"

  print_success "已配置 RUNTIME-${chip} 容器挂载 ($override_file)"
}

wire_sophon_override() {
  local target="$1" chip="${1^^}"
  local module_dir="${EASYAIOT_ROOT}/RUNTIME-${chip}"
  local override_file="${VIDEO_DIR}/.docker-compose.runtime.override.yaml"
  local env_file="${VIDEO_DIR}/.env.docker"
  local build_var="EASYAIOT_${chip}_BUILD_DIR"
  local build_dir="${!build_var:-$module_dir/build}"
  local runtime_bin="$build_dir/RUNTIME"
  local container_dir="/opt/easyaiot/RUNTIME-${chip}"
  local model_file="yolov8n-bm1688-int8-4b.bmodel"
  if [[ "$target" == bm1684 ]]; then
    model_file="yolov8n-bm1684.bmodel"
  fi

  if [[ ! -x "$runtime_bin" ]]; then
    rm -f "$override_file"
    print_warning "${chip} 运行时未编译: $runtime_bin（已清理旧挂载配置）"
    return 0
  fi
  local sdk_path
  sdk_path="$(bash "$module_dir/scripts/${target}_preflight.sh" --library-path)"
  if [[ ! -f "$env_file" ]]; then
    if [[ -f "${VIDEO_DIR}/env.example" ]]; then cp "${VIDEO_DIR}/env.example" "$env_file"; else touch "$env_file"; fi
  fi
  # config/lib are nested mount targets below the read-only module mount.
  # runc cannot create a missing nested target after mounting module_dir :ro.
  mkdir -p "${module_dir}/config" "${module_dir}/lib"
  if [[ "$build_dir" != "$module_dir/build" ]]; then
    mkdir -p "${module_dir}/build"
  fi
  if [[ "$target" == bm1684 && ! -f "$module_dir/models/coco.names" ]]; then
    install -m 0644 "${EASYAIOT_ROOT}/RUNTIME-BM1688/models/coco.names" "$module_dir/models/coco.names"
  fi
  local libs_dir
  libs_dir="$(stage_sophon_libs "$target" "$runtime_bin" "$sdk_path")"
  if [[ -z "$libs_dir" ]]; then
    print_warning "未收集到 BMRuntime/BMCV/Sophon OpenCV 动态库；请确认 SOPHONSDK 已安装"
  fi

  local model_path="${container_dir}/models/${model_file}"
  local classes_path="${container_dir}/models/coco.names"
  local ld_path="${container_dir}/lib:${sdk_path}"
  _set_env_docker_kv_local "$env_file" EASYAIOT_RUNTIME_TARGET "$target"
  if [[ "$target" == bm1684 && -n "${RUNTIME_BM1684_DEVICE_ID:-}" ]]; then
    _set_env_docker_kv_local "$env_file" RUNTIME_BM1684_DEVICE_ID "$RUNTIME_BM1684_DEVICE_ID"
  fi
  _set_env_docker_kv_local "$env_file" "RUNTIME_${chip}_BIN" "${container_dir}/build/RUNTIME"
  _set_env_docker_kv_local "$env_file" "RUNTIME_${chip}_CONFIG_DIR" "${container_dir}/config"
  _set_env_docker_kv_local "$env_file" "RUNTIME_${chip}_CLASSES_PATH" "$classes_path"
  _clear_other_hardware_env "$env_file" "$chip"
  _set_env_docker_kv_local "$env_file" RUNTIME_BIN ""
  _set_env_docker_kv_local "$env_file" RUNTIME_CONFIG_DIR ""
  if [[ -f "${module_dir}/models/${model_file}" ]]; then
    _set_env_docker_kv_local "$env_file" "RUNTIME_${chip}_MODEL_PATH" "$model_path"
  else
    _set_env_docker_kv_local "$env_file" "RUNTIME_${chip}_MODEL_PATH" ""
    print_warning "未找到默认 BModel；请上传 ${chip} .bmodel 后在 VIDEO 模型管理中选择"
  fi
  _set_env_docker_kv_local "$env_file" LD_LIBRARY_PATH "$ld_path"
  _set_env_docker_kv_local "$env_file" USE_GPU "false"
  _set_env_docker_kv_local "$env_file" RUNTIME_PREFER_GPU "false"

  local devices_block="" dev
  local devices=(/dev/bmdev-ctl /dev/bm-sophon0 /dev/bm-tpu* /dev/ion /dev/vpu /dev/dri
                 /dev/soph-base /dev/soph-sys /dev/soph-vpss /dev/soph_vc_dec /dev/soph_vc_enc)
  if [[ "$target" == bm1684 ]]; then
    devices=(/dev/bmdev-ctl /dev/bm-sophon[0-9]* /dev/bm-tpu* /dev/bm-vpp*
             /dev/bm-vpu* /dev/bm-jpu* /dev/ion /dev/vpu /dev/vpu[0-9]*
             /dev/jpu /dev/jpu[0-9]* /dev/vpp)
  fi
  for dev in "${devices[@]}"; do
    [[ -e "$dev" ]] || continue
    devices_block+="      - ${dev}:${dev}"$'\n'
  done
  {
    echo "# Auto-generated by VIDEO/scripts/ensure_runtime_cpp.sh — RUNTIME-${chip} 芯片运行时挂载"
    echo "services:"
    echo "  video-service:"
    echo "    volumes:"
    echo "      - ${module_dir}:${container_dir}:ro"
    echo "      - ${module_dir}/config:${container_dir}/config:rw"
    if [[ "$build_dir" != "$module_dir/build" ]]; then
      echo "      - ${build_dir}:${container_dir}/build:ro"
    fi
    if [[ -n "$libs_dir" ]]; then echo "      - ${libs_dir}:${container_dir}/lib:ro"; fi
    if [[ -n "$devices_block" ]]; then
      echo "    devices:"
      printf '%s' "$devices_block"
    else
      print_warning "未检测到 ${chip} 设备节点；容器内硬件任务将无法启动" >&2
    fi
    echo "    environment:"
    echo "      - EASYAIOT_RUNTIME_TARGET=${target}"
    echo "      - RUNTIME_${chip}_BIN=${container_dir}/build/RUNTIME"
    echo "      - RUNTIME_${chip}_CONFIG_DIR=${container_dir}/config"
    echo "      - RUNTIME_${chip}_CLASSES_PATH=${classes_path}"
    if [[ -f "${module_dir}/models/${model_file}" ]]; then echo "      - RUNTIME_${chip}_MODEL_PATH=${model_path}"; fi
    echo "      - RUNTIME_BIN="
    echo "      - RUNTIME_CONFIG_DIR="
    echo "      - LD_LIBRARY_PATH=${ld_path}"
    echo "      - USE_GPU=false"
    echo "      - RUNTIME_PREFER_GPU=false"
  } > "$override_file"
  print_success "已配置 RUNTIME-${chip} 容器挂载 ($override_file)"
}

wire_nvidia_override() {
  local module_dir="${EASYAIOT_ROOT}/RUNTIME-NVIDIA"
  local override_file="${VIDEO_DIR}/.docker-compose.runtime.override.yaml"
  local env_file="${VIDEO_DIR}/.env.docker"
  local runtime_bin="${module_dir}/build/RUNTIME"
  if [[ ! -x "$runtime_bin" ]]; then
    rm -f "$override_file"
    print_warning "NVIDIA 运行时未编译: $runtime_bin（已清理旧挂载配置）"
    return 0
  fi
  if [[ ! -f "$env_file" ]]; then
    if [[ -f "${VIDEO_DIR}/env.example" ]]; then cp "${VIDEO_DIR}/env.example" "$env_file"; else touch "$env_file"; fi
  fi
  # config/lib are nested mount targets below the read-only module mount.
  # runc cannot create a missing nested target after mounting module_dir :ro.
  mkdir -p "${module_dir}/config" "${module_dir}/lib"
  local libs_dir
  libs_dir="$(stage_nvidia_libs)"
  local classes_path="/opt/easyaiot/RUNTIME-NVIDIA/models/coco.names"
  local model_path="/opt/easyaiot/RUNTIME-NVIDIA/models/yolov8n-nvidia-fp16.engine"
  local ld_path="/opt/easyaiot/RUNTIME-NVIDIA/lib:/usr/local/cuda/lib64:/usr/lib/x86_64-linux-gnu:/usr/lib/aarch64-linux-gnu"
  _set_env_docker_kv_local "$env_file" EASYAIOT_RUNTIME_TARGET "nvidia"
  _set_env_docker_kv_local "$env_file" RUNTIME_NVIDIA_BIN "$runtime_bin"
  _set_env_docker_kv_local "$env_file" RUNTIME_NVIDIA_CONFIG_DIR "/opt/easyaiot/RUNTIME-NVIDIA/config"
  _set_env_docker_kv_local "$env_file" RUNTIME_NVIDIA_CLASSES_PATH "$classes_path"
  _clear_other_hardware_env "$env_file" NVIDIA
  _set_env_docker_kv_local "$env_file" RUNTIME_BIN ""
  _set_env_docker_kv_local "$env_file" RUNTIME_CONFIG_DIR ""
  if [[ -f "${module_dir}/models/yolov8n-nvidia-fp16.engine" ]]; then
    _set_env_docker_kv_local "$env_file" RUNTIME_NVIDIA_MODEL_PATH "$model_path"
  else
    _set_env_docker_kv_local "$env_file" RUNTIME_NVIDIA_MODEL_PATH ""
    print_warning "未找到默认 TensorRT engine；请在 NVIDIA 盒子上构建 .engine/.plan 后在模型管理中选择"
  fi
  _set_env_docker_kv_local "$env_file" LD_LIBRARY_PATH "$ld_path"
  _set_env_docker_kv_local "$env_file" NVIDIA_VISIBLE_DEVICES "all"

  {
    echo "# Auto-generated by VIDEO/scripts/ensure_runtime_cpp.sh — RUNTIME-NVIDIA 硬件运行时挂载"
    echo "services:"
    echo "  video-service:"
    echo "    runtime: nvidia"
    echo "    volumes:"
    echo "      - ${module_dir}:/opt/easyaiot/RUNTIME-NVIDIA:ro"
    echo "      - ${module_dir}/config:/opt/easyaiot/RUNTIME-NVIDIA/config:rw"
    if [[ -n "$libs_dir" ]]; then echo "      - ${libs_dir}:/opt/easyaiot/RUNTIME-NVIDIA/lib:ro"; fi
    echo "    environment:"
    echo "      - EASYAIOT_RUNTIME_TARGET=nvidia"
    echo "      - RUNTIME_NVIDIA_BIN=/opt/easyaiot/RUNTIME-NVIDIA/build/RUNTIME"
    echo "      - RUNTIME_NVIDIA_CONFIG_DIR=/opt/easyaiot/RUNTIME-NVIDIA/config"
    echo "      - RUNTIME_NVIDIA_CLASSES_PATH=${classes_path}"
    if [[ -f "${module_dir}/models/yolov8n-nvidia-fp16.engine" ]]; then echo "      - RUNTIME_NVIDIA_MODEL_PATH=${model_path}"; fi
    echo "      - NVIDIA_VISIBLE_DEVICES=all"
    echo "      - NVIDIA_DRIVER_CAPABILITIES=compute,video,utility"
    echo "      - LD_LIBRARY_PATH=${ld_path}"
    echo "      - RUNTIME_BIN="
    echo "      - RUNTIME_CONFIG_DIR="
  } > "$override_file"
  print_success "已配置 RUNTIME-NVIDIA 容器挂载与 NVIDIA Container Runtime ($override_file)"
}

wire_amd_runtimes() {
  local preferred="${1:-amd}"
  local override_file="${VIDEO_DIR}/.docker-compose.runtime.override.yaml"
  local env_file="${VIDEO_DIR}/.env.docker"
  local gpu_dir="${EASYAIOT_ROOT}/RUNTIME-AMD-GPU"
  local npu_dir="${EASYAIOT_ROOT}/RUNTIME-AMD-NPU"
  local gpu_prefix="${EASYAIOT_AMD_INSTALL_DIR:-/opt/easyaiot/RUNTIME-AMD-GPU}"
  local npu_prefix="${EASYAIOT_AMD_NPU_INSTALL_DIR:-/opt/easyaiot/RUNTIME-AMD-NPU}"
  local gpu_bin=build/RUNTIME npu_bin=build/RUNTIME
  local gpu_build="${EASYAIOT_AMD_BUILD_DIR:-$gpu_dir/build}"
  local npu_build="${EASYAIOT_AMD_NPU_BUILD_DIR:-$npu_dir/build}"
  if [[ ! -x "$gpu_build/RUNTIME" ]]; then
    gpu_bin=bin/RUNTIME
    if [[ ! -x "$gpu_dir/$gpu_bin" && -x "$gpu_prefix/$gpu_bin" ]]; then gpu_dir="$gpu_prefix"; fi
  fi
  if [[ ! -x "$npu_build/RUNTIME" ]]; then
    npu_bin=bin/RUNTIME
    if [[ ! -x "$npu_dir/$npu_bin" && -x "$npu_prefix/$npu_bin" ]]; then npu_dir="$npu_prefix"; fi
  fi
  local gpu_ready="" npu_ready="" target="$preferred"
  if [[ -x "$gpu_dir/$gpu_bin" || -x "$gpu_build/RUNTIME" ]]; then gpu_ready=1; fi
  if [[ -x "$npu_dir/$npu_bin" || -x "$npu_build/RUNTIME" ]]; then npu_ready=1; fi
  if [[ -z "$gpu_ready" && -z "$npu_ready" ]]; then
    rm -f "$override_file"
    if [[ -f "$env_file" ]]; then
      _clear_other_hardware_env "$env_file" ""
      _set_env_docker_kv_local "$env_file" EASYAIOT_RUNTIME_TARGET ""
    fi
    print_warning "未找到 AMD GPU/NPU 可执行文件，已清理旧挂载配置"
    case "${EASYAIOT_RUNTIME_TARGET:-${RUNTIME_TARGET:-auto}}" in
      auto|AUTO|'') [[ "${EASYAIOT_RUNTIME_REQUIRED:-0}" != 1 ]] ;;
      *) return 1 ;;
    esac
    return
  fi
  if [[ "$preferred" == amd-npu && -z "$npu_ready" || "$preferred" == amd && -z "$gpu_ready" ]]; then
    case "${EASYAIOT_RUNTIME_TARGET:-${RUNTIME_TARGET:-auto}}" in
      auto|AUTO|'')
        if [[ -n "$npu_ready" ]]; then target=amd-npu; else target=amd; fi
        ;;
      *) print_error "未部署指定的 $preferred 运行时，请检查编译和安装目录"; return 1 ;;
    esac
  fi
  if [[ ! -f "$env_file" ]]; then
    if [[ -f "${VIDEO_DIR}/env.example" ]]; then cp "${VIDEO_DIR}/env.example" "$env_file"; else touch "$env_file"; fi
  fi
  if [[ -n "$gpu_ready" ]]; then
    mkdir -p "${gpu_dir}/config"
    if [[ "$gpu_bin" == build/RUNTIME && "$gpu_build" != "$gpu_dir/build" ]]; then
      mkdir -p "${gpu_dir}/build"
    fi
  fi
  if [[ -n "$npu_ready" ]]; then
    mkdir -p "${npu_dir}/config"
    if [[ "$npu_bin" == build/RUNTIME && "$npu_build" != "$npu_dir/build" ]]; then
      mkdir -p "${npu_dir}/build"
    fi
  fi
  local deps_dir="${EASYAIOT_AMD_DEPS_DIR:-}"
  if [[ -n "$gpu_ready" && -z "$deps_dir" && -f "${gpu_dir}/deploy.env" ]]; then
    deps_dir="$(sed -n 's/^EASYAIOT_AMD_DEPS_DIR=//p' "${gpu_dir}/deploy.env" | tail -n1)"
  fi
  if [[ -n "$gpu_ready" && -z "$deps_dir" ]]; then
    if [[ -d "${gpu_dir}/deps" ]]; then
      deps_dir="${gpu_dir}/deps"
    elif [[ -d "${HOME}/rtamd-deps" ]]; then
      deps_dir="${HOME}/rtamd-deps"
    else
      deps_dir="${gpu_dir}/deps"
    fi
  fi
  local npu_deps_root="${EASYAIOT_AMD_NPU_DEPS_DIR:-}"
  local npu_deps_dir="${EASYAIOT_AMD_NPU_DEPS_DIR_HOST:-${EASYAIOT_AMD_NPU_RYZENAI_ROOT:-}}"
  if [[ -n "$npu_ready" && -f "$npu_dir/deploy.env" ]]; then
    if [[ -z "$npu_deps_root" ]]; then
      npu_deps_root="$(sed -n 's/^EASYAIOT_AMD_NPU_DEPS_DIR=//p' "$npu_dir/deploy.env" | tail -n1)"
    fi
    if [[ -z "$npu_deps_dir" ]]; then
      npu_deps_dir="$(sed -n 's/^EASYAIOT_AMD_NPU_RYZENAI_ROOT=//p' "$npu_dir/deploy.env" | tail -n1)"
    fi
  fi
  npu_deps_root="${npu_deps_root:-$npu_dir/deps}"
  npu_deps_dir="${npu_deps_dir:-$npu_deps_root/ryzenai}"
  local gufo_dir="${EASYAIOT_AMD_GUFO_RUNTIME:-${HOME}/gufo/runtime}"
  if [[ "$gpu_ready" == "1" && ! -d "$deps_dir" ]]; then
    print_warning "未找到 AMD GPU 依赖目录: $deps_dir；请先执行 RUNTIME-AMD-GPU/install_linux.sh deps"
  fi
  if [[ "$npu_ready" == "1" && ! -d "$npu_deps_dir" ]]; then
    print_warning "未找到 Ryzen AI NPU 依赖目录: $npu_deps_dir；请先执行 RUNTIME-AMD-NPU/scripts/setup_ryzenai_runtime.sh"
  fi
  local gpu_container_dir="/opt/easyaiot/RUNTIME-AMD-GPU"
  local npu_container_dir="/opt/easyaiot/RUNTIME-AMD-NPU"
  local container_deps="/opt/easyaiot/rtamd-deps"
  local container_npu_deps="/opt/easyaiot/ryzenai-deps"
  local container_npu_deps_root="${npu_container_dir}/deps"
  local container_gufo="/opt/easyaiot/gufo-runtime"
  local gpu_classes_path="${gpu_container_dir}/models/coco.names"
  local npu_classes_path="${npu_container_dir}/models/coco.names"
  local npu_config="${npu_container_dir}/config/vaiml_config.json"

  # 统一生成 Compose 和 .env.docker，清空已移除模块的旧路径。
  local -A amd_env=()
  local key
  amd_env[EASYAIOT_RUNTIME_TARGET]="${target}"
  amd_env[RUNTIME_AMD_BIN]="${gpu_ready:+${gpu_container_dir}/${gpu_bin}}"
  amd_env[RUNTIME_AMD_CONFIG_DIR]="${gpu_ready:+${gpu_container_dir}/config}"
  amd_env[RUNTIME_AMD_CLASSES_PATH]="${gpu_ready:+${gpu_classes_path}}"
  amd_env[RUNTIME_AMD_NPU_BIN]="${npu_ready:+${npu_container_dir}/${npu_bin}}"
  amd_env[RUNTIME_AMD_NPU_CONFIG_DIR]="${npu_ready:+${npu_container_dir}/config}"
  amd_env[RUNTIME_AMD_NPU_CLASSES_PATH]="${npu_ready:+${npu_classes_path}}"
  amd_env[EASYAIOT_AMD_DEPS_DIR]="${gpu_ready:+${container_deps}}"
  amd_env[EASYAIOT_AMD_NPU_DEPS_DIR]="${npu_ready:+${container_npu_deps_root}}"
  amd_env[RUNTIME_AMD_NPU_CONFIG_FILE]="${npu_ready:+${npu_config}}"
  amd_env[RUNTIME_AMD_NPU_CACHE_DIR]="${npu_ready:+${npu_container_dir}/config/.vitisai-cache}"
  amd_env[RUNTIME_AMD_NPU_DEVICE]="${npu_ready:+/dev/accel/accel0}"
  amd_env[RYZEN_AI_INSTALLATION_PATH]="${npu_ready:+${container_npu_deps}}"
  amd_env[EASYAIOT_AMD_NPU_RYZENAI_ROOT]="${npu_ready:+${container_npu_deps}}"
  amd_env[XILINX_XRT]="${npu_ready:+/opt/xilinx/xrt}"
  amd_env[EASYAIOT_AMD_GUFO_RUNTIME]="${gpu_ready:+${container_gufo}}"
  amd_env[RUNTIME_BIN]=""
  amd_env[RUNTIME_CONFIG_DIR]=""
  amd_env[USE_GPU]="true"
  amd_env[RUNTIME_PREFER_GPU]="true"
  amd_env[LIBVA_DRIVER_NAME]="radeonsi"
  amd_env[AI_DECODE_HWACCEL]="vaapi"
  amd_env[FFMPEG_HWACCEL]="auto"
  amd_env[GPU_MAX_HW_QUEUES]="1"
  _clear_other_hardware_env "$env_file" AMD
  for key in "${!amd_env[@]}"; do
    _set_env_docker_kv_local "$env_file" "$key" "${amd_env[$key]}"
  done

  local devices_block="" dev
  local devices=(/dev/kfd /dev/dri)
  [[ -n "$npu_ready" ]] && devices+=(/dev/accel/accel0)
  for dev in "${devices[@]}"; do
    [[ -e "$dev" ]] || continue
    devices_block+="      - ${dev}:${dev}"$'\n'
  done
  if [[ -z "$devices_block" ]]; then
    print_warning "未检测到 AMD 设备节点，请检查宿主机驱动"
  fi
  {
    echo "# Auto-generated by VIDEO/scripts/ensure_runtime_cpp.sh — AMD GPU/NPU 硬件运行时挂载（默认 target=${target}）"
    echo "services:"
    echo "  video-service:"
    if [[ -n "${EASYAIOT_RUNTIME_VIDEO_IMAGE:-}" ]]; then
      echo "    image: ${EASYAIOT_RUNTIME_VIDEO_IMAGE}"
    fi
    echo "    security_opt:"
    echo "      - seccomp:unconfined"
    echo "    cap_add:"
    echo "      - IPC_LOCK"
    echo "    ulimits:"
    echo "      memlock:"
    echo "        soft: -1"
    echo "        hard: -1"
    echo "    volumes:"
    if [[ "$gpu_ready" == "1" ]]; then
      echo "      - ${gpu_dir}:${gpu_container_dir}:ro"
      echo "      - ${gpu_dir}/config:${gpu_container_dir}/config:rw"
      if [[ "$gpu_bin" == build/RUNTIME && "$gpu_build" != "$gpu_dir/build" ]]; then
        echo "      - ${gpu_build}:${gpu_container_dir}/build:ro"
      fi
    fi
    if [[ "$npu_ready" == "1" ]]; then
      echo "      - ${npu_dir}:${npu_container_dir}:ro"
      echo "      - ${npu_dir}/config:${npu_container_dir}/config:rw"
      if [[ "$npu_bin" == build/RUNTIME && "$npu_build" != "$npu_dir/build" ]]; then
        echo "      - ${npu_build}:${npu_container_dir}/build:ro"
      fi
    fi
    if [[ -n "$gpu_ready" && -d "$deps_dir" ]]; then
      echo "      - ${deps_dir}:${container_deps}:ro"
    fi
    if [[ -n "$npu_ready" && -d "$npu_deps_dir" ]]; then echo "      - ${npu_deps_dir}:${container_npu_deps}:ro"; fi
    if [[ -n "$npu_ready" && -d "$npu_deps_root/rocm/lib" ]]; then
      echo "      - ${npu_deps_root}/rocm/lib:${container_npu_deps_root}/rocm/lib:ro"
    elif [[ -n "$npu_ready" && -d /opt/rocm/lib ]]; then
      echo "      - /opt/rocm/lib:${container_npu_deps_root}/rocm/lib:ro"
    fi
    if [[ -n "$npu_ready" && -d "${XILINX_XRT:-/opt/xilinx/xrt}" ]]; then
      echo "      - ${XILINX_XRT:-/opt/xilinx/xrt}:/opt/xilinx/xrt:ro"
    fi
    if [[ -n "$gpu_ready" && -d "$gufo_dir" ]]; then
      echo "      - ${gufo_dir}:${container_gufo}:ro"
    fi
    if [[ -n "$devices_block" ]]; then
      echo "    devices:"
      printf '%s' "$devices_block"
    fi
    echo "    environment:"
    for key in "${!amd_env[@]}"; do
      echo "      - ${key}=${amd_env[$key]}"
    done
  } > "$override_file"
  print_success "已配置 AMD 运行时容器挂载（GPU=${gpu_ready:-0} NPU=${npu_ready:-0} 默认=${target}: $override_file）"
}

ascend_runtime_module_suffix() {
  case "$1" in
    ascend310b) printf '310B\n' ;;
    ascend310p|ascend300v) printf '310P\n' ;;
    ascend300iduo) printf '300I-DUO\n' ;;
    *) return 1 ;;
  esac
}

ascend_runtime_env_suffix() {
  case "$1" in
    ascend310b) printf '310B\n' ;;
    ascend310p|ascend300v) printf '310P\n' ;;
    ascend300iduo) printf '300I_DUO\n' ;;
    *) return 1 ;;
  esac
}

wire_ascend_override() {
  local target="$1" module_suffix env_suffix
  module_suffix="$(ascend_runtime_module_suffix "$target")" || {
    print_error "不支持的昇腾运行时: $target"
    return 1
  }
  env_suffix="$(ascend_runtime_env_suffix "$target")" || return 1
  local module="RUNTIME-ASCEND-$module_suffix"
  local module_dir="${EASYAIOT_ROOT}/$module"
  local container_dir="/opt/easyaiot/$module"
  local build_var="ASCEND_${env_suffix}_BUILD_DIR"
  local device_var="RUNTIME_ASCEND_${env_suffix}_DEVICE_ID"
  local device_count_var="RUNTIME_ASCEND_${env_suffix}_DEVICE_COUNT"
  local build_dir="${!build_var:-$module_dir/build}"
  local config_dir="$module_dir/config"
  local override_file="${VIDEO_DIR}/.docker-compose.runtime.override.yaml"
  local cann_env cann_dir
  if [[ ! -x "$build_dir/RUNTIME" ]]; then
    print_error "未找到 $module 二进制，请先执行构建"
    return 1
  fi
  source "$module_dir/scripts/cann_env.sh"
  cann_env="$(find_cann_env)" || return 1
  cann_dir="$(cd "$(dirname "$cann_env")" && pwd -P)" || return 1
  cann_env="$cann_dir/${cann_env##*/}"
  build_dir="$(cd "$build_dir" && pwd -P)" || return 1
  mkdir -p "$config_dir" "$module_dir/build"
  local env_file="${VIDEO_DIR}/.env.docker"
  if [[ ! -f "$env_file" ]]; then
    if [[ -f "${VIDEO_DIR}/env.example" ]]; then cp "${VIDEO_DIR}/env.example" "$env_file"; else touch "$env_file"; fi
  fi
  _clear_other_hardware_env "$env_file" "ASCEND_${env_suffix}"
  _set_env_docker_kv_local "$env_file" EASYAIOT_RUNTIME_TARGET "$target"
  _set_env_docker_kv_local "$env_file" "RUNTIME_ASCEND_${env_suffix}_BIN" "$container_dir/build/RUNTIME"
  _set_env_docker_kv_local "$env_file" "RUNTIME_ASCEND_${env_suffix}_CONFIG_DIR" "$container_dir/config"
  _set_env_docker_kv_local "$env_file" RUNTIME_BIN ""
  _set_env_docker_kv_local "$env_file" RUNTIME_CONFIG_DIR ""
  {
    echo "services:"
    echo "  video-service:"
    echo "    runtime: ascend"
    echo "    volumes:"
    printf '      - "%s:%s:ro"\n' "$module_dir" "$container_dir"
    printf '      - "%s:%s/config:rw"\n' "$config_dir" "$container_dir"
    if [[ "$build_dir" != "$module_dir/build" ]]; then
      printf '      - "%s:%s/build:ro"\n' "$build_dir" "$container_dir"
    fi
    printf '      - "%s:%s:ro"\n' "$cann_dir" "$cann_dir"
    echo "    environment:"
    printf '      - "ASCEND_CANN_ENV=%s"\n' "$cann_env"
    local visible_default="0"
    if [[ "$target" == "ascend300iduo" ]]; then visible_default="0,1"; fi
    printf '      - "ASCEND_VISIBLE_DEVICES=%s"\n' "${ASCEND_VISIBLE_DEVICES:-$visible_default}"
    if [[ "$target" == "ascend300iduo" ]]; then
      local explicit_device="${!device_var:-${RUNTIME_ASCEND_DEVICE_ID:-}}"
      if [[ -n "$explicit_device" ]]; then
        printf '      - "%s=%s"\n' "$device_var" "$explicit_device"
      fi
      local explicit_count="${!device_count_var:-${RUNTIME_ASCEND_DEVICE_COUNT:-}}"
      if [[ -n "$explicit_count" ]]; then
        printf '      - "%s=%s"\n' "$device_count_var" "$explicit_count"
      fi
    else
      printf '      - "%s=%s"\n' "$device_var" "${!device_var:-${RUNTIME_ASCEND_DEVICE_ID:-0}}"
    fi
    echo "      - ASCEND_ALLOW_LINK=True"
    echo "      - EASYAIOT_RUNTIME_TARGET=$target"
    echo "      - RUNTIME_ASCEND_${env_suffix}_BIN=$container_dir/build/RUNTIME"
    echo "      - RUNTIME_ASCEND_${env_suffix}_CONFIG_DIR=$container_dir/config"
  } > "$override_file"
  print_success "已配置 $module 与 Ascend Docker Runtime ($override_file)"
}

wire_hisi_override() {
  local target="$1" env_suffix module
  env_suffix="$(hisi_runtime_env_suffix "$target")" || {
    print_error "不支持的海思运行时: $target"
    return 1
  }
  module="$(hisi_runtime_module "$target")" || {
    print_error "不支持的海思运行时: $target"
    return 1
  }
  local install_var="EASYAIOT_${env_suffix}_INSTALL_DIR"
  local build_var="EASYAIOT_${env_suffix}_BUILD_DIR"
  local module_dir="${EASYAIOT_ROOT}/$module"
  local prefix="${!install_var:-${EASYAIOT_HISI_INSTALL_DIR:-/opt/easyaiot/$module}}"
  local build_dir="${!build_var:-${EASYAIOT_HISI_BUILD_DIR:-$module_dir/build}}"
  local runtime_bin=build/RUNTIME
  if [[ ! -x "$build_dir/RUNTIME" ]]; then
    runtime_bin=bin/RUNTIME
    if [[ ! -x "$module_dir/$runtime_bin" && -x "$prefix/$runtime_bin" ]]; then
      module_dir="$prefix"
      build_dir="${!build_var:-${EASYAIOT_HISI_BUILD_DIR:-$module_dir/build}}"
    fi
  fi
  local ready=""
  if [[ -x "$module_dir/$runtime_bin" || -x "$build_dir/RUNTIME" ]]; then ready=1; fi
  local override_file="${VIDEO_DIR}/.docker-compose.runtime.override.yaml"
  local env_file="${VIDEO_DIR}/.env.docker"
  if [[ -z "$ready" ]]; then
    rm -f "$override_file"
    if [[ -f "$env_file" ]]; then
      _clear_other_hardware_env "$env_file" ""
      _set_env_docker_kv_local "$env_file" EASYAIOT_RUNTIME_TARGET ""
    fi
    print_warning "未找到 ${module} 可执行文件，已清理旧挂载配置"
    case "${EASYAIOT_RUNTIME_TARGET:-${RUNTIME_TARGET:-auto}}" in
      auto|AUTO|'') [[ "${EASYAIOT_RUNTIME_REQUIRED:-0}" != 1 ]] ;;
      *) return 1 ;;
    esac
    return
  fi
  if [[ ! -f "$env_file" ]]; then
    if [[ -f "${VIDEO_DIR}/env.example" ]]; then cp "${VIDEO_DIR}/env.example" "$env_file"; else touch "$env_file"; fi
  fi
  mkdir -p "${module_dir}/config"
  if [[ "$runtime_bin" == build/RUNTIME && "$build_dir" != "$module_dir/build" ]]; then
    mkdir -p "${module_dir}/build"
  fi
  local deps_dir="${EASYAIOT_HISI_DEPS_DIR:-}"
  if [[ -z "$deps_dir" && -f "${module_dir}/deploy.env" ]]; then
    deps_dir="$(sed -n 's/^EASYAIOT_HISI_DEPS_DIR=//p' "${module_dir}/deploy.env" | tail -n1)"
  fi
  local sdk_dir="${EASYAIOT_HISI_SDK_DIR:-}"
  if [[ -z "$sdk_dir" && -f "${module_dir}/deploy.env" ]]; then
    sdk_dir="$(sed -n 's/^EASYAIOT_HISI_SDK_DIR=//p' "${module_dir}/deploy.env" | tail -n1)"
  fi
  if [[ -z "$deps_dir" ]]; then
    if [[ -d "${VIDEO_DIR}/.runtime-hisi-libs" ]]; then
      deps_dir="${VIDEO_DIR}/.runtime-hisi-libs"
    elif [[ -n "$sdk_dir" && -d "$sdk_dir" ]]; then
      deps_dir="$sdk_dir"
    else
      deps_dir="${module_dir}/deps"
    fi
  fi
  local container_dir="/opt/easyaiot/${module}"
  local container_deps="/opt/easyaiot/hisi-deps"
  local container_classes_path="${container_dir}/models/coco.names"

  # 统一生成 Compose 和 .env.docker，清空其他硬件目标的旧路径。
  local -A hisi_env=()
  local key
  hisi_env[EASYAIOT_RUNTIME_TARGET]="${target}"
  hisi_env[RUNTIME_${env_suffix}_BIN]="${ready:+${container_dir}/${runtime_bin}}"
  hisi_env[RUNTIME_${env_suffix}_CONFIG_DIR]="${ready:+${container_dir}/config}"
  hisi_env[RUNTIME_${env_suffix}_CLASSES_PATH]="${ready:+${container_classes_path}}"
  hisi_env[EASYAIOT_HISI_DEPS_DIR]="${ready:+${container_deps}}"
  hisi_env[RUNTIME_BIN]=""
  hisi_env[RUNTIME_CONFIG_DIR]=""
  hisi_env[USE_GPU]="false"
  hisi_env[RUNTIME_PREFER_GPU]="false"
  _clear_other_hardware_env "$env_file" "$env_suffix"
  for key in "${!hisi_env[@]}"; do
    _set_env_docker_kv_local "$env_file" "$key" "${hisi_env[$key]}"
  done

  local devices_block="" dev
  local devices=(/dev/svp_npu /dev/hi_mpi /dev/hi_sys /dev/hi_vdec /dev/hi_venc)
  for dev in "${devices[@]}"; do
    [[ -e "$dev" ]] || continue
    devices_block+="      - ${dev}:${dev}"$'\n'
  done
  {
    echo "# Auto-generated by VIDEO/scripts/ensure_runtime_cpp.sh — HiSilicon 硬件运行时挂载（module=${module}, target=${target}）"
    echo "services:"
    echo "  video-service:"
    if [[ -n "${EASYAIOT_RUNTIME_VIDEO_IMAGE:-}" ]]; then
      echo "    image: ${EASYAIOT_RUNTIME_VIDEO_IMAGE}"
    fi
    echo "    volumes:"
    echo "      - ${module_dir}:${container_dir}:ro"
    echo "      - ${module_dir}/config:${container_dir}/config:rw"
    if [[ "$runtime_bin" == build/RUNTIME && "$build_dir" != "$module_dir/build" ]]; then
      echo "      - ${build_dir}:${container_dir}/build:ro"
    fi
    if [[ -d "$deps_dir" ]]; then
      echo "      - ${deps_dir}:${container_deps}:ro"
    fi
    if [[ -n "$devices_block" ]]; then
      echo "    devices:"
      printf '%s' "$devices_block"
    fi
    echo "    environment:"
    for key in "${!hisi_env[@]}"; do
      echo "      - ${key}=${hisi_env[$key]}"
    done
  } > "$override_file"
  print_success "已配置 HiSilicon 运行时容器挂载（target=${target}: $override_file）"
}

ensure_hisi_runtime() {
  local target="${1:-hi3519dv500}"
  local module_name env_suffix
  module_name="$(hisi_runtime_module "$target")" || {
    print_error "不支持的海思运行时: $target"
    return 1
  }
  env_suffix="$(hisi_runtime_env_suffix "$target")" || {
    print_error "不支持的海思运行时: $target"
    return 1
  }
  local module_dir="${EASYAIOT_ROOT}/${module_name}"
  local runtime_install="${module_dir}/install_linux.sh"
  local build_var="EASYAIOT_${env_suffix}_BUILD_DIR"
  local install_var="EASYAIOT_${env_suffix}_INSTALL_DIR"
  local build_dir="${!build_var:-${EASYAIOT_HISI_BUILD_DIR:-$module_dir/build}}"
  local prefix="${!install_var:-${EASYAIOT_HISI_INSTALL_DIR:-/opt/easyaiot/$module_name}}"
  if [[ -x "$build_dir/RUNTIME" || -x "$module_dir/bin/RUNTIME" || -x "$prefix/bin/RUNTIME" ||
        "${EASYAIOT_RUNTIME_PREINSTALLED:-0}" == 1 || ! -f "$runtime_install" ]]; then
    wire_hisi_override "$target"
    return
  fi
  local soc
  soc="$(hisi_runtime_soc "$target")" || { print_error "不支持的海思运行时: $target"; return 1; }
  print_info "编译 ${module_name}（${soc}：MPP 硬解 + SVP NPU 推理 + MPP 硬编）..."
  local rt_log="${EASYAIOT_ROOT}/.scripts/docker/logs/runtime_${target}_$(date +%Y%m%d_%H%M%S).log"
  mkdir -p "$(dirname "$rt_log")" 2>/dev/null || true
  print_info "${module_name} 编译日志: ${rt_log}"
  if ! EASYAIOT_HISI_SOC="$soc" bash "$runtime_install" build 2>&1 | tee "$rt_log"; then
    print_error "${module_name} 编译失败；不会回退到 ONNX/CPU/软件编解码"
    print_error "完整日志: ${rt_log}"
    tail -n 80 "$rt_log" 2>/dev/null | while IFS= read -r line; do print_error "  ${line}"; done || true
    rm -f "${VIDEO_DIR}/.docker-compose.runtime.override.yaml"
    if [[ "${EASYAIOT_RUNTIME_REQUIRED:-0}" == "1" ]]; then return 1; fi
    return 0
  fi
  wire_hisi_override "$target"
}

_sunrise5_max_glibc() {
  local max="" file ver
  command -v readelf >/dev/null 2>&1 || return 0
  for file in "$@"; do
    [[ -f "$file" ]] || continue
    while IFS= read -r ver; do
      [[ -n "$ver" ]] || continue
      if [[ -z "$max" ]] || [[ "$(printf '%s\n' "$max" "$ver" | sort -V | tail -n1)" == "$ver" ]]; then
        max="$ver"
      fi
    done < <(readelf --version-info "$file" 2>/dev/null | grep -oE 'GLIBC_[0-9]+(\.[0-9]+)+' || true)
  done
  printf '%s' "$max"
}

wire_sunrise5_override() {
  local module="RUNTIME-SUNRISE5"
  local module_dir="${EASYAIOT_ROOT}/$module"
  local install_var="EASYAIOT_SUNRISE5_INSTALL_DIR"
  local build_var="EASYAIOT_SUNRISE5_BUILD_DIR"
  local prefix="${!install_var:-/opt/easyaiot/$module}"
  local build_dir="${!build_var:-$module_dir/build}"
  local runtime_bin=build/RUNTIME
  if [[ ! -x "$build_dir/RUNTIME" ]]; then
    runtime_bin=bin/RUNTIME
    if [[ ! -x "$module_dir/$runtime_bin" && -x "$prefix/$runtime_bin" ]]; then
      module_dir="$prefix"
      build_dir="${!build_var:-$module_dir/build}"
    fi
  fi
  local host_runtime_bin="$module_dir/$runtime_bin"
  [[ -x "$host_runtime_bin" ]] || host_runtime_bin="$build_dir/RUNTIME"
  local ready=""
  if [[ -x "$host_runtime_bin" ]]; then ready=1; fi
  local override_file="${VIDEO_DIR}/.docker-compose.runtime.override.yaml"
  local env_file="${VIDEO_DIR}/.env.docker"
  if [[ -z "$ready" ]]; then
    rm -f "$override_file"
    if [[ -f "$env_file" ]]; then
      _clear_other_hardware_env "$env_file" ""
      _set_env_docker_kv_local "$env_file" EASYAIOT_RUNTIME_TARGET ""
    fi
    print_warning "未找到 ${module} 可执行文件，已清理旧挂载配置"
    case "${EASYAIOT_RUNTIME_TARGET:-${RUNTIME_TARGET:-auto}}" in
      auto|AUTO|'') [[ "${EASYAIOT_RUNTIME_REQUIRED:-0}" != 1 ]] ;;
      *) return 1 ;;
    esac
    return 0
  fi
  if [[ ! -f "$env_file" ]]; then
    if [[ -f "${VIDEO_DIR}/env.example" ]]; then cp "${VIDEO_DIR}/env.example" "$env_file"; else touch "$env_file"; fi
  fi
  mkdir -p "${module_dir}/config" "${module_dir}/lib"
  if [[ "$runtime_bin" == build/RUNTIME && "$build_dir" != "$module_dir/build" ]]; then
    mkdir -p "${module_dir}/build"
  fi

  local libs_dir
  libs_dir="$(stage_sunrise5_libs "$host_runtime_bin")"
  if [[ -z "$libs_dir" ]]; then
    print_warning "未收集到 RDK X5 运行时依赖库（libdnn/libmultimedia 等）；请在 RDK X5 主机执行并在容器内挂载厂商库"
  fi
  local glibc_req
  glibc_req="$(_sunrise5_max_glibc "$host_runtime_bin" ${libs_dir:+"$libs_dir"/*.so*})"
  if [[ -n "$glibc_req" && "$(printf '%s\n' 2.34 "$glibc_req" | sort -V | head -n1)" == 2.34 ]]; then
    print_warning "RUNTIME-SUNRISE5 / RDK X5 依赖 GLIBC_${glibc_req}，需要 glibc >= 2.34 的 ARM64 容器镜像（如 Ubuntu 22.04）；VIDEO 默认 ARM64 镜像基于 AlmaLinux 8（glibc 2.28），无法加载该二进制和厂商库"
  fi

  local container_dir="/opt/easyaiot/${module}"
  local container_classes_path="${container_dir}/models/coco.names"
  local container_lib_dir="${container_dir}/lib"
  local ld_path="${container_lib_dir}:/usr/hobot/lib:/usr/lib/aarch64-linux-gnu"
  local host_model_dir="${EASYAIOT_SUNRISE5_MODEL_DIR:-/opt/hobot/model/x5/basic}"
  local model_name="yolov8_640x640_nv12.bin"
  local container_model_root="/opt/hobot/model/x5/basic"
  local model_exists="" model_path=""
  if [[ -f "${host_model_dir}/${model_name}" ]]; then
    model_exists=1
    model_path="${container_model_root}/${model_name}"
  elif [[ -f "${module_dir}/models/${model_name}" ]]; then
    model_exists=1
    model_path="${container_dir}/models/${model_name}"
  fi

  # 统一生成 Compose 和 .env.docker，清空其他硬件目标的旧路径。
  local -A sunrise5_env=()
  local key
  sunrise5_env[EASYAIOT_RUNTIME_TARGET]="sunrise5"
  sunrise5_env[RUNTIME_SUNRISE5_BIN]="${container_dir}/${runtime_bin}"
  sunrise5_env[RUNTIME_SUNRISE5_CONFIG_DIR]="${container_dir}/config"
  sunrise5_env[RUNTIME_SUNRISE5_CLASSES_PATH]="${container_classes_path}"
  sunrise5_env[RUNTIME_SUNRISE5_MODEL_PATH]="${model_path}"
  sunrise5_env[RUNTIME_BIN]=""
  sunrise5_env[RUNTIME_CONFIG_DIR]=""
  sunrise5_env[USE_GPU]="false"
  sunrise5_env[RUNTIME_PREFER_GPU]="false"
  sunrise5_env[LD_LIBRARY_PATH]="${ld_path}"
  _clear_other_hardware_env "$env_file" SUNRISE5
  for key in "${!sunrise5_env[@]}"; do
    _set_env_docker_kv_local "$env_file" "$key" "${sunrise5_env[$key]}"
  done

  local devices_block="" dev
  local devices=(/dev/bpu /dev/vpu /dev/ion /dev/dri)
  for dev in "${devices[@]}"; do
    [[ -e "$dev" ]] || continue
    devices_block+="      - ${dev}:${dev}"$'\n'
  done
  {
    echo "# Auto-generated by VIDEO/scripts/ensure_runtime_cpp.sh — RUNTIME-SUNRISE5（RDK X5）硬件运行时挂载"
    echo "services:"
    echo "  video-service:"
    if [[ -n "${EASYAIOT_RUNTIME_VIDEO_IMAGE:-}" ]]; then
      echo "    image: ${EASYAIOT_RUNTIME_VIDEO_IMAGE}"
    fi
    echo "    volumes:"
    echo "      - ${module_dir}:${container_dir}:ro"
    echo "      - ${module_dir}/config:${container_dir}/config:rw"
    if [[ "$runtime_bin" == build/RUNTIME && "$build_dir" != "$module_dir/build" ]]; then
      echo "      - ${build_dir}:${container_dir}/build:ro"
    fi
    if [[ -n "$libs_dir" ]]; then
      echo "      - ${libs_dir}:${container_lib_dir}:ro"
    fi
    if [[ -d "$host_model_dir" ]]; then
      echo "      - ${host_model_dir}:${container_model_root}:ro"
    fi
    if [[ -n "$devices_block" ]]; then
      echo "    devices:"
      printf '%s' "$devices_block"
    else
      print_warning "未检测到 RDK X5 设备节点（/dev/bpu、/dev/vpu、/dev/ion、/dev/dri），容器内硬件任务将无法启动"
    fi
    echo "    environment:"
    for key in "${!sunrise5_env[@]}"; do
      if [[ "$key" == "RUNTIME_SUNRISE5_MODEL_PATH" && -z "$model_exists" ]]; then
        continue
      fi
      echo "      - ${key}=${sunrise5_env[$key]}"
    done
    if [[ -z "$model_exists" ]]; then
      print_warning "未找到 RDK X5 默认模型 ${model_name}；请上传 .bin 模型或配置 EASYAIOT_SUNRISE5_MODEL_DIR"
    fi
  } > "$override_file"
  print_success "已配置 RUNTIME-SUNRISE5 容器挂载（target=sunrise5: $override_file）"
}

ensure_sunrise5_runtime() {
  local module_name="RUNTIME-SUNRISE5"
  local module_dir="${EASYAIOT_ROOT}/${module_name}"
  local runtime_install="${module_dir}/install_linux.sh"
  local build_dir="${EASYAIOT_SUNRISE5_BUILD_DIR:-$module_dir/build}"
  local prefix="${EASYAIOT_SUNRISE5_INSTALL_DIR:-/opt/easyaiot/$module_name}"
  if [[ -x "$build_dir/RUNTIME" || -x "$module_dir/bin/RUNTIME" || -x "$prefix/bin/RUNTIME" ||
        "${EASYAIOT_RUNTIME_PREINSTALLED:-0}" == 1 || ! -f "$runtime_install" ]]; then
    wire_sunrise5_override
    return 0
  fi
  print_info "编译 ${module_name}（RDK X5：VPU 硬解 + BPU 推理 + VPU 硬编）..."
  local rt_log="${EASYAIOT_ROOT}/.scripts/docker/logs/runtime_sunrise5_$(date +%Y%m%d_%H%M%S).log"
  mkdir -p "$(dirname "$rt_log")" 2>/dev/null || true
  print_info "${module_name} 编译日志: ${rt_log}"
  if ! bash "$runtime_install" build 2>&1 | tee "$rt_log"; then
    print_error "${module_name} 编译失败；不会回退到 ONNX/CPU/软件编解码"
    print_error "完整日志: ${rt_log}"
    tail -n 80 "$rt_log" 2>/dev/null | while IFS= read -r line; do print_error "  ${line}"; done || true
    rm -f "${VIDEO_DIR}/.docker-compose.runtime.override.yaml"
    if [[ "${EASYAIOT_RUNTIME_REQUIRED:-0}" == "1" ]]; then return 1; fi
    return 0
  fi
  wire_sunrise5_override
}

ensure_ascend_runtime() {
  local target="$1" module_suffix env_suffix
  module_suffix="$(ascend_runtime_module_suffix "$target")" || {
    print_error "不支持的昇腾运行时: $target"
    return 1
  }
  env_suffix="$(ascend_runtime_env_suffix "$target")" || return 1
  local module_dir="${EASYAIOT_ROOT}/RUNTIME-ASCEND-$module_suffix"
  local build_var="ASCEND_${env_suffix}_BUILD_DIR"
  if [[ ! -x "${!build_var:-$module_dir/build}/RUNTIME" ]]; then
    bash "$module_dir/install_linux.sh" build || return 1
  fi
  wire_ascend_override "$target"
}

wire_generic_runtime_override() {
  local deploy_env="${EASYAIOT_ROOT}/RUNTIME/deploy.env"
  local override_file="${VIDEO_DIR}/.docker-compose.runtime.override.yaml"
  local env_file="${VIDEO_DIR}/.env.docker"

  # 从芯片运行时切回通用运行时时清掉遗留配置。
  if [[ -f "$env_file" ]]; then
    _set_env_docker_kv_local "$env_file" EASYAIOT_RUNTIME_TARGET "generic"
    _clear_other_hardware_env "$env_file" ""
  fi

  if [[ ! -f "$deploy_env" ]]; then
    rm -f "$override_file"
    print_warning "未找到 $deploy_env，跳过 RUNTIME 容器挂载"
    return 0
  fi

  set -a
  # shellcheck disable=SC1090
  source "$deploy_env"
  set +a

  if [[ ! -x "${RUNTIME_BIN:-}" ]]; then
    print_warning "RUNTIME 二进制不可执行: ${RUNTIME_BIN:-}"
    return 0
  fi

  if [[ ! -f "$env_file" ]]; then
    if [[ -f "${VIDEO_DIR}/env.example" ]]; then
      cp "${VIDEO_DIR}/env.example" "$env_file"
    else
      touch "$env_file"
    fi
  fi

  # Only mount a CUDA toolkit dir that contains libcudart.
  # Never mount generic system lib dirs (e.g. /usr/lib/x86_64-linux-gnu) —
  # they contain libc and break the container entrypoint.
  local cuda_host="" cuda_volume_line=""
  if [[ -n "${RUNTIME_CUDA_LIB_HOST:-}" ]]; then
    local cand
    IFS=':' read -r -a _cuda_cands <<< "${RUNTIME_CUDA_LIB_HOST}"
    for cand in "${_cuda_cands[@]}"; do
      [[ -d "$cand" ]] || continue
      case "$cand" in
        /usr/lib|/usr/lib/*|/lib|/lib/*|/usr/lib64|/lib64) continue ;;
      esac
      if compgen -G "${cand}/libcudart.so*" >/dev/null 2>&1; then
        cuda_host="$cand"
        break
      fi
    done
  fi

  local ld_path="/opt/easyaiot/runtime-conda-lib:/opt/easyaiot/ort-lib:/opt/conda/lib/python3.11/site-packages/nvidia/cudnn/lib"
  if [[ -n "$cuda_host" ]]; then
    ld_path="${ld_path}:/opt/easyaiot/cuda-lib"
    cuda_volume_line="      - ${cuda_host}:/opt/easyaiot/cuda-lib:ro"
  fi

  _set_env_docker_kv_local "$env_file" RUNTIME_BIN "/opt/easyaiot/RUNTIME/build/RUNTIME"
  _set_env_docker_kv_local "$env_file" LD_LIBRARY_PATH "$ld_path"
  _set_env_docker_kv_local "$env_file" USE_GPU "${USE_GPU:-true}"
  _set_env_docker_kv_local "$env_file" RUNTIME_PREFER_GPU "${RUNTIME_PREFER_GPU:-true}"
  _set_env_docker_kv_local "$env_file" RUNTIME_HOST_DIR "${RUNTIME_HOST_DIR}"
  _set_env_docker_kv_local "$env_file" RUNTIME_CONDA_LIB_HOST "${RUNTIME_CONDA_LIB_HOST}"
  _set_env_docker_kv_local "$env_file" RUNTIME_ORT_LIB_HOST "${RUNTIME_ORT_LIB_HOST}"
  if [[ -n "$cuda_host" ]]; then
    _set_env_docker_kv_local "$env_file" RUNTIME_CUDA_LIB_HOST "$cuda_host"
  else
    # Clear stale unsafe value from earlier installs
    _set_env_docker_kv_local "$env_file" RUNTIME_CUDA_LIB_HOST ""
  fi

  {
    echo "# Auto-generated by VIDEO/scripts/ensure_runtime_cpp.sh — RUNTIME 高性能执行器挂载"
    echo "services:"
    echo "  video-service:"
    echo "    volumes:"
    echo "      - ${RUNTIME_HOST_DIR}:/opt/easyaiot/RUNTIME:ro"
    echo "      - ${RUNTIME_HOST_DIR}/config:/opt/easyaiot/RUNTIME/config:rw"
    echo "      - ${RUNTIME_CONDA_LIB_HOST}:/opt/easyaiot/runtime-conda-lib:ro"
    echo "      - ${RUNTIME_ORT_LIB_HOST}:/opt/easyaiot/ort-lib:ro"
    if [[ -n "$cuda_volume_line" ]]; then
      echo "$cuda_volume_line"
    fi
    echo "    environment:"
    echo "      - EASYAIOT_RUNTIME_TARGET=generic"
    echo "      - RUNTIME_BIN=/opt/easyaiot/RUNTIME/build/RUNTIME"
    echo "      - LD_LIBRARY_PATH=${ld_path}"
    echo "      - USE_GPU=${USE_GPU:-true}"
    echo "      - RUNTIME_PREFER_GPU=${RUNTIME_PREFER_GPU:-true}"
  } > "$override_file"

  print_success "已配置 RUNTIME 容器挂载 ($override_file)"
}

ensure_rockchip_runtime() {
  local target="$1" chip="${1^^}"
  local runtime_install="${EASYAIOT_ROOT}/RUNTIME-${chip}/install_linux.sh"
  local runtime_bin="${EASYAIOT_ROOT}/RUNTIME-${chip}/build/RUNTIME"

  if [[ ! -f "$runtime_install" ]]; then
    print_warning "未找到 $runtime_install，跳过 RUNTIME-${chip} 编译"
    return 0
  fi

  if [[ "${EASYAIOT_RUNTIME_PREINSTALLED:-0}" == "1" ]] || [[ -x "$runtime_bin" ]]; then
    print_info "检测到 RUNTIME-${chip} 已编译，仅配置 VIDEO 容器挂载..."
    wire_rockchip_override "$target"
    return 0
  fi

  print_info "编译 RUNTIME-${chip}（Rockchip MPP + RGA + RKNN NPU）..."
  local rt_log="${EASYAIOT_ROOT}/.scripts/docker/logs/runtime_${target}_$(date +%Y%m%d_%H%M%S).log"
  mkdir -p "$(dirname "$rt_log")" 2>/dev/null || true
  print_info "RUNTIME-${chip} 编译日志: ${rt_log}"
  if ! bash "$runtime_install" build 2>&1 | tee "$rt_log"; then
    print_warning "RUNTIME-${chip} 编译失败：${chip} 硬件任务将不可用，通用/普通算法任务不受影响"
    print_error "========================================"
    print_error "  RUNTIME-${chip} 部署失败 — 详细日志"
    print_error "========================================"
    print_error "完整日志: ${rt_log}"
    print_error "日志末尾 (tail -80):"
    tail -n 80 "$rt_log" 2>/dev/null | while IFS= read -r line; do print_error "  ${line}"; done || true
    print_error "可跳过: EASYAIOT_RUNTIME_SKIP=1"
    print_error "或强制失败: EASYAIOT_RUNTIME_REQUIRED=1"
    rm -f "${VIDEO_DIR}/.docker-compose.runtime.override.yaml"
    if [[ "${EASYAIOT_RUNTIME_REQUIRED:-0}" == "1" ]]; then
      print_error "EASYAIOT_RUNTIME_REQUIRED=1，终止"
      return 1
    fi
    return 0
  fi

  wire_rockchip_override "$target"
}

ensure_sophon_runtime() {
  local target="$1" chip="${1^^}"
  local module_dir="${EASYAIOT_ROOT}/RUNTIME-${chip}"
  local build_var="EASYAIOT_${chip}_BUILD_DIR"
  local runtime_install="$module_dir/install_linux.sh"
  local runtime_bin="${!build_var:-$module_dir/build}/RUNTIME"
  if [[ ! -f "$runtime_install" ]]; then
    print_warning "未找到 $runtime_install，跳过 RUNTIME-${chip} 编译"
    return 0
  fi
  if [[ "${EASYAIOT_RUNTIME_PREINSTALLED:-0}" == "1" ]] || [[ -x "$runtime_bin" ]]; then
    print_info "检测到 RUNTIME-${chip} 已编译，仅配置 VIDEO 容器挂载..."
    wire_sophon_override "$target"
    return 0
  fi

  print_info "编译 RUNTIME-${chip}（Sophon VPU + BMCV + TPU）..."
  local rt_log="${EASYAIOT_ROOT}/.scripts/docker/logs/runtime_${target}_$(date +%Y%m%d_%H%M%S).log"
  mkdir -p "$(dirname "$rt_log")" 2>/dev/null || true
  print_info "RUNTIME-${chip} 编译日志: ${rt_log}"
  if ! bash "$runtime_install" build 2>&1 | tee "$rt_log"; then
    print_error "RUNTIME-${chip} 编译失败；不会回退到 ONNX/CPU"
    print_error "完整日志: ${rt_log}"
    tail -n 80 "$rt_log" 2>/dev/null | while IFS= read -r line; do print_error "  ${line}"; done || true
    rm -f "${VIDEO_DIR}/.docker-compose.runtime.override.yaml"
    if [[ "${EASYAIOT_RUNTIME_REQUIRED:-0}" == "1" ]]; then return 1; fi
    return 0
  fi
  wire_sophon_override "$target"
}

ensure_nvidia_runtime() {
  local runtime_install="${EASYAIOT_ROOT}/RUNTIME-NVIDIA/install_linux.sh"
  local runtime_bin="${EASYAIOT_ROOT}/RUNTIME-NVIDIA/build/RUNTIME"
  if [[ ! -f "$runtime_install" ]]; then
    print_warning "未找到 $runtime_install，跳过 RUNTIME-NVIDIA 编译"
    return 0
  fi
  if [[ "${EASYAIOT_RUNTIME_PREINSTALLED:-0}" == "1" ]] || [[ -x "$runtime_bin" ]]; then
    print_info "检测到 RUNTIME-NVIDIA 已编译，仅配置 VIDEO 容器挂载..."
    wire_nvidia_override
    return 0
  fi
  print_info "编译 RUNTIME-NVIDIA（NVDEC + CUDA 融合预处理 + TensorRT/CUDA Graph）..."
  local rt_log="${EASYAIOT_ROOT}/.scripts/docker/logs/runtime_nvidia_$(date +%Y%m%d_%H%M%S).log"
  mkdir -p "$(dirname "$rt_log")" 2>/dev/null || true
  print_info "RUNTIME-NVIDIA 编译日志: ${rt_log}"
  if ! bash "$runtime_install" build 2>&1 | tee "$rt_log"; then
    print_error "RUNTIME-NVIDIA 编译失败；不会回退到 ONNX/CPU/软件解码"
    print_error "完整日志: ${rt_log}"
    tail -n 80 "$rt_log" 2>/dev/null | while IFS= read -r line; do print_error "  ${line}"; done || true
    rm -f "${VIDEO_DIR}/.docker-compose.runtime.override.yaml"
    if [[ "${EASYAIOT_RUNTIME_REQUIRED:-0}" == "1" ]]; then return 1; fi
    return 0
  fi
  wire_nvidia_override
}

ensure_amd_runtime() {
  local target="${1:-amd}"
  local module_name="RUNTIME-AMD-GPU"
  if [[ "$target" == "amd-npu" ]]; then
    module_name="RUNTIME-AMD-NPU"
  fi
  local module_dir="${EASYAIOT_ROOT}/${module_name}"
  local runtime_install="${module_dir}/install_linux.sh"
  local build_dir="${EASYAIOT_AMD_BUILD_DIR:-$module_dir/build}"
  local prefix="${EASYAIOT_AMD_INSTALL_DIR:-/opt/easyaiot/$module_name}"
  if [[ "$target" == amd-npu ]]; then
    prefix="${EASYAIOT_AMD_NPU_INSTALL_DIR:-/opt/easyaiot/$module_name}"
    build_dir="${EASYAIOT_AMD_NPU_BUILD_DIR:-$module_dir/build}"
  fi
  if [[ -x "$build_dir/RUNTIME" || -x "$module_dir/bin/RUNTIME" || -x "$prefix/bin/RUNTIME" ||
        "${EASYAIOT_RUNTIME_PREINSTALLED:-0}" == 1 || ! -f "$runtime_install" ]]; then
    wire_amd_runtimes "$target"
    return
  fi
  local desc="VAAPI 硬解 + HIP 预处理 + MIGraphX GPU 推理 + VAAPI 硬编"
  if [[ "$target" == "amd-npu" ]]; then
    desc="VAAPI 硬解 + HIP 预处理 + VitisAI NPU 推理 + VAAPI 硬编"
  fi
  print_info "编译 ${module_name}（${desc}）..."
  local rt_log="${EASYAIOT_ROOT}/.scripts/docker/logs/runtime_$(echo "${module_name}" | tr '[:upper:]' '[:lower:]')_$(date +%Y%m%d_%H%M%S).log"
  mkdir -p "$(dirname "$rt_log")" 2>/dev/null || true
  print_info "${module_name} 编译日志: ${rt_log}"
  if ! bash "$runtime_install" build 2>&1 | tee "$rt_log"; then
    print_error "${module_name} 编译失败；不会回退到 ONNX/CPU/软件编解码"
    print_error "完整日志: ${rt_log}"
    tail -n 80 "$rt_log" 2>/dev/null | while IFS= read -r line; do print_error "  ${line}"; done || true
    rm -f "${VIDEO_DIR}/.docker-compose.runtime.override.yaml"
    if [[ "${EASYAIOT_RUNTIME_REQUIRED:-0}" == "1" ]]; then return 1; fi
    return 0
  fi
  wire_amd_runtimes "$target"
}

ensure_runtime_cpp() {
  if [[ "$(uname -s)" != "Linux" ]]; then
    print_warning "当前系统 $(uname -s) 非 Linux：跳过 RUNTIME（C++/CUDA）一键编译。mac/Windows 请使用普通算法任务，或自行交叉编译。"
    return 0
  fi
  if [[ "${EASYAIOT_RUNTIME_SKIP:-0}" == "1" ]]; then
    print_warning "EASYAIOT_RUNTIME_SKIP=1，跳过 RUNTIME（高性能）编译"
    return 0
  fi

  local target
  target="$(detect_runtime_target)"
  case "$target" in
    rk3568|rk3576|rk3588) ensure_rockchip_runtime "$target"; return 0 ;;
    bm1684|bm1688) ensure_sophon_runtime "$target"; return ;;
    nvidia) ensure_nvidia_runtime; return 0 ;;
    amd|amd-npu) ensure_amd_runtime "$target"; return 0 ;;
    ascend310b|ascend310p|ascend300v|ascend300iduo) ensure_ascend_runtime "$target"; return ;;
    sunrise5) ensure_sunrise5_runtime; return 0 ;;
    hi3519dv500|hi3516dv500) ensure_hisi_runtime "$target"; return 0 ;;
  esac

  local runtime_install="${EASYAIOT_ROOT}/RUNTIME/install_linux.sh"
  if [[ ! -f "$runtime_install" ]]; then
    print_warning "未找到 $runtime_install，跳过 RUNTIME 编译"
    return 0
  fi

  # 全量部署已把 RUNTIME 提前编译时，此处仅 wire 挂载，避免重复长编译
  if [[ "${EASYAIOT_RUNTIME_PREINSTALLED:-0}" == "1" ]] \
    || [[ -x "${EASYAIOT_ROOT}/RUNTIME/build/RUNTIME" && -f "${EASYAIOT_ROOT}/RUNTIME/deploy.env" ]]; then
    print_info "检测到 RUNTIME 已编译，仅配置 VIDEO 容器挂载..."
    wire_runtime_override
    return 0
  fi

  print_info "安装/编译 RUNTIME（算法任务高性能执行器，默认 GPU）..."
  local rt_log="${EASYAIOT_ROOT}/.scripts/docker/logs/runtime_cpp_$(date +%Y%m%d_%H%M%S).log"
  mkdir -p "$(dirname "$rt_log")" 2>/dev/null || true
  print_info "RUNTIME 编译日志: ${rt_log}"
  if ! bash "$runtime_install" install 2>&1 | tee "$rt_log"; then
    print_warning "RUNTIME 编译失败：高性能任务将不可用，普通算法任务仍可使用"
    print_error "========================================"
    print_error "  RUNTIME 部署失败 — 详细日志"
    print_error "========================================"
    print_error "完整日志: ${rt_log}"
    print_error "日志末尾 (tail -80):"
    tail -n 80 "$rt_log" 2>/dev/null | while IFS= read -r line; do print_error "  ${line}"; done || true
    print_error "可跳过: EASYAIOT_RUNTIME_SKIP=1"
    print_error "或强制失败: EASYAIOT_RUNTIME_REQUIRED=1"
    rm -f "${VIDEO_DIR}/.docker-compose.runtime.override.yaml"
    if [[ "${EASYAIOT_RUNTIME_REQUIRED:-0}" == "1" ]]; then
      print_error "EASYAIOT_RUNTIME_REQUIRED=1，终止"
      return 1
    fi
    # 默认不阻断 VIDEO 后续部署（其它模块/VIDEO 容器仍可继续）
    return 0
  fi

  wire_runtime_override
}

main() {
  local cmd="${1:-install}"
  case "$cmd" in
    install|"")
      ensure_runtime_cpp
      ;;
    wire)
      wire_runtime_override
      ;;
    help|-h|--help)
      sed -n '2,18p' "$0"
      ;;
    *)
      print_error "未知命令: $cmd"
      exit 1
      ;;
  esac
}

main "$@"
