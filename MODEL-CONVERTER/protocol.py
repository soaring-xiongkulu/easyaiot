"""Process and workspace protocol shared by the standalone converters."""

import argparse
import fcntl
from http.server import BaseHTTPRequestHandler
import json
import os
from pathlib import Path
import re
import signal
import socketserver
import subprocess
import sys
import tempfile
from threading import Lock
import time
from urllib.parse import parse_qs, urlsplit


CONVERSION_TIMEOUT = 50 * 60
_processes = set()
_processes_lock = Lock()
LOAD_ENV = """
set -e
module=$1
shift
if [ -r "$module/env.sh" ]; then
    set -a
    source "$module/env.sh" >&2
    set +a
fi
exec "$@"
"""


def require_file(path):
    if path.is_symlink() or not path.is_file() or path.stat().st_size == 0:
        raise ValueError(f"Missing or empty {path.name}")


def _kill_group(process):
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass


def _stop(*_):
    raise KeyboardInterrupt


class Tools:
    def __init__(self, module, job=None, deadline=None):
        self.module = module
        self.job = job
        self.deadline = deadline

    def asset(self, name):
        return self.module / "libexec" / name

    def run(self, *args, capture=False):
        # Use the interpreter or executables selected by this module's env.sh.
        cmd = ["/bin/bash", "-c", LOAD_ENV, "converter", self.module, *args]
        timeout = 12 if self.deadline is None else max(0.1, self.deadline - time.monotonic())
        with tempfile.TemporaryFile() as output, (
            (self.job / "compiler.log").open("a+b") if self.job else tempfile.TemporaryFile()
        ) as log:
            with subprocess.Popen(
                cmd, cwd=self.job, stdin=subprocess.DEVNULL,
                stdout=log if self.job and not capture else output, stderr=log, start_new_session=True,
            ) as process:
                with _processes_lock:
                    _processes.add(process)
                try:
                    status = process.wait(timeout=timeout)
                except BaseException:
                    _kill_group(process)
                    process.wait()
                    raise
                finally:
                    with _processes_lock:
                        _processes.discard(process)
            if status:
                log.seek(max(0, log.seek(0, os.SEEK_END) - 3000))
                raise RuntimeError(f"{args[0]} ({status})\n{log.read().decode(errors='replace').strip()}")
            output.seek(0)
            return output.read(16384).decode(errors="replace").strip()


def main(target, extension, probe, convert, *, source_formats=("onnx",)):
    signal.signal(signal.SIGTERM, _stop)
    parser = argparse.ArgumentParser(prog=f"CONVERTER ({target})")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("probe")
    for command, argument in (("convert", "job"), ("serve", "socket")):
        subparser = commands.add_parser(command)
        subparser.add_argument("workspace", type=Path)
        subparser.add_argument(argument)
    args = parser.parse_args()
    module = Path(sys.argv[0]).resolve().parent

    def status():
        return {"target": target, "detail": probe(Tools(module))}

    def run_job(name):
        if not re.fullmatch(r"job-[a-zA-Z0-9_-]{8,64}", name):
            raise ValueError("Invalid job directory")
        workspace = args.workspace.resolve(strict=True)
        job = workspace / name
        if not job.is_dir() or job.is_symlink():
            raise ValueError("Job directory is unavailable")
        metadata = json.loads((job / "job.json").read_text(encoding="utf-8"))
        if metadata.get("target") != target:
            raise ValueError("Job target does not match this module")
        source_format = metadata.get("source_format", "onnx")
        if source_format not in source_formats:
            raise ValueError("Unsupported source format")
        source = job / f"source.{source_format}"
        require_file(source)
        output = job / f"model{extension}"
        deadline = time.monotonic() + CONVERSION_TIMEOUT
        with (workspace / f"{target}.lock").open("a") as lock:
            while True:
                try:
                    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    break
                except BlockingIOError:
                    if time.monotonic() >= deadline:
                        raise TimeoutError("Timed out waiting for the converter")
                    time.sleep(0.25)
            if output.exists() or output.is_symlink():
                raise ValueError("Job output already exists")
            convert(Tools(module, job, deadline), source, output, metadata)
        return {"target": target}

    if args.command == "serve":
        serve(Path(args.socket), status, run_job)
        return
    try:
        print(json.dumps(status() if args.command == "probe" else run_job(args.job)))
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        print(str(error), file=sys.stderr)
        raise SystemExit(1) from None


def serve(socket_path, status, run_job):
    class Handler(BaseHTTPRequestHandler):
        def address_string(self):
            return "local"

        def do_GET(self):
            if self.path == "/probe":
                self.reply(status)
            else:
                self.send_error(404)

        def do_POST(self):
            path = urlsplit(self.path)
            if path.path == "/convert":
                self.reply(lambda: run_job(parse_qs(path.query).get("job", [""])[0]))
            else:
                self.send_error(404)

        def reply(self, operation):
            try:
                result = operation()
                code = 200
            except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
                result, code = {"error": str(error)}, 422
            data = json.dumps(result).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            try:
                self.wfile.write(data)
            except (BrokenPipeError, ConnectionResetError):
                pass

    class Server(socketserver.ThreadingUnixStreamServer):
        daemon_threads = True

    with Server(str(socket_path), Handler) as server:
        try:
            socket_path.chmod(0o660)
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            with _processes_lock:
                for process in _processes:
                    _kill_group(process)
            socket_path.unlink(missing_ok=True)
