#!/usr/bin/env bash
# Optional management of independently installed RUNTIME services (no local VIDEO).
set -euo pipefail
target="${1:?missing target}"
tasks="${2:?missing task directory}"
service="${3:-}"
action="${4:-help}"
source_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
python=/usr/bin/python3
case "$target" in
    ascend300v) profile=ascend310p ;;
    *) profile="$target" ;;
esac
[[ "$profile" =~ ^[a-z0-9]+$ ]] || exit 2
unit="easyaiot-edge-$profile.service"
conf="/etc/easyaiot/edge-$profile"
state="/var/lib/easyaiot/edge-$profile"
unit_path="/etc/systemd/system/$unit"

case "$action" in
    edge-check|edge-enable)
        input="${5:?用法: edge-check|edge-enable <edge.json>}"
        [[ -s "$input" ]] || { echo "找不到边缘纳管配置: $input" >&2; exit 2; }
        [[ "$tasks" =~ ^/[A-Za-z0-9_./-]+$ && "$service" =~ ^[A-Za-z0-9_.-]*$ ]] || exit 2
        args=(--target "$target" --task-dir "$tasks" --state-dir "$state")
        if [[ -n "$service" ]]; then args+=(--service "$service"); fi
        "$python" -I "$source_dir/edge_agent.py" "${args[@]}" --config "$input" --check
        [[ "$action" == edge-enable ]] || exit 0
        ;;
    edge-status) exec systemctl status "$unit" --no-pager ;;
    edge-disable) exec systemctl disable --now "$unit" ;;
    *) echo "edge-check <edge.json> | edge-enable <edge.json> | edge-status | edge-disable" >&2; exit 2 ;;
esac

[[ "$EUID" -eq 0 ]] || { echo "请用 sudo 启用边缘纳管" >&2; exit 1; }
command -v systemctl >/dev/null || { echo "需要 systemd" >&2; exit 1; }
"$python" -I -c 'import paho.mqtt.client' || {
    echo "请为 /usr/bin/python3 安装 python3-paho-mqtt 或 paho-mqtt>=1.6,<3" >&2
    exit 1
}
umask 077
install -d -m 0700 "$conf" "$state"
install -m 0700 "$source_dir/edge_agent.py" "$conf/edge_agent.py.new"
mv -f "$conf/edge_agent.py.new" "$conf/edge_agent.py"
install -m 0600 "$input" "$conf/edge-agent.json.new"
mv -f "$conf/edge-agent.json.new" "$conf/edge-agent.json"
cat > "$unit_path" <<EOF
[Unit]
Description=EasyAIoT edge management ($target)
Wants=network-online.target
After=network-online.target

[Service]
Type=simple
ExecStart=$python -I $conf/edge_agent.py ${args[*]} --config $conf/edge-agent.json
Restart=on-failure
RestartSec=10
UMask=0077
NoNewPrivileges=true
ProtectKernelTunables=true
ProtectKernelModules=true
PrivateTmp=true
ProtectSystem=strict
ReadWritePaths=$state

[Install]
WantedBy=multi-user.target
EOF
chmod 0644 "$unit_path"
systemctl daemon-reload
systemctl enable "$unit"
systemctl restart "$unit"
echo "查看纳管日志: journalctl -u $unit -f"
