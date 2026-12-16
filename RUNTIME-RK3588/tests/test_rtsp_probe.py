#!/usr/bin/env python3
import os
import socket
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PROBE = ROOT / "scripts" / "rtsp_probe.py"


class RtspProbeTest(unittest.TestCase):
    def listen(self):
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.bind(("127.0.0.1", 0))
        sock.listen(5)
        self.addCleanup(sock.close)
        return sock.getsockname()[1]

    def closed_port(self):
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
        sock.close()
        return port

    def fake_ffprobe(self, body):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        path = Path(temporary.name) / "ffprobe"
        path.write_text("#!/bin/bash\n" + body + "\n", encoding="utf-8")
        path.chmod(0o755)
        return str(path)

    def run_probe(self, url, *args, env=None):
        merged = dict(os.environ)
        if env:
            merged.update(env)
        return subprocess.run(
            ["python3", str(PROBE), *args, url],
            text=True,
            capture_output=True,
            env=merged,
            timeout=10,
        )

    def test_tcp_only_redacts_credentials(self):
        port = self.listen()
        result = self.run_probe(
            f"rtsp://admin:TopSecret123@127.0.0.1:{port}/stream1", "--tcp-only"
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn(
            f"RTSP_OK url=rtsp://***:***@127.0.0.1:{port}/stream1 mode=tcp-only",
            result.stdout,
        )
        self.assertNotIn("TopSecret123", result.stdout + result.stderr)

    def test_placeholder_credentials_are_reported_on_connection_refused(self):
        port = self.closed_port()
        result = self.run_probe(
            f"rtsp://user:password@127.0.0.1:{port}/stream1", "--tcp-only"
        )
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        output = result.stdout + result.stderr
        self.assertIn("RTSP_FAIL reason=tcp_failed", output)
        self.assertIn("示例占位凭据", output)
        self.assertIn(f"url=rtsp://***:***@127.0.0.1:{port}/stream1", output)
        self.assertNotIn(f"rtsp://user:password@127.0.0.1:{port}", output)

    def test_accepts_supported_h264_stream_via_ffprobe(self):
        port = self.listen()
        ffprobe = self.fake_ffprobe(
            """printf '%s\\n' '{"streams":[{"codec_name":"h264","width":640,"height":360,"avg_frame_rate":"15/1"}]}'"""
        )
        result = self.run_probe(
            f"rtsp://127.0.0.1:{port}/smoke",
            env={"EASYAIOT_RK3588_FFPROBE": ffprobe},
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("codec=h264 resolution=640x360 fps=15/1", result.stdout)

    def test_rejects_codec_unsupported_by_mpp(self):
        port = self.listen()
        ffprobe = self.fake_ffprobe(
            """printf '%s\\n' '{"streams":[{"codec_name":"mpeg4","width":640,"height":360}]}'"""
        )
        result = self.run_probe(
            f"rtsp://127.0.0.1:{port}/stream1",
            env={"EASYAIOT_RK3588_FFPROBE": ffprobe},
        )
        self.assertEqual(result.returncode, 4, result.stdout + result.stderr)
        self.assertIn("reason=unsupported_codec", result.stdout)
        self.assertIn("不受 RK3588 MPP 支持", result.stdout)

    def test_reports_ffprobe_stream_open_failure(self):
        port = self.listen()
        ffprobe = self.fake_ffprobe(
            'echo "rtsp://127.0.0.1/stream1: Method Not Allowed (405)" >&2\nexit 1'
        )
        result = self.run_probe(
            f"rtsp://127.0.0.1:{port}/stream1",
            env={"EASYAIOT_RK3588_FFPROBE": ffprobe},
        )
        self.assertEqual(result.returncode, 3, result.stdout + result.stderr)
        self.assertIn("reason=stream_open_failed", result.stdout)
        self.assertIn("Method Not Allowed", result.stdout)

    def test_ffprobe_error_output_redacts_credentials(self):
        port = self.listen()
        ffprobe = self.fake_ffprobe(
            'echo "rtsp://admin:TopSecret123@127.0.0.1/stream1: Method Not Allowed (405)" >&2\nexit 1'
        )
        result = self.run_probe(
            f"rtsp://admin:TopSecret123@127.0.0.1:{port}/stream1",
            env={"EASYAIOT_RK3588_FFPROBE": ffprobe},
        )
        output = result.stdout + result.stderr
        self.assertEqual(result.returncode, 3, output)
        self.assertIn("rtsp://***:***@127.0.0.1/stream1", output)
        self.assertNotIn("TopSecret123", output)

    def test_rejects_non_rtsp_url(self):
        result = self.run_probe("http://example.com/stream")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("reason=invalid_url", result.stdout)


if __name__ == "__main__":
    unittest.main()
