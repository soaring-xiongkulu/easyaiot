"""抓拍采集 Agent 单元测试（Python 3.8 可运行，不依赖 PIL/ffmpeg/onvif）。

覆盖：策略校验与槽位计算、SQLite 队列语义、zip+manifest 产物、限速上传、
断网重试、全量/事件/抽样三类帧的调度与打包。
"""
from __future__ import annotations

import json
import os
import threading
import time
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from snap_capture import packer
from snap_capture.agent import AgentSettings, SnapCaptureAgent
from snap_capture.settings import (CapturePolicy, CameraSpec, PolicyError,
                                   save_cached_policy, load_cached_policy)
from snap_capture.store import (KIND_EVENT, KIND_FULL, KIND_SAMPLE, STATUS_SENT,
                                SnapStore)
from snap_capture.transport import CloudClient, CloudError, put_file

JPEG_BYTES = b"\xff\xd8" + b"\x00" * 64 + b"\xff\xd9"


def _policy(**overrides) -> CapturePolicy:
    raw = {
        "policy_version": 3,
        "node_id": 7,
        "slot_index": 6,
        "slot_count": 100,
        "upload_rate_limit_kbps": 700,
        "full": {"capture_interval_sec": 10, "upload_interval_sec": 600,
                 "resolution_tier": "1080p"},
        "event": {"capture_interval_sec": 5},
        "sample": {"sample_interval_sec": 300},
        "cameras": [{"device_id": "cam_76", "onvif": True,
                     "snapshot_url": "http://192.168.1.76/snapshot"}],
    }
    raw.update(overrides)
    return CapturePolicy.from_dict(raw)


# ---------------- 策略 ----------------

def test_policy_defaults_and_slot():
    policy = _policy(slot_index=None)
    assert policy.slot() == 7 % 100
    assert policy.expected_frames_per_window() == 60
    assert policy.package_limit_bytes() == 52 * 1024 * 1024
    assert policy.upload_start_offset_sec() == pytest.approx(7 * 6.0)
    ranked = _policy(slot_index=6)
    assert ranked.slot() == 6
    assert ranked.upload_start_offset_sec() == pytest.approx(36.0)


def test_policy_rejects_bad_values():
    with pytest.raises(PolicyError):
        _policy(full={"capture_interval_sec": 7, "upload_interval_sec": 600})
    with pytest.raises(PolicyError):
        _policy(full={"resolution_tier": "4k"})
    with pytest.raises(PolicyError):
        _policy(upload_rate_limit_kbps=4000)
    with pytest.raises(PolicyError):
        _policy(full={"upload_interval_sec": 700})


def test_policy_cache_roundtrip(tmp_path):
    path = str(tmp_path / "state" / "policy.json")
    policy = _policy()
    save_cached_policy(path, policy)
    restored = load_cached_policy(path, 7)
    assert restored is not None
    assert restored.policy_version == policy.policy_version
    assert restored.cameras[0].device_id == "cam_76"
    assert load_cached_policy(str(tmp_path / "missing.json"), 7) is None


# ---------------- 队列 ----------------

def test_store_queue_priority_and_retry(tmp_path):
    store = SnapStore(str(tmp_path))
    full_id = store.enqueue(KIND_FULL, 7, "cam_76", "snap-full/box7/cam_76/20261221/2350.zip",
                            str(tmp_path / "a.zip"), window_start=100, window_end=200, bytes_=10)
    event_id = store.enqueue(KIND_EVENT, 7, "cam_76", "snap-event/box7/cam_76/20261221/235001.jpg",
                             str(tmp_path / "b.jpg"), window_start=210, window_end=210, bytes_=5)
    assert event_id is not None
    assert store.has_pending_high_priority()
    first = store.next_upload(now=0)
    assert first["id"] == event_id, "事件帧必须抢占全量包"
    store.mark_status(event_id, STATUS_SENT)
    second = store.next_upload(now=0)
    assert second["id"] == full_id

    store.mark_failed(full_id, "boom", attempts=1)
    assert store.next_upload(now=0) is None, "失败包在退避期内不可重试"
    assert store.fail_candidates(now=time.time() + 10)[0]["id"] == full_id
    store.revive_failed(full_id)
    assert store.next_upload(now=time.time() + 10)["id"] == full_id


def test_store_duplicate_object_key_is_ignored(tmp_path):
    store = SnapStore(str(tmp_path))
    key = "snap-full/box7/cam_76/20261221/2350.zip"
    assert store.enqueue(KIND_FULL, 7, "cam_76", key, "a.zip") is not None
    assert store.enqueue(KIND_FULL, 7, "cam_76", key, "a.zip") is None
    assert store.has_package(key)


def test_store_frame_span_and_prune(tmp_path):
    store = SnapStore(str(tmp_path))
    frame = str(tmp_path / "f.jpg")
    with open(frame, "wb") as handle:
        handle.write(JPEG_BYTES)
    assert store.record_frame("cam_76", 1000, frame, 10, 1000.5, 12, "abc")
    assert not store.record_frame("cam_76", 1000, frame, 10, 1000.5, 12, "abc"), "同槽位幂等"
    assert store.frame_span("cam_76") == (1000, 1000)
    assert store.frame_count("cam_76", 0, 2000) == 1
    assert store.prune_frames(2000) == 1


# ---------------- 打包 ----------------

def _make_frames(store, tmp_path, slots):
    frames = []
    for slot in slots:
        path = str(tmp_path / ("%s.jpg" % slot))
        with open(path, "wb") as handle:
            handle.write(JPEG_BYTES)
        store.record_frame("cam_76", slot, path, len(JPEG_BYTES), slot + 0.2, 15, "sha-%s" % slot)
        frames.append({"slot_ts": slot, "path": path, "bytes": len(JPEG_BYTES),
                       "actual_ts": slot + 0.2, "fetch_ms": 15, "sha256": "sha-%s" % slot})
    return frames


def test_build_package_manifest_and_missing(tmp_path):
    camera = CameraSpec(device_id="cam_76", onvif=True)
    window_start, window_end = 1766331600, 1766332200  # 任意整窗口
    slots = [window_start + index * 10 for index in range(0, 5)]
    frames = _make_frames(SnapStore(str(tmp_path / "db")), tmp_path, slots)
    built = packer.build_package(
        node_id=7, camera=camera, frames=frames, window_start=window_start,
        window_end=window_end, capture_interval_sec=10, resolution_tier="1080p",
        out_dir=str(tmp_path / "queue"),
    )
    assert built["ok"]
    assert built["expected"] == 60 and built["actual"] == 5
    with zipfile.ZipFile(built["zip_path"]) as archive:
        names = archive.namelist()
        assert len(names) == 5
        for info in archive.infolist():
            assert info.compress_type == zipfile.ZIP_STORED, "JPEG 不再二次压缩"
    manifest = json.loads(open(built["manifest_path"], "r", encoding="utf-8").read())
    assert manifest["schema"] == "snap_package.v1"
    assert manifest["node_id"] == 7 and manifest["device_id"] == "cam_76"
    assert manifest["actual"] == 5
    assert len(manifest["missing_slots"]) == 55
    assert manifest["entries"][0]["slot_ts"].endswith("+0800") or manifest["entries"][0]["slot_ts"]
    assert built["object_key"].startswith("snap-full/box7/cam_76/")
    assert built["manifest_key"].endswith(".manifest.json")


def test_build_package_empty_window(tmp_path):
    built = packer.build_package(
        node_id=7, camera=CameraSpec(device_id="cam_76"), frames=[],
        window_start=0, window_end=600, capture_interval_sec=10,
        resolution_tier="720p", out_dir=str(tmp_path),
    )
    assert not built["ok"]
    assert built["reason"] == "empty-window"


def test_object_keys_layout():
    key = packer.object_key_for_package(7, "cam_76", 1766332200)
    assert key.startswith("snap-full/box7/cam_76/")
    assert key.endswith(".zip")
    assert packer.manifest_key_for(key).endswith(".manifest.json")
    assert packer.object_key_for_image("snap-sample", 7, "cam_76", 1766332200).startswith("snap-sample/box7/cam_76/")
    assert packer.object_key_for_image("snap-event", 7, "cam_76", 1766332200, seq=3).endswith("_003.jpg")


# ---------------- 传输 ----------------

class _UploadStub(BaseHTTPRequestHandler):
    received = []
    mode = "ok"

    def log_message(self, *args):
        return

    def do_PUT(self):
        size = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(size)
        _UploadStub.received.append(body)
        self.send_response(200)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_POST(self):
        size = int(self.headers.get("Content-Length") or 0)
        payload = json.loads(self.rfile.read(size).decode("utf-8") or "{}")
        if _UploadStub.mode == "reject":
            body = json.dumps({"code": 500, "msg": "rejected"}).encode("utf-8")
        elif self.path.endswith("/snap/upload-ticket"):
            urls = {item["object_key"]: "http://127.0.0.1:%d/put/%s" % (
                self.server.server_port, item["object_key"].replace("/", "_"))
                for item in payload.get("objects") or []}
            body = json.dumps({"code": 0, "data": {"urls": urls, "expires_in": 300}}).encode("utf-8")
        elif self.path.endswith("/snap/upload-complete"):
            body = json.dumps({"code": 0, "data": {"package_id": 1}}).encode("utf-8")
        else:
            body = json.dumps({"code": 0, "data": {}}).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if _UploadStub.mode == "reject":
            body = json.dumps({"code": 500, "msg": "rejected"}).encode("utf-8")
        elif self.path.startswith("/snap/capture-policy"):
            body = json.dumps({"code": 0, "data": {
                "policy_version": 9, "node_id": 7, "slot_index": 3,
                "cameras": [{"device_id": "cam_76", "onvif": True}]}}).encode("utf-8")
        elif self.path.startswith("/snap/event/active"):
            body = json.dumps({"code": 0, "data": {"events": [{"device_id": "cam_76"}]}}).encode("utf-8")
        else:
            body = json.dumps({"code": 0, "data": {}}).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


@pytest.fixture()
def stub_server():
    server = ThreadingHTTPServer(("127.0.0.1", 0), _UploadStub)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    _UploadStub.received = []
    _UploadStub.mode = "ok"
    yield server
    server.shutdown()


def test_put_file_throttles(stub_server, tmp_path):
    path = str(tmp_path / "payload.bin")
    with open(path, "wb") as handle:
        handle.write(b"x" * 20480)
    url = "http://127.0.0.1:%d/put/x" % stub_server.server_port
    started = time.time()
    result = put_file(url, path, bytes_per_sec=102400)
    elapsed = time.time() - started
    assert result["bytes"] == 20480
    assert elapsed >= 0.15, "限速未生效"
    assert _UploadStub.received and len(_UploadStub.received[-1]) == 20480


def test_cloud_client_policy_ticket_complete(stub_server, tmp_path):
    client = CloudClient("http://127.0.0.1:%d" % stub_server.server_port, 7, "token")
    policy = CapturePolicy.from_dict(client.fetch_policy())
    assert policy.policy_version == 9 and policy.node_id == 7
    events = client.fetch_active_events()
    assert events[0]["device_id"] == "cam_76"
    urls = client.request_ticket(KIND_FULL, "cam_76", [
        {"object_key": "snap-full/box7/a.zip", "bytes": 10, "content_type": "application/zip"},
    ])
    assert "snap-full/box7/a.zip" in urls
    done = client.complete({"kind": KIND_FULL, "device_id": "cam_76", "object_key": "snap-full/box7/a.zip"})
    assert done["package_id"] == 1


def test_cloud_client_rejects_business_error(stub_server):
    client = CloudClient("http://127.0.0.1:%d" % stub_server.server_port, 7, "token")
    _UploadStub.mode = "reject"
    with pytest.raises(CloudError):
        client.fetch_policy()


# ---------------- Agent 调度 ----------------

class _FakeFetcher:
    def __init__(self):
        self.calls = []

    def fetch(self, camera, stream, tier, out_path):
        self.calls.append((camera.device_id, stream, tier, os.path.basename(out_path)))
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        with open(out_path, "wb") as handle:
            handle.write(JPEG_BYTES)
        return {"ok": True, "fetch_ms": 8, "bytes": len(JPEG_BYTES), "sha256": "sha", "via": "fake", "error": ""}


class _FakeClient:
    def __init__(self):
        self.completed = []
        self.fail_next = False

    def request_ticket(self, kind, device_id, objects):
        if self.fail_next:
            self.fail_next = False
            raise CloudError("network down")
        return {item["object_key"]: "http://127.0.0.1:1/put" for item in objects}

    def complete(self, payload):
        self.completed.append(payload)
        return {"package_id": len(self.completed)}


def _agent(tmp_path, monkeypatch):
    monkeypatch.setenv("SNAP_CAPTURE_ROOT", str(tmp_path))
    monkeypatch.setenv("SNAP_CAPTURE_API_BASE", "http://127.0.0.1:1/video")
    monkeypatch.setenv("NODE_ID", "7")
    agent = SnapCaptureAgent(AgentSettings())
    agent.fetcher = _FakeFetcher()
    agent.client = _FakeClient()
    agent.uploader = lambda url, path, bytes_per_sec=None, content_type="": {
        "bytes": os.path.getsize(path), "duration_ms": 1, "bytes_per_sec": 0.0}
    agent.policy = _policy()
    return agent


def test_full_capture_once_per_slot(tmp_path, monkeypatch):
    agent = _agent(tmp_path, monkeypatch)
    policy = agent.policy
    camera = policy.cameras[0]
    base = 1766331600.0
    agent._maybe_capture_full(policy, camera, 0, base + 0.3)
    agent._maybe_capture_full(policy, camera, 0, base + 0.6)
    assert len(agent.fetcher.calls) == 1, "同一槽位只抓一张"
    agent._maybe_capture_full(policy, camera, 0, base + 10.3)
    assert len(agent.fetcher.calls) == 2
    assert agent.store.frame_count("cam_76", 0, int(base) + 60) == 2


def test_pack_closed_window_enqueues_single_package(tmp_path, monkeypatch):
    agent = _agent(tmp_path, monkeypatch)
    policy = agent.policy
    window_end = 1766332200
    for index in range(3):
        slot = window_end - 600 + index * 10
        path = os.path.join(str(tmp_path), "f%d.jpg" % slot)
        with open(path, "wb") as handle:
            handle.write(JPEG_BYTES)
        agent.store.record_frame("cam_76", slot, path, len(JPEG_BYTES), slot + 0.1, 9, "s")
    # 直接对已关闭窗口打包，避免依赖当前时间
    agent._pack_one(policy, policy.cameras[0], window_end - 600, window_end)
    row = agent.store.next_upload(now=0)
    assert row is not None and row["kind"] == KIND_FULL
    assert row["expected"] == 60 and row["actual"] == 3
    assert agent.store.frame_count("cam_76", window_end - 600, window_end) == 0


def test_event_and_sample_capture_enqueue_images(tmp_path, monkeypatch):
    agent = _agent(tmp_path, monkeypatch)
    policy = agent.policy
    camera = policy.cameras[0]
    now = 1766331600.0
    agent._event_deadline["cam_76"] = now + 30
    agent._maybe_capture_event(policy, camera, now)
    agent._maybe_capture_event(policy, camera, now + 1)  # 间隔不足 5s
    assert len([c for c in agent.fetcher.calls if c[1] == "main"]) == 1
    agent._maybe_capture_event(policy, camera, now + 6)
    assert len([c for c in agent.fetcher.calls if c[1] == "main"]) == 2

    period = int(now // 300) * 300
    agent._maybe_capture_sample(policy, camera, period + policy.upload_start_offset_sec() + 0.1)
    kinds = agent.store.pending_stats()
    assert kinds[KIND_EVENT] == 2 and kinds[KIND_SAMPLE] == 1


def test_upload_success_marks_sent_and_removes_file(tmp_path, monkeypatch):
    agent = _agent(tmp_path, monkeypatch)
    path = str(tmp_path / "pkg.zip")
    with open(path, "wb") as handle:
        handle.write(b"zip-bytes")
    agent.store.enqueue(KIND_EVENT, 7, "cam_76", "snap-event/box7/cam_76/20261221/235001.jpg",
                        path, window_start=1, window_end=1, bytes_=9)
    row = agent.store.next_upload(now=0)
    agent._upload_row(row, rate=None)
    assert agent.client.completed
    assert not os.path.isfile(path), "上传成功后删除本地文件"
    assert agent.store.pending_stats()[KIND_EVENT] == 0


def test_upload_failure_keeps_file_for_retry(tmp_path, monkeypatch):
    agent = _agent(tmp_path, monkeypatch)
    path = str(tmp_path / "pkg2.zip")
    with open(path, "wb") as handle:
        handle.write(b"zip-bytes")
    agent.store.enqueue(KIND_EVENT, 7, "cam_76", "snap-event/box7/cam_76/20261221/235002.jpg",
                        path, window_start=2, window_end=2, bytes_=9)
    agent.client.fail_next = True
    row = agent.store.next_upload(now=0)
    agent._upload_row(row, rate=None)
    assert os.path.isfile(path), "断网时必须保留本地包"
    assert agent.store.pending_stats()[KIND_EVENT] == 1


def test_full_upload_waits_for_stagger_and_yields_to_event(tmp_path, monkeypatch):
    agent = _agent(tmp_path, monkeypatch)
    policy = agent.policy
    window_end = int(time.time() // 600) * 600
    zip_path = str(tmp_path / "w.zip")
    with open(zip_path, "wb") as handle:
        handle.write(b"zip")
    agent.store.enqueue(KIND_FULL, 7, "cam_76", "snap-full/box7/cam_76/x/2350.zip", zip_path,
                        window_start=window_end - 600, window_end=window_end, bytes_=3)
    # 槽位未到：不启动全量上传
    start_at = agent._full_upload_start(policy, window_end)
    assert start_at >= window_end + policy.upload_start_offset_sec()
    # 事件待传时全量让行
    event_path = str(tmp_path / "e.jpg")
    with open(event_path, "wb") as handle:
        handle.write(JPEG_BYTES)
    agent.store.enqueue(KIND_EVENT, 7, "cam_76", "snap-event/box7/cam_76/x/1.jpg", event_path,
                        window_start=1, window_end=1, bytes_=len(JPEG_BYTES))
    assert agent.store.has_pending_high_priority()
    agent._send_once(policy)
    assert agent.client.completed and agent.client.completed[0]["kind"] == KIND_EVENT


def test_housekeep_drops_oldest_when_over_quota(tmp_path, monkeypatch):
    agent = _agent(tmp_path, monkeypatch)
    policy = agent.policy
    policy.disk_quota_gb = 5
    big = str(tmp_path / "big.zip")
    with open(big, "wb") as handle:
        handle.write(b"x" * 1024)
    agent.store.enqueue(KIND_FULL, 7, "cam_76", "snap-full/box7/cam_76/x/old.zip", big,
                        window_start=1, window_end=int(time.time()), bytes_=6 * 1024 ** 3)
    agent._housekeep(policy)
    assert agent.store.pending_stats()[KIND_FULL] == 0
    assert agent._stats["dropped"] >= 1


def test_status_exposes_runtime_fields(tmp_path, monkeypatch):
    agent = _agent(tmp_path, monkeypatch)
    payload = agent.status()
    assert payload["node_id"] == 7
    assert payload["policy_version"] == 3
    assert payload["policy"]["slot"] == 6
    assert "queue" in payload and "stats" in payload
    bandwidth = payload["bandwidth"]
    assert bandwidth["tier"] == 0 and bandwidth["pool_kbps"] == 10000
    assert bandwidth["backfill_allowed"] is True


# ---------------- 上行分层整形（执行面） ----------------

from snap_capture.shaper import UplinkShaper


def test_shaper_defaults_and_derived_budgets():
    shaper = UplinkShaper(_policy())
    state = shaper.state(now=1000.0)
    assert state["tier"] == 0 and state["tier_name"] == "full"
    assert state["pool_kbps"] == 10000
    assert state["video_kbps"] == 4000
    assert state["snapshot_burst_kbps"] == 5000
    assert state["snapshot_mean_kbps"] == 1000  # 突发额度/5，每 5 秒一个桶
    # 全量包产能不放大：min(补传 3000, upload_rate_limit 700)
    assert state["backfill_kbps"] == 700
    assert state["backfill_cap_kbps"] == 3000
    assert state["backfill_allowed"] is True
    assert state["full_capture_allowed"] is True
    assert state["snapshot_tokens_bytes"] == 625000  # 5000kbps 的 1 秒额度


def test_shaper_downgrades_only_after_two_windows():
    shaper = UplinkShaper(_policy())
    now = 1000.0

    def push_window(nbytes=375000):
        nonlocal now
        shaper.note_transfer(nbytes, 1.0, 5000, now=now)  # 目标 5000、实测不足 → 拥塞
        now += 60
        shaper.tick(now)
        return shaper.state(now)

    assert push_window()["tier"] == 0, "单个窗口不降档"
    state = push_window()
    assert state["tier"] == 1 and state["congested"] is True
    assert state["available_kbps"] == pytest.approx(3000.0)
    assert state["pool_kbps"] == 2100  # 3000 × 70%
    for _ in range(4):  # 每级需连续两个窗口，逐级退到 2~4Mbps 档
        state = push_window()
    assert state["tier"] == 3
    assert state["video_kbps"] == 1500
    assert state["backfill_kbps"] == 0 and state["backfill_allowed"] is False
    assert state["snapshot_tier"] == "720p"
    assert state["snapshot_interval_factor"] == 2
    for _ in range(2):  # 实测掉到 1.2Mbps → <2Mbps 档：只保留事件帧
        state = push_window(nbytes=150000)
    assert state["tier"] == 4
    assert state["available_kbps"] == pytest.approx(1200.0)
    assert state["full_capture_allowed"] is False
    assert state["sample_capture_allowed"] is False


def test_shaper_recovers_one_tier_per_window():
    shaper = UplinkShaper(_policy())
    now = 1000.0
    while shaper.state(now)["tier"] < 3:
        shaper.note_transfer(375000, 1.0, 5000, now=now)
        now += 60
        shaper.tick(now)
    assert shaper.state(now)["tier"] == 3
    for expected in (2, 1, 0):
        shaper.note_transfer(87500, 1.0, 700, now=now)  # 700kbps 达成 → 不拥塞
        now += 60
        shaper.tick(now)
        state = shaper.state(now)
        assert state["tier"] == expected, "每级停留一个窗口，逐级回退"
        assert state["congested"] is False


def test_shaper_snapshot_bucket_serializes_images():
    shaper = UplinkShaper(_policy())
    now = 1000.0
    image_bytes = 577 * 1024
    assert shaper.snapshot_wait_seconds(image_bytes, now) == 0.0
    shaper.consume_snapshot(image_bytes, now)
    wait = shaper.snapshot_wait_seconds(image_bytes, now)
    assert wait > 3.0, "单张 577KB 耗尽 5Mbps 桶后必须等补充"
    assert shaper.snapshot_wait_seconds(image_bytes, now + wait + 5) == 0.0


def test_send_once_pauses_backfill_on_weak_tier(tmp_path, monkeypatch):
    agent = _agent(tmp_path, monkeypatch)
    agent.shaper.update_policy(agent.policy)
    now = 1000.0
    for _ in range(4):  # 打到 2~4Mbps 档
        agent.shaper.note_transfer(375000, 1.0, 5000, now=now)
        now += 60
        agent.shaper.tick(now)
    assert agent.shaper.backfill_admitted() is False
    zip_path = str(tmp_path / "w2.zip")
    with open(zip_path, "wb") as handle:
        handle.write(b"zip")
    agent.store.enqueue(KIND_FULL, 7, "cam_76", "snap-full/box7/cam_76/x/2351.zip", zip_path,
                        window_start=1, window_end=1, bytes_=3)
    monkeypatch.setattr(agent, "_full_upload_start", lambda policy, window_end: 0.0)
    agent._send_once(agent.policy)
    assert not agent.client.completed, "弱网暂停档不得启动补传"
    assert agent.store.pending_stats()[KIND_FULL] == 1