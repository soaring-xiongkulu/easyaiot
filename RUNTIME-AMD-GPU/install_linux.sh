#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ACTION="${1:-help}"
ARG1="${2:-}"
ARG2="${3:-}"
DEFAULT_PREFIX="/opt/easyaiot/RUNTIME-AMD-GPU"
PREFIX="${EASYAIOT_AMD_INSTALL_DIR:-$DEFAULT_PREFIX}"
CONFIG_DIR="${EASYAIOT_AMD_CONFIG_DIR:-/etc/easyaiot/runtime-amd}"
ENV_FILE="${EASYAIOT_AMD_ENV_FILE:-${CONFIG_DIR}/runtime.env}"
DEPS_DIR="${EASYAIOT_AMD_DEPS_DIR:-${ROOT}/deps}"
BUILD_DIR="${EASYAIOT_AMD_BUILD_DIR:-${ROOT}/build}"
SERVICE="${EASYAIOT_AMD_SERVICE_NAME:-easyaiot-runtime-amd}"
SYSTEMD_DIR="${EASYAIOT_AMD_SYSTEMD_DIR:-/etc/systemd/system}"
UNIT="$SYSTEMD_DIR/${SERVICE}@.service"

info() { echo "[AMD] $*"; }
fail() { echo "[AMD 失败] $*" >&2; exit 1; }
systemd_available() {
  [[ "$SYSTEMD_DIR" == /etc/systemd/system && -d /run/systemd/system ]] && command -v systemctl >/dev/null 2>&1
}
as_root() {
  if [[ "$EUID" -eq 0 || "$SYSTEMD_DIR" != /etc/systemd/system ]]; then "$@"
  elif command -v sudo >/dev/null 2>&1; then sudo "$@"
  else fail "该操作需要 root 权限"; fi
}
safe_name() { [[ "$1" =~ ^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$ ]]; }
validate_paths() {
  [[ "$PREFIX" == /* && "$PREFIX" != / && "$PREFIX" != /opt ]] || fail "安装目录不安全: $PREFIX"
  [[ "$CONFIG_DIR" == /* && "$CONFIG_DIR" != / && "$CONFIG_DIR" != /etc ]] || fail "配置目录不安全: $CONFIG_DIR"
}

build() { EASYAIOT_AMD_DEPS_DIR="$DEPS_DIR" bash "$ROOT/scripts/build_linux.sh"; }

write_env_file() {
  local tmp
  tmp="$(mktemp)"
  local LD_LIBRARY_PATH=""
  if [[ -f "${DEPS_DIR}/env.sh" ]]; then
    # shellcheck disable=SC1091
    source "${DEPS_DIR}/env.sh"
  fi
  {
    echo "EASYAIOT_AMD_DEPS_DIR=\"${DEPS_DIR}\""
    echo "LD_LIBRARY_PATH=\"${LD_LIBRARY_PATH:-}\""
  } > "$tmp"
  if [[ "$(realpath -m "$DEPS_DIR")" == "$ROOT/deps" ]]; then
    local line
    while IFS= read -r line; do
      printf '%s\n' "${line//"$DEPS_DIR"/"$PREFIX/deps"}"
    done < "$tmp" > "$tmp.relocated"
    mv -f "$tmp.relocated" "$tmp"
  fi
  as_root install -d "$CONFIG_DIR" "$(dirname "$ENV_FILE")"
  as_root install -m 0644 "$tmp" "$ENV_FILE"
  sed -i 's/^/export /' "$tmp"
  as_root install -m 0644 "$tmp" "$PREFIX/env.sh"
  rm -f -- "$tmp"
}

install_files() {
  as_root install -d "$SYSTEMD_DIR" "$PREFIX/bin" "$PREFIX/models" "$PREFIX/config" "$CONFIG_DIR"
  [[ "$BUILD_DIR/RUNTIME" -ef "$PREFIX/bin/RUNTIME" ]] || as_root install -m 0755 "$BUILD_DIR/RUNTIME" "$PREFIX/bin/RUNTIME"
  if [[ "$(realpath -m "$PREFIX")" != "$ROOT" ]]; then
    as_root install -m 0644 "$ROOT/config/config.example.ini" "$PREFIX/config/config.example.ini"
    local model
    for model in "$ROOT"/models/*.onnx "$ROOT"/models/*.names; do
      [[ -f "$model" ]] || continue
      as_root install -m 0644 "$model" "$PREFIX/models/"
    done
  fi
  [[ ! -f "$BUILD_DIR/VERSION" ]] || as_root install -m 0644 "$BUILD_DIR/VERSION" "$PREFIX/VERSION"
  if [[ "$(realpath -m "$DEPS_DIR")" == "$ROOT/deps" && "$(realpath -m "$PREFIX")" != "$ROOT" ]]; then
    local component
    as_root install -d "$PREFIX/deps"
    for component in ort rocm miopen; do
      [[ -d "$DEPS_DIR/$component" ]] || continue
      as_root cp -a "$DEPS_DIR/$component" "$PREFIX/deps/"
    done
  fi
  write_env_file
  local unit_tmp
  unit_tmp="$(mktemp)"
  sed -e "s|@PREFIX@|$PREFIX|g" -e "s|@CONFIG_DIR@|$CONFIG_DIR|g" \
      -e "s|@ENV_FILE@|$ENV_FILE|g" \
      "$ROOT/systemd/easyaiot-runtime-amd@.service" > "$unit_tmp"
  as_root install -m 0644 "$unit_tmp" "$UNIT"
  rm -f -- "$unit_tmp"
  if systemd_available; then
    as_root systemctl daemon-reload
  fi
}

add_task() {
  local name="$1" source="$2"
  safe_name "$name" || fail "任务名只能包含字母、数字、点、下划线和短横线"
  [[ -s "$source" ]] || fail "配置文件不存在或为空: $source"
  grep -Eqi '^[[:space:]]*model_path(_[0-9]+)?[[:space:]]*=[[:space:]]*.*\.onnx[[:space:]]*$' "$source" \
    || fail "配置必须包含 .onnx 模型；不会回退 CPU"
  grep -Eqi '^[[:space:]]*require_vaapi[[:space:]]*=[[:space:]]*true[[:space:]]*$' "$source" \
    || fail "配置必须显式 require_vaapi=true"
  grep -Eqi '^[[:space:]]*require_rocm[[:space:]]*=[[:space:]]*true[[:space:]]*$' "$source" \
    || fail "配置必须显式 require_rocm=true"
  grep -Eqi '^[[:space:]]*encoder[[:space:]]*=[[:space:]]*h264_vaapi[[:space:]]*$' "$source" \
    || fail "配置必须使用 encoder=h264_vaapi（禁止软件编码回退）"
  validate_paths
  [[ -x "$BUILD_DIR/RUNTIME" ]] || build
  EASYAIOT_AMD_DEPS_DIR="$DEPS_DIR" bash "$ROOT/scripts/amd_preflight.sh"
  install_files
  local task_ini
  task_ini="$(mktemp)"
  local line
  while IFS= read -r line || [[ -n "$line" ]]; do
    printf '%s\n' "${line//"$DEFAULT_PREFIX/"/"$PREFIX/"}"
  done < "$source" > "$task_ini"
  as_root install -m 0600 "$task_ini" "$CONFIG_DIR/$name.ini"
  rm -f -- "$task_ini"
  if systemd_available; then
    as_root systemctl enable --now "$SERVICE@$name.service"
    info "任务已启动: $SERVICE@$name"
  else
    info "systemd 不可用；手工运行: set -a && source $ENV_FILE && $PREFIX/bin/RUNTIME $CONFIG_DIR/$name.ini"
  fi
}

remove_task() {
  local name="$1"
  safe_name "$name" || fail "任务名无效"
  if systemd_available; then
    as_root systemctl disable --now "$SERVICE@$name.service" 2>/dev/null || true
  fi
  [[ ! -f "$CONFIG_DIR/$name.ini" ]] || as_root rm -f -- "$CONFIG_DIR/$name.ini"
  info "已移除任务: $name"
}

case "$ACTION" in
  build) build ;;
  preflight) EASYAIOT_AMD_DEPS_DIR="$DEPS_DIR" bash "$ROOT/scripts/amd_preflight.sh" --build ;;
  deps) EASYAIOT_AMD_DEPS_DIR="$DEPS_DIR" bash "$ROOT/scripts/setup_ort_migraphx.sh" ;;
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
    [[ "$SYSTEMD_DIR" == /etc/systemd/system ]] || fail "暂存目录中的单元请先部署到系统服务目录"
    as_root systemctl "$ACTION" "$SERVICE@$ARG1.service"
    ;;
  clean)
    [[ "$(realpath -m "$BUILD_DIR")" == "$ROOT/build" ]] || fail "构建目录不安全"
    find "$ROOT/build" -mindepth 1 -maxdepth 1 -exec rm -rf -- {} + 2>/dev/null || true
    rm -f -- "$ROOT/deploy.env"
    ;;
  help|-h|--help)
    cat <<EOF
RUNTIME-AMD 独立部署（VAAPI 硬解 -> HIP 预处理 -> MIGraphX GPU 推理 -> VAAPI H264 硬编 -> RTMP）
  $0 preflight
  $0 deps                              # 准备 onnxruntime-migraphx + executable GPU 运行时
  $0 build
  $0 install <config.ini> [task-name]
  $0 add <task-name> <config.ini>      # 多 RTSP / 多进程，每进程可配置多 ONNX 模型
  $0 start|stop|restart|status <task-name>
  $0 remove <task-name>
环境变量:
  EASYAIOT_AMD_DEPS_DIR=...            # 依赖目录，默认 $ROOT/deps
  EASYAIOT_AMD_GUFO_RUNTIME=...        # 复用已有 hipBLASLt 等库，默认 $HOME/gufo/runtime
EOF
    ;;
  *) fail "未知操作: $ACTION" ;;
esac
