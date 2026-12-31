#!/usr/bin/env bash
set -euo pipefail
[[ $(uname -m) == aarch64 ]] && grep -aiEq '(D-Robotics|Horizon).*X5' /proc/device-tree/model || {
    echo '需要 RDK X5 / Sunrise 5 的 aarch64 系统' >&2
    exit 1
}
for node in /dev/bpu /dev/vpu; do
    [[ -c $node && -r $node && -w $node ]] || { echo "缺少设备或访问权限 $node" >&2; exit 1; }
done
libs=$(ldconfig -p)
for lib in libdnn.so libmultimedia.so; do
    grep -Fq "$lib " <<<"$libs" || { echo "缺少 $lib 请安装对应 RDK X5 系统 SDK" >&2; exit 1; }
done
if [[ ${1:-} == --build ]]; then
    for header in dnn/hb_dnn.h hb_media_codec.h; do
        [[ -r /usr/include/$header ]] || { echo "缺少 $header" >&2; exit 1; }
    done
    pkg-config --print-errors --exists opencv4 libavformat libavcodec libavutil libevent jsoncpp libcurl glib-2.0
fi
echo "SUNRISE5_PREFLIGHT_OK $(tr -d '\0' </proc/device-tree/model) /dev/bpu /dev/vpu"
