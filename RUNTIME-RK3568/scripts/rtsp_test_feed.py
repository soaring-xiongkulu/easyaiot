#!/usr/bin/env python3
"""Local GStreamer RTSP test feed for RK3568 runtime verification.

Serves a 640x360@15 H.264 test stream on rtsp://127.0.0.1:18554/smoke by default.
"""
from __future__ import annotations

import argparse

import gi

gi.require_version("Gst", "1.0")
gi.require_version("GstRtspServer", "1.0")
from gi.repository import GLib, Gst, GstRtspServer

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = "18554"
DEFAULT_MOUNTS = ("smoke", "smoke2")
LAUNCH = (
    "( videotestsrc is-live=true pattern=ball ! "
    "video/x-raw,format=I420,width=640,height=360,framerate=15/1 ! "
    "openh264enc bitrate=500000 gop-size=15 ! "
    "h264parse ! rtph264pay name=pay0 pt=96 config-interval=1 )"
)


def missing_plugin_message(elements):
    return (
        "缺少 GStreamer 插件: %s；请安装 gstreamer1.0-plugins-bad 与 "
        "gstreamer1.0-plugins-good" % ", ".join(elements)
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description="本机 RTSP 测试流服务")
    parser.add_argument("--host", default=DEFAULT_HOST, help="监听地址")
    parser.add_argument("--port", default=DEFAULT_PORT, help="监听端口")
    parser.add_argument(
        "--mount",
        action="append",
        dest="mounts",
        help="挂载路径，可重复指定，默认 smoke 与 smoke2",
    )
    args = parser.parse_args(argv)
    mounts = [m.strip("/") for m in (args.mounts or DEFAULT_MOUNTS) if m.strip("/")]
    if not mounts:
        raise SystemExit("至少需要一个非空 --mount 路径")

    Gst.init(None)
    encoder = "openh264enc"
    launch = LAUNCH
    if not Gst.ElementFactory.find(encoder):
        encoder = "x264enc"
        launch = launch.replace("openh264enc bitrate=500000 gop-size=15",
                                "x264enc bitrate=500 key-int-max=15 tune=zerolatency speed-preset=ultrafast")
    required = [encoder, "h264parse", "rtph264pay"]
    missing = [name for name in required if Gst.ElementFactory.find(name) is None]
    if missing:
        raise SystemExit(missing_plugin_message(missing))

    server = GstRtspServer.RTSPServer()
    server.set_address(args.host)
    server.set_service(str(args.port))
    mount_points = server.get_mount_points()
    for name in mounts:
        factory = GstRtspServer.RTSPMediaFactory()
        factory.set_shared(True)
        factory.set_launch(launch)
        mount_points.add_factory("/" + name, factory)

    if not server.attach(None):
        raise SystemExit(
            "无法绑定 RTSP 测试流服务 %s:%s" % (args.host, args.port)
        )
    print(
        "RTSP test feed listening on rtsp://%s:%s/{%s}"
        % (args.host, args.port, ",".join(mounts)),
        flush=True,
    )
    GLib.MainLoop().run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
