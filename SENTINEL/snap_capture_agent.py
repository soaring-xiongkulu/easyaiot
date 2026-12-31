#!/usr/bin/env python3
"""盒子侧抓拍采集 Agent 入口（ONVIF 快照路径）。

用法：
    python3 snap_capture_agent.py                # 前台运行（systemd Type=simple）
    SNAP_CAPTURE_PORT=9171 python3 snap_capture_agent.py

环境变量（策略级配置一律由云端下发，不在此配置）：
    NODE_ID / COMPUTE_NODE_ID   盒子编号（= 平台 edge_compute_node.id）
    AGENT_TOKEN                 节点令牌（同时接受 MEDIA_INTERNAL_TOKEN）
    SNAP_CAPTURE_API_BASE       VIDEO 控制面地址，默认 http://127.0.0.1:6000/video
    SNAP_CAPTURE_ROOT           本地缓冲根目录，默认 /var/lib/easyaiot/snap-capture
    SNAP_CAPTURE_PORT           运行态接口端口，默认 9171
"""
from __future__ import annotations

import json
import logging
import os
import signal
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict

from snap_capture.agent import AgentSettings, SnapCaptureAgent

LOG = logging.getLogger("easyaiot.snap_capture")


class StatusHandler(BaseHTTPRequestHandler):
    server_version = "EasyAIoTSnapCapture/1.0"

    @property
    def agent(self) -> SnapCaptureAgent:
        return self.server.agent  # type: ignore[attr-defined]

    def log_message(self, fmt, *args):  # 避免每条健康检查刷屏
        LOG.debug("%s - %s", self.address_string(), fmt % args)

    def _authorized(self) -> bool:
        token = (self.server.token or "") if hasattr(self.server, "token") else ""
        if not token:
            return True
        provided = (self.headers.get("X-Agent-Token") or self.headers.get("X-Media-Internal-Token") or "").strip()
        return provided == token

    def _write(self, status: int, payload: Dict[str, Any]) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path == "/actuator/health":
            self._write(200, {"status": "UP"})
            return
        if path in ("/snap-capture/status", "/snap-capture/health"):
            if not self._authorized():
                self._write(403, {"code": 403, "msg": "invalid agent token"})
                return
            try:
                self._write(200, {"code": 0, "msg": "success", "data": self.agent.status()})
            except Exception as exc:  # 运行态接口不允许把进程带崩
                LOG.exception("读取运行态失败")
                self._write(500, {"code": 500, "msg": str(exc)})
            return
        self._write(404, {"code": 404, "msg": "not found"})


def serve_status(agent: SnapCaptureAgent, host: str, port: int, token: str) -> ThreadingHTTPServer:
    server = ThreadingHTTPServer((host, port), StatusHandler)
    server.daemon_threads = True
    server.agent = agent  # type: ignore[attr-defined]
    server.token = token  # type: ignore[attr-defined]
    thread = threading.Thread(target=server.serve_forever, name="snap-status", daemon=True)
    thread.start()
    LOG.info("运行态接口监听 %s:%s", host, port)
    return server


def main() -> int:
    logging.basicConfig(
        level=(os.getenv("SNAP_CAPTURE_LOG_LEVEL") or "INFO").upper(),
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )
    settings = AgentSettings()
    try:
        agent = SnapCaptureAgent(settings)
    except Exception as exc:
        LOG.error("抓拍 Agent 初始化失败: %s", exc)
        return 2
    agent.start()
    host = os.getenv("SNAP_CAPTURE_HOST") or "0.0.0.0"
    port = int(os.getenv("SNAP_CAPTURE_PORT") or 9171)
    server = None
    try:
        server = serve_status(agent, host, port, settings.token)
    except OSError as exc:
        LOG.warning("运行态接口监听失败（不影响采集）: %s", exc)

    stop_event = threading.Event()

    def _shutdown(signum, _frame):
        LOG.info("收到信号 %s，准备退出", signum)
        stop_event.set()

    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            signal.signal(sig, _shutdown)
        except (ValueError, OSError):
            pass

    try:
        while not stop_event.wait(1.0):
            pass
    except KeyboardInterrupt:
        pass
    finally:
        agent.stop()
        if server:
            server.shutdown()
    LOG.info("抓拍 Agent 已退出")
    return 0


if __name__ == "__main__":
    sys.exit(main())