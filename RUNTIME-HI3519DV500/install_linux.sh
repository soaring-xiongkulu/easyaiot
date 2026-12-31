#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ACTION="${1:-help}"
ARG1="${2:-}"
ARG2="${3:-}"
DEFAULT_PREFIX="/opt/easyaiot/RUNTIME-HI3519DV500"
PREFIX="${EASYAIOT_HI3519DV500_INSTALL_DIR:-${EASYAIOT_HISI_INSTALL_DIR:-$DEFAULT_PREFIX}}"
CONFIG_DIR="${EASYAIOT_HI3519DV500_CONFIG_DIR:-${EASYAIOT_HISI_CONFIG_DIR:-/etc/easyaiot/runtime-hi3519dv500}}"
ENV_FILE="${EASYAIOT_HI3519DV500_ENV_FILE:-${EASYAIOT_HISI_ENV_FILE:-${CONFIG_DIR}/runtime.env}}"
DEPS_DIR="${EASYAIOT_HISI_DEPS_DIR:-/opt/easyaiot/hisi-deps}"
BUILD_DIR="${EASYAIOT_HI3519DV500_BUILD_DIR:-${EASYAIOT_HISI_BUILD_DIR:-${ROOT}/build}}"
SERVICE="${EASYAIOT_HI3519DV500_SERVICE_NAME:-${EASYAIOT_HISI_SERVICE_NAME:-easyaiot-runtime-hi3519dv500}}"
SYSTEMD_DIR="${EASYAIOT_HI3519DV500_SYSTEMD_DIR:-${EASYAIOT_HISI_SYSTEMD_DIR:-/etc/systemd/system}}"
UNIT="$SYSTEMD_DIR/${SERVICE}@.service"

info() { echo "[HISI] $*"; }
fail() { echo "[HISI 失败] $*" >&2; exit 1; }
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
  [[ "$DEPS_DIR" == /* && "$DEPS_DIR" != / && "$DEPS_DIR" != /opt ]] || fail "依赖目录不安全: $DEPS_DIR"
}

first_existing_dir() {
  local candidate
  for candidate in "$@"; do
    [[ -n "$candidate" && -d "$candidate" ]] && { printf '%s\n' "$candidate"; return 0; }
  done
  return 1
}

detect_sources() {
  SDK_DIR="${EASYAIOT_HISI_SDK_DIR:-}"
  if [[ -z "$SDK_DIR" ]]; then
    SDK_DIR="$(first_existing_dir \
      "${ROOT}/deps/hisi-sdk" \
      "/opt/easyaiot/hisi-sdk" \
      "${HISI_NVR_DIR:-}/edge-nvr/platforms/hi3519/app/hi19dv500sdk" \
      || true)"
  fi
  THIRDPART_DIR="${EASYAIOT_HISI_THIRDPART_DIR:-}"
  if [[ -z "$THIRDPART_DIR" ]]; then
    THIRDPART_DIR="$(first_existing_dir \
      "${ROOT}/deps/hisi-thirdpart" \
      "${HISI_NVR_DIR:-}/edge-nvr/platforms/hi3519/app/thirdpart" \
      || true)"
  fi
}

build() {
  EASYAIOT_HISI_DEPS_DIR="$DEPS_DIR" \
  EASYAIOT_HISI_SDK_DIR="${SDK_DIR:-}" \
  EASYAIOT_HISI_THIRDPART_DIR="${THIRDPART_DIR:-}" \
  bash "$ROOT/scripts/build_linux.sh"
}

install_shared_libs() {
  local dest="$1"
  as_root install -d "$dest"
  copy_glob() {
    local pattern="$1"
    shift
    local dir file
    for dir in "$@"; do
      [[ -n "$dir" && -d "$dir" ]] || continue
      for file in "$dir"/$pattern; do
        [[ -e "$file" || -L "$file" ]] || continue
        as_root cp -a "$file" "$dest/"
      done
    done
  }
  if [[ -n "${THIRDPART_DIR:-}" ]]; then
    copy_glob 'libavformat.so*' "$THIRDPART_DIR/ffmpeg/lib"
    copy_glob 'libavcodec.so*' "$THIRDPART_DIR/ffmpeg/lib"
    copy_glob 'libavutil.so*' "$THIRDPART_DIR/ffmpeg/lib"
    copy_glob 'libswscale.so*' "$THIRDPART_DIR/ffmpeg/lib"
    copy_glob 'libswresample.so*' "$THIRDPART_DIR/ffmpeg/lib"
    copy_glob 'libcurl.so*' "$THIRDPART_DIR/curl/lib"
    copy_glob 'libssl.so*' "$THIRDPART_DIR/openssl/lib"
    copy_glob 'libcrypto.so*' "$THIRDPART_DIR/openssl/lib"
    copy_glob 'librtmp.so*' "$THIRDPART_DIR/rtmpdump/lib"
  fi
  if [[ -n "${SDK_DIR:-}" ]]; then
    copy_glob 'libss_mpi.so*' "$SDK_DIR/lib"
    copy_glob 'libss_mpi_sysbind.so*' "$SDK_DIR/lib"
    copy_glob 'libss_mpi_sysmem.so*' "$SDK_DIR/lib"
    copy_glob 'libss_mpi_ive.so*' "$SDK_DIR/lib"
    copy_glob 'libss_mpi_km.so*' "$SDK_DIR/lib"
    copy_glob 'libsvp_acl*.so*' "$SDK_DIR/lib"
    copy_glob 'libsvp_aicpu*.so*' "$SDK_DIR/lib"
    copy_glob 'libsecurec.so*' "$SDK_DIR/lib"
    copy_glob 'libprotobuf-c.so*' "$SDK_DIR/lib"
    copy_glob 'libss_tde.so*' "$SDK_DIR/lib"
    copy_glob 'libss_ivs*.so*' "$SDK_DIR/lib"
  fi
}

write_env_files() {
  local ld="$DEPS_DIR/lib:$DEPS_DIR"
  [[ -n "${LD_LIBRARY_PATH:-}" ]] && ld="$ld:$LD_LIBRARY_PATH"

  local deps_env_tmp
  deps_env_tmp="$(mktemp)"
  {
    echo "EASYAIOT_HISI_DEPS_DIR=\"${DEPS_DIR}\""
    echo "LD_LIBRARY_PATH=\"${ld}\""
  } > "$deps_env_tmp"
  as_root install -m 0644 "$deps_env_tmp" "$DEPS_DIR/env.sh"

  local env_tmp
  env_tmp="$(mktemp)"
  {
    echo "EASYAIOT_HISI_DEPS_DIR=\"${DEPS_DIR}\""
    echo "EASYAIOT_HISI_SDK_DIR=\"${SDK_DIR:-}\""
    echo "LD_LIBRARY_PATH=\"${ld}\""
  } > "$env_tmp"
  as_root install -d "$CONFIG_DIR" "$(dirname "$ENV_FILE")"
  as_root install -m 0644 "$env_tmp" "$ENV_FILE"
  sed -i 's/^/export /' "$env_tmp"
  as_root install -m 0644 "$env_tmp" "$PREFIX/env.sh"
  rm -f -- "$deps_env_tmp" "$env_tmp"
}

install_files() {
  detect_sources
  as_root install -d "$SYSTEMD_DIR" "$PREFIX/bin" "$PREFIX/models" "$PREFIX/config" "$CONFIG_DIR" "$DEPS_DIR/lib"
  [[ "$BUILD_DIR/RUNTIME" -ef "$PREFIX/bin/RUNTIME" ]] || as_root install -m 0755 "$BUILD_DIR/RUNTIME" "$PREFIX/bin/RUNTIME"
  if [[ "$(realpath -m "$PREFIX")" != "$ROOT" ]]; then
    as_root install -m 0644 "$ROOT/config/config.example.ini" "$PREFIX/config/config.example.ini"
    local model
    for model in "$ROOT"/models/*.om "$ROOT"/models/*.names; do
      [[ -f "$model" ]] || continue
      as_root install -m 0644 "$model" "$PREFIX/models/"
    done
  fi
  [[ ! -f "$BUILD_DIR/VERSION" ]] || as_root install -m 0644 "$BUILD_DIR/VERSION" "$PREFIX/VERSION"
  install_shared_libs "$DEPS_DIR/lib"
  write_env_files
  local unit_tmp
  unit_tmp="$(mktemp)"
  sed -e "s|@PREFIX@|$PREFIX|g" -e "s|@CONFIG_DIR@|$CONFIG_DIR|g" \
      -e "s|@ENV_FILE@|$ENV_FILE|g" \
      "$ROOT/systemd/easyaiot-runtime-hi3519dv500@.service" > "$unit_tmp"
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
  grep -Eqi '^[[:space:]]*model_path(_[0-9]+)?[[:space:]]*=[[:space:]]*.*\.om[[:space:]]*$' "$source" \
    || fail "配置必须包含 .om 模型；不会回退 CPU"
  grep -Eqi '^[[:space:]]*require_vdec[[:space:]]*=[[:space:]]*true[[:space:]]*$' "$source" \
    || fail "配置必须显式 require_vdec=true"
  grep -Eqi '^[[:space:]]*require_svp[[:space:]]*=[[:space:]]*true[[:space:]]*$' "$source" \
    || fail "配置必须显式 require_svp=true"
  grep -Eqi '^[[:space:]]*require_venc[[:space:]]*=[[:space:]]*true[[:space:]]*$' "$source" \
    || fail "配置必须显式 require_venc=true"
  grep -Eqi '^[[:space:]]*encoder[[:space:]]*=[[:space:]]*h264_venc[[:space:]]*$' "$source" \
    || fail "配置必须使用 encoder=h264_venc（禁止软件编码回退）"
  grep -Eqi '^[[:space:]]*decoder[[:space:]]*=[[:space:]]*(h264_vdec|hevc_vdec)' "$source" \
    || fail "配置必须使用 decoder=h264_vdec,hevc_vdec"
  validate_paths
  [[ -x "$BUILD_DIR/RUNTIME" ]] || build
  install_files
  EASYAIOT_HISI_DEPS_DIR="$DEPS_DIR" EASYAIOT_HISI_SDK_DIR="${SDK_DIR:-}" \
    EASYAIOT_HISI_THIRDPART_DIR="${THIRDPART_DIR:-}" bash "$ROOT/scripts/hisi_preflight.sh"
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
  build) detect_sources; build ;;
  preflight) detect_sources; EASYAIOT_HISI_DEPS_DIR="$DEPS_DIR" EASYAIOT_HISI_SDK_DIR="${SDK_DIR:-}" \
    EASYAIOT_HISI_THIRDPART_DIR="${THIRDPART_DIR:-}" bash "$ROOT/scripts/hisi_preflight.sh" --build ;;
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
RUNTIME-HI3519DV500 独立部署（MPP VDEC -> VPSS -> SVP ACL OM 推理 -> MPP VENC H264 -> RTMP）
  $0 preflight
  $0 build
  $0 install <config.ini> [task-name]
  $0 add <task-name> <config.ini>
  $0 start|stop|restart|status <task-name>
  $0 remove <task-name>
环境变量:
  EASYAIOT_HISI_SDK_DIR=...            # 海思 SDK（含 include/ 与 lib/）
  EASYAIOT_HISI_THIRDPART_DIR=...      # NVR thirdpart（含 ffmpeg/ curl/ json/）
  EASYAIOT_HISI_DEPS_DIR=...           # 运行时依赖库目录，默认 /opt/easyaiot/hisi-deps
  EASYAIOT_HI3519DV500_INSTALL_DIR=...        # 安装目录，默认 $DEFAULT_PREFIX
EOF
    ;;
  *) fail "未知操作: $ACTION" ;;
esac
