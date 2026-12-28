"""Exercise NVDEC, CUDA preprocessing and TensorRT on an NVIDIA GPU with an existing engine and stream."""

import argparse
import json
from pathlib import Path
import socket
import subprocess
import tempfile
import time
from urllib.request import Request, urlopen


def main():
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("engine", type=Path)
    parser.add_argument("source", help="RTSP URL or local H.264/H.265 MP4")
    parser.add_argument("--classes", type=Path, default=root / "models/coco.names")
    parser.add_argument("--runtime", type=Path, default=root / "build/RUNTIME")
    parser.add_argument("--seconds", type=int, default=10)
    parser.add_argument("--endpoint", default="nvdec-cuda-surface",
                        help="Required decode_ep returned by /metrics")
    parser.add_argument("--require-no-drops", action="store_true",
                        help="Fail if any decode/infer/result queue dropped a frame")
    args = parser.parse_args()
    if args.seconds < 1 or "\n" in args.source or "\r" in args.source:
        parser.error("expected a positive duration and one source")

    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    base = f"http://127.0.0.1:{port}"
    with tempfile.TemporaryDirectory() as tmp:
        config = Path(tmp) / "smoke.ini"
        config.write_text(
            f"[video]\nrtsp_url={args.source}\n[ai]\nmodel_path={args.engine.resolve()}\n"
            f"classes_path={args.classes.resolve()}\n[task]\ncontrol_port={port}\n"
            "[features]\nenable_alarm=false\n[video_task]\nalgo_bus_transport=http\n"
        )
        process = subprocess.Popen([args.runtime, config])
        try:
            deadline = time.monotonic() + 30
            while time.monotonic() < deadline:
                if process.poll() is not None:
                    raise RuntimeError("runtime exited before the first inference")
                try:
                    with urlopen(base + "/metrics", timeout=2) as response:
                        start = json.load(response)
                    if start["inferred"] > 0:
                        break
                except OSError:
                    pass
                time.sleep(0.2)
            else:
                raise RuntimeError("no inference within 30 seconds")
            if start["decode_ep"] != args.endpoint:
                raise RuntimeError(
                    f"unexpected decode endpoint {start['decode_ep']!r}, expected {args.endpoint!r}")
            time.sleep(args.seconds)
            with urlopen(base + "/metrics", timeout=2) as response:
                end = json.load(response)
            print(json.dumps(end, indent=2))
            if end["errors"]:
                raise RuntimeError("hardware pipeline reported errors")
            if any(end[key] <= start[key] for key in ("decoded", "inferred")):
                raise RuntimeError("hardware pipeline stalled")
            drops = end["decode_drops"] + end["infer_drops"] + end["result_drops"]
            if args.require_no_drops and drops:
                raise RuntimeError(f"bounded queues dropped {drops} frames")
            with urlopen(Request(base + "/stop", method="POST"), timeout=2) as response:
                response.read()
            if process.wait(timeout=10) != 0:
                raise RuntimeError("runtime failed on shutdown")
        finally:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()


if __name__ == "__main__":
    main()
