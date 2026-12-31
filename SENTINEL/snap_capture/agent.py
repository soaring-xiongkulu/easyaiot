"""采集编排：全量帧网格 / 抽样帧 / 事件帧 + 打包 + 限速上传 + 策略热加载。

线程模型（均为守护线程，由 stop() 统一退出）：
- policy : 拉策略（版本号变化才应用）+ 轮询活动事件窗口
- capture: 三类帧共用一个调度循环，保证同一路不并发取帧
- pack   : 关闭窗口 → zip + manifest
- send   : 队列 → 预签名 PUT（事件/抽样抢占，全量让行并按节点槽位错峰启动）
"""
from __future__ import annotations

import logging
import os
import random
import threading
import time
from typing import Any, Dict, List, Optional

from . import packer
from .capture import FrameFetcher, sha256_file
from .settings import CapturePolicy, PolicyError, load_cached_policy, save_cached_policy
from .shaper import UplinkShaper
from .store import (KIND_EVENT, KIND_FULL, KIND_SAMPLE, STATUS_DROPPED,
                    STATUS_EXPIRED, STATUS_PENDING, STATUS_SENT, STATUS_UPLOADING,
                    SnapStore)
from .transport import CloudClient, CloudError, put_file

LOG = logging.getLogger("easyaiot.snap_capture.agent")

CONTENT_TYPES = {
    ".zip": "application/zip",
    ".json": "application/json",
    ".jpg": "image/jpeg",
}


class AgentSettings:
    """进程级配置（环境变量），策略级配置一律走云端下发。"""

    def __init__(self) -> None:
        self.root = os.path.realpath(os.path.expanduser(
            os.getenv("SNAP_CAPTURE_ROOT") or "/var/lib/easyaiot/snap-capture"))
        self.api_base = (os.getenv("SNAP_CAPTURE_API_BASE") or "http://127.0.0.1:6000/video").rstrip("/")
        self.node_id = _env_int(["SNAP_CAPTURE_NODE_ID", "COMPUTE_NODE_ID", "NODE_ID"], 0)
        self.token = (os.getenv("SNAP_CAPTURE_TOKEN") or os.getenv("AGENT_TOKEN") or
                      os.getenv("MEDIA_INTERNAL_TOKEN") or "").strip()
        self.policy_poll_sec = _env_int(["SNAP_CAPTURE_POLICY_SEC"], 60)
        self.event_poll_sec = _env_int(["SNAP_CAPTURE_EVENT_POLL_SEC"], 5)
        self.tick_sec = max(0.2, _env_int(["SNAP_CAPTURE_TICK_MS"], 500) / 1000.0)
        self.ffmpeg_bin = os.getenv("FFMPEG_BIN") or "ffmpeg"

    def frames_dir(self) -> str:
        return os.path.join(self.root, "frames")

    def queue_dir(self) -> str:
        return os.path.join(self.root, "queue")

    def policy_cache_path(self) -> str:
        return os.path.join(self.root, "state", "policy.json")

    def snapshot_cache_path(self) -> str:
        return os.path.join(self.root, "state", "snapshot-uri.json")

    def validate(self) -> None:
        if self.node_id <= 0:
            raise RuntimeError("缺少 NODE_ID/COMPUTE_NODE_ID，无法确定盒子编号")


def _env_int(names: List[str], default: int) -> int:
    for name in names:
        raw = os.getenv(name)
        if raw is None or str(raw).strip() == "":
            continue
        try:
            return int(float(str(raw).strip()))
        except ValueError:
            continue
    return default


class SnapCaptureAgent:
    def __init__(self, settings: AgentSettings):
        settings.validate()
        self.settings = settings
        self.store = SnapStore(settings.root)
        self.fetcher = FrameFetcher(ffmpeg_path=settings.ffmpeg_bin,
                                    cache_path=settings.snapshot_cache_path())
        self.client = CloudClient(settings.api_base, settings.node_id, settings.token)
        # 可注入的上传实现（单测替换；生产即 pre-signed PUT + 限速）
        self.uploader = put_file
        self.policy: Optional[CapturePolicy] = load_cached_policy(
            settings.policy_cache_path(), settings.node_id)
        if self.policy is None:
            LOG.warning("本地无策略缓存，等待云端下发")
        # 上行分层整形执行面（P2 抓拍突发桶 / P3 补传准入 / 弱网五档）
        self.shaper = UplinkShaper(self.policy)
        self._stop = threading.Event()
        self._threads: List[threading.Thread] = []
        self._lock = threading.RLock()
        self._last_full_slot: Dict[str, int] = {}
        self._last_sample_period: Dict[str, int] = {}
        self._event_deadline: Dict[str, float] = {}
        self._event_last_capture: Dict[str, float] = {}
        self._last_error = ""
        self._policy_error = ""
        self._stats = {
            "captures_ok": 0, "captures_failed": 0,
            "uploads_ok": 0, "uploads_failed": 0,
            "dropped": 0, "expired": 0,
        }
        self._last_capture_ts = 0.0
        self._last_policy_ts = 0.0

    # ---------------- 生命周期 ----------------

    def start(self) -> None:
        LOG.info("抓拍 Agent 启动 node=%s root=%s api=%s",
                 self.settings.node_id, self.settings.root, self.settings.api_base)
        resumed = self.store.reset_uploading()
        if resumed:
            LOG.info("恢复上次中断的上传任务 %s 个", resumed)
        self._spawn("snap-policy", self._policy_loop)
        self._spawn("snap-capture", self._capture_loop)
        self._spawn("snap-pack", self._pack_loop)
        self._spawn("snap-send", self._send_loop)

    def stop(self) -> None:
        self._stop.set()
        for thread in self._threads:
            thread.join(timeout=10)
        self._threads = []

    def _spawn(self, name: str, target) -> None:
        thread = threading.Thread(target=target, name=name, daemon=True)
        thread.start()
        self._threads.append(thread)

    def _running(self) -> bool:
        return not self._stop.is_set()

    def _sleep(self, seconds: float) -> bool:
        """可被 stop() 打断的睡眠；返回 False 表示应退出。"""
        return not self._stop.wait(max(0.05, seconds))

    # ---------------- 策略 ----------------

    def _policy_loop(self) -> None:
        while self._running():
            self._refresh_policy()
            self._refresh_events()
            self._sleep(self.settings.policy_poll_sec)

    def _refresh_policy(self) -> None:
        try:
            raw = self.client.fetch_policy()
            candidate = CapturePolicy.from_dict(raw)
            if candidate.node_id and candidate.node_id != self.settings.node_id:
                raise PolicyError("策略 node_id(%s) 与本机(%s) 不一致" % (
                    candidate.node_id, self.settings.node_id))
            current = self.policy
            if current and candidate.policy_version == current.policy_version:
                self._last_policy_ts = time.time()
                return
            with self._lock:
                self.policy = candidate
            self.shaper.update_policy(candidate)
            save_cached_policy(self.settings.policy_cache_path(), candidate)
            self._policy_error = ""
            self._last_policy_ts = time.time()
            LOG.info("策略已更新 version=%s cameras=%s tier=%s interval=%ss",
                     candidate.policy_version, len(candidate.cameras),
                     candidate.full.resolution_tier, candidate.full.capture_interval_sec)
        except (CloudError, PolicyError, ValueError) as exc:
            self._policy_error = str(exc)
            LOG.warning("拉取策略失败，沿用本地缓存: %s", exc)

    def _refresh_events(self) -> None:
        try:
            events = self.client.fetch_active_events()
        except CloudError as exc:
            LOG.debug("事件窗口轮询失败: %s", exc)
            return
        policy = self.policy
        if not policy or not policy.event.enabled:
            return
        now = time.time()
        for item in events:
            device_id = str(item.get("device_id") or item.get("deviceId") or "").strip()
            if not device_id:
                continue
            # 云端给的是“仍在持续”的事件，盒子本地续期一次抓拍间隔即可
            self._event_deadline[device_id] = now + policy.event.capture_interval_sec * 1.5

    def _onvif_cameras(self) -> List[Any]:
        policy = self.policy
        if not policy or not policy.full.enabled and not policy.event.enabled and not policy.sample.enabled:
            return []
        return [cam for cam in policy.cameras if cam.onvif]

    # ---------------- 采集 ----------------

    def _capture_loop(self) -> None:
        while self._running():
            policy = self.policy
            if policy is None:
                self._sleep(2)
                continue
            now = time.time()
            try:
                cameras = self._onvif_cameras()
                for index, camera in enumerate(cameras):
                    self._maybe_capture_full(policy, camera, index, now)
                    self._maybe_capture_sample(policy, camera, now)
                    self._maybe_capture_event(policy, camera, now)
            except Exception:  # 单轮异常不得杀死采集线程
                LOG.exception("采集循环异常")
            if not self._sleep(self.settings.tick_sec):
                break

    def _frames_path(self, kind: str, device_id: str, ts: float) -> str:
        directory = os.path.join(self.settings.frames_dir(), kind, device_id,
                                 time.strftime("%Y%m%d", time.localtime(ts)))
        os.makedirs(directory, exist_ok=True)
        return os.path.join(directory, "%s.jpg" % time.strftime("%Y%m%d%H%M%S", time.localtime(ts)))

    def _maybe_capture_full(self, policy: CapturePolicy, camera, index: int, now: float) -> None:
        if not policy.full.enabled:
            return
        # 弱网档位：<2Mbps 只保留事件帧；2~4Mbps 降到 720p 且采集间隔翻倍
        if not self.shaper.full_capture_allowed():
            return
        interval = policy.full.capture_interval_sec * self.shaper.snapshot_interval_factor()
        slot_ts = int(now // interval) * interval
        # 盒内多路错峰 250ms，避免同秒多次 HTTP 造成约 1MB 突发
        due_at = slot_ts + index * 0.25
        if now < due_at:
            return
        if self._last_full_slot.get(camera.device_id, 0) >= slot_ts:
            return
        self._last_full_slot[camera.device_id] = slot_ts
        path = self._frames_path("full", camera.device_id, slot_ts)
        tier = self.shaper.snapshot_tier(policy.full.resolution_tier)
        result = self.fetcher.fetch(camera, policy.full.stream, tier, path)
        self._record_capture("full", camera.device_id, slot_ts, path, result)

    def _maybe_capture_sample(self, policy: CapturePolicy, camera, now: float) -> None:
        if not policy.sample.enabled:
            return
        if not self.shaper.sample_capture_allowed():
            return  # <2Mbps 只保留事件帧
        t2 = policy.sample.sample_interval_sec
        period_start = int(now // t2) * t2
        if self._last_sample_period.get(camera.device_id, 0) >= period_start:
            return
        t0 = float(t2) / float(max(1, policy.slot_count))
        due_at = period_start + policy.slot() * t0
        if now < due_at:
            return
        self._last_sample_period[camera.device_id] = period_start
        path = self._frames_path("sample", camera.device_id, now)
        result = self.fetcher.fetch(camera, policy.sample.stream, "1080p", path)
        if not result["ok"]:
            self._bump("captures_failed")
            return
        self._bump("captures_ok")
        self._last_capture_ts = time.time()
        object_key = packer.object_key_for_image(packer.SPACE_SAMPLE, self.settings.node_id,
                                                camera.device_id, now)
        self.store.enqueue(
            kind=KIND_SAMPLE, node_id=self.settings.node_id, device_id=camera.device_id,
            object_key=object_key, local_path=path, window_start=int(now), window_end=int(now),
            bytes_=int(result["bytes"]),
        )

    def _maybe_capture_event(self, policy: CapturePolicy, camera, now: float) -> None:
        if not policy.event.enabled:
            return
        deadline = self._event_deadline.get(camera.device_id, 0.0)
        if now > deadline:
            self._event_deadline.pop(camera.device_id, None)
            return
        last = self._event_last_capture.get(camera.device_id, 0.0)
        if now - last < policy.event.capture_interval_sec:
            return
        self._event_last_capture[camera.device_id] = now
        # 事件帧固定 1080p 主码流，不随全量帧档位变化（已确认）
        path = self._frames_path("event", camera.device_id, now)
        result = self.fetcher.fetch(camera, policy.event.stream, "1080p", path)
        if not result["ok"]:
            self._bump("captures_failed")
            return
        self._bump("captures_ok")
        self._last_capture_ts = time.time()
        seq = int(now) % 1000
        object_key = packer.object_key_for_image(packer.SPACE_EVENT, self.settings.node_id,
                                                camera.device_id, now, seq=seq)
        self.store.enqueue(
            kind=KIND_EVENT, node_id=self.settings.node_id, device_id=camera.device_id,
            object_key=object_key, local_path=path, window_start=int(now), window_end=int(now),
            bytes_=int(result["bytes"]),
        )

    def _record_capture(self, kind: str, device_id: str, slot_ts: int, path: str,
                        result: Dict[str, Any]) -> None:
        if not result.get("ok"):
            self._bump("captures_failed")
            return
        self._bump("captures_ok")
        self._last_capture_ts = time.time()
        self.store.record_frame(
            device_id=device_id, slot_ts=slot_ts, path=path, bytes_=int(result["bytes"]),
            actual_ts=time.time(), fetch_ms=int(result["fetch_ms"]),
            sha256=str(result["sha256"]),
        )

    def _bump(self, key: str, delta: int = 1) -> None:
        with self._lock:
            self._stats[key] = self._stats.get(key, 0) + delta

    # ---------------- 打包 ----------------

    def _pack_loop(self) -> None:
        while self._running():
            policy = self.policy
            if policy is None:
                self._sleep(2)
                continue
            try:
                self._pack_closed_windows(policy)
                self._prune_stale_frames(policy)
            except Exception:
                LOG.exception("打包循环异常")
            if not self._sleep(2.0):
                break

    def _pack_closed_windows(self, policy: CapturePolicy) -> None:
        if not policy.full.enabled:
            return
        t1 = policy.full.upload_interval_sec
        now = time.time()
        window_end = int(now // t1) * t1
        for camera in policy.cameras:
            if not camera.onvif:
                continue
            span = self.store.frame_span(camera.device_id)
            if not span:
                continue
            first_slot, last_slot = span
            # 从最旧未打包帧所在窗口开始补打，最多回补一天，避免长时间离线后一次性扫描过多窗口
            cursor_end = int(first_slot // t1) * t1 + t1
            rollback_limit = window_end - t1 * 144
            if cursor_end < rollback_limit:
                self.store.prune_frames(rollback_limit)
                cursor_end = rollback_limit
            while cursor_end <= window_end:
                self._pack_one(policy, camera, cursor_end - t1, cursor_end)
                cursor_end += t1
            if first_slot < window_end - t1 * 24:  # 超过一天的陈旧帧直接清掉
                self.store.prune_frames(window_end - t1 * 24)

    def _pack_one(self, policy: CapturePolicy, camera, window_start: int, window_end: int) -> None:
        object_key = packer.object_key_for_package(self.settings.node_id, camera.device_id, window_end)
        if self.store.has_package(object_key):
            self.store.delete_frames_between(camera.device_id, window_start, window_end)
            return
        frames = self.store.frames_between(camera.device_id, window_start, window_end)
        if not frames:
            return
        try:
            built = packer.build_package(
                node_id=self.settings.node_id, camera=camera, frames=frames,
                window_start=window_start, window_end=window_end,
                capture_interval_sec=policy.full.capture_interval_sec,
                resolution_tier=policy.full.resolution_tier,
                out_dir=self.settings.queue_dir(),
                max_package_bytes=policy.package_limit_bytes(),
            )
        except OSError as exc:
            LOG.warning("打包失败 device=%s window_end=%s: %s", camera.device_id, window_end, exc)
            return
        if not built.get("ok"):
            LOG.info("窗口无有效帧，跳过 device=%s window_end=%s reason=%s",
                     camera.device_id, window_end, built.get("reason"))
            self.store.delete_frames_between(camera.device_id, window_start, window_end)
            return
        self.store.enqueue(
            kind=KIND_FULL, node_id=self.settings.node_id, device_id=camera.device_id,
            object_key=built["object_key"], local_path=built["zip_path"],
            window_start=window_start, window_end=window_end, bytes_=int(built["bytes"]),
            expected=int(built["expected"]), actual=int(built["actual"]),
            manifest_key=built["manifest_key"], manifest_path=built["manifest_path"],
        )
        self.store.delete_frames_between(camera.device_id, window_start, window_end)
        LOG.info("已打包 device=%s window=[%s,%s) 帧=%s/%s 体积=%sKB",
                 camera.device_id, packer.iso_local(window_start), packer.iso_local(window_end),
                 built["actual"], built["expected"], int(built["bytes"]) // 1024)

    def _prune_stale_frames(self, policy: CapturePolicy) -> None:
        if not policy.full.enabled:
            return
        cutoff = int(time.time()) - max(3600, policy.full.upload_interval_sec * 3)
        removed = self.store.prune_frames(cutoff)
        if removed:
            LOG.info("清理陈旧未打包帧 %s 张", removed)

    # ---------------- 上传 ----------------

    def _send_loop(self) -> None:
        last_housekeep = 0.0
        while self._running():
            policy = self.policy
            if policy is None:
                self._sleep(2)
                continue
            try:
                if time.time() - last_housekeep > 60:
                    self._housekeep(policy)
                    last_housekeep = time.time()
                self._send_once(policy)
            except Exception:
                LOG.exception("上传循环异常")
            if not self._sleep(1.0):
                break

    def _send_once(self, policy: CapturePolicy) -> None:
        self.shaper.tick()
        row = self._claim_next(policy)
        if row is None:
            return
        kind = row["kind"]
        size = int(row["bytes"] or 0) or _size(row["local_path"])
        if kind == KIND_FULL:
            start_at = self._full_upload_start(policy, int(row["window_end"]))
            now = time.time()
            if now < start_at:
                self._sleep(min(2.0, start_at - now))
                return
            if self.store.has_pending_high_priority():
                return  # 事件/抽样抢道，全量包让行
            if not self.shaper.backfill_admitted():
                # P3 准入：弱网暂停档，或 P1+P2 占用已达业务承载 70%
                LOG.debug("补传暂停（档位/占用不满足准入）key=%s", row["object_key"])
                return
            wait = self.shaper.backfill_wait_seconds(size)
            if wait > 2.0:
                return  # 令牌不足，下一轮再试，避免阻塞事件帧
            if wait > 0:
                self._sleep(wait)
            self.shaper.consume_backfill(size)
            outcome = self._upload_row(row, self.shaper.backfill_rate_bps())
            if outcome != "sent":
                self.shaper.refund_backfill(size)
            return
        # P2 事件/抽样：单张突发桶 + 上传线程串行（禁止多张并传）
        wait = self.shaper.snapshot_wait_seconds(size)
        if wait > 2.0:
            return
        if wait > 0:
            self._sleep(wait)
        self.shaper.consume_snapshot(size)
        outcome = self._upload_row(row, self.shaper.snapshot_rate_bps())
        if outcome != "sent":
            self.shaper.refund_snapshot(size)

    def _claim_next(self, policy: CapturePolicy):
        for failed in self.store.fail_candidates():
            self.store.revive_failed(int(failed["id"]))
        return self.store.next_upload()

    def _full_upload_start(self, policy: CapturePolicy, window_end: int) -> float:
        jitter = policy.upload_jitter_sec
        offset = policy.upload_start_offset_sec()
        if jitter:
            offset += random.Random("jitter:%d" % window_end).uniform(0.0, float(jitter))
        return float(window_end) + offset

    def _upload_row(self, row, rate: Optional[float]) -> str:
        package_id = int(row["id"])
        kind = row["kind"]
        object_key = row["object_key"]
        files = [row["local_path"]]
        objects = [{
            "object_key": object_key,
            "bytes": int(row["bytes"] or _size(row["local_path"])),
            "content_type": CONTENT_TYPES.get(os.path.splitext(object_key)[1], "application/octet-stream"),
        }]
        if row["manifest_key"] and row["manifest_path"]:
            files.append(row["manifest_path"])
            objects.append({
                "object_key": row["manifest_key"],
                "bytes": _size(row["manifest_path"]),
                "content_type": "application/json",
            })
        for path in files:
            if not os.path.isfile(path):
                self.store.mark_status(package_id, STATUS_DROPPED, error="本地文件缺失")
                self._bump("dropped")
                LOG.warning("本地文件缺失，丢弃 package=%s key=%s", package_id, object_key)
                return "dropped"
        self.store.mark_status(package_id, STATUS_UPLOADING)
        started = time.time()
        target_kbps = (float(rate) * 8.0 / 1000.0) if rate else 0.0
        try:
            urls = self.client.request_ticket(kind, row["device_id"], objects)
            for path, item in zip(files, objects):
                url = urls.get(item["object_key"])
                if not url:
                    raise CloudError("凭证缺少对象 %s" % item["object_key"])
                put_started = time.time()
                put_bytes = int(item["bytes"] or _size(path))
                self.uploader(url, path, bytes_per_sec=rate, content_type=item["content_type"])
                # 实测样本：用于 60 秒滑窗判拥塞与弱网降档
                self.shaper.note_transfer(put_bytes, time.time() - put_started, target_kbps)
            payload = {
                "kind": kind,
                "device_id": row["device_id"],
                "object_key": object_key,
                "manifest_key": row["manifest_key"],
                "window_start": row["window_start"],
                "window_end": row["window_end"],
                "bytes": int(row["bytes"] or 0),
                "expected": int(row["expected"] or 0),
                "actual": int(row["actual"] or 0),
                # 全量包的 sha256 已在 manifest 里，避免重复读取 15MB 文件
                "sha256": "" if kind == KIND_FULL else _sha_or_empty(row["local_path"]),
                "captured_at": packer.iso_local(int(row["window_end"] or time.time())),
            }
            self.client.complete(payload)
            upload_ms = int((time.time() - started) * 1000)
            self.store.mark_status(package_id, STATUS_SENT, upload_ms=upload_ms)
            self._bump("uploads_ok")
            _safe_unlink(row["local_path"])
            if row["manifest_path"]:
                _safe_unlink(row["manifest_path"])
            LOG.info("上传完成 kind=%s device=%s key=%s 体积=%sKB 耗时=%sms",
                     kind, row["device_id"], object_key,
                     int(row["bytes"] or 0) // 1024, upload_ms)
            return "sent"
        except (CloudError, OSError, ValueError) as exc:
            attempts = int(row["attempts"] or 0) + 1
            retry_at = self.store.mark_failed(package_id, str(exc), attempts)
            self._bump("uploads_failed")
            self._last_error = str(exc)
            LOG.warning("上传失败 kind=%s key=%s attempts=%s 下次=%+.0fs: %s",
                        kind, object_key, attempts, retry_at - time.time(), exc)
            return "failed"

    def _housekeep(self, policy: CapturePolicy) -> None:
        now = time.time()
        retention = {
            KIND_FULL: policy.full.retention_days,
            KIND_EVENT: policy.event.retention_days,
            KIND_SAMPLE: policy.sample.retention_days,
        }
        for kind, days in retention.items():
            cutoff = int(now - days * 86400)
            for row in self.store.expired_packages(cutoff, kinds=[kind]):
                self.store.mark_status(int(row["id"]), STATUS_EXPIRED, error="超出保留天数")
                _safe_unlink(row["local_path"])
                if row["manifest_path"]:
                    _safe_unlink(row["manifest_path"])
                self._bump("expired")
        quota_bytes = policy.disk_quota_gb * 1024 * 1024 * 1024
        while self.store.queued_bytes() > quota_bytes:
            oldest = self.store.oldest_pending(kinds=[KIND_FULL])
            if oldest is None:
                break
            self.store.mark_status(int(oldest["id"]), STATUS_DROPPED, error="本地配额超限 drop_oldest")
            _safe_unlink(oldest["local_path"])
            if oldest["manifest_path"]:
                _safe_unlink(oldest["manifest_path"])
            self._bump("dropped")
            LOG.warning("本地缓冲超配额，丢弃最旧包 key=%s", oldest["object_key"])

    # ---------------- 运行态 ----------------

    def status(self) -> Dict[str, Any]:
        policy = self.policy
        store_status = self.store.status()
        payload = {
            "node_id": self.settings.node_id,
            "root": self.settings.root,
            "api_base": self.settings.api_base,
            "running": self._running(),
            "policy_version": policy.policy_version if policy else None,
            "policy_error": self._policy_error,
            "last_policy_ts": self._last_policy_ts,
            "last_capture_ts": self._last_capture_ts,
            "last_error": self._last_error,
            "stats": dict(self._stats),
            "queue": store_status,
            "event_devices": list(self._event_deadline.keys()),
            "cameras": [cam.device_id for cam in policy.cameras] if policy else [],
            "bandwidth": self.shaper.state(),
        }
        if policy:
            payload["policy"] = {
                "full": policy.full.to_dict(),
                "event": policy.event.to_dict(),
                "sample": policy.sample.to_dict(),
                "slot": policy.slot(),
                "slot_count": policy.slot_count,
                "upload_start_offset_sec": policy.upload_start_offset_sec(),
                "estimated_package_bytes": policy.estimated_package_bytes(),
                "budget_ratio": round(policy.budget_ratio(), 4),
            }
        return payload


def _size(path: str) -> int:
    try:
        return os.path.getsize(path)
    except OSError:
        return 0


def _sha_or_empty(path: str) -> str:
    try:
        return sha256_file(path)
    except OSError:
        return ""


def _safe_unlink(path: Optional[str]) -> None:
    if not path:
        return
    try:
        os.unlink(path)
    except OSError:
        pass