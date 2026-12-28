#!/usr/bin/env python3
"""Probe an RTSP endpoint before the RK3576 runtime starts.

Exit codes:
  0  endpoint reachable and video codec accepted (or --tcp-only)
  1  invalid argument / URL
  2  DNS or TCP connection failed
  3  ffprobe could not open or parse the RTSP stream
  4  video codec is not supported by RK3576 MPP
"""
from __future__ import annotations

import argparse
import errno
import json
import os
import re
import shutil
import socket
import subprocess
import sys
from urllib.parse import urlsplit, urlunsplit

SUPPORTED_CODECS = ("h264", "hevc", "vp8", "vp9", "av1", "mjpeg")
_CREDENTIAL_URL_RE = re.compile(r"(rtsps?://)[^/\s@]+@")


def redact_text(text: str) -> str:
    """Replace credentials embedded in RTSP URLs inside free-form tool output."""
    return _CREDENTIAL_URL_RE.sub(r"\1***:***@", text)


class ProbeError(Exception):
    def __init__(self, code: int, reason: str, detail: str):
        super().__init__(detail)
        self.code = code
        self.reason = reason
        self.detail = detail


def _split_url(url: str):
    parts = urlsplit(url)
    try:
        host = parts.hostname
        port = parts.port
    except ValueError as exc:
        raise ProbeError(1, "invalid_url", "RTSP 地址格式无效: %s" % exc)
    if parts.scheme not in ("rtsp", "rtsps") or not host:
        raise ProbeError(
            1,
            "invalid_url",
            "RTSP 地址必须以 rtsp:// 或 rtsps:// 开头并包含主机",
        )
    if port is None:
        port = 322 if parts.scheme == "rtsps" else 554
    return parts, host, port


def _host_display(host: str) -> str:
    return "[%s]" % host if ":" in host else host


def redact_url(url: str) -> str:
    """Return a URL safe for logs (credentials replaced with ***)."""
    try:
        parts, host, port = _split_url(url)
    except ProbeError:
        return "<invalid-rtsp-url>"
    host_display = _host_display(host)
    if parts.username is not None or parts.password is not None:
        netloc = "***:***@%s:%d" % (host_display, port)
    else:
        netloc = "%s:%d" % (host_display, port)
    return urlunsplit((parts.scheme, netloc, parts.path, parts.query, parts.fragment))


def is_example_placeholder(url: str) -> bool:
    try:
        parts, _host, _port = _split_url(url)
    except ProbeError:
        return False
    return parts.username == "user" and parts.password == "password"


def _placeholder_note(url: str) -> str:
    if is_example_placeholder(url):
        return "该地址仍包含示例占位凭据 user:password（可能未替换为实际摄像头地址）；"
    return ""


def check_tcp(host: str, port: int, timeout: float) -> None:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return
    except socket.gaierror as exc:
        raise ProbeError(2, "dns_failed", "域名解析失败 %s: %s" % (host, exc))
    except (TimeoutError, socket.timeout):
        raise ProbeError(
            2,
            "tcp_timeout",
            "TCP 连接 %s:%d 超时（%.1f 秒）" % (host, port, timeout),
        )
    except OSError as exc:
        labels = {
            errno.ENETUNREACH: "网络不可达（No route to host）",
            errno.EHOSTUNREACH: "主机不可达（No route to host）",
            errno.ECONNREFUSED: "端口拒绝连接（Connection refused）",
        }
        label = labels.get(exc.errno, "TCP 连接失败")
        suffix = "" if not exc.strerror else ": %s" % exc.strerror
        raise ProbeError(2, "tcp_failed", "%s %s:%d%s" % (label, host, port, suffix))


def _run_ffprobe(ffprobe: str, url: str, timeout: float) -> dict:
    # The subprocess deadline covers FFmpeg 4.x, which treats -timeout as listen mode.
    cmd = [
        ffprobe,
        "-v",
        "error",
        "-rtsp_transport",
        "tcp",
        "-select_streams",
        "v:0",
        "-show_entries",
        "stream=codec_name,width,height,avg_frame_rate",
        "-of",
        "json",
        url,
    ]
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=max(timeout + 5.0, 8.0),
        )
    except subprocess.TimeoutExpired:
        raise ProbeError(
            3,
            "stream_timeout",
            "ffprobe 在 %.0f 秒内未完成 RTSP 流探测" % max(timeout + 5.0, 8.0),
        )
    except OSError as exc:
        raise ProbeError(3, "ffprobe_failed", "无法执行 ffprobe: %s" % exc)

    if proc.returncode != 0 or not proc.stdout.strip():
        detail = "ffprobe 未返回视频流信息"
        for line in proc.stderr.splitlines():
            line = redact_text(line.strip())
            if line:
                detail = "RTSP 握手或取流失败: %s" % line
                break
        raise ProbeError(3, "stream_open_failed", detail)

    try:
        info = json.loads(proc.stdout)
    except (TypeError, ValueError) as exc:
        raise ProbeError(3, "ffprobe_parse_failed", "ffprobe 输出无法解析: %s" % exc)

    streams = info.get("streams") if isinstance(info, dict) else None
    if not isinstance(streams, list) or not streams:
        raise ProbeError(3, "stream_open_failed", "RTSP 流中没有视频轨道")
    return streams[0]


def probe(url: str, timeout: float = 5.0, tcp_only: bool = False) -> str:
    parts, host, port = _split_url(url)
    display = redact_url(url)
    note = _placeholder_note(url)

    try:
        check_tcp(host, port, timeout)
    except ProbeError as exc:
        raise ProbeError(exc.code, exc.reason, note + exc.detail)

    endpoint = "%s:%d" % (_host_display(host), port)
    if tcp_only:
        return "RTSP_OK url=%s mode=tcp-only endpoint=%s" % (display, endpoint)

    ffprobe = os.environ.get("EASYAIOT_RK3576_FFPROBE") or shutil.which("ffprobe")
    if not ffprobe:
        print(
            "RTSP_WARN url=%s detail=未找到 ffprobe，仅完成 TCP 连通性检查"
            % display,
            file=sys.stderr,
        )
        return "RTSP_OK url=%s mode=tcp-only endpoint=%s" % (display, endpoint)

    try:
        stream = _run_ffprobe(ffprobe, url, timeout)
    except ProbeError as exc:
        raise ProbeError(exc.code, exc.reason, note + exc.detail)

    codec = str(stream.get("codec_name") or "unknown").lower()
    if codec not in SUPPORTED_CODECS:
        raise ProbeError(
            4,
            "unsupported_codec",
            "视频编码 %s 不受 RK3576 MPP 支持（支持 H.264/H.265/VP8/VP9/AV1/MJPEG），请在摄像头改为 H.264 或 H.265"
            % codec,
        )

    width = stream.get("width", "?")
    height = stream.get("height", "?")
    fps = stream.get("avg_frame_rate") or "?"
    return "RTSP_OK url=%s codec=%s resolution=%sx%s fps=%s endpoint=%s" % (
        display,
        codec,
        width,
        height,
        fps,
        endpoint,
    )


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="探测 RTSP 地址连通性与视频编码（RK3576 MPP 预检）"
    )
    parser.add_argument("url", help="rtsp:// 或 rtsps:// 地址")
    parser.add_argument(
        "--timeout",
        type=float,
        default=5.0,
        help="TCP/ffprobe 超时秒数，默认 5",
    )
    parser.add_argument(
        "--tcp-only",
        action="store_true",
        help="只检查 DNS 与 TCP 端口，不调用 ffprobe",
    )
    args = parser.parse_args(argv)
    timeout = max(0.2, float(args.timeout))
    try:
        print(probe(args.url, timeout=timeout, tcp_only=args.tcp_only))
        return 0
    except ProbeError as exc:
        print(
            "RTSP_FAIL reason=%s url=%s detail=%s"
            % (exc.reason, redact_url(args.url), exc.detail)
        )
        return exc.code


if __name__ == "__main__":
    sys.exit(main())
