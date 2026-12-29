#!/usr/bin/env python3
"""Standalone RUNTIME edge agent using the same MQTT protocol as the RK packages."""
from __future__ import annotations

import argparse
import configparser
import hashlib
import hmac
import http.client
import json
import os
import platform
import re
import shutil
import signal
import socket
import subprocess
import threading
import time
import urllib.error
import urllib.request
import uuid
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse


SPEC_VERSION = "easyaiot.edge.telemetry/v1"
AGENT_VERSION = "1.1.0"


def compact_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def sign_envelope(token: str, message_type: str, node_id: int, payload: dict[str, Any]) -> dict[str, Any]:
    payload_text = compact_json(payload)
    message_id = uuid.uuid4().hex
    sent_at = int(time.time() * 1000)
    canonical = "\n".join((SPEC_VERSION, message_type, str(node_id), message_id, str(sent_at), payload_text))
    signature = hmac.new(token.encode(), canonical.encode(), hashlib.sha256).hexdigest()
    return {
        "specVersion": SPEC_VERSION,
        "messageType": message_type,
        "nodeId": node_id,
        "messageId": message_id,
        "sentAt": sent_at,
        "payload": payload_text,
        "signature": signature,
    }


def verify_envelope(envelope: dict[str, Any], token: str, node_id: int, message_type: str) -> dict[str, Any]:
    if envelope.get("specVersion") != SPEC_VERSION or envelope.get("messageType") != message_type:
        raise ValueError("协议版本或消息类型不匹配")
    if int(envelope.get("nodeId") or 0) != node_id:
        raise ValueError("nodeId 不匹配")
    sent_at = int(envelope.get("sentAt") or 0)
    if abs(int(time.time() * 1000) - sent_at) > 120_000:
        raise ValueError("命令已过期")
    payload_text = str(envelope.get("payload") or "")
    canonical = "\n".join((SPEC_VERSION, message_type, str(node_id), str(envelope.get("messageId") or ""),
                            str(sent_at), payload_text))
    expected = hmac.new(token.encode(), canonical.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, str(envelope.get("signature") or "")):
        raise ValueError("命令签名无效")
    payload = json.loads(payload_text)
    if not isinstance(payload, dict):
        raise ValueError("命令 payload 必须是对象")
    return payload


def read_text(path: str) -> str:
    try:
        return Path(path).read_text(encoding="utf-8", errors="ignore").strip()
    except OSError:
        return ""


def hardware_fingerprint() -> str:
    parts = [read_text("/etc/machine-id"), read_text("/sys/class/dmi/id/product_uuid")]
    cpuinfo = read_text("/proc/cpuinfo")
    serial = re.search(r"^Serial\s*:\s*(\S+)", cpuinfo, re.MULTILINE | re.IGNORECASE)
    if serial:
        parts.append(serial.group(1))
    parts.extend((platform.machine(), socket.gethostname()))
    return hashlib.sha256("|".join(filter(None, parts)).encode()).hexdigest()


def local_ip() -> str:
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect(("8.8.8.8", 80))
        return sock.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        sock.close()


def read_meminfo() -> dict[str, int]:
    values: dict[str, int] = {}
    for line in read_text("/proc/meminfo").splitlines():
        if ":" not in line:
            continue
        key, raw = line.split(":", 1)
        match = re.search(r"\d+", raw)
        if match:
            values[key] = int(match.group()) * 1024
    return values


def cpu_sample() -> tuple[int, int]:
    fields = read_text("/proc/stat").partition("\n")[0].split()[1:]
    if len(fields) < 4 or not all(value.isdigit() for value in fields):
        return 0, 0
    values = [int(value) for value in fields]
    idle = values[3] + (values[4] if len(values) > 4 else 0)
    return sum(values), idle


def temperatures() -> list[float]:
    result: list[float] = []
    for path in Path("/sys/class/thermal").glob("thermal_zone*/temp"):
        try:
            value = float(path.read_text().strip())
            if value > 1000:
                value /= 1000.0
            if -20 <= value <= 150:
                result.append(value)
        except (OSError, ValueError):
            continue
    return result


# target: vendor, product, accelerator, chips per device, default control port.
# Atlas 300V uses the 310P binary and systemd template but has its own task target.
PROFILES = {
    "generic": ("generic", platform.machine(), "cpu", 0, 8000),
    "bm1684": ("sophon", "BM1684", "tpu", 1, 8000),
    "bm1688": ("sophon", "BM1688", "tpu", 1, 8000),
    "nvidia": ("nvidia", "NVIDIA", "gpu", 1, 8000),
    "ascend310b": ("huawei", "Ascend 310B", "npu", 1, 8200),
    "ascend310p": ("huawei", "Ascend 310P", "npu", 1, 8200),
    "ascend300v": ("huawei", "Atlas 300V", "npu", 1, 8200),
    "ascend300iduo": ("huawei", "Atlas 300I Duo", "npu", 2, 8200),
}
TASK_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}")
LOCAL_HTTP = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def read_config(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("配置必须为 JSON 对象")
    config = data.get("control_plane", data)
    if not isinstance(config, dict) or config.get("enabled") is not True:
        raise ValueError("请显式设置 control_plane.enabled=true")
    url = str(config.get("url") or config.get("control_plane_url") or "").rstrip("/")
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.hostname or parsed.username or parsed.query or parsed.fragment:
        raise ValueError("control_plane.url 必须是中心 VIDEO 边缘计算接口的 HTTP(S) 地址")
    config["control_plane_url"] = url
    for key, default, low, high in (
        ("agent_port", 9100, 1024, 65535),
        ("heartbeat_interval_seconds", 10, 5, 300),
    ):
        value = config.get(key, default)
        if type(value) is not int or not low <= value <= high:
            raise ValueError(f"{key} 必须是 {low}–{high} 的整数")
        config[key] = value
    if "accelerator_count" in config:
        count = config["accelerator_count"]
        if type(count) is not int or not 0 <= count <= 64:
            raise ValueError("accelerator_count 必须为 0–64 的整数")
    for key in ("join_token", "node_name", "soc_model", "runtime_version"):
        if key in config and not isinstance(config[key], str):
            raise ValueError(f"{key} 必须为字符串")
    return config


def gpu_snapshot() -> list[dict[str, Any]]:
    """Discrete GPUs expose NVML via nvidia-smi, Jetson exposes per-mille load."""
    try:
        result = subprocess.run(
            ["nvidia-smi", "--query-gpu=name,utilization.gpu,temperature.gpu", "--format=csv,noheader,nounits"],
            capture_output=True, text=True, check=True, timeout=2,
        )
        rows = []
        for line in result.stdout.splitlines():
            if not line.strip():
                continue
            name, load, temp = (field.strip() for field in line.rsplit(",", 2))
            item = {"name": name, "core": len(rows)}
            if load.isdigit():
                item["loadPercent"] = min(100, int(load))
            if temp.isdigit():
                item["temperatureC"] = int(temp)
            rows.append(item)
        if rows:
            return rows
    except (OSError, subprocess.SubprocessError, ValueError):
        pass
    for path in Path("/sys/class/devfreq").glob("*gpu*/device/load"):
        raw = read_text(str(path))
        if raw.isdigit():
            return [{"name": "Jetson GPU", "core": 0, "loadPercent": min(100, int(raw) / 10)}]
    return []


def accelerator_snapshot(target: str, count: int) -> list[dict[str, Any]]:
    """Keep missing vendor counters distinct from a measured zero."""
    if target == "nvidia":
        return gpu_snapshot()
    rows = []
    if target.startswith("bm"):
        for driver in ("bm-tpu", "bm-sophon"):
            for path in sorted(Path("/sys/class", driver).glob(f"{driver}*/device/npu_usage")):
                # Some drivers print both the recent window (usage) and lifetime average (avusage).
                counter = read_text(str(path))
                load = re.match(r'^\s*"?usage"?\s*:\s*(\d{1,3})(?=[\s,%]|$)', counter, re.I)
                if not load:
                    load = re.fullmatch(r"(\d{1,3})\s*%?", counter)
                if load and int(load[1]) <= 100:
                    rows.append({"name": path.parent.parent.name, "core": len(rows), "loadPercent": int(load[1])})
    elif target.startswith("ascend") and count and shutil.which("npu-smi"):
        # CANN's usages report is per physical device and chip. The Duo has two chips.
        # Physical NPU IDs need not start at 0, e.g. on Atlas 300V systems.
        try:
            listing = subprocess.run(["npu-smi", "info", "-l"], capture_output=True, text=True,
                                     check=True, timeout=1)
            cards = re.findall(r"(?im)^\s*NPU ID\s*:\s*(\d+)\s*$", listing.stdout)
        except (OSError, subprocess.SubprocessError):
            cards = []
        for index in range(count):
            card, chip = divmod(index, PROFILES[target][3])
            if cards:
                if card >= len(cards):
                    break
                card = int(cards[card])
            try:
                report = subprocess.run(
                    ["npu-smi", "info", "-t", "usages", "-i", str(card), "-c", str(chip)],
                    capture_output=True, text=True, check=True, timeout=1,
                )
            except (OSError, subprocess.SubprocessError):
                break
            load = re.search(r"(?im)^\s*AI\s*Core\s+(?:Usage Rate|Utilization)[^:\n]*:\s*(\d+(?:\.\d+)?)", report.stdout)
            if load and float(load[1]) <= 100:
                rows.append({"name": f"NPU-{card}-{chip}", "core": index, "loadPercent": float(load[1])})
    return rows


def parse_broker(raw: str) -> tuple[str, int, bool]:
    parsed = urlparse(raw if "://" in raw else f"mqtt://{raw}")
    if not parsed.hostname:
        raise ValueError(f"MQTT Broker 地址无效: {raw}")
    secure = parsed.scheme in ("mqtts", "ssl", "tls")
    return parsed.hostname, parsed.port or (8883 if secure else 1883), secure


def local_json(port: int, endpoint: str) -> dict[str, Any]:
    with LOCAL_HTTP.open(f"http://127.0.0.1:{port}/{endpoint}", timeout=1.0) as response:
        data = json.loads(response.read(1024 * 1024))
    if not isinstance(data, dict):
        raise ValueError("运行时健康数据格式无效")
    return data


class Agent:
    def __init__(self, config_path: Path, target: str, task_dir: Path, service: str, state_dir: Path):
        self.config = read_config(config_path)
        self.target = target
        self.task_dir = task_dir
        if service and not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", service):
            raise ValueError("无效的系统服务名")
        self.service = service
        self.state_path = state_dir / "edge-agent-state.json"
        self.previous_frames: dict[tuple[str, int], tuple[float, int]] = {}
        if target in ("ascend310p", "ascend300v"):
            for ini in task_dir.glob("*.ini"):
                if re.search(r"(?im)^\s*target\s*=\s*ascend300v\b", read_text(str(ini))):
                    self.target = "ascend300v"
                    break
        self.hardware = self.hardware_info()
        self.state: dict[str, Any] = {}
        self.client = None
        self.connected = threading.Event()
        self.stop_event = threading.Event()
        self.cpu_previous = cpu_sample()
        self.httpd: ThreadingHTTPServer | None = None
        self.latest_payload: dict[str, Any] = {}
        self.seen_command_messages: dict[str, float] = {}

    def load_state(self) -> None:
        if self.state_path.is_file():
            self.state = json.loads(self.state_path.read_text(encoding="utf-8"))

    def save_state(self) -> None:
        temporary = self.state_path.with_suffix(".tmp")
        fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_NOFOLLOW, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(self.state, stream, ensure_ascii=False)
        temporary.replace(self.state_path)

    def hardware_info(self) -> dict[str, Any]:
        provider, model, kind, count, _ = PROFILES[self.target]
        if self.target == "nvidia":
            board = read_text("/proc/device-tree/model").rstrip("\0")
            devices = gpu_snapshot()
            if "jetson" in board.lower():
                model = board
            elif devices:
                model = devices[0]["name"]
            count = len(devices) or count
        elif self.target == "bm1688":
            board = (read_text("/proc/device-tree/compatible") + " " + read_text("/proc/device-tree/model")).lower()
            if "cv186" in board:
                model = "CV186X"
        return {
            "name": self.config.get("node_name") or socket.gethostname(),
            "host": local_ip(),
            "nodeKind": "edge_box",
            "hardwareProvider": provider,
            "socModel": self.config.get("soc_model") or model,
            "acceleratorType": kind,
            "acceleratorCount": self.config.get("accelerator_count", count),
            "runtimeTarget": self.target,
            "runtimeVersion": self.config.get("runtime_version"),
            "agentVersion": AGENT_VERSION,
            "agentPort": self.config["agent_port"],
        }

    def task_rows(self) -> list[tuple[str, int, str | None]]:
        # Read installed instances on each sample so add/remove needs no Agent restart.
        rows = []
        for path in sorted(self.task_dir.glob("*.ini")):
            if self.target == "generic" and path.name.endswith(".example.ini"):
                continue
            if not TASK_NAME.fullmatch(path.stem):
                continue
            ini = configparser.ConfigParser(interpolation=None, strict=False, inline_comment_prefixes=("#", ";"))
            try:
                with path.open(encoding="utf-8-sig") as stream:
                    ini.read_file(stream)
                if not ini.has_section("task"):
                    continue
                port = ini.getint("task", "control_port", fallback=PROFILES[self.target][-1])
                if not 1 <= port <= 65535 or port == self.config["agent_port"]:
                    raise ValueError("control_port 超出范围或与 Agent 端口冲突")
                camera = ini.get("video_task", "device_id", fallback=None)
                rows.append((path.stem, port, camera))
            except (OSError, ValueError, configparser.Error) as exc:
                # Do not log INI contents: camera URLs can contain credentials.
                print(f"[edge-agent] 无法读取 {path.name}: {type(exc).__name__}", flush=True)
        return rows

    def task_health(self) -> list[dict[str, Any]]:
        rows = self.task_rows()
        ports = Counter(port for _, port, _ in rows)
        installed = {(name, port) for name, port, _ in rows if ports[port] == 1}
        self.previous_frames = {key: value for key, value in self.previous_frames.items() if key in installed}

        def probe_task(task: tuple[str, int, str | None]) -> dict[str, Any]:
            name, port, camera = task
            # A response on a shared port cannot identify which installed instance is running.
            if ports[port] > 1:
                return {"id": name, "name": name, "deviceId": camera, "status": "port_conflict", "fps": None}
            return self.probe(task)

        with ThreadPoolExecutor(max_workers=8) as pool:
            return list(pool.map(probe_task, rows))

    def probe(self, task: tuple[str, int, str | None]) -> dict[str, Any]:
        name, port, camera = task
        row = (name, port)
        item = {"id": name, "name": name, "status": "offline", "fps": None, "deviceId": camera}
        try:
            health = local_json(port, "health")
            actual = health.get("runtime_target") or health.get("target")
            expected = "ascend310p" if self.target == "ascend300v" else self.target
            if (health.get("status") != "ok" or health.get("ok") is False
                    or (actual and actual not in (self.target, expected))
                    or (self.target != "generic" and not actual)
                    or (self.target == "generic" and ("metrics" not in health or health.get("streaming") is False))):
                self.previous_frames.pop(row, None)
                return item
            if self.target.startswith("ascend"):
                try:
                    health.update(local_json(port, "metrics"))
                except (OSError, ValueError, http.client.HTTPException):
                    pass  # /health still indicates whether the stream is available.
            stats = health.get("metrics") or health
            frames = stats.get("inferred_frames", stats.get("inferred", stats.get("infer_out")))
            fps = health.get("fps")
            if frames is not None:
                frames = int(frames)
                now = time.monotonic()
                before = self.previous_frames.get(row)
                self.previous_frames[row] = (now, frames)
                if before and now > before[0] and frames >= before[1]:
                    fps = round((frames - before[1]) / (now - before[0]), 2)
            item.update({
                "status": "online", "fps": fps, "deviceId": camera,
                "acceleratorId": health.get("device_id"),
                "inferEndpoint": health.get("infer_ep"), "decodeEndpoint": health.get("decode_ep"),
                "dropped": sum(stats.get(key, 0) for key in
                               ("decode_drops", "infer_drops", "result_drops", "frames_dropped", "event_drops")),
            })
        except (OSError, ValueError, TypeError, AttributeError, OverflowError, http.client.HTTPException):
            self.previous_frames.pop(row, None)
        return item

    def control_request(self, route: str, body: dict[str, Any]) -> dict[str, Any]:
        url = self.config["control_plane_url"] + "/" + route
        headers = {"Content-Type": "application/json"}
        if "joinToken" in body:
            headers["X-Edge-Join-Token"] = body["joinToken"]
        request = urllib.request.Request(url, data=compact_json(body).encode(), headers=headers, method="POST")
        try:
            with urllib.request.urlopen(request, timeout=15) as response:
                result = json.loads(response.read().decode())
        except urllib.error.HTTPError as exc:
            raise RuntimeError(f"中心 {route} 失败 HTTP {exc.code}") from exc
        if not isinstance(result, dict) or result.get("code") != 0 or not isinstance(result.get("data"), dict):
            raise RuntimeError(f"中心 {route} 响应无效")
        return result["data"]

    def enroll(self) -> None:
        self.load_state()
        if self.state.get("nodeId") and self.state.get("agentToken"):
            if self.state.get("control_plane_url") != self.config["control_plane_url"]:
                raise RuntimeError("中心地址已变更，请先核对本机节点凭据")
            self.refresh_runtime_config()
            return
        self.state = self.control_request("enroll", {
            "fingerprint": hardware_fingerprint(),
            **self.hardware,
            "maxTaskCount": len(self.task_rows()),
            "joinToken": self.config.get("join_token") or "",
        })
        self.state["control_plane_url"] = self.config["control_plane_url"]
        self.save_state()

    def refresh_runtime_config(self) -> None:
        self.state.update(self.control_request("runtime-config", {
            "nodeId": self.state["nodeId"],
            "agentToken": self.state["agentToken"],
        }))
        self.save_state()

    def heartbeat_payload(self) -> dict[str, Any]:
        total_now, idle_now = cpu_sample()
        total_before, idle_before = self.cpu_previous
        self.cpu_previous = (total_now, idle_now)
        delta_total = total_now - total_before
        cpu_percent = None
        if total_before and delta_total > 0:
            busy = delta_total - max(0, idle_now - idle_before)
            cpu_percent = round(100.0 * max(0, busy) / delta_total, 2)
        mem = read_meminfo()
        mem_total = mem.get("MemTotal", 0)
        mem_available = mem.get("MemAvailable", mem.get("MemFree", 0))
        mem_used = max(0, mem_total - mem_available)
        disk = shutil.disk_usage("/")
        temp_values = temperatures()
        pipelines = self.task_health()
        devices = accelerator_snapshot(self.target, self.hardware["acceleratorCount"])
        payload = {
            **self.hardware,
            "hostname": socket.gethostname(),
            "host": local_ip(),
            "maxTaskCount": len(pipelines),
            "activeTasks": sum(item.get("status") == "online" for item in pipelines),
            "cpuPercent": cpu_percent,
            "memPercent": round(mem_used * 100.0 / mem_total, 2) if mem_total else None,
            "memUsedBytes": mem_used,
            "memTotalBytes": mem_total,
            "diskPercent": round(disk.used * 100.0 / disk.total, 2) if disk.total else None,
            "diskUsedBytes": disk.used,
            "diskTotalBytes": disk.total,
            "temperatureC": round(max(temp_values), 1) if temp_values else None,
            "acceleratorInfo": devices,
            "pipelines": pipelines,
            "remoteAccess": {"enabled": False},
        }
        self.latest_payload = payload
        return payload

    def publish(self, message_type: str, payload: dict[str, Any], retain: bool = False) -> None:
        if not self.client or not self.connected.is_set():
            return
        node_id = int(self.state["nodeId"])
        envelope = sign_envelope(self.state["agentToken"], message_type, node_id, payload)
        topic_key = "commandAck" if message_type == "command-ack" else message_type
        topic = self.state["topics"][topic_key]
        self.client.publish(topic, compact_json(envelope), qos=1, retain=retain)

    def on_connect(self, client, userdata, flags, rc, *args) -> None:
        if int(rc) != 0:
            print(f"[edge-agent] MQTT 连接失败 rc={rc}", flush=True)
            return
        self.connected.set()
        client.subscribe(self.state["topics"]["command"], qos=1)
        self.publish("status", {"online": True, "reason": "connected"}, retain=True)
        print("[edge-agent] MQTT 已连接，边缘遥测开始上报", flush=True)

    def on_disconnect(self, client, userdata, rc, *args) -> None:
        self.connected.clear()
        print(f"[edge-agent] MQTT 已断开 rc={rc}", flush=True)

    def on_message(self, client, userdata, message) -> None:
        command_id = "unknown"
        try:
            envelope = json.loads(message.payload.decode())
            payload = verify_envelope(envelope, self.state["agentToken"], int(self.state["nodeId"]), "command")
            message_id = str(envelope.get("messageId") or "")
            now = time.time()
            self.seen_command_messages = {
                key: timestamp for key, timestamp in self.seen_command_messages.items()
                if now - timestamp < 300
            }
            if not message_id:
                raise ValueError("命令缺少 messageId")
            if message_id in self.seen_command_messages:
                print(f"[edge-agent] 忽略重复命令消息 {message_id}", flush=True)
                return
            self.seen_command_messages[message_id] = now
            if not payload.get("commandId"):
                return
            command_id = str(payload["commandId"])
            result = self.execute_command(str(payload.get("command") or ""))
            self.publish("command-ack", {"commandId": command_id, "status": "success", "result": result})
        except Exception as exc:
            if command_id != "unknown":
                self.publish("command-ack", {"commandId": command_id, "status": "failed", "error": str(exc)})

    def execute_command(self, command: str) -> str:
        if command == "ping":
            return "pong"
        if command == "status":
            return compact_json(self.latest_payload)
        if command in ("runtime.restart", "runtime.reload"):
            if not self.service:
                raise ValueError("本机运行时没有托管的 systemd 服务")
            # Only local INIs determine unit names. Never accept a service or path from MQTT.
            units = [f"{self.service}@{name}.service" for name, _, _ in self.task_rows()]
            if not units:
                raise ValueError("本机没有已安装的推理任务")
            subprocess.run(["systemctl", "try-restart", *units], check=True, timeout=30)
            return "runtime restarted"
        raise ValueError("不支持的运维命令")

    def start_http(self) -> None:
        agent = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):  # noqa: N802
                if self.path not in ("/health", "/api/v1/status"):
                    self.send_error(404)
                    return
                body = compact_json({
                    "status": "ok",
                    "platform": agent.target,
                    "nodeId": agent.state.get("nodeId"),
                    "mqttConnected": agent.connected.is_set(),
                    "telemetry": agent.latest_payload,
                }).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, fmt, *args):
                return

        self.httpd = ThreadingHTTPServer(("127.0.0.1", self.config["agent_port"]), Handler)
        threading.Thread(target=self.httpd.serve_forever, name="edge-agent-http", daemon=True).start()

    def run(self) -> None:
        import paho.mqtt.client as mqtt
        self.enroll()
        self.start_http()

        brokers = self.state.get("mqttBrokerUrls") or []
        if not brokers:
            raise RuntimeError("纳管响应没有 MQTT Broker")
        host, port, secure = parse_broker(str(brokers[0]))
        options = {"client_id": self.state["mqttClientId"], "clean_session": True}
        if hasattr(mqtt, "CallbackAPIVersion"):
            options["callback_api_version"] = mqtt.CallbackAPIVersion.VERSION1
        self.client = mqtt.Client(**options)
        self.client.username_pw_set(self.state["mqttUsername"], self.state["mqttPassword"])
        if secure:
            self.client.tls_set()
        self.client.on_connect = self.on_connect
        self.client.on_disconnect = self.on_disconnect
        self.client.on_message = self.on_message
        self.client.reconnect_delay_set(min_delay=1, max_delay=30)
        self.client.connect(host, port, keepalive=30)
        self.client.loop_start()
        interval = min(self.config["heartbeat_interval_seconds"],
                       max(5, int(self.state.get("heartbeatIntervalSeconds") or 10)))
        try:
            while not self.stop_event.is_set():
                sample = self.heartbeat_payload()
                if not self.connected.is_set():
                    self.connected.wait(5)
                self.publish("heartbeat", sample)
                self.stop_event.wait(interval)
        finally:
            if self.connected.is_set():
                self.publish("status", {"online": False, "reason": "shutdown"}, retain=True)
                time.sleep(0.2)
            self.client.disconnect()
            self.client.loop_stop()
            if self.httpd:
                self.httpd.shutdown()

    def stop(self, *_args) -> None:
        self.stop_event.set()


def main() -> int:
    parser = argparse.ArgumentParser(description="EasyAIoT standalone RUNTIME edge agent")
    parser.add_argument("--target", choices=PROFILES, required=True)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--task-dir", type=Path, required=True)
    parser.add_argument("--state-dir", type=Path, required=True)
    parser.add_argument("--service", default="")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    try:
        agent = Agent(args.config, args.target, args.task_dir, args.service, args.state_dir)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    if args.check:
        print(compact_json(agent.heartbeat_payload()))
        return 0
    signal.signal(signal.SIGTERM, agent.stop)
    signal.signal(signal.SIGINT, agent.stop)
    agent.run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
