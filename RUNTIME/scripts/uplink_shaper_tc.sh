#!/bin/sh
# 上行分层整形（P0–P3）的 tc 落地脚本 —— 规范10 §10。
#
# 为什么需要 tc：RUNTIME 的 P1 视频是 `ffmpeg -c copy` 转发，无法用 `-maxrate` 限码率，
# 1080p 主码流 4Mbps + I 帧尖峰 6~8Mbps 只能在内核出口整形平滑到 P1 上限 5Mbps。
# 抓拍（P2）与补传（P3）已由 capture-agent 的令牌桶限速，本脚本只补 P1/P0 与"总量不超池"。
#
# 用法（盒子 root）：
#   ./uplink_shaper_tc.sh dry-run   # 只打印将执行的命令，不改内核
#   ./uplink_shaper_tc.sh apply     # 应用（幂等，先清后建）
#   ./uplink_shaper_tc.sh status    # 查看 class/统计
#   ./uplink_shaper_tc.sh clear     # 移除整形
#
# 分类依据：按"目的地址:端口"识别队列（盒子出口看不到进程归属，SRS 与抓拍同源）。
# 三个 *_DST 均可填多个（逗号分隔），例如：
#   SIGNAL_DST=192.168.0.240:6000,192.168.0.240:48080  # 策略接口 + 平台网关
# 必须按现场填写，否则全部流量落到 P3（best-effort），视频得不到 P1 担保。
set -eu

DEV="${UPLINK_DEV:-}"                    # 出口网卡，留空自动探测默认路由网卡
P0_RATE="${P0_RATE:-300kbit}";  P0_CEIL="${P0_CEIL:-1000kbit}"
P1_RATE="${P1_RATE:-4000kbit}"; P1_CEIL="${P1_CEIL:-5000kbit}"
P2_RATE="${P2_RATE:-920kbit}";  P2_CEIL="${P2_CEIL:-5000kbit}"
P3_RATE="${P3_RATE:-100kbit}";  P3_CEIL="${P3_CEIL:-3000kbit}"
# 叶子队列：优先 fq_codel；JetPack 5.10.104-tegra 未编入 sch_fq_codel/sch_cake，
# 不可用时自动回退内置 pfifo（此时只有 HTB 限速、没有 AQM）
LEAF_QDISC="${LEAF_QDISC:-fq_codel}"
VIDEO_DST="${VIDEO_DST:-}"   # 视频上游（origin SRS），例：192.168.0.240:1935
SNAP_DST="${SNAP_DST:-}"     # 对象存储（抓拍桶），例：192.168.0.240:9000
SIGNAL_DST="${SIGNAL_DST:-}" # 控制面（平台 API/网关），例：192.168.0.240:6000,192.168.0.240:48080
# 三个 * _DST 均支持逗号分隔多个 "host" 或 "host:port"，逐条生成 u32 filter

ACTION="${1:-status}"

if [ -z "$DEV" ]; then
    DEV="$(ip route show default 2>/dev/null | awk '/default/ {print $5; exit}')"
fi
if [ -z "$DEV" ]; then
    echo "无法确定出口网卡，请用 UPLINK_DEV=eth0 指定" >&2
    exit 1
fi

# 把 host:port / host 拆成 match 表达式
match_expr() {
    spec="$1"
    host="${spec%%:*}"
    port=""
    if [ "$host" != "$spec" ]; then
        port="${spec##*:}"
    fi
    echo -n "match ip dst ${host}/32"
    if [ -n "$port" ]; then
        echo -n " match ip dport ${port} 0xffff"
    fi
}

# 逗号分隔的多值逐条生成 filter（同一 queue 共用同一 prio，按顺序匹配）
add_filters() {
    flowid="$1"
    specs="$2"
    prio="$3"
    [ -n "$specs" ] || return 0
    printf '%s\n' "$specs" | tr ',' '\n' | while IFS= read -r spec; do
        [ -n "$spec" ] || continue
        echo "tc filter add dev $DEV parent 1: protocol ip prio $prio u32 $(match_expr "$spec") flowid $flowid"
    done
}

build_cmd() {
    cat <<EOF
tc qdisc del dev $DEV root 2>/dev/null || true
tc qdisc add dev $DEV root handle 1: htb default 40
tc class add dev $DEV parent 1: classid 1:1 htb rate ${1:-15000kbit} ceil ${1:-15000kbit}
tc class add dev $DEV parent 1:1 classid 1:10 htb rate $P0_RATE ceil $P0_CEIL prio 0
tc class add dev $DEV parent 1:1 classid 1:20 htb rate $P1_RATE ceil $P1_CEIL prio 1
tc class add dev $DEV parent 1:1 classid 1:30 htb rate $P2_RATE ceil $P2_CEIL prio 2
tc class add dev $DEV parent 1:1 classid 1:40 htb rate $P3_RATE ceil $P3_CEIL prio 3
tc qdisc add dev $DEV parent 1:10 handle 110: $LEAF_QDISC 2>/dev/null || tc qdisc add dev $DEV parent 1:10 handle 110: pfifo
tc qdisc add dev $DEV parent 1:20 handle 120: $LEAF_QDISC 2>/dev/null || tc qdisc add dev $DEV parent 1:20 handle 120: pfifo
tc qdisc add dev $DEV parent 1:30 handle 130: $LEAF_QDISC 2>/dev/null || tc qdisc add dev $DEV parent 1:30 handle 130: pfifo
tc qdisc add dev $DEV parent 1:40 handle 140: $LEAF_QDISC 2>/dev/null || tc qdisc add dev $DEV parent 1:40 handle 140: pfifo
EOF
    add_filters 1:10 "$SIGNAL_DST" 1
    add_filters 1:20 "$VIDEO_DST" 2
    add_filters 1:30 "$SNAP_DST" 3
}

case "$ACTION" in
    dry-run)
        echo "# 出口网卡 $DEV（总池 ${UPLINK_TOTAL:-15000kbit}）"
        build_cmd "${UPLINK_TOTAL:-15000kbit}"
        ;;
    apply)
        [ "$(id -u)" = "0" ] || { echo "需要 root" >&2; exit 1; }
        build_cmd "${UPLINK_TOTAL:-15000kbit}" | sh -eu
        echo "已应用：P0 $P0_RATE/$P0_CEIL  P1 $P1_RATE/$P1_CEIL  P2 $P2_RATE/$P2_CEIL  P3 $P3_RATE/$P3_CEIL"
        ;;
    status)
        tc -s class show dev "$DEV" 2>/dev/null || echo "未安装 tc 或未应用整形"
        tc filter show dev "$DEV" parent 1: 2>/dev/null || true
        ;;
    clear)
        [ "$(id -u)" = "0" ] || { echo "需要 root" >&2; exit 1; }
        tc qdisc del dev "$DEV" root 2>/dev/null || true
        echo "已移除 $DEV 的整形"
        ;;
    *)
        echo "用法: $0 {dry-run|apply|status|clear}" >&2
        exit 2
        ;;
esac
