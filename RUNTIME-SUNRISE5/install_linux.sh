#!/usr/bin/env bash
set -euo pipefail
umask 077
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
prefix=/opt/easyaiot/RUNTIME-SUNRISE5
state=/var/lib/easyaiot/sunrise5
config=$prefix/config
runtime_env_dir=/etc/easyaiot/runtime-sunrise5
runtime_env=$runtime_env_dir/runtime.env
command=${1:-help}
arg=${2:-}
manifest=${arg:-${EASYAIOT_SUNRISE5_MANIFEST:-$root/config/standalone.tasks.example.json}}
unit=easyaiot-sunrise5
fail() { echo "$*" >&2; exit 1; }
root_only() { [[ $EUID == 0 ]] || fail "请使用 sudo 运行 $command"; }
valid_id() { [[ $1 =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}$ ]] || fail '非法任务 ID'; }
compile() { python3 "$root/scripts/standalone_manifest.py" "$manifest" "$@"; }
build() { (umask 022; bash "$root/build.sh"); }

verify() {
    local port=$1
    python3 - "$port" <<'PY'
import json, sys, time, urllib.request
url = 'http://127.0.0.1:' + sys.argv[1] + '/health'
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
deadline = time.monotonic() + 35
baseline = None
while time.monotonic() < deadline:
    try:
        with opener.open(url, timeout=2) as response:
            data = json.load(response)
        m = data['metrics']
        if data['service'] == 'RUNTIME-SUNRISE5' and data['status'] == 'ok':
            if baseline and m['frames_decoded'] > baseline[0] and m['bpu_completed'] > baseline[1]:
                print('SUNRISE5_VERIFY_OK', data['task_id'], json.dumps(m, ensure_ascii=False))
                break
            baseline = (m['frames_decoded'], m['bpu_completed'])
    except (OSError, ValueError, KeyError):
        pass
    time.sleep(1)
else:
    sys.exit('35 秒内未观察到 VPU 和 BPU 同时推进，请检查任务日志及输入流')
PY
}

install_module() {
    root_only
    local user=${EASYAIOT_SUNRISE5_USER:-${SUDO_USER:-sunrise}}
    [[ $user =~ ^[a-z_][a-z0-9_-]*$ ]] && id "$user" >/dev/null || fail '请设置 EASYAIOT_SUNRISE5_USER'
    [[ $(id -u "$user") != 0 ]] || fail '运行服务需要普通用户'
    local group
    group=$(id -gn "$user")
    install -d -m 755 "$prefix" "$state"
    install -d -m 755 "$prefix"/{bin,lib,models,scripts}
    install -d -m 750 -g "$group" "$config"
    install -d -m 755 "$runtime_env_dir"
    install -d -m 750 -o "$user" -g "$group" "$state/alerts"
    install -m 755 "$root/build/RUNTIME" "$prefix/bin/RUNTIME.new"
    install -m 755 "$root"/scripts/{rtsp_test_feed.py,test_feed.sh,test_feed_service.sh,verify_board.py,standalone_manifest.py,probe.py} "$prefix/scripts/"
    install -m 644 "$root/models/coco.names" "$prefix/models/"
    install -m 644 "$root/VERSION" "$prefix/"
    install -m 755 "$root/scripts/sunrise5_preflight.sh" "$prefix/scripts/"
    local ld_library_path="$prefix/lib:/usr/hobot/lib:/usr/lib/aarch64-linux-gnu"
    local env_tmp
    env_tmp=$(mktemp)
    cat > "$env_tmp" <<EOF
EASYAIOT_SUNRISE5_INSTALL_DIR="$prefix"
RUNTIME_SUNRISE5_BIN="$prefix/bin/RUNTIME"
RUNTIME_SUNRISE5_CONFIG_DIR="$config"
LD_LIBRARY_PATH="$ld_library_path"
EOF
    install -m 644 "$env_tmp" "$runtime_env"
    sed 's/^/export /' "$env_tmp" > "$prefix/env.sh"
    chmod 644 "$prefix/env.sh"
    rm -f -- "$env_tmp"
    local model=/opt/hobot/model/x5/basic/yolov8_640x640_nv12.bin
    if [[ -s $model ]]; then ln -sfn "$model" "$prefix/models/${model##*/}"; fi
    runuser -u "$user" -- bash "$prefix/scripts/sunrise5_preflight.sh"
    if [[ $command == install-bin ]]; then
        mv -f "$prefix/bin/RUNTIME.new" "$prefix/bin/RUNTIME"
        echo "已安装 $prefix/bin/RUNTIME"
        return
    fi
    local id port
    stage=$(mktemp -d "$prefix/.tasks.XXXXXXXX")
    trap 'rm -rf -- "$stage"' EXIT
    chgrp "$group" "$stage"
    chmod 750 "$stage"
    compile --output "$stage" --image-root "$state/alerts" > "$stage/tasks"
    while read -r id port; do
        chgrp "$group" "$stage/$id.ini"
        chmod 640 "$stage/$id.ini"
        runuser -u "$user" -- "$prefix/bin/RUNTIME.new" --check-model "$stage/$id.ini"
    done < "$stage/tasks"
    cat > "$stage/unit" <<EOF
[Unit]
Description=EasyAIoT Sunrise 5 realtime detection %i
After=network-online.target
Wants=network-online.target
[Service]
User=$user
WorkingDirectory=$prefix
EnvironmentFile=-$runtime_env
ExecStart=$prefix/bin/RUNTIME $config/standalone-%i.ini
Restart=on-failure
RestartSec=4
TimeoutStopSec=15
UMask=0027
NoNewPrivileges=yes
[Install]
WantedBy=multi-user.target
EOF
    install -m 644 "$stage/unit" "/etc/systemd/system/$unit@.service"
    systemctl daemon-reload
    if [[ -f $config/standalone.list ]]; then
        while read -r id port; do
            valid_id "$id"
            if ! grep -Fqx "$id $port" "$stage/tasks"; then
                systemctl disable --now "$unit@$id.service"
                rm -f "$config/standalone-$id.ini"
            fi
        done < "$config/standalone.list"
    fi
    mv -f "$prefix/bin/RUNTIME.new" "$prefix/bin/RUNTIME"
    while read -r id port; do
        install -o "$user" -g "$group" -m 600 "$stage/$id.ini" "$config/standalone-$id.ini"
    done < "$stage/tasks"
    install -m 644 "$stage/tasks" "$config/standalone.list"
    while read -r id port; do
        systemctl enable "$unit@$id.service"
        systemctl restart "$unit@$id.service"
    done < "$config/standalone.list"
    while read -r id port; do verify "$port"; done < "$config/standalone.list"
}

manage() {
    [[ -r $config/standalone.list ]] || fail '请先 install 任务清单或使用 sudo'
    [[ -z $arg ]] || valid_id "$arg"
    local id port found=0 rc=0
    while read -r id port; do
        valid_id "$id"
        [[ -z $arg || $id == "$arg" ]] || continue
        found=1
        case "$command" in
            list) echo "$id $port" ;;
            status) systemctl is-active "$unit@$id.service" || rc=1
                    curl --noproxy '*' -fsS --max-time 3 "http://127.0.0.1:$port/health" || rc=1
                    echo ;;
            verify) verify "$port" || rc=1 ;;
            logs) journalctl --no-pager -n 60 -u "$unit@$id.service" ;;
            uninstall) root_only
                       systemctl disable --now "$unit@$id.service"
                       rm -f "$config/standalone-$id.ini" ;;
            *) systemctl "$command" "$unit@$id.service" ;;
        esac
    done < "$config/standalone.list"
    ((found)) || fail '任务不存在'
    if [[ $command == uninstall ]]; then
        rm -f "$config/standalone.list" "/etc/systemd/system/$unit@.service"
        systemctl daemon-reload
    fi
    return "$rc"
}

case "$command" in
    test-deps) root_only
               apt-get install -y python3-gi gir1.2-gst-rtsp-server-1.0 gstreamer1.0-plugins-good \
                   gstreamer1.0-plugins-bad gstreamer1.0-plugins-ugly ffmpeg ;;
    preflight) bash "$root/scripts/sunrise5_preflight.sh" --build ;;
    deps) root_only
          apt-get install -y build-essential cmake pkg-config libavformat-dev libavcodec-dev libavutil-dev \
              libopencv-dev libjsoncpp-dev libevent-dev libcurl4-openssl-dev libglib2.0-dev python3 curl ffmpeg ;;
    build) build ;;
    config-check|check-config|validate-config) compile ;;
    probe|probe-streams)
        tmp=$(mktemp -d)
        trap 'rm -rf -- "$tmp"' EXIT
        compile --output "$tmp"
        for ini in "$tmp"/*.ini; do
            python3 "$root/scripts/probe.py" "$ini"
        done ;;
    install|update|install-bin)
        root_only
        if [[ $command != install-bin ]]; then compile; fi
        build
        install_module ;;
    start|stop|restart|status|list|logs|verify) manage ;;
    enable|disable)
        root_only
        [[ -n $arg ]] || fail '请指定任务 ID'
        valid_id "$arg"
        grep -Eq "^$arg [0-9]+$" "$config/standalone.list" || fail '未安装任务'
        systemctl "$command" --now "$unit@$arg.service" ;;
    uninstall) [[ -z $arg ]] || fail '卸载独立服务请省略任务 ID'
               manage ;;
    test-feed)
        shift
        case "${1:-}" in
            install|uninstall|start|stop|restart|status)
                exec bash "$root/scripts/test_feed_service.sh" "$@" ;;
            *) exec bash "$root/scripts/test_feed.sh" "$@" ;;
        esac ;;
    help|-h|--help) echo 'sunrise5 preflight | deps | build | install-bin | test-deps | config-check/probe/install/update 清单.json | test-feed | list | start/stop/restart/status/logs/verify [任务ID] | enable/disable 任务ID | uninstall' ;;
    *) fail "未知命令 $command" ;;
esac
