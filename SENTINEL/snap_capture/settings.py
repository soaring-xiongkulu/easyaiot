"""采集策略模型：云端下发 → 本地缓存 → 热加载。

策略 JSON 与 RUNTIME（非 ONVIF 的 C++ capture task）共用同一份契约，
字段含义见 docs/VibeCoding/报告/报告9-...方案评审.md 第 6 章。
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

# 画质三档 = 分辨率三档（已确认），单张字节仅用于预算估算与告警，不参与采集
TIER_HEIGHT = {"1080p": 1080, "720p": 720, "640p": 640}
TIER_BYTES = {"1080p": 250 * 1024, "720p": 90 * 1024, "640p": 60 * 1024}

OVERFLOW_POLICIES = ("drop_oldest", "degrade_sub", "extend_interval")
TIER_NAMES = tuple(TIER_HEIGHT.keys())


class PolicyError(ValueError):
    """策略非法：调用方应保留旧策略并告警，不得半应用。"""


def _as_bool(value: Any, default: bool) -> bool:
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in ("1", "true", "yes", "on")


def _as_int(value: Any, default: int) -> int:
    if value is None or value == "":
        return default
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return default


@dataclass
class CameraSpec:
    device_id: str
    device_name: str = ""
    onvif: bool = False
    snapshot_url: str = ""
    rtsp_main: str = ""
    rtsp_sub: str = ""
    username: str = ""
    password: str = ""

    @classmethod
    def from_dict(cls, raw: Dict[str, Any]) -> "CameraSpec":
        device_id = str(raw.get("device_id") or raw.get("deviceId") or "").strip()
        if not device_id:
            raise PolicyError("cameras 条目缺少 device_id")
        return cls(
            device_id=device_id,
            device_name=str(raw.get("device_name") or raw.get("deviceName") or ""),
            onvif=_as_bool(raw.get("onvif"), False),
            snapshot_url=str(raw.get("snapshot_url") or raw.get("snapshotUrl") or "").strip(),
            rtsp_main=str(raw.get("rtsp_main") or raw.get("rtspMain") or raw.get("rtsp_url") or "").strip(),
            rtsp_sub=str(raw.get("rtsp_sub") or raw.get("rtspSub") or "").strip(),
            username=str(raw.get("username") or ""),
            password=str(raw.get("password") or ""),
        )

    def rtsp_url(self, want: str) -> str:
        """want=main/sub；子码流缺失时回退主码流。"""
        if want == "sub" and self.rtsp_sub:
            return self.rtsp_sub
        return self.rtsp_main or self.rtsp_sub


@dataclass
class FullPolicy:
    enabled: bool = True
    capture_interval_sec: int = 10
    upload_interval_sec: int = 600
    retention_days: int = 3
    stream: str = "snapshot"  # snapshot | main | sub
    pack_scope: str = "camera"  # camera（固定单路一包）
    resolution_tier: str = "1080p"

    @classmethod
    def from_dict(cls, raw: Dict[str, Any]) -> "FullPolicy":
        raw = raw or {}
        return cls(
            enabled=_as_bool(raw.get("enabled"), True),
            capture_interval_sec=_as_int(raw.get("capture_interval_sec"), 10),
            upload_interval_sec=_as_int(raw.get("upload_interval_sec"), 600),
            retention_days=_as_int(raw.get("retention_days"), 3),
            stream=str(raw.get("stream") or "snapshot").strip().lower(),
            pack_scope=str(raw.get("pack_scope") or "camera").strip().lower(),
            resolution_tier=str(raw.get("resolution_tier") or "1080p").strip().lower(),
        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "enabled": self.enabled,
            "capture_interval_sec": self.capture_interval_sec,
            "upload_interval_sec": self.upload_interval_sec,
            "retention_days": self.retention_days,
            "stream": self.stream,
            "pack_scope": self.pack_scope,
            "resolution_tier": self.resolution_tier,
        }


@dataclass
class EventPolicy:
    enabled: bool = True
    capture_interval_sec: int = 5
    retention_days: int = 4
    stream: str = "main"
    slot_second: Optional[int] = None  # None → node_id % 60
    priority: str = "high"

    @classmethod
    def from_dict(cls, raw: Dict[str, Any]) -> "EventPolicy":
        raw = raw or {}
        slot_raw = raw.get("slot_second")
        slot_second = None if slot_raw in (None, "") else _as_int(slot_raw, 0) % 60
        return cls(
            enabled=_as_bool(raw.get("enabled"), True),
            capture_interval_sec=_as_int(raw.get("capture_interval_sec"), 5),
            retention_days=_as_int(raw.get("retention_days"), 4),
            stream=str(raw.get("stream") or "main").strip().lower(),
            slot_second=slot_second,
            priority=str(raw.get("priority") or "high").strip().lower(),
        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "enabled": self.enabled,
            "capture_interval_sec": self.capture_interval_sec,
            "retention_days": self.retention_days,
            "stream": self.stream,
            "slot_second": self.slot_second,
            "priority": self.priority,
        }


@dataclass
class SamplePolicy:
    enabled: bool = True
    sample_interval_sec: int = 300
    retention_days: int = 5
    stream: str = "main"

    @classmethod
    def from_dict(cls, raw: Dict[str, Any]) -> "SamplePolicy":
        raw = raw or {}
        return cls(
            enabled=_as_bool(raw.get("enabled"), True),
            sample_interval_sec=_as_int(raw.get("sample_interval_sec"), 300),
            retention_days=_as_int(raw.get("retention_days"), 5),
            stream=str(raw.get("stream") or "main").strip().lower(),
        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "enabled": self.enabled,
            "sample_interval_sec": self.sample_interval_sec,
            "retention_days": self.retention_days,
            "stream": self.stream,
        }


@dataclass
class CapturePolicy:
    policy_version: int = 0
    node_id: int = 0
    slot_index: Optional[int] = None
    slot_count: int = 100
    upload_jitter_sec: int = 1
    upload_rate_limit_kbps: int = 700
    # 业务承载 10Mbps 的分层整形额度（P1 视频 / P2 抓拍突发 / P3 断网补传），
    # 各上限是天花板、不叠加；总池 = min(uplink_total_kbps, 实测可用 × 0.7)。
    uplink_total_kbps: int = 10000
    video_rate_limit_kbps: int = 5000
    snapshot_burst_kbps: int = 5000
    backfill_rate_limit_kbps: int = 3000
    max_package_mb: int = 52
    disk_quota_gb: int = 20
    overflow_policy: str = "drop_oldest"
    full: FullPolicy = field(default_factory=FullPolicy)
    event: EventPolicy = field(default_factory=EventPolicy)
    sample: SamplePolicy = field(default_factory=SamplePolicy)
    cameras: List[CameraSpec] = field(default_factory=list)

    # ---------- 解析 / 序列化 ----------

    @classmethod
    def from_dict(cls, raw: Dict[str, Any]) -> "CapturePolicy":
        if not isinstance(raw, dict):
            raise PolicyError("策略响应不是 JSON 对象")
        cameras = [CameraSpec.from_dict(item) for item in (raw.get("cameras") or []) if isinstance(item, dict)]
        slot_index_raw = raw.get("slot_index")
        policy = cls(
            policy_version=_as_int(raw.get("policy_version") or raw.get("version"), 0),
            node_id=_as_int(raw.get("node_id"), 0),
            slot_index=None if slot_index_raw in (None, "") else _as_int(slot_index_raw, 0),
            slot_count=_as_int(raw.get("slot_count"), 100),
            upload_jitter_sec=_as_int(raw.get("upload_jitter_sec"), 1),
            upload_rate_limit_kbps=_as_int(raw.get("upload_rate_limit_kbps"), 700),
            uplink_total_kbps=_as_int(raw.get("uplink_total_kbps"), 10000),
            video_rate_limit_kbps=_as_int(raw.get("video_rate_limit_kbps"), 5000),
            snapshot_burst_kbps=_as_int(raw.get("snapshot_burst_kbps"), 5000),
            backfill_rate_limit_kbps=_as_int(raw.get("backfill_rate_limit_kbps"), 3000),
            max_package_mb=_as_int(raw.get("max_package_mb"), 52),
            disk_quota_gb=_as_int(raw.get("disk_quota_gb"), 20),
            overflow_policy=str(raw.get("overflow_policy") or "drop_oldest").strip().lower(),
            full=FullPolicy.from_dict(raw.get("full") or {}),
            event=EventPolicy.from_dict(raw.get("event") or {}),
            sample=SamplePolicy.from_dict(raw.get("sample") or {}),
            cameras=cameras,
        )
        policy.validate()
        return policy

    def to_dict(self) -> Dict[str, Any]:
        return {
            "policy_version": self.policy_version,
            "node_id": self.node_id,
            "slot_index": self.slot_index,
            "slot_count": self.slot_count,
            "upload_jitter_sec": self.upload_jitter_sec,
            "upload_rate_limit_kbps": self.upload_rate_limit_kbps,
            "uplink_total_kbps": self.uplink_total_kbps,
            "video_rate_limit_kbps": self.video_rate_limit_kbps,
            "snapshot_burst_kbps": self.snapshot_burst_kbps,
            "backfill_rate_limit_kbps": self.backfill_rate_limit_kbps,
            "max_package_mb": self.max_package_mb,
            "disk_quota_gb": self.disk_quota_gb,
            "overflow_policy": self.overflow_policy,
            "full": self.full.to_dict(),
            "event": self.event.to_dict(),
            "sample": self.sample.to_dict(),
            "cameras": [
                {
                    "device_id": cam.device_id,
                    "device_name": cam.device_name,
                    "onvif": cam.onvif,
                    "snapshot_url": cam.snapshot_url,
                    "rtsp_main": cam.rtsp_main,
                    "rtsp_sub": cam.rtsp_sub,
                    "username": cam.username,
                    "password": cam.password,
                }
                for cam in self.cameras
            ],
        }

    def validate(self) -> None:
        full = self.full
        if full.resolution_tier not in TIER_HEIGHT:
            raise PolicyError("resolution_tier 非法: %s" % full.resolution_tier)
        if full.pack_scope != "camera":
            raise PolicyError("pack_scope 仅支持 camera（单路一包）")
        if full.stream not in ("snapshot", "main", "sub"):
            raise PolicyError("full.stream 非法: %s" % full.stream)
        if not (1 <= full.capture_interval_sec <= 60):
            raise PolicyError("full.capture_interval_sec 需在 1~60")
        if not (60 <= full.upload_interval_sec <= 3600) or 86400 % full.upload_interval_sec != 0:
            raise PolicyError("full.upload_interval_sec 需在 60~3600 且整除 86400")
        if full.upload_interval_sec % full.capture_interval_sec != 0:
            raise PolicyError("upload_interval_sec 必须整除 capture_interval_sec 的整数倍")
        if not (1 <= full.retention_days <= 30):
            raise PolicyError("full.retention_days 需在 1~30")
        if self.overflow_policy not in OVERFLOW_POLICIES:
            raise PolicyError("overflow_policy 非法: %s" % self.overflow_policy)
        if not (256 <= self.upload_rate_limit_kbps <= 1024):
            raise PolicyError("upload_rate_limit_kbps 需在 256~1024")
        if not (8 <= self.max_package_mb <= 52):
            raise PolicyError("max_package_mb 需在 8~52")
        if not (2000 <= self.uplink_total_kbps <= 20000):
            raise PolicyError("uplink_total_kbps 需在 2000~20000")
        if not (512 <= self.video_rate_limit_kbps <= 20000):
            raise PolicyError("video_rate_limit_kbps 需在 512~20000")
        if not (256 <= self.snapshot_burst_kbps <= 20000):
            raise PolicyError("snapshot_burst_kbps 需在 256~20000")
        if not (256 <= self.backfill_rate_limit_kbps <= 20000):
            raise PolicyError("backfill_rate_limit_kbps 需在 256~20000")
        for cap, label in ((self.video_rate_limit_kbps, "video_rate_limit_kbps"),
                           (self.snapshot_burst_kbps, "snapshot_burst_kbps"),
                           (self.backfill_rate_limit_kbps, "backfill_rate_limit_kbps")):
            if cap > self.uplink_total_kbps:
                raise PolicyError("%s 不得超过 uplink_total_kbps" % label)
        if not (60 <= self.slot_count <= 600):
            raise PolicyError("slot_count 需在 60~600")
        if not (0 <= self.upload_jitter_sec <= 5):
            raise PolicyError("upload_jitter_sec 需在 0~5")
        if not (5 <= self.disk_quota_gb <= 80):
            raise PolicyError("disk_quota_gb 需在 5~80")
        if not (1 <= self.event.capture_interval_sec <= 60):
            raise PolicyError("event.capture_interval_sec 需在 1~60")
        if self.event.stream not in ("main", "sub"):
            raise PolicyError("event.stream 非法: %s" % self.event.stream)
        if not (60 <= self.sample.sample_interval_sec <= 3600):
            raise PolicyError("sample.sample_interval_sec 需在 60~3600")

    # ---------- 派生量 ----------

    def slot(self) -> int:
        """槽位：云端排名优先，缺省用 node_id % slot_count 兜底（允许偶发碰撞）。"""
        if self.slot_index is not None:
            return self.slot_index % self.slot_count
        if self.node_id <= 0:
            return 0
        return self.node_id % self.slot_count

    def upload_start_offset_sec(self) -> float:
        """窗口结束后，本盒开始上传的偏移（t0 = t1 / slot_count）。"""
        return self.slot() * (float(self.full.upload_interval_sec) / float(self.slot_count))

    def event_slot_second(self) -> int:
        if self.event.slot_second is not None:
            return int(self.event.slot_second) % 60
        return int(self.node_id) % 60 if self.node_id > 0 else 0

    def expected_frames_per_window(self) -> int:
        return int(self.full.upload_interval_sec // self.full.capture_interval_sec)

    def estimated_package_bytes(self, camera_count: int = 1) -> int:
        return self.expected_frames_per_window() * TIER_BYTES[self.full.resolution_tier]

    def package_limit_bytes(self) -> int:
        return self.max_package_mb * 1024 * 1024

    def budget_ratio(self, camera_count: int = 1) -> float:
        """日增字节 / (业务承载总池 × 0.7 × 86400 / 8)。仅用于本地告警，不做拦截。"""
        daily = camera_count * (86400.0 / self.full.capture_interval_sec) * TIER_BYTES[self.full.resolution_tier]
        budget = float(self.uplink_total_kbps) * 1000.0 * 0.7 * 86400.0 / 8.0
        return daily / budget if budget else 0.0


def default_policy(node_id: int) -> CapturePolicy:
    return CapturePolicy(node_id=node_id, cameras=[])


def load_cached_policy(path: str, node_id: int) -> Optional[CapturePolicy]:
    try:
        with open(path, "r", encoding="utf-8") as handle:
            raw = json.load(handle)
        return CapturePolicy.from_dict(raw)
    except (OSError, ValueError) as exc:
        if isinstance(exc, FileNotFoundError):
            return None
        raise PolicyError("本地策略缓存不可用: %s" % exc)


def save_cached_policy(path: str, policy: CapturePolicy) -> None:
    directory = os.path.dirname(os.path.abspath(path))
    if directory:
        os.makedirs(directory, exist_ok=True)
    tmp_path = path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as handle:
        json.dump(policy.to_dict(), handle, ensure_ascii=False, indent=2)
    os.replace(tmp_path, path)