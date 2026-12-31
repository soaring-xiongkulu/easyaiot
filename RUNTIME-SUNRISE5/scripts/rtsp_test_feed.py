#!/usr/bin/env python3
"""Serve the RDK X5 sample image on a loopback-only RTSP mount."""
from pathlib import Path
import argparse
import re
import subprocess
import tempfile
import gi

gi.require_version("Gst", "1.0")
gi.require_version("GstRtspServer", "1.0")
from gi.repository import GLib, Gst, GstRtspServer

parser = argparse.ArgumentParser()
parser.add_argument("--image", type=Path, default=Path(
    "/app/pydev_demo/02_detection_sample/03_ultralytics_yolov8/kite.jpg"))
parser.add_argument("--clip", type=Path, help="预编码 MP4（H.264 或 --hevc），用于验证解码吞吐")
parser.add_argument("--port", type=int, default=18554)
parser.add_argument("--hevc", action="store_true")
parser.add_argument("--check", action="store_true")
parser.add_argument("--prepare", type=Path, help="编码测试图为 10 FPS Annex B H.264 循环片段")
args = parser.parse_args()
if not args.clip and not args.image.is_file() and args.image == parser.get_default("image"):
    sample = next(Path("/app").glob("*/02_*/*yolov8/kite.jpg"), None)
    if sample:
        args.image = sample
if args.clip and not args.clip.is_file():
    parser.error("请用 --clip 指定本机 MP4 文件")
if not args.clip and not args.image.is_file():
    parser.error("请用 --image 指定测试 JPG")
if args.prepare:
    if args.clip or args.hevc:
        parser.error("--prepare 仅用于将 JPG 转为本机测试源")
    args.prepare.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.prepare.parent) as work:
        raw = Path(work) / "demo.h264"
        subprocess.run([
            "ffmpeg", "-nostdin", "-loglevel", "error", "-loop", "1", "-framerate", "10",
            "-i", str(args.image), "-vf", "scale=960:640", "-t", "2", "-c:v", "libx264",
            "-threads", "1", "-bf", "0", "-g", "10", "-preset", "veryfast",
            "-x264-params", "aud=1:slices=1:repeat-headers=1", "-maxrate", "1500k", "-bufsize", "1600k",
            "-crf", "16", "-pix_fmt", "yuv420p", "-f", "h264", str(raw),
        ], check=True)
        raw.replace(args.prepare)
    args.clip = args.prepare
Gst.init(None)
encoder = "x265enc" if args.hevc else "x264enc"
pay = "rtph265pay" if args.hevc else "rtph264pay"
loop = args.clip and args.clip.suffix == ".h264" and not args.hevc
if loop:
    plugins = ("appsrc", "identity")
elif args.clip:
    plugins = ("qtdemux", "h265parse" if args.hevc else "h264parse")
else:
    plugins = ("jpegdec", "imagefreeze", encoder)
for plugin in (*plugins, pay):
    if not Gst.ElementFactory.find(plugin):
        parser.error(f"缺少 GStreamer 插件 {plugin}")
if loop:
    units = [block for block in re.split(b"(?=\\x00\\x00\\x00\\x01\\x09)", args.clip.read_bytes()) if block]
    if not units or any(not unit.startswith(b"\x00\x00\x00\x01\x09") for unit in units):
        parser.error("请用 --prepare 生成带 AUD 的循环片段")
if args.check:
    print("SUNRISE5_FEED_OK", args.image)
    raise SystemExit(0)
server = GstRtspServer.RTSPServer()
server.set_address("127.0.0.1")
server.set_service(str(args.port))
factory = GstRtspServer.RTSPMediaFactory()
factory.set_shared(True)
source = str((args.clip or args.image).resolve()).replace("\\", "\\\\").replace('"', '\\"')
source_element = f'filesrc location="{source}"'
if loop:
    source_element = ('appsrc name=input is-live=true format=time block=true max-bytes=262144 '
                      'caps=video/x-h264,stream-format=byte-stream,alignment=au,framerate=10/1')
    pipeline = "identity sync=true"

    def attach_source(_factory, media):
        frame_id = 0

        def submit(src, _length):
            nonlocal frame_id
            block = units[frame_id % len(units)]
            buf = Gst.Buffer.new_allocate(None, len(block), None)
            buf.fill(0, block)
            buf.duration = Gst.SECOND // 10
            buf.pts = frame_id * (Gst.SECOND // 10)
            buf.dts = buf.pts
            frame_id += 1
            src.emit('push-buffer', buf)

        media.get_element().get_by_name('input').connect('need-data', submit)

    factory.connect('media-configure', attach_source)
elif args.clip:
    parser_name = "h265parse" if args.hevc else "h264parse"
    pipeline = f'qtdemux ! {parser_name}'
else:
    pipeline = (
        'jpegdec ! imagefreeze is-live=true ! videoconvert ! videoscale ! '
        'video/x-raw,format=I420,width=960,height=640,framerate=10/1 ! '
        f'{encoder} tune=zerolatency speed-preset=ultrafast bitrate=1600 key-int-max=10'
    )
factory.set_launch(
    f'( {source_element} ! {pipeline} ! {pay} name=pay0 pt=96 config-interval={0 if loop else 1} )'
)
server.get_mount_points().add_factory("/smoke", factory)
if not server.attach(None):
    raise SystemExit("无法绑定回环 RTSP 端口")
print(f"rtsp://127.0.0.1:{args.port}/smoke", flush=True)
GLib.MainLoop().run()
