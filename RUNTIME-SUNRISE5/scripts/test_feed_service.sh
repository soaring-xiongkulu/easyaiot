#!/usr/bin/env bash
# Optional local source for testing on a board without cameras.
set -euo pipefail
prefix=/opt/easyaiot/RUNTIME-SUNRISE5
service=easyaiot-sunrise5-demo.service
case "${1:-status}" in
    install)
        [[ $EUID == 0 ]] || { echo '请用 sudo 安装本地测试源' >&2; exit 1; }
        user=${EASYAIOT_SUNRISE5_USER:-${SUDO_USER:-sunrise}}
        [[ $user =~ ^[a-z_][a-z0-9_-]*$ ]] && [[ $(id -u "$user") -gt 0 ]]
        [[ -r "$prefix/scripts/test_feed.sh" ]] || { echo '请先运行 install-bin' >&2; exit 1; }
        demo=/var/lib/easyaiot/sunrise5/demo
        install -d -m 750 -o "$user" -g "$(id -gn "$user")" "$demo"
        runuser -u "$user" -- bash "$prefix/scripts/test_feed.sh" --prepare "$demo/sample.h264" --check
        cat > "/etc/systemd/system/$service" <<EOF
[Unit]
Description=EasyAIoT X5 loopback RTSP demo
[Service]
User=$user
ExecStart=/bin/bash $prefix/scripts/test_feed.sh --clip $demo/sample.h264
NoNewPrivileges=yes
Restart=on-failure
RestartSec=5
[Install]
WantedBy=multi-user.target
EOF
        systemctl daemon-reload
        systemctl enable "$service"
        systemctl restart "$service"
        ;;
    uninstall)
        systemctl disable --now "$service"
        rm -f "/etc/systemd/system/$service"
        systemctl daemon-reload ;;
    start|stop|restart|status) systemctl "$1" "$service" ;;
    *) echo 'test-feed install|uninstall|start|stop|restart|status' >&2; exit 1 ;;
esac
