#!/usr/bin/env bash
set -euo pipefail
common="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
chip="${1:-}"
case "$chip" in 310B|310P) ;; *) exit 2 ;; esac
shift
module="RUNTIME-ASCEND-$chip"
base="$(dirname -- "$common")/$module"
build_var="ASCEND_${chip}_BUILD_DIR"
build_dir="${!build_var:-$base/build}"
installed="/opt/easyaiot/$module"
configs="/etc/easyaiot/runtime-ascend-${chip,,}"
service="easyaiot-runtime-ascend-${chip,,}"
template="$service@.service"
service_dir=/etc/systemd/system
entry="$base/install_linux.sh"

usage() {
    cat <<USAGE
$module
  preflight [设备ID]               检查 CANN 与 $chip 设备
  build                            编译 RUNTIME
  config-check <任务.ini>          校验模型和配置路径
  run <任务.ini>                   前台运行单路实时任务
  install <任务.ini> [任务名]      编译并安装 systemd 任务
  add <任务名> <任务.ini>          增加 systemd 任务
  start|stop|restart|status <任务名>
  logs|verify|remove <任务名>
USAGE
}

run_runtime() {
    source "$common/scripts/cann_env.sh"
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
    source "$common/scripts/cann_env.sh"
    load_cann_env
    if [[ -x "$build_dir/RUNTIME" || -x "$installed/bin/RUNTIME" ]]; then
        run_runtime --check-device "${1:-0}"
    else
        command -v npu-smi >/dev/null || { echo "npu-smi is missing from the Ascend driver" >&2; return 1; }
        local report
        report="$(npu-smi info)"
        printf '%s\n' "$report"
        source "$common/scripts/detect_target.sh"
        grep -qx "ascend${chip,,}" <<< "$(ascend_targets_in_report "$report")" || {
            echo "npu-smi did not report an Ascend $chip device" >&2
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
    if [[ ! -x "$build_dir/RUNTIME" ]]; then bash "$common/scripts/build_linux.sh" "$chip"; fi
    run_runtime --check-config "$config"
    install -d "$installed/bin"
    install -d -m 0700 "$configs"
    install -m 0755 "$build_dir/RUNTIME" "$installed/bin/RUNTIME.new"
    mv -f -- "$installed/bin/RUNTIME.new" "$installed/bin/RUNTIME"
    if [[ -f "$build_dir/VERSION" ]]; then
        install -m 0644 "$build_dir/VERSION" "$installed/bin/VERSION"
    fi
    install -m 0755 "$common/scripts/run.sh" "$installed/bin/run.sh"
    install -m 0644 "$common/scripts/cann_env.sh" "$installed/bin/cann_env.sh"
    local unit_file
    unit_file="$(mktemp)"
    sed -e "s|@CHIP@|$chip|g" -e "s|@CONFIGS@|$configs|g" -e "s|@INSTALLED@|$installed|g" \
        "$common/systemd/runtime@.service.in" > "$unit_file"
    install -m 0644 "$unit_file" "$service_dir/$template"
    rm -f -- "$unit_file"
    ln -sfnT -- "$config" "$configs/$name.ini"
    systemctl daemon-reload
    systemctl enable "$service@$name.service"
    systemctl restart "$service@$name.service"
}

case "${1:-help}" in
    help|-h|--help) usage ;;
    preflight) preflight "${2:-0}" ;;
    build) shift; bash "$common/scripts/build_linux.sh" "$chip" "$@" ;;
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
