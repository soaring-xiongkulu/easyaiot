#!/usr/bin/env bash
set -euo pipefail
script_dir=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
# Optional board-local GStreamer bundle, extracted from Ubuntu arm64 packages.
gst=${SUNRISE5_GST_DIR:-$HOME/easyaiot/x5-test-gstreamer}/usr/lib/aarch64-linux-gnu
if [[ -d $gst/girepository-1.0 ]]; then
    export LD_LIBRARY_PATH="$gst${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
    export GI_TYPELIB_PATH="$gst/girepository-1.0${GI_TYPELIB_PATH:+:$GI_TYPELIB_PATH}"
    export GST_PLUGIN_PATH="$gst/gstreamer-1.0${GST_PLUGIN_PATH:+:$GST_PLUGIN_PATH}"
    mkdir -p "${XDG_CACHE_HOME:-$HOME/.cache}"
    export GST_REGISTRY="${XDG_CACHE_HOME:-$HOME/.cache}/easyaiot-sunrise5-gst.bin"
fi
exec /usr/bin/python3 "$script_dir/rtsp_test_feed.py" "$@"
