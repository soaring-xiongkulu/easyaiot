#!/usr/bin/env bash
set -euo pipefail
base="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
module=RUNTIME-ASCEND-310B
build_dir="${ASCEND_310B_BUILD_DIR:-$base/build}"
installed="/opt/easyaiot/$module"
configs=/etc/easyaiot/runtime-ascend-310b
service=easyaiot-runtime-ascend-310b
template="$service@.service"
service_dir=/etc/systemd/system
entry="$base/install_linux.sh"

usage() {
    cat <<USAGE
$module
  preflight [设备ID]               检查 CANN 与 310B 设备
  build                            编译 RUNTIME
  config-check <任务.ini>          校验模型和配置路径
  run <任务.ini>                   前台运行单路实时任务
  install <任务.ini> [任务名]      编译并安装 systemd 任务
  add <任务名> <任务.ini>          增加 systemd 任务
  edge-check|edge-enable <edge.json>   校验或启用「边缘计算」MQTT 纳管
  edge-status|edge-disable             查看或停用纳管服务
  start|stop|restart|status <任务名>
  logs|verify|remove <任务名>
USAGE
}

run_runtime() {
    source "$base/scripts/cann_env.sh"
    load_cann_env
    if [[ -x "$build_dir/RUNTIME" ]]; then
        "$build_dir/RUNTIME" "$@"
    elif [[ -x "$installed/bin/RUNTIME" ]]; then
        "$installed/bin/RUNTIME" "$@"
    else
        echo "Run $entry build first" >&2
        return 1
    fi
}

preflight() {
    source "$base/scripts/cann_env.sh"
    load_cann_env
    if [[ -x "$build_dir/RUNTIME" || -x "$installed/bin/RUNTIME" ]]; then
        local output
        output="$(run_runtime --check-device "${1:-0}")" || return 1
        printf '%s\n' "$output"
        if [[ "$output" == *VDEC_UNAVAILABLE* ]]; then
            echo "Warning: DVPP VDEC is unavailable on this device. Set [ascend] decoder=ffmpeg to skip the failed VDEC attempt, or keep decoder=auto to fall back to FFmpeg software decode." >&2
        fi
    else
        command -v npu-smi >/dev/null || { echo "npu-smi is missing from the Ascend driver" >&2; return 1; }
        local report
        report="$(npu-smi info)"
        printf '%s\n' "$report"
        [[ "${report,,}" =~ (^|[^[:alnum:]_])(ascend[[:space:]_-]*)?310b[0-9]*([^[:alnum:]_]|$) ]] || {
            echo "npu-smi did not report an Ascend 310B device" >&2
            return 1
        }
        echo "CANN environment and supported Ascend hardware detected. Build RUNTIME to check the selected ACL device and DVPP."
    fi
}

task_name() {
    [[ "$1" =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,62}$ ]] || { echo "Invalid task name" >&2; exit 2; }
}

require_systemd() {
    if [[ ! -d /run/systemd/system ]] || ! command -v systemctl >/dev/null; then
        echo "systemd is unavailable. Foreground mode: $entry run <task.ini>" >&2
        exit 1
    fi
}

require_root() {
    (( EUID == 0 )) || { echo "Run this systemd deployment command with sudo" >&2; exit 1; }
}

deploy() {
    local name="$1" config="$2"
    task_name "$name"
    require_root
    require_systemd
    config="$(realpath -e -- "$config")"
    [[ "$config" != "$configs/$name.ini" ]] || { echo "Use the source INI path" >&2; return 1; }
    if [[ ! -x "$build_dir/RUNTIME" ]]; then bash "$base/scripts/build_linux.sh"; fi
    run_runtime --check-config "$config"
    install -d "$installed/bin"
    install -d -m 0700 "$configs"
    install -m 0755 "$build_dir/RUNTIME" "$installed/bin/RUNTIME.new"
    mv -f -- "$installed/bin/RUNTIME.new" "$installed/bin/RUNTIME"
    if [[ -f "$build_dir/VERSION" ]]; then
        install -m 0644 "$build_dir/VERSION" "$installed/bin/VERSION"
    fi
    install -m 0755 "$base/scripts/run.sh" "$installed/bin/run.sh"
    install -m 0644 "$base/scripts/cann_env.sh" "$installed/bin/cann_env.sh"
    install -m 0644 "$base/systemd/$template" "$service_dir/$template"
    ln -sfnT -- "$config" "$configs/$name.ini"
    systemctl daemon-reload
    systemctl enable "$service@$name.service"
    systemctl restart "$service@$name.service"
}

case "${1:-help}" in
    edge-check|edge-enable|edge-status|edge-disable) exec bash "$base/../RUNTIME/scripts/install_edge_agent.sh" ascend310b "$configs" "$service" "$@" ;;
    help|-h|--help) usage ;;
    preflight) preflight "${2:-0}" ;;
    build) shift; bash "$base/scripts/build_linux.sh" "$@" ;;
    config-check) run_runtime --check-config "${2:?Missing task INI}" ;;
    run) run_runtime "${2:?Missing task INI}" ;;
    install) deploy "${3:-default}" "${2:?Missing task INI}" ;;
    add) deploy "${2:?Missing task name}" "${3:?Missing task INI}" ;;
    start|stop|restart|status|remove|logs|verify)
        operation="$1"
        name="${2:?Missing task name}"
        task_name "$name"
        require_systemd
        unit="$service@$name.service"
        case "$operation" in
            logs) journalctl -u "$unit" -n 200 --follow ;;
            remove)
                require_root
                systemctl disable --now "$unit"
                rm -f -- "$configs/$name.ini"
                ;;
            verify)
                systemctl is-active --quiet "$unit"
                # Control is intentionally loopback-only. Pass the task's port, or use its default.
                port="${3:-8200}"
                [[ "$port" =~ ^[0-9]{1,5}$ ]] && (( 10#$port >= 1 && 10#$port <= 65535 )) || exit 2
                curl --fail --silent --show-error --retry 10 --retry-delay 1 --retry-connrefused \
                    --max-time 2 "http://127.0.0.1:$port/health"
                printf '\n'
                ;;
            *) systemctl "$operation" "$unit" ;;
        esac
        ;;
    *) usage >&2; exit 2 ;;
esac
