"""云端交互：策略拉取、事件窗口轮询、上传凭证、限速 PUT。

上传走「预签名 PUT 直连对象存储」，不经过应用服务器中转；盒子不持有对象存储凭证。
控制面接口契约（阶段②在 VIDEO 落地，两端字段名保持一致）：

- GET  {base}/snap/capture-policy?node_id=N   → {code:0,data:{...CapturePolicy}}
- GET  {base}/snap/event/active?node_id=N     → {code:0,data:{events:[{device_id,since,until}]}}
- POST {base}/snap/upload-ticket              → {code:0,data:{urls:{object_key:url},expires_in}}
- POST {base}/snap/upload-complete            → {code:0,data:{package_id}}
"""
from __future__ import annotations

import json
import logging
import os
import time
from http.client import HTTPConnection, HTTPSConnection
from typing import Any, Dict, List, Optional
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

LOG = logging.getLogger("easyaiot.snap_capture.transport")

DEFAULT_TIMEOUT = 15.0
DEFAULT_UPLOAD_TIMEOUT = 600.0
CHUNK_SIZE = 16 * 1024


class CloudError(RuntimeError):
    """云端返回非 0 code 或网络异常。"""


class CloudClient:
    def __init__(self, base_url: str, node_id: int, token: str, timeout: float = DEFAULT_TIMEOUT):
        self.base_url = (base_url or "").rstrip("/")
        self.node_id = int(node_id)
        self.token = token or ""
        self.timeout = timeout

    # ---------- 基础 ----------

    def _headers(self) -> Dict[str, str]:
        headers = {
            "Content-Type": "application/json",
            "X-Node-Id": str(self.node_id),
        }
        if self.token:
            headers["X-Agent-Token"] = self.token
            headers["X-Media-Internal-Token"] = self.token
        return headers

    def _request(self, path: str, method: str = "GET", payload: Optional[Dict[str, Any]] = None,
                 timeout: Optional[float] = None) -> Dict[str, Any]:
        url = self.base_url + path
        body = None
        if payload is not None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        request = Request(url, data=body, method=method, headers=self._headers())
        try:
            with urlopen(request, timeout=timeout or self.timeout) as response:
                raw = response.read().decode("utf-8") or "{}"
                status = response.status
        except Exception as exc:  # URLError / HTTPError / socket
            raise CloudError("%s %s 失败: %s" % (method, path, exc))
        try:
            parsed = json.loads(raw)
        except ValueError as exc:
            raise CloudError("%s %s 响应非 JSON: %s" % (method, path, exc))
        if status < 200 or status >= 300 or int(parsed.get("code", 1)) != 0:
            raise CloudError("%s %s 被拒绝: http=%s body=%s" % (method, path, status, str(parsed)[:300]))
        return parsed.get("data") or {}

    # ---------- 策略 / 事件 ----------

    def fetch_policy(self) -> Dict[str, Any]:
        return self._request("/snap/capture-policy?node_id=%d" % self.node_id)

    def fetch_active_events(self) -> List[Dict[str, Any]]:
        data = self._request("/snap/event/active?node_id=%d" % self.node_id)
        events = data.get("events") or []
        return [item for item in events if isinstance(item, dict)]

    # ---------- 上传 ----------

    def request_ticket(self, kind: str, device_id: str, objects: List[Dict[str, Any]]) -> Dict[str, str]:
        data = self._request("/snap/upload-ticket", method="POST", payload={
            "node_id": self.node_id,
            "kind": kind,
            "device_id": device_id,
            "objects": objects,
        })
        urls = data.get("urls") or {}
        if not isinstance(urls, dict):
            raise CloudError("上传凭证缺少 urls")
        return {str(key): str(value) for key, value in urls.items()}

    def complete(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        enriched = dict(payload)
        enriched["node_id"] = self.node_id
        return self._request("/snap/upload-complete", method="POST", payload=enriched)


def put_file(upload_url: str, path: str, bytes_per_sec: Optional[float] = None,
             content_type: str = "application/octet-stream",
             timeout: float = DEFAULT_UPLOAD_TIMEOUT) -> Dict[str, Any]:
    """限速 PUT：按 token bucket 的近似实现（分块发送 + 补齐时间差）。"""
    parsed = urlsplit(upload_url)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise CloudError("上传凭证 URL 非法: %s" % upload_url)
    target = parsed.path or "/"
    if parsed.query:
        target += "?" + parsed.query
    connection_cls = HTTPSConnection if parsed.scheme == "https" else HTTPConnection
    port = parsed.port or (443 if parsed.scheme == "https" else 80)
    size = os.path.getsize(path)
    started = time.time()
    connection = connection_cls(parsed.hostname, port, timeout=timeout)
    try:
        connection.putrequest("PUT", target, skip_host=True)
        connection.putheader("Host", parsed.netloc)
        connection.putheader("Content-Type", content_type)
        connection.putheader("Content-Length", str(size))
        connection.endheaders()
        sent = 0
        with open(path, "rb") as handle:
            while True:
                chunk = handle.read(CHUNK_SIZE)
                if not chunk:
                    break
                connection.send(chunk)
                sent += len(chunk)
                if bytes_per_sec and bytes_per_sec > 0:
                    due = sent / bytes_per_sec
                    elapsed = time.time() - started
                    if due > elapsed:
                        time.sleep(min(due - elapsed, 1.0))
        response = connection.getresponse()
        body = response.read(2048)
        if response.status < 200 or response.status >= 300:
            raise CloudError("上传被拒绝: http=%s body=%s" % (
                response.status, body.decode("utf-8", errors="replace")[:300]))
    finally:
        connection.close()
    return {"bytes": size, "duration_ms": int((time.time() - started) * 1000),
            "bytes_per_sec": (size / (time.time() - started)) if time.time() > started else 0.0}


def backoff_seconds(attempts: int) -> float:
    return min(300.0, float(2 ** min(max(attempts, 1), 8)))