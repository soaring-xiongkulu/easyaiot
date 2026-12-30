#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ACTION="${1:-help}"
ARG1="${2:-}"
ARG2="${3:-}"
PREFIX="${EASYAIOT_AMD_NPU_INSTALL_DIR:-/opt/easyaiot/RUNTIME-AMD-NPU}"
CONFIG_DIR="${EASYAIOT_AMD_NPU_CONFIG_DIR:-/etc/easyaiot/runtime-amd-npu}"
ENV_FILE="${EASYAIOT_AMD_NPU_ENV_FILE:-${CONFIG_DIR}/runtime.env}"
DEPS_DIR="${EASYAIOT_AMD_NPU_DEPS_DIR:-${ROOT}/deps}"
SERVICE="${EASYAIOT_AMD_NPU_SERVICE_NAME:-easyaiot-runtime-amd-npu}"
UNIT="/etc/systemd/system/${SERVICE}@.service"

info() { echo "[AMD-NPU] $*"; }
fail() { echo "[AMD-NPU 失败] $*" >&2; exit 1; }
as_root() {
  if [[ "$EUID" -eq 0 ]]; then "$@"
  elif command -v sudo >/dev/null 2>&1; then sudo "$@"
  else fail "该操作需要 root 权限"; fi
}
safe_name() { [[ "$1" =~ ^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$ ]]; }
validate_paths() {
  [[ "$PREFIX" == /* && "$PREFIX" != / && "$PREFIX" != /opt ]] || fail "安装目录不安全: $PREFIX"
  [[ "$CONFIG_DIR" == /* && "$CONFIG_DIR" != / && "$CONFIG_DIR" != /etc ]] || fail "配置目录不安全: $CONFIG_DIR"
}

build() { EASYAIOT_AMD_NPU_DEPS_DIR="$DEPS_DIR" bash "$ROOT/scripts/build_linux.sh"; }

write_env_file() {
  local tmp
  tmp="$(mktemp)"
  if [[ -f "${DEPS_DIR}/env.sh" ]]; then
    # shellcheck disable=SC1091
    source "${DEPS_DIR}/env.sh"
  fi
  {
    echo "export EASYAIOT_AMD_NPU_DEPS_DIR=\"${EASYAIOT_AMD_NPU_DEPS_DIR:-$DEPS_DIR}\""
    echo "export EASYAIOT_AMD_NPU_RYZENAI_ROOT=\"${EASYAIOT_AMD_NPU_RYZENAI_ROOT:-$DEPS_DIR/ryzenai}\""
    echo "export EASYAIOT_AMD_NPU_ORT_ROOT=\"${EASYAIOT_AMD_NPU_ORT_ROOT:-}\""
    echo "export EASYAIOT_AMD_NPU_VAIP_CONFIG=\"${EASYAIOT_AMD_NPU_VAIP_CONFIG:-}\""
    echo "export RYZEN_AI_INSTALLATION_PATH=\"${RYZEN_AI_INSTALLATION_PATH:-$DEPS_DIR/ryzenai}\""
    echo "export XILINX_XRT=\"${XILINX_XRT:-/opt/xilinx/xrt}\""
    echo "export LD_LIBRARY_PATH=\"${LD_LIBRARY_PATH:-}\""
  } > "$tmp"
  as_root install -d "$CONFIG_DIR"
  as_root install -m 0644 "$tmp" "$ENV_FILE"
  rm -f -- "$tmp"
}

install_files() {
  validate_paths
  [[ -x "$ROOT/build/RUNTIME" ]] || build
  as_root install -d "$PREFIX/bin" "$PREFIX/models" "$PREFIX/config" "$CONFIG_DIR"
  as_root install -m 0755 "$ROOT/build/RUNTIME" "$PREFIX/bin/RUNTIME"
  as_root install -m 0644 "$ROOT/models/coco.names" "$PREFIX/models/coco.names"
  as_root install -m 0644 "$ROOT/config/config.example.ini" "$PREFIX/config/config.example.ini"
  [[ ! -f "$ROOT/build/VERSION" ]] || as_root install -m 0644 "$ROOT/build/VERSION" "$PREFIX/VERSION"
  write_env_file
  local unit_tmp
  unit_tmp="$(mktemp)"
  sed -e "s|@PREFIX@|$PREFIX|g" -e "s|@CONFIG_DIR@|$CONFIG_DIR|g" \
      -e "s|@ENV_FILE@|$ENV_FILE|g" \
      "$ROOT/systemd/easyaiot-runtime-amd-npu@.service" > "$unit_tmp"
  as_root install -m 0644 "$unit_tmp" "$UNIT"
  rm -f -- "$unit_tmp"
  if command -v systemctl >/dev/null 2>&1 && [[ -d /run/systemd/system ]]; then
    as_root systemctl daemon-reload
  fi
}

add_task() {
  local name="$1" source="$2"
  safe_name "$name" || fail "任务名只能包含字母、数字、点、下划线和短横线"
  [[ -s "$source" ]] || fail "配置文件不存在或为空: $source"
  grep -Eqi '^model_path(_[0-9]+)?[[:space:]]*=[[:space:]]*.*\.onnx[[:space:]]*$' "$source" \
    || fail "配置必须包含 .onnx 模型；不会回退 CPU"
  grep -Eqi '^require_vaapi[[:space:]]*=[[:space:]]*true' "$source" \
    || fail "配置必须显式 require_vaapi=true"
  grep -Eqi '^require_rocm[[:space:]]*=[[:space:]]*true' "$source" \
    || fail "配置必须显式 require_rocm=true"
  grep -Eqi '^require_npu[[:space:]]*=[[:space:]]*true' "$source" \
    || fail "配置必须显式 require_npu=true；不会回退 CPU 推理"
  grep -Eqi '^encoder[[:space:]]*=[[:space:]]*h264_vaapi' "$source" \
    || fail "配置必须使用 encoder=h264_vaapi（禁止软件编码回退）"
  local vaip_cfg
  vaip_cfg="$(sed -n '/^\[npu\]/,/^\[/s/^[[:space:]]*config_file[[:space:]]*=[[:space:]]*//p' "$source" | head -n1 | tr -d '\r')"
  [[ -n "$vaip_cfg" && -f "$vaip_cfg" ]] \
    || fail "配置 [npu] config_file 必须指向存在的 VitisAI/VOE NPU 配置文件: ${vaip_cfg:-<empty>}"
  EASYAIOT_AMD_NPU_DEPS_DIR="$DEPS_DIR" bash "$ROOT/scripts/amd_npu_preflight.sh"
  install_files
  as_root install -m 0600 "$source" "$CONFIG_DIR/$name.ini"
  if command -v systemctl >/dev/null 2>&1 && [[ -d /run/systemd/system ]]; then
    as_root systemctl enable --now "$SERVICE@$name.service"
    info "任务已启动: $SERVICE@$name"
  else
    info "systemd 不可用；手工运行: source $ENV_FILE && $PREFIX/bin/RUNTIME $CONFIG_DIR/$name.ini"
  fi
}

remove_task() {
  local name="$1"
  safe_name "$name" || fail "任务名无效"
  if command -v systemctl >/dev/null 2>&1 && [[ -d /run/systemd/system ]]; then
    as_root systemctl disable --now "$SERVICE@$name.service" 2>/dev/null || true
  fi
  [[ ! -f "$CONFIG_DIR/$name.ini" ]] || as_root rm -f -- "$CONFIG_DIR/$name.ini"
  info "已移除任务: $name"
}

case "$ACTION" in
  build) build ;;
  preflight) EASYAIOT_AMD_NPU_DEPS_DIR="$DEPS_DIR" bash "$ROOT/scripts/amd_npu_preflight.sh" ;;
  deps) EASYAIOT_AMD_NPU_DEPS_DIR="$DEPS_DIR" bash "$ROOT/scripts/setup_ryzenai_runtime.sh" ;;
  install)
    [[ -n "$ARG1" ]] || fail "用法: $0 install <config.ini> [task-name]"
    add_task "${ARG2:-default}" "$ARG1"
    ;;
  add)
    [[ -n "$ARG1" && -n "$ARG2" ]] || fail "用法: $0 add <task-name> <config.ini>"
    add_task "$ARG1" "$ARG2"
    ;;
  remove)
    [[ -n "$ARG1" ]] || fail "用法: $0 remove <task-name>"
    remove_task "$ARG1"
    ;;
  start|stop|restart|status)
    [[ -n "$ARG1" ]] || fail "用法: $0 $ACTION <task-name>"
    safe_name "$ARG1" || fail "任务名无效"
    as_root systemctl "$ACTION" "$SERVICE@$ARG1.service"
    ;;
  clean)
    [[ "$ROOT/build" == "$ROOT"/* ]] || fail "构建目录不安全"
    find "$ROOT/build" -mindepth 1 -maxdepth 1 -exec rm -rf -- {} + 2>/dev/null || true
    rm -f -- "$ROOT/deploy.env"
    ;;
  help|-h|--help)
    cat <<EOF
RUNTIME-AMD-NPU 独立部署（VAAPI 硬解 -> HIP 预处理 -> VitisAI NPU 推理 -> VAAPI H264 硬编 -> RTMP）
  $0 preflight
  $0 deps                              # 安装 XRT 并解包 Ryzen AI 1.9 C++ runtime（onnxruntime-vitisai + VOE）
  $0 build
  $0 install <config.ini> [task-name]
  $0 add <task-name> <config.ini>      # 多 RTSP / 多进程，每进程可配置多 ONNX 模型
  $0 start|stop|restart|status <task-name>
  $0 remove <task-name>
环境变量:
  EASYAIOT_AMD_NPU_DEPS_DIR=...          # 依赖目录，默认 $ROOT/deps
  EASYAIOT_AMD_NPU_RUNTIME_DEB=...       # ryzen-ai-runtime_1.9.0-1_amd64.deb 路径
  EASYAIOT_AMD_NPU_XRT_DEBS=...          # XRT deb 目录，默认 $ROOT/../shuai/RAI_1.9_Linux_NPU_XRT
  EASYAIOT_AMD_NPU_VAIP_CONFIG=...       # vaip_config.json/vitisai_config.json 路径
EOF
    ;;
  *) fail "未知操作: $ACTION" ;;
esac
