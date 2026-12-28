#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ACTION="${1:-install}"
ACTION_ARG="${2:-}"
PREFIX="${EASYAIOT_RK3568_INSTALL_DIR:-/opt/easyaiot/RUNTIME-RK3568}"
CONFIG_DIR="${EASYAIOT_RK3568_CONFIG_DIR:-/etc/easyaiot}"
STATE_DIR="${EASYAIOT_RK3568_STATE_DIR:-${CONFIG_DIR}/runtime-rk3568}"
MANIFEST_FILE="${STATE_DIR}/tasks.json"
TASK_CONFIG_DIR="${STATE_DIR}/tasks"
TASK_STATE_FILE="${STATE_DIR}/tasks.tsv"
LEGACY_CONFIG_FILE="${EASYAIOT_RK3568_CONFIG_FILE:-${CONFIG_DIR}/runtime-rk3568.ini}"
SERVICE_BASENAME="${EASYAIOT_RK3568_SERVICE_NAME:-easyaiot-runtime-rk3568}"
UNIT_FILE="${EASYAIOT_RK3568_UNIT_FILE:-/etc/systemd/system/${SERVICE_BASENAME}@.service}"
LEGACY_UNIT_FILE="/etc/systemd/system/${SERVICE_BASENAME}.service"
EDGE_AGENT_CONFIG="${STATE_DIR}/edge-agent.json"
EDGE_AGENT_STATE="${STATE_DIR}/edge-agent-state.json"
EDGE_AGENT_UNIT="/etc/systemd/system/${SERVICE_BASENAME}-edge-agent.service"
FRPC_CONFIG="${STATE_DIR}/frpc.toml"
FRPC_BIN="${PREFIX}/bin/frpc"
FRPC_UNIT="/etc/systemd/system/${SERVICE_BASENAME}-frpc.service"
BIN="${PREFIX}/bin/RUNTIME"
BENCH="${PREFIX}/bin/RUNTIME-RK3568-BENCH"
RUN_DIR="${PREFIX}/run"
LOG_DIR="${EASYAIOT_RK3568_LOG_DIR:-/var/log/easyaiot/runtime-rk3568}"
MANIFEST_TOOL="${ROOT}/scripts/standalone_manifest.py"
PROBE_TOOL="${ROOT}/scripts/rtsp_probe.py"
TEST_FEED_SCRIPT="${PREFIX}/scripts/rtsp_test_feed.py"
TEST_FEED_SERVICE_BASENAME="${EASYAIOT_RK3568_TEST_FEED_SERVICE_NAME:-easyaiot-rk3568-test-feed}"
TEST_FEED_UNIT="${EASYAIOT_RK3568_TEST_FEED_UNIT_FILE:-/etc/systemd/system/${TEST_FEED_SERVICE_BASENAME}.service}"
TEST_FEED_URL="rtsp://127.0.0.1:18554/smoke"
TEST_FEED_URL_2="rtsp://127.0.0.1:18554/smoke2"
MANIFEST_SOURCE=""
PLAN_DIR=""
TMP_DIR=""
DOWNLOADED_MODEL=""
STREAM_PROBE_DONE=0

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m'

info() { echo -e "${BLUE}[RK3568]${NC} $*"; }
ok() { echo -e "${GREEN}[RK3568 OK]${NC} $*"; }
warn() { echo -e "${YELLOW}[RK3568 提示]${NC} $*"; }
fail() { echo -e "${RED}[RK3568 失败]${NC} $*" >&2; exit 1; }

cleanup() {
  if [[ -n "$TMP_DIR" && -d "$TMP_DIR" ]]; then
    rm -rf -- "$TMP_DIR"
  fi
}
trap cleanup EXIT

as_root() {
  if [[ "${EUID}" -eq 0 ]]; then
    "$@"
  elif command -v sudo >/dev/null 2>&1; then
    sudo "$@"
  else
    fail "该操作需要 root 权限；请使用 sudo 重新执行"
  fi
}

validate_paths() {
  [[ "$PREFIX" = /* && "$PREFIX" != "/" && "$PREFIX" != "/opt" ]] \
    || fail "安装目录必须是安全的绝对路径: $PREFIX"
  [[ "$STATE_DIR" = /* && "$STATE_DIR" != "/" && "$STATE_DIR" != "$CONFIG_DIR" ]] \
    || fail "任务状态目录必须是安全的绝对路径: $STATE_DIR"
  [[ "$LOG_DIR" = /* && "$LOG_DIR" != "/" && "$LOG_DIR" != "/var/log" ]] \
    || fail "日志目录必须是安全的绝对路径: $LOG_DIR"
  for path in "$PREFIX" "$STATE_DIR" "$LOG_DIR"; do
    [[ "$path" != *$'\n'* && "$path" != *' '* ]] \
      || fail "路径不能包含空格或换行: $path"
  done
}

systemd_running() {
  command -v systemctl >/dev/null 2>&1 && [[ -d /run/systemd/system ]]
}

ensure_build_toolchain() {
  local missing=0 needs_ffmpeg_dev=1
  for cmd in cmake c++ make pkg-config curl python3; do
    command -v "$cmd" >/dev/null 2>&1 || missing=1
  done
  if command -v pkg-config >/dev/null 2>&1; then
    if pkg-config --exists libavformat libavcodec libavutil; then
      needs_ffmpeg_dev=0
    else
      missing=1
    fi
    { pkg-config --exists opencv4 || pkg-config --exists opencv ||
      [[ -f /usr/include/opencv4/opencv2/core.hpp && -f /usr/include/opencv4/opencv2/imgproc.hpp &&
         -f /usr/include/opencv4/opencv2/imgcodecs.hpp ]]; } || missing=1
    { pkg-config --exists libglog || [[ -f /usr/include/glog/logging.h || -f /usr/local/include/glog/logging.h ]]; } \
      || missing=1
    { pkg-config --exists jsoncpp || [[ -f /usr/include/jsoncpp/json/json.h || -f /usr/local/include/jsoncpp/json/json.h ]]; } \
      || missing=1
  fi
  [[ "$missing" -eq 0 ]] && return 0

  if [[ "${EASYAIOT_RK3568_INSTALL_BUILD_DEPS:-1}" = "0" ]]; then
    fail "缺少本机编译工具；请安装 CMake、C++ 编译器、pkg-config、curl 与 Python 3"
  fi
  command -v apt-get >/dev/null 2>&1 \
    || fail "缺少编译工具且当前系统不是 apt 系；请先安装 CMake/C++、Python 3 及 OpenCV、FFmpeg、glog、jsoncpp 开发包"

  info "首次使用，正在补齐本机编译工具与通用开发包（不会安装其他 EasyAIoT 模块）"
  local packages=(build-essential cmake pkg-config curl ca-certificates python3
    libopencv-core-dev libopencv-imgproc-dev libopencv-imgcodecs-dev
    libgoogle-glog-dev libjsoncpp-dev libinih-dev libpugixml-dev)
  if [[ "$needs_ffmpeg_dev" -eq 1 ]]; then
    packages+=(libavformat-dev libavcodec-dev libavutil-dev)
  fi
  as_root env DEBIAN_FRONTEND=noninteractive apt-get update
  as_root env DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends "${packages[@]}"
}

preflight_build() { bash "$ROOT/scripts/rk3568_preflight.sh" --build; }
preflight_runtime() { bash "$ROOT/scripts/rk3568_preflight.sh"; }

prepare_build_dependencies() {
  bash "$ROOT/scripts/rk3568_preflight.sh" --devices
  ensure_build_toolchain
  bash "$ROOT/scripts/ensure_rknn_sdk.sh"
}

prompt_value() {
  local prompt="$1" value=""
  if [[ -t 0 ]]; then
    read -r -p "$prompt" value
  fi
  printf '%s' "$value"
}

download_legacy_model() {
  local url="${EASYAIOT_RK3568_MODEL_URL:-}"
  [[ -n "$url" ]] || return 1
  [[ "$url" != *$'\n'* && "$url" != *$'\r'* ]] || fail "模型下载地址不能包含换行"
  DOWNLOADED_MODEL="${TMP_DIR}/legacy-model.rknn"
  info "正在下载旧版单模型参数指定的 RKNN 模型"
  curl --fail --location --retry 3 --connect-timeout 15 --output "$DOWNLOADED_MODEL" "$url"
  [[ -s "$DOWNLOADED_MODEL" ]] || fail "下载到的 RKNN 模型为空"
  if [[ -n "${EASYAIOT_RK3568_MODEL_SHA256:-}" ]]; then
    local actual
    actual="$(sha256sum "$DOWNLOADED_MODEL" | awk '{print $1}')"
    [[ "$actual" == "${EASYAIOT_RK3568_MODEL_SHA256}" ]] || fail "RKNN 模型 SHA256 校验失败"
  fi
}

create_legacy_manifest() {
  local rtsp="$1" model="$2" classes="$3"
  [[ "$rtsp" == rtsp://* || "$rtsp" == rtsps://* ]] \
    || fail "旧版 EASYAIOT_RK3568_RTSP_URL 必须使用 rtsp:// 或 rtsps://"
  [[ -s "$model" && "$model" == *.rknn ]] || fail "旧版模型路径无效: $model"
  [[ -s "$classes" ]] || fail "类别文件不存在: $classes"
  MANIFEST_SOURCE="${TMP_DIR}/legacy.tasks.json"
  python3 "$MANIFEST_TOOL" legacy \
    --output "$MANIFEST_SOURCE" \
    --rtsp "$rtsp" \
    --model "$model" \
    --classes "$classes" \
    --device-id "${EASYAIOT_RK3568_DEVICE_ID:-rk3568-camera-001}" \
    --device-name "${EASYAIOT_RK3568_DEVICE_NAME:-RK3568独立摄像头}" \
    --control-port "${EASYAIOT_RK3568_CONTROL_PORT:-8123}"
  warn "已兼容旧版单 RTSP/单模型参数；后续建议直接维护 $MANIFEST_FILE"
}

ini_value() {
  local file="$1" section="$2" key="$3"
  awk -F= -v wanted_section="$section" -v wanted_key="$key" '
    /^\[/ { current=$0; gsub(/^\[|\]$/, "", current); next }
    current == wanted_section && $1 == wanted_key {
      sub(/^[^=]*=/, ""); print; exit
    }
  ' "$file"
}

legacy_ini_value() {
  ini_value "$LEGACY_CONFIG_FILE" "$1" "$2"
}

stream_probe_enabled() {
  [[ "${EASYAIOT_RK3568_SKIP_STREAM_CHECK:-0}" != "1" ]]
}

probe_stream_url() {
  local task_id="$1" url="$2" manifest_hint="$3"
  [[ -n "$url" ]] || fail "任务 $task_id 缺少 rtsp_url（请检查 $manifest_hint）"
  [[ -f "$PROBE_TOOL" ]] || fail "缺少 RTSP 探测脚本: $PROBE_TOOL"
  local timeout="${EASYAIOT_RK3568_STREAM_CHECK_TIMEOUT:-5}"
  local output="" status=0
  output="$(python3 "$PROBE_TOOL" --timeout "$timeout" "$url" 2>&1)" || status=$?
  if [[ "$status" -eq 0 ]]; then
    info "任务 $task_id RTSP 探测通过: $output"
    return 0
  fi
  {
    echo -e "${RED}[RK3568 失败]${NC} 任务 $task_id 的 RTSP 视频流不可用，已中止部署/启动（未改动服务）"
    echo "  探测结果: $output"
    echo -e "${YELLOW}[RK3568 修复指引]${NC}"
    echo "  1) 修改任务清单里的 RTSP 地址：$manifest_hint"
    echo "     找到 tasks 中 id=$task_id 的 rtsp_url，替换为真机可达的摄像头地址"
    echo "     格式：rtsp://用户名:密码@摄像头IP:554/路径"
    echo "  2) 在 RK3568 本机验证地址（应输出 h264 或 hevc）："
    echo "     ffprobe -v error -rtsp_transport tcp '<新地址>'"
    echo "  3) 重新执行部署："
    echo "     sudo bash $ROOT/install_linux.sh update $manifest_hint"
    echo "     只检查清单中全部视频流："
    echo "     sudo bash $ROOT/install_linux.sh probe $manifest_hint"
    echo "  4) 暂时没有摄像头时，用本机测试流完成硬件验收："
    echo "     sudo bash $ROOT/install_linux.sh test-feed install"
    echo "     sudo bash $ROOT/install_linux.sh install $ROOT/config/standalone.tasks.local-test.json"
    echo "  5) 摄像头暂时离线、只想先完成安装："
    echo "     EASYAIOT_RK3568_SKIP_STREAM_CHECK=1 重试原命令"
    if [[ "$output" == *"示例占位凭据"* || "$output" == *"user:password"* ]]; then
      echo "  说明：当前地址仍包含示例占位凭据 user:password，请先替换为真实摄像头地址"
    fi
  } >&2
  exit 1
}

probe_plan_streams() {
  if ! stream_probe_enabled; then
    warn "已跳过 RTSP 视频流探测（EASYAIOT_RK3568_SKIP_STREAM_CHECK=1）"
    STREAM_PROBE_DONE=1
    return 0
  fi
  local task_id control_port config
  while IFS=$'\t' read -r task_id control_port; do
    [[ -n "$task_id" ]] || continue
    config="${PLAN_DIR}/tasks/${task_id}.ini"
    [[ -s "$config" ]] || fail "任务计划缺少配置: $config"
    probe_stream_url "$task_id" "$(ini_value "$config" video rtsp_url)" "$MANIFEST_SOURCE"
  done <"${PLAN_DIR}/tasks.tsv"
  STREAM_PROBE_DONE=1
}

probe_installed_streams() {
  local target="${1:-}"
  if ! stream_probe_enabled; then
    warn "已跳过 RTSP 视频流探测（EASYAIOT_RK3568_SKIP_STREAM_CHECK=1）"
    STREAM_PROBE_DONE=1
    return 0
  fi
  require_task_state
  validate_target_task "$target"
  local task_id control_port config
  while IFS=$'\t' read -r task_id control_port; do
    [[ -n "$task_id" ]] || continue
    config="$TASK_CONFIG_DIR/${task_id}.ini"
    [[ -s "$config" ]] || fail "任务配置不存在: $config"
    probe_stream_url "$task_id" "$(ini_value "$config" video rtsp_url)" "$MANIFEST_FILE"
  done < <(selected_task_rows "$target")
  STREAM_PROBE_DONE=1
}

resolve_manifest_source() {
  local explicit="${ACTION_ARG:-${EASYAIOT_RK3568_MANIFEST:-}}"
  if [[ -n "$explicit" ]]; then
    MANIFEST_SOURCE="$explicit"
  elif [[ -n "${EASYAIOT_RK3568_RTSP_URL:-}" ]]; then
    local model="${EASYAIOT_RK3568_MODEL_PATH:-}"
    if [[ -z "$model" && -n "${EASYAIOT_RK3568_MODEL_URL:-}" ]]; then
      download_legacy_model
      model="$DOWNLOADED_MODEL"
    fi
    create_legacy_manifest \
      "${EASYAIOT_RK3568_RTSP_URL}" \
      "$model" \
      "${EASYAIOT_RK3568_CLASSES_PATH:-${ROOT}/models/coco.names}"
    return 0
  elif [[ -s "$MANIFEST_FILE" ]]; then
    MANIFEST_SOURCE="$MANIFEST_FILE"
    info "使用已安装任务清单: $MANIFEST_FILE"
  elif [[ -s "$LEGACY_CONFIG_FILE" ]]; then
    local rtsp model classes
    rtsp="$(legacy_ini_value video rtsp_url)"
    model="$(legacy_ini_value ai model_path)"
    classes="$(legacy_ini_value ai classes_path)"
    create_legacy_manifest "$rtsp" "$model" "${classes:-${ROOT}/models/coco.names}"
    warn "检测到旧版单进程配置，已迁移为任务清单"
    return 0
  else
    MANIFEST_SOURCE="$(prompt_value '请输入 RK3568 任务清单路径（JSON）: ')"
  fi

  [[ -n "$MANIFEST_SOURCE" ]] || fail "未提供任务清单。先复制并编辑示例：cp RUNTIME-RK3568/config/standalone.tasks.example.json ./rk3568.tasks.json"
  if [[ "$MANIFEST_SOURCE" != /* ]]; then
    MANIFEST_SOURCE="$(pwd)/${MANIFEST_SOURCE}"
  fi
  [[ -s "$MANIFEST_SOURCE" ]] || fail "任务清单不存在或为空: $MANIFEST_SOURCE"
}

compile_task_plan() {
  command -v python3 >/dev/null 2>&1 || fail "任务清单编译需要 Python 3"
  [[ -x "$MANIFEST_TOOL" || -f "$MANIFEST_TOOL" ]] || fail "任务清单编译器不存在: $MANIFEST_TOOL"
  PLAN_DIR="${TMP_DIR}/plan"
  python3 "$MANIFEST_TOOL" compile \
    --manifest "$MANIFEST_SOURCE" \
    --output "$PLAN_DIR" \
    --prefix "$PREFIX" \
    --log-dir "$LOG_DIR" \
    --default-classes "$ROOT/models/coco.names"
}

build_runtime() {
  info "编译 RK3568 专用 MPP/RGA/RKNN 运行时"
  bash "$ROOT/scripts/build_linux.sh"
  [[ -x "$ROOT/build/RUNTIME" ]] || fail "编译完成但未找到 RUNTIME"
  [[ -x "$ROOT/build/RUNTIME-RK3568-BENCH" ]] || fail "编译完成但未找到基准程序"
}

check_planned_models() {
  local probe_dir="${TMP_DIR}/rknn-check"
  local probe="${probe_dir}/bin/RUNTIME-RK3568-BENCH"
  local key source_model status
  info "用板端 RKNN 运行库试加载任务模型"
  # 从临时安装目录运行，使用安装后的动态库搜索路径。
  cmake --install "$ROOT/build" --prefix "$probe_dir" >/dev/null
  while IFS=$'\t' read -r key source_model; do
    status=0
    (ulimit -c 0; as_root "$probe" --check-model "$source_model") || status=$?
    if [[ "$status" -ne 0 ]]; then
      fail "RKNN 模型自检失败: $key（退出码 $status）。请核对板端 librknnrt、RKNPU 驱动与模型版本。"
    fi
  done <"${PLAN_DIR}/model-checks.tsv"
}

same_path() {
  [[ "$(readlink -f "$1" 2>/dev/null || printf '%s' "$1")" == \
     "$(readlink -f "$2" 2>/dev/null || printf '%s' "$2")" ]]
}

install_runtime_files() {
  info "安装独立运行文件、共享模型与逐路任务配置"
  as_root cmake --install "$ROOT/build" --prefix "$PREFIX"
  as_root install -d "$PREFIX/config" "$PREFIX/models" "$PREFIX/scripts" \
    "$RUN_DIR" "$LOG_DIR" "$STATE_DIR" "$TASK_CONFIG_DIR"
  # 仓库位于 /opt/easyaiot 时，默认安装目录就是模块源码目录。
  if [[ ! "$ROOT" -ef "$PREFIX" ]]; then
    as_root install -m 0644 "$ROOT/config/config.example.ini" "$PREFIX/config/config.example.ini"
    as_root install -m 0644 "$ROOT/config/standalone.tasks.example.json" "$PREFIX/config/standalone.tasks.example.json"
    as_root install -m 0644 "$ROOT/config/standalone.tasks.local-test.json" "$PREFIX/config/standalone.tasks.local-test.json"
    as_root install -m 0644 "$ROOT/README.md" "$PREFIX/README.md"
    as_root install -m 0755 "$ROOT/scripts/rk3568_preflight.sh" "$PREFIX/scripts/rk3568_preflight.sh"
    as_root install -m 0755 "$ROOT/scripts/smoke_runtime.sh" "$PREFIX/scripts/smoke_runtime.sh"
    as_root install -m 0755 "$ROOT/scripts/convert_rknn_model.py" "$PREFIX/scripts/convert_rknn_model.py"
    as_root install -m 0755 "$ROOT/scripts/prepare_yolov8n_rk3568.sh" "$PREFIX/scripts/prepare_yolov8n_rk3568.sh"
    as_root install -m 0755 "$ROOT/scripts/optimize_yolo_onnx.py" "$PREFIX/scripts/optimize_yolo_onnx.py"
    as_root install -m 0755 "$MANIFEST_TOOL" "$PREFIX/scripts/standalone_manifest.py"
    as_root install -m 0755 "$ROOT/scripts/rtsp_probe.py" "$PREFIX/scripts/rtsp_probe.py"
    as_root install -m 0755 "$ROOT/scripts/rtsp_test_feed.py" "$PREFIX/scripts/rtsp_test_feed.py"
    as_root install -m 0755 "$ROOT/scripts/edge_agent.py" "$PREFIX/scripts/edge_agent.py"
  fi

  local key source_model target_model source_classes target_classes
  while IFS=$'\t' read -r key source_model target_model source_classes target_classes; do
    [[ -n "$key" ]] || continue
    if ! same_path "$source_model" "$target_model"; then
      as_root install -m 0644 "$source_model" "$target_model"
    fi
    if ! same_path "$source_classes" "$target_classes"; then
      as_root install -m 0644 "$source_classes" "$target_classes"
    fi
    [[ -s "$target_model" ]] || fail "模型安装失败: $target_model"
    [[ -s "$target_classes" ]] || fail "类别文件安装失败: $target_classes"
    ok "模型就绪: $key → $target_model"
  done <"${PLAN_DIR}/models.tsv"

  # 这里只清理由本脚本生成的逐路 INI；用户清单、模型和日志均保留。
  as_root find "$TASK_CONFIG_DIR" -maxdepth 1 -type f -name '*.ini' -delete
  local task_id control_port
  while IFS=$'\t' read -r task_id control_port; do
    [[ -n "$task_id" ]] || continue
    as_root install -d "$LOG_DIR/$task_id" "$LOG_DIR/$task_id/alerts"
    as_root install -m 0640 "${PLAN_DIR}/tasks/${task_id}.ini" "$TASK_CONFIG_DIR/${task_id}.ini"
  done <"${PLAN_DIR}/tasks.tsv"
  as_root install -m 0640 "${PLAN_DIR}/tasks.tsv" "$TASK_STATE_FILE"
  as_root install -m 0640 "${PLAN_DIR}/manifest.json" "$MANIFEST_FILE"
  as_root install -m 0600 "${PLAN_DIR}/edge-agent.json" "$EDGE_AGENT_CONFIG"
  ok "任务清单已落地: $MANIFEST_FILE"
}

plan_flag() {
  local path="$1"
  python3 - "$PLAN_DIR/edge-agent.json" "$path" <<'PY'
import json, sys
value = json.load(open(sys.argv[1], encoding='utf-8'))
for key in sys.argv[2].split('.'):
    value = value.get(key) if isinstance(value, dict) else None
print('1' if value is True else '0')
PY
}

installed_flag() {
  local path="$1"
  [[ -s "$EDGE_AGENT_CONFIG" ]] || { echo 0; return; }
  python3 - "$EDGE_AGENT_CONFIG" "$path" <<'PY'
import json, sys
value = json.load(open(sys.argv[1], encoding='utf-8'))
for key in sys.argv[2].split('.'):
    value = value.get(key) if isinstance(value, dict) else None
print('1' if value is True else '0')
PY
}

ensure_edge_agent_dependency() {
  [[ "$(plan_flag enabled)" == "1" ]] || return 0
  python3 -c 'import paho.mqtt.client' >/dev/null 2>&1 && return 0
  info "安装 MQTT Agent 依赖 paho-mqtt"
  if command -v apt-get >/dev/null 2>&1; then
    as_root apt-get update
    as_root apt-get install -y python3-paho-mqtt python3-pip || true
  fi
  if ! python3 -c 'import paho.mqtt.client' >/dev/null 2>&1; then
    command -v pip3 >/dev/null 2>&1 || fail "缺少 pip3，无法安装 paho-mqtt"
    as_root pip3 install --break-system-packages 'paho-mqtt>=1.6.1,<3' \
      || as_root pip3 install 'paho-mqtt>=1.6.1,<3'
  fi
  python3 -c 'import paho.mqtt.client' >/dev/null 2>&1 || fail "paho-mqtt 安装失败"
}

install_frpc() {
  [[ "$(plan_flag remote_access.enabled)" == "1" ]] || return 0
  local source_binary download_url expected_sha version archive extract_dir actual
  IFS=$'\t' read -r source_binary download_url expected_sha version <"${PLAN_DIR}/frpc-source.tsv"
  if [[ -n "$source_binary" ]]; then
    [[ -x "$source_binary" ]] || fail "remote_access.frpc_binary 不可执行: $source_binary"
    as_root install -m 0755 "$source_binary" "$FRPC_BIN"
  else
    [[ -n "$download_url" ]] || fail "FRP 已启用但没有 frpc_binary 或 download_url"
    archive="${TMP_DIR}/frpc.tar.gz"
    info "下载 FRP ${version} arm64 客户端"
    curl --fail --location --retry 3 --connect-timeout 15 --output "$archive" "$download_url"
    if [[ -n "$expected_sha" ]]; then
      actual="$(sha256sum "$archive" | awk '{print $1}')"
      [[ "$actual" == "$expected_sha" ]] || fail "frpc 安装包 SHA256 校验失败"
    fi
    extract_dir="${TMP_DIR}/frpc-extract"
    mkdir -p "$extract_dir"
    tar -xzf "$archive" -C "$extract_dir"
    source_binary="$(find "$extract_dir" -type f -name frpc -perm -u+x -print -quit)"
    [[ -n "$source_binary" ]] || fail "frpc 安装包内未找到可执行文件"
    as_root install -m 0755 "$source_binary" "$FRPC_BIN"
  fi
  as_root install -m 0600 "${PLAN_DIR}/frpc.toml" "$FRPC_CONFIG"
  "$FRPC_BIN" verify -c "$FRPC_CONFIG" || fail "frpc.toml 校验失败"
  ok "FRP 客户端已就绪；服务入口和 SSH 隧道按清单独立启用"
}

install_edge_systemd_units() {
  command -v systemctl >/dev/null 2>&1 || return 0
  if [[ "$(plan_flag enabled)" == "1" ]]; then
    local agent_unit="${TMP_DIR}/${SERVICE_BASENAME}-edge-agent.service"
    cat >"$agent_unit" <<EOF
[Unit]
Description=EasyAIoT RK3568 MQTT edge management agent
Wants=network-online.target
After=network-online.target

[Service]
Type=simple
WorkingDirectory=${PREFIX}
ExecStart=/usr/bin/python3 ${PREFIX}/scripts/edge_agent.py --config ${EDGE_AGENT_CONFIG}
Restart=always
RestartSec=3
NoNewPrivileges=true
ProtectSystem=full
ReadWritePaths=${STATE_DIR} ${LOG_DIR}

[Install]
WantedBy=multi-user.target
EOF
    as_root install -m 0644 "$agent_unit" "$EDGE_AGENT_UNIT"
  elif [[ -f "$EDGE_AGENT_UNIT" ]]; then
    as_root rm -f -- "$EDGE_AGENT_UNIT"
  fi

  if [[ "$(plan_flag remote_access.enabled)" == "1" ]]; then
    local frpc_unit="${TMP_DIR}/${SERVICE_BASENAME}-frpc.service"
    cat >"$frpc_unit" <<EOF
[Unit]
Description=EasyAIoT RK3568 optional FRP remote access
Wants=network-online.target ${SERVICE_BASENAME}-edge-agent.service
After=network-online.target ${SERVICE_BASENAME}-edge-agent.service

[Service]
Type=simple
ExecStart=${FRPC_BIN} -c ${FRPC_CONFIG}
Restart=always
RestartSec=3
NoNewPrivileges=true
ProtectSystem=full

[Install]
WantedBy=multi-user.target
EOF
    as_root install -m 0644 "$frpc_unit" "$FRPC_UNIT"
  elif [[ -f "$FRPC_UNIT" ]]; then
    as_root rm -f -- "$FRPC_UNIT"
  fi
  systemd_running && as_root systemctl daemon-reload
}

stop_edge_services() {
  command -v systemctl >/dev/null 2>&1 || return 0
  as_root systemctl stop "${SERVICE_BASENAME}-frpc.service" >/dev/null 2>&1 || true
  as_root systemctl stop "${SERVICE_BASENAME}-edge-agent.service" >/dev/null 2>&1 || true
}

start_edge_services() {
  systemd_running || {
    [[ "$(installed_flag enabled)" == "1" ]] \
      && warn "当前系统没有 systemd；推理任务可运行，但 MQTT Agent/FRP 需手动守护"
    return 0
  }
  if [[ "$(installed_flag enabled)" == "1" ]]; then
    as_root systemctl enable --now "${SERVICE_BASENAME}-edge-agent.service"
    ok "MQTT 边缘 Agent 已启动"
  fi
  if [[ "$(installed_flag remote_access.enabled)" == "1" ]]; then
    as_root systemctl enable --now "${SERVICE_BASENAME}-frpc.service"
    ok "可选 FRP 远程访问已启动"
  fi
}

edge_services_status() {
  [[ "$(installed_flag enabled)" == "1" ]] || { info "MQTT 平台纳管：未启用"; return 0; }
  if systemd_running && systemctl is-active --quiet "${SERVICE_BASENAME}-edge-agent.service"; then
    ok "MQTT 平台纳管：在线"
  else
    warn "MQTT 平台纳管：Agent 未运行"
  fi
  if [[ "$(installed_flag remote_access.enabled)" == "1" ]]; then
    if systemd_running && systemctl is-active --quiet "${SERVICE_BASENAME}-frpc.service"; then
      ok "FRP 远程访问：在线"
    else
      warn "FRP 远程访问：未连接"
    fi
  else
    info "FRP 远程访问：按清单关闭"
  fi
}

install_systemd_template() {
  command -v systemctl >/dev/null 2>&1 || return 0
  local generated="${TMP_DIR}/${SERVICE_BASENAME}@.service"
  cat >"$generated" <<EOF
[Unit]
Description=EasyAIoT RK3568 AI runtime stream %i
Wants=network-online.target
After=network-online.target

[Service]
Type=simple
# RUNTIME 未设置 POST_ENABLED 时按 true 处理，而板端没有 Nacos/POST：保持关闭让告警直接发布，
# 不必先等探活失败再按旁路直发（POST_FAIL_STRATEGY=closed 时甚至会全部抑制）。
# 确需接入中心 POST 的定制后处理时，用 drop-in 覆盖（systemctl edit）。
Environment=POST_ENABLED=false
WorkingDirectory=${PREFIX}
ExecStart=${BIN} ${TASK_CONFIG_DIR}/%i.ini
Restart=on-failure
RestartSec=2
TimeoutStopSec=20
KillSignal=SIGTERM
LimitNOFILE=1048576
LimitMEMLOCK=infinity
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF
  as_root install -m 0644 "$generated" "$UNIT_FILE"
  if systemd_running; then
    as_root systemctl daemon-reload
  fi
}

require_task_state() {
  [[ -s "$TASK_STATE_FILE" ]] || fail "尚无已安装任务；请先执行 install <任务清单.json>"
}

task_exists() {
  local wanted="$1"
  awk -F'\t' -v wanted="$wanted" '$1 == wanted { found=1 } END { exit !found }' "$TASK_STATE_FILE"
}

validate_target_task() {
  local target="${1:-}"
  [[ -z "$target" ]] && return 0
  [[ "$target" =~ ^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$ ]] || fail "任务 ID 非法: $target"
  task_exists "$target" || fail "未找到任务: $target"
}

selected_task_rows() {
  local target="${1:-}"
  if [[ -z "$target" ]]; then
    cat "$TASK_STATE_FILE"
  else
    awk -F'\t' -v wanted="$target" '$1 == wanted' "$TASK_STATE_FILE"
  fi
}

instance_name() { printf '%s@%s.service' "$SERVICE_BASENAME" "$1"; }
pid_file() { printf '%s/%s.pid' "$RUN_DIR" "$1"; }
task_log_file() { printf '%s/%s/runtime.log' "$LOG_DIR" "$1"; }

stop_legacy_service() {
  local legacy_pid_file="${RUN_DIR}/${SERVICE_BASENAME}.pid" legacy_pid=""
  if systemd_running && [[ -f "$LEGACY_UNIT_FILE" ]]; then
    as_root systemctl stop "${SERVICE_BASENAME}.service" >/dev/null 2>&1 || true
    as_root systemctl disable "${SERVICE_BASENAME}.service" >/dev/null 2>&1 || true
  fi
  if [[ -s "$legacy_pid_file" ]]; then
    legacy_pid="$(cat "$legacy_pid_file" 2>/dev/null || true)"
    if [[ "$legacy_pid" =~ ^[0-9]+$ ]] && kill -0 "$legacy_pid" 2>/dev/null; then
      as_root kill "$legacy_pid" 2>/dev/null || true
    fi
    as_root rm -f -- "$legacy_pid_file"
  fi
  if [[ -f "$LEGACY_UNIT_FILE" ]]; then
    as_root rm -f -- "$LEGACY_UNIT_FILE"
    if systemd_running; then
      as_root systemctl daemon-reload
    fi
    warn "已移除旧版单进程服务，迁移到逐路服务实例"
  fi
}

fallback_running() {
  local file
  file="$(pid_file "$1")"
  [[ -s "$file" ]] || return 1
  local pid
  pid="$(cat "$file" 2>/dev/null || true)"
  [[ "$pid" =~ ^[0-9]+$ ]] && kill -0 "$pid" 2>/dev/null
}

stop_fallback_task() {
  local task_id="$1" file pid
  file="$(pid_file "$task_id")"
  if fallback_running "$task_id"; then
    pid="$(cat "$file")"
    as_root kill "$pid" 2>/dev/null || true
    for _ in $(seq 1 20); do
      kill -0 "$pid" 2>/dev/null || break
      sleep 0.25
    done
    if kill -0 "$pid" 2>/dev/null; then
      as_root kill -KILL "$pid" 2>/dev/null || true
    fi
  fi
  as_root rm -f -- "$file"
}

service_stop() {
  local target="${1:-}"
  [[ -s "$TASK_STATE_FILE" ]] || return 0
  validate_target_task "$target"
  local task_id control_port
  while IFS=$'\t' read -r task_id control_port; do
    [[ -n "$task_id" ]] || continue
    if systemd_running && [[ -f "$UNIT_FILE" ]]; then
      as_root systemctl stop "$(instance_name "$task_id")" >/dev/null 2>&1 || true
    fi
    stop_fallback_task "$task_id"
  done < <(selected_task_rows "$target")
}

disable_installed_instances() {
  [[ -s "$TASK_STATE_FILE" ]] || return 0
  command -v systemctl >/dev/null 2>&1 || return 0
  local task_id control_port
  while IFS=$'\t' read -r task_id control_port; do
    [[ -n "$task_id" ]] || continue
    as_root systemctl disable "$(instance_name "$task_id")" >/dev/null 2>&1 || true
  done <"$TASK_STATE_FILE"
}

service_start() {
  local target="${1:-}"
  [[ -x "$BIN" ]] || fail "运行程序不存在，请先执行 install: $BIN"
  require_task_state
  validate_target_task "$target"
  preflight_runtime
  if [[ "$STREAM_PROBE_DONE" -eq 0 ]]; then
    if stream_probe_enabled; then
      local probe_task_id probe_control_port probe_file
      while IFS=$'\t' read -r probe_task_id probe_control_port; do
        [[ -n "$probe_task_id" ]] || continue
        if systemd_running && [[ -f "$UNIT_FILE" ]] &&
           systemctl is-active --quiet "$(instance_name "$probe_task_id")"; then
          continue
        fi
        fallback_running "$probe_task_id" && continue
        probe_file="$TASK_CONFIG_DIR/${probe_task_id}.ini"
        [[ -s "$probe_file" ]] || fail "任务配置不存在: $probe_file"
        probe_stream_url "$probe_task_id" "$(ini_value "$probe_file" video rtsp_url)" "$MANIFEST_FILE"
      done < <(selected_task_rows "$target")
    else
      warn "已跳过 RTSP 视频流探测（EASYAIOT_RK3568_SKIP_STREAM_CHECK=1）"
    fi
    STREAM_PROBE_DONE=1
  fi
  as_root install -d "$RUN_DIR" "$LOG_DIR"

  local task_id control_port file log_file
  while IFS=$'\t' read -r task_id control_port; do
    [[ -n "$task_id" ]] || continue
    file="$TASK_CONFIG_DIR/${task_id}.ini"
    log_file="$(task_log_file "$task_id")"
    [[ -s "$file" ]] || fail "任务配置不存在: $file"
    as_root install -d "$LOG_DIR/$task_id"
    if systemd_running && [[ -f "$UNIT_FILE" ]]; then
      as_root systemctl enable --now "$(instance_name "$task_id")" >/dev/null
    else
      if fallback_running "$task_id"; then
        warn "任务 $task_id 已经运行"
        continue
      fi
      # 与 systemd 单元的 Environment=POST_ENABLED=false 保持一致（见 install_systemd_template）
      as_root env POST_ENABLED="${POST_ENABLED:-false}" bash -c 'nohup "$1" "$2" >>"$3" 2>&1 & echo $! >"$4"' \
        _ "$BIN" "$file" "$log_file" "$(pid_file "$task_id")"
    fi
    ok "任务已启动: $task_id（RTSP 独立进程，控制端口 $control_port）"
  done < <(selected_task_rows "$target")
}

service_status() {
  local target="${1:-}" failed=0 state
  require_task_state
  validate_target_task "$target"
  local task_id control_port
  while IFS=$'\t' read -r task_id control_port; do
    [[ -n "$task_id" ]] || continue
    if systemd_running && [[ -f "$UNIT_FILE" ]]; then
      state="$(systemctl is-active "$(instance_name "$task_id")" 2>/dev/null || true)"
      if [[ "$state" == "active" ]]; then
        ok "$task_id：运行中，health=http://127.0.0.1:${control_port}/health"
      else
        warn "$task_id：$state"
        failed=1
      fi
    elif fallback_running "$task_id"; then
      ok "$task_id：运行中，PID=$(cat "$(pid_file "$task_id")")，health=http://127.0.0.1:${control_port}/health"
    else
      warn "$task_id：未运行"
      failed=1
    fi
  done < <(selected_task_rows "$target")
  return "$failed"
}

service_logs() {
  local target="${1:-}"
  require_task_state
  validate_target_task "$target"
  if systemd_running && [[ -f "$UNIT_FILE" ]]; then
    local args=() task_id control_port
    while IFS=$'\t' read -r task_id control_port; do
      [[ -n "$task_id" ]] && args+=( -u "$(instance_name "$task_id")" )
    done < <(selected_task_rows "$target")
    if [[ -t 1 && "${EASYAIOT_RK3568_LOG_FOLLOW:-1}" = "1" ]]; then
      as_root journalctl "${args[@]}" -n 200 -f
    else
      as_root journalctl "${args[@]}" -n 200 --no-pager
    fi
    return 0
  fi

  local task_id control_port log_file
  while IFS=$'\t' read -r task_id control_port; do
    [[ -n "$task_id" ]] || continue
    log_file="$(task_log_file "$task_id")"
    echo "===== $task_id ====="
    [[ -f "$log_file" ]] && tail -n 200 "$log_file" || warn "日志尚未生成: $log_file"
  done < <(selected_task_rows "$target")
  if [[ -n "$target" && -t 1 && "${EASYAIOT_RK3568_LOG_FOLLOW:-1}" = "1" ]]; then
    tail -n 200 -f "$(task_log_file "$target")"
  fi
}

verify_one_task() {
  local task_id="$1" control_port="$2" health=""
  local endpoint="http://127.0.0.1:${control_port}/health"
  info "等待任务 $task_id 的硬件流水线就绪: $endpoint"
  for _ in $(seq 1 "${EASYAIOT_RK3568_VERIFY_RETRIES:-45}"); do
    health="$(curl --silent --show-error --fail --max-time 2 "$endpoint" 2>/dev/null || true)"
    if grep -Eq '"platform"[[:space:]]*:[[:space:]]*"rk3568"' <<<"$health" &&
       grep -Eq '"infer_ep"[[:space:]]*:[[:space:]]*"rknn-rk3568' <<<"$health" &&
       grep -Eq '"decode_ep"[[:space:]]*:[[:space:]]*"mpp-rk3568"' <<<"$health" &&
       grep -Eq '"mpp_frames"[[:space:]]*:[[:space:]]*[1-9]' <<<"$health" &&
       grep -Eq '"npu_completed"[[:space:]]*:[[:space:]]*[1-9]' <<<"$health"; then
      ok "$task_id 验收通过：MPP 已解码视频帧，RGA 与 RKNN 已完成推理"
      return 0
    fi
    sleep 1
  done
  if [[ -z "$health" ]]; then
    warn "任务 $task_id 健康接口未就绪，最近日志如下"
  else
    warn "任务 $task_id 的硬件流水线未完成验收，最近日志如下"
  fi
  EASYAIOT_RK3568_LOG_FOLLOW=0 service_logs "$task_id" || true
  return 1
}

verify_runtime() {
  local target="${1:-}" failed=0
  require_task_state
  validate_target_task "$target"
  preflight_runtime
  local task_id control_port
  while IFS=$'\t' read -r task_id control_port; do
    [[ -n "$task_id" ]] || continue
    verify_one_task "$task_id" "$control_port" || failed=1
  done < <(selected_task_rows "$target")
  [[ "$failed" -eq 0 ]] || fail "一个或多个 RK3568 任务验收失败"
}

list_tasks() {
  require_task_state
  printf '%-24s %-8s %s\n' "任务" "端口" "配置"
  local task_id control_port
  while IFS=$'\t' read -r task_id control_port; do
    printf '%-24s %-8s %s\n' "$task_id" "$control_port" "$TASK_CONFIG_DIR/${task_id}.ini"
  done <"$TASK_STATE_FILE"
}

test_feed_deps_ok() {
  python3 -c 'import gi; gi.require_version("Gst", "1.0"); gi.require_version("GstRtspServer", "1.0"); from gi.repository import Gst, GstRtspServer; Gst.init(None)' >/dev/null 2>&1 || return 1
  command -v gst-inspect-1.0 >/dev/null 2>&1 || return 1
  gst-inspect-1.0 openh264enc >/dev/null 2>&1 || gst-inspect-1.0 x264enc >/dev/null 2>&1 || return 1
  gst-inspect-1.0 rtph264pay >/dev/null 2>&1 || return 1
}

ensure_test_feed_dependency() {
  test_feed_deps_ok && return 0
  if [[ "${EASYAIOT_RK3568_TEST_FEED_INSTALL_DEPS:-1}" = "1" ]] &&
     command -v apt-get >/dev/null 2>&1; then
    info "安装本机 RTSP 测试流依赖（python3-gi / GStreamer RTSP Server）"
    as_root env DEBIAN_FRONTEND=noninteractive apt-get update >/dev/null || true
    as_root env DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
      python3-gi gir1.2-gst-rtsp-server-1.0 || true
  fi
  test_feed_deps_ok && return 0
  if ! python3 -c 'import gi; gi.require_version("Gst", "1.0"); gi.require_version("GstRtspServer", "1.0"); from gi.repository import Gst, GstRtspServer' >/dev/null 2>&1; then
    fail "缺少 Python GStreamer RTSP 依赖；请安装: apt-get install -y python3-gi gir1.2-gst-rtsp-server-1.0"
  fi
  fail "缺少 GStreamer H.264 插件 openh264enc 或 x264enc，以及 rtph264pay；请安装: apt-get install -y gstreamer1.0-plugins-bad gstreamer1.0-plugins-good"
}

install_test_feed() {
  validate_paths
  [[ -f "$ROOT/scripts/rtsp_test_feed.py" ]] || fail "缺少本机测试流脚本: $ROOT/scripts/rtsp_test_feed.py"
  ensure_test_feed_dependency
  systemd_running || fail "当前系统没有 systemd；可手动运行: /usr/bin/python3 $ROOT/scripts/rtsp_test_feed.py"
  if ! same_path "$ROOT/scripts/rtsp_test_feed.py" "$TEST_FEED_SCRIPT"; then
    as_root install -d "$(dirname "$TEST_FEED_SCRIPT")"
    as_root install -m 0755 "$ROOT/scripts/rtsp_test_feed.py" "$TEST_FEED_SCRIPT"
  fi
  local generated
  generated="$(mktemp)"
  cat >"$generated" <<EOF
[Unit]
Description=EasyAIoT RK3568 local RTSP test feed
After=network.target

[Service]
Type=simple
ExecStart=/usr/bin/python3 ${TEST_FEED_SCRIPT}
Restart=always
RestartSec=2

[Install]
WantedBy=multi-user.target
EOF
  as_root install -m 0644 "$generated" "$TEST_FEED_UNIT"
  rm -f -- "$generated"
  as_root systemctl daemon-reload
  as_root systemctl enable "${TEST_FEED_SERVICE_BASENAME}.service" >/dev/null
  as_root systemctl restart "${TEST_FEED_SERVICE_BASENAME}.service" >/dev/null
  local attempt
  for attempt in $(seq 1 10); do
    if python3 "$PROBE_TOOL" --timeout 2 "$TEST_FEED_URL" >/dev/null 2>&1 &&
       python3 "$PROBE_TOOL" --timeout 2 "$TEST_FEED_URL_2" >/dev/null 2>&1; then
      ok "本机测试流已启动: $TEST_FEED_URL 与 $TEST_FEED_URL_2"
      return 0
    fi
    sleep 1
  done
  warn "本机测试流服务已启动但探测未通过，最近日志如下"
  as_root journalctl -u "${TEST_FEED_SERVICE_BASENAME}.service" --no-pager -n 20 -o cat || true
  fail "本机测试流未就绪: $TEST_FEED_URL"
}

test_feed_action() {
  local sub="${1:-status}"
  case "$sub" in
    install)
      install_test_feed
      ;;
    start)
      systemd_running || fail "当前系统没有 systemd"
      [[ -f "$TEST_FEED_UNIT" ]] || fail "尚未安装本机测试流；请先执行 bash $ROOT/install_linux.sh test-feed install"
      as_root systemctl enable --now "${TEST_FEED_SERVICE_BASENAME}.service" >/dev/null
      ok "本机测试流已启动: $TEST_FEED_URL 与 $TEST_FEED_URL_2"
      ;;
    stop)
      if systemd_running; then
        as_root systemctl stop "${TEST_FEED_SERVICE_BASENAME}.service" >/dev/null 2>&1 || true
      fi
      ok "本机测试流已停止"
      ;;
    status)
      if systemd_running && systemctl is-active --quiet "${TEST_FEED_SERVICE_BASENAME}.service"; then
        ok "本机测试流运行中: $TEST_FEED_URL 与 $TEST_FEED_URL_2"
      else
        warn "本机测试流未运行: $TEST_FEED_URL"
        return 1
      fi
      ;;
    uninstall)
      if systemd_running; then
        as_root systemctl disable --now "${TEST_FEED_SERVICE_BASENAME}.service" >/dev/null 2>&1 || true
      fi
      as_root rm -f -- "$TEST_FEED_UNIT"
      if ! same_path "$ROOT/scripts/rtsp_test_feed.py" "$TEST_FEED_SCRIPT"; then
        as_root rm -f -- "$TEST_FEED_SCRIPT"
      fi
      if systemd_running; then
        as_root systemctl daemon-reload
      fi
      ok "本机测试流已卸载"
      ;;
    *)
      fail "未知 test-feed 子命令: $sub（可用 install|start|stop|status|uninstall）"
      ;;
  esac
}

install_all() {
  validate_paths
  TMP_DIR="$(mktemp -d)"
  command -v python3 >/dev/null 2>&1 || ensure_build_toolchain
  resolve_manifest_source
  compile_task_plan
  probe_plan_streams
  prepare_build_dependencies
  build_runtime
  check_planned_models
  stop_edge_services
  stop_legacy_service
  service_stop
  disable_installed_instances
  install_runtime_files
  ensure_edge_agent_dependency
  install_frpc
  install_systemd_template
  install_edge_systemd_units
  service_start
  start_edge_services
  verify_runtime
  echo ""
  ok "部署完成：每路 RTSP 一个受监管进程，模型文件按清单共享安装"
  echo "  查看任务: $0 list"
  echo "  查看状态: $0 status [任务ID]"
  echo "  查看日志: $0 logs [任务ID]"
  echo "  修改配置: 编辑 $MANIFEST_FILE 后执行 $0 update"
  echo "  性能验收: $BENCH <模型.rknn> test.jpg 30 10 <类别.names>"
  if [[ "$(installed_flag enabled)" == "1" ]]; then
    echo "  平台纳管: MQTT Agent 已启用，状态会自动出现在 WEB「边缘计算」"
  fi
}

check_manifest() {
  validate_paths
  TMP_DIR="$(mktemp -d)"
  resolve_manifest_source
  compile_task_plan
  ok "任务清单校验通过。硬件和模型加载将在安装时检查"
  info "可在部署前单独探测视频流：bash $ROOT/install_linux.sh probe <任务清单.json>"
}

uninstall_runtime() {
  validate_paths
  stop_edge_services
  stop_legacy_service
  service_stop
  disable_installed_instances
  if command -v systemctl >/dev/null 2>&1 && [[ -f "$UNIT_FILE" ]]; then
    as_root rm -f -- "$UNIT_FILE"
    systemd_running && as_root systemctl daemon-reload
  fi
  if command -v systemctl >/dev/null 2>&1; then
    as_root systemctl disable "${SERVICE_BASENAME}-edge-agent.service" >/dev/null 2>&1 || true
    as_root systemctl disable "${SERVICE_BASENAME}-frpc.service" >/dev/null 2>&1 || true
  fi
  as_root rm -f -- "$EDGE_AGENT_UNIT" "$FRPC_UNIT" "$BIN" "$BENCH" "$FRPC_BIN"
  systemd_running && as_root systemctl daemon-reload
  warn "程序与服务模板已移除；任务清单、逐路配置、模型和日志仍保留，避免误删现场数据"
  echo "  清单: $MANIFEST_FILE"
  echo "  配置: $TASK_CONFIG_DIR"
  echo "  模型: $PREFIX/models"
  echo "  日志: $LOG_DIR"
}

show_help() {
  cat <<EOF
RUNTIME-RK3568 多路独立部署

用法:
  $0 install <任务清单.json>
  $0 update [任务清单.json]
  $0 config-check <任务清单.json>
  $0 probe <任务清单.json|任务ID>
  $0 {start|stop|restart|status|logs|verify} [任务ID]
  $0 test-feed {install|start|stop|status|uninstall}
  $0 {list|preflight|deps|build|uninstall|help}

RTSP 预检：
  install/update/start/restart 前会检查每路 RTSP 的 TCP 连通性与视频编码
  （需 H.264/H.265/VP8/VP9/MJPEG）。失败会打印原因与修改指引并中止，
  不会改坏已运行的服务。确认摄像头暂时离线时可加：
  EASYAIOT_RK3568_SKIP_STREAM_CHECK=1

无摄像头验收：
  $0 test-feed install
  $0 install $ROOT/config/standalone.tasks.local-test.json

推荐流程：
  cp RUNTIME-RK3568/config/standalone.tasks.example.json ./rk3568.tasks.json
  # 内置模型已可用；编辑 tasks 中的 RTSP。新增业务模型时再扩展 models。
  sudo bash .scripts/docker/install_linux.sh rk3568 install ./rk3568.tasks.json

约定与 RUNTIME 一致：realtime 一路 RTSP 一份 INI、一个受监管进程；一份 INI
可通过 model_path、model_path_<key> 装载多个 RKNN 模型。模型文件只安装一次，
不同视频流按 models 列表自由复用。安装后由 systemd 模板实例开机自启；无 systemd
时使用逐任务 PID 和日志文件。不会在盒子上启动 WEB、AI、VIDEO、EMQX 或 Docker；
启用 control_plane 后只启动轻量 MQTT Agent，连接中心平台已有的 EMQX/iot-sink/VIDEO。

任务清单可选：
  control_plane.enabled=true  接入中心平台「边缘计算」统一管理
  remote_access.enabled=true  再启用 FRP；service 与 ssh 两条隧道分别开关

旧版 EASYAIOT_RK3568_RTSP_URL + EASYAIOT_RK3568_MODEL_PATH/MODEL_URL 仍可用，
脚本会自动转换成单任务清单；它只用于兼容，不再是推荐部署方式。
EOF
}

case "$ACTION" in
  install|update)
    install_all
    ;;
  config-check|check-config|validate-config)
    check_manifest
    ;;
  probe|probe-streams)
    validate_paths
    TMP_DIR="$(mktemp -d)"
    if [[ -n "$ACTION_ARG" && "$ACTION_ARG" != *.json && ! -f "$ACTION_ARG" ]]; then
      probe_installed_streams "$ACTION_ARG"
      ok "任务 $ACTION_ARG 的 RTSP 视频流探测通过"
    elif [[ -n "$ACTION_ARG" || -n "${EASYAIOT_RK3568_MANIFEST:-}" ]]; then
      resolve_manifest_source
      compile_task_plan
      probe_plan_streams
      ok "清单中的 RTSP 视频流探测通过"
    elif [[ -s "$TASK_STATE_FILE" ]]; then
      probe_installed_streams ""
      ok "已安装任务的 RTSP 视频流探测通过"
    else
      fail "用法: bash $0 probe <任务清单.json> 或 probe [任务ID]"
    fi
    ;;
  test-feed)
    test_feed_action "$ACTION_ARG"
    ;;
  preflight)
    validate_paths
    preflight_runtime
    ;;
  deps)
    validate_paths
    prepare_build_dependencies
    preflight_build
    ;;
  build)
    validate_paths
    prepare_build_dependencies
    build_runtime
    ;;
  start)
    validate_paths
    service_start "$ACTION_ARG"
    [[ -z "$ACTION_ARG" ]] && start_edge_services
    verify_runtime "$ACTION_ARG"
    ;;
  stop)
    validate_paths
    [[ -z "$ACTION_ARG" ]] && stop_edge_services
    service_stop "$ACTION_ARG"
    ok "RK3568 任务已停止${ACTION_ARG:+: $ACTION_ARG}"
    ;;
  restart)
    validate_paths
    probe_installed_streams "$ACTION_ARG"
    [[ -z "$ACTION_ARG" ]] && stop_edge_services
    service_stop "$ACTION_ARG"
    service_start "$ACTION_ARG"
    [[ -z "$ACTION_ARG" ]] && start_edge_services
    verify_runtime "$ACTION_ARG"
    ;;
  status)
    validate_paths
    status_rc=0
    service_status "$ACTION_ARG" || status_rc=$?
    [[ -z "$ACTION_ARG" ]] && edge_services_status
    exit "$status_rc"
    ;;
  logs)
    validate_paths
    service_logs "$ACTION_ARG"
    ;;
  verify)
    validate_paths
    verify_runtime "$ACTION_ARG"
    ;;
  list)
    validate_paths
    list_tasks
    ;;
  uninstall)
    uninstall_runtime
    ;;
  help|-h|--help)
    show_help
    ;;
  *)
    show_help >&2
    exit 2
    ;;
esac
