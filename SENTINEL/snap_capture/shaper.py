"""上行分层整形执行面（规范10 §10）：P2/P3 令牌桶 + 60 秒滑窗 + 弱网五档。

口径与 RUNTIME 的 C++ 版（`RUNTIME/src/capture/UplinkShaper.*`）逐条一致：

- 总池：``pool = min(uplink_total_kbps, 实测可用 × 0.7)``；
- 实测可用：被动探测，一次 PUT 的实测吞吐低于限速目标 85% 视为链路拥塞，取实测吞吐
  作为可用带宽估值；否则按「业务承载满额」处理（否则会自己压自己）；
- 弱网五档：≥8 / 6~8 / 4~6 / 2~4 / <2Mbps；连续两个 60 秒窗口低于阈值才降档，
  每级停留 ≥60 秒，恢复逐级回退；
- P2 抓拍：桶容量 = ``snapshot_burst_kbps`` 的 1 秒额度，补充速率 = 容量/5（每 5 秒一个桶），
  单张 577KB 可在 5Mbps 桶内一次过；并发由上传线程串行化保证（禁止多张并传）；
- P3 补传：令牌 = 实际发送速率（与 ``upload_rate_limit_kbps`` 取小，不放大既有产能），
  且只在 ``tier <= 1`` 且 P1+P2 占用 < 业务承载 70% 时准入。
"""
from __future__ import annotations

import threading
import time
from typing import Any, Dict, Optional

from .settings import TIER_HEIGHT, CapturePolicy

# 五档：0 满速 ≥8Mbps；1 6~8；2 4~6；3 2~4；4 <2Mbps
TIER_NAMES = ("full", "high", "normal", "weak", "critical")
TIER_LOWER_KBPS = (8000.0, 6000.0, 4000.0, 2000.0, 0.0)
TIER_VIDEO_KBPS = (4000, 4000, 2500, 1500, 1000)

WINDOW_SEC = 60.0
MIN_TIER_DWELL_SEC = 60.0
CONGESTION_RATIO = 0.85
POOL_RATIO = 0.7
SNAPSHOT_BUCKET_SECONDS = 5
MIN_KBPS = 64


def _kbps_to_bytes(kbps: float) -> float:
    return float(kbps) * 1000.0 / 8.0


class _Bucket:
    """连续补充令牌桶（字节）。"""

    def __init__(self) -> None:
        self.tokens = 0.0
        self.capacity = 0.0
        self.rate = 0.0
        self.last = 0.0

    def refill(self, now: float) -> float:
        if self.capacity <= 0.0:
            self.tokens = 0.0
            self.last = now
            return 0.0
        if self.last <= 0.0:
            self.tokens = self.capacity
            self.last = now
            return self.tokens
        self.tokens = min(self.capacity, self.tokens + self.rate * max(0.0, now - self.last))
        self.last = now
        return self.tokens

    def configure(self, capacity: float, rate: float, now: float) -> None:
        self.capacity = max(0.0, capacity)
        self.rate = max(0.0, rate)
        self.tokens = min(self.tokens, self.capacity)
        if self.last <= 0.0:
            self.tokens = self.capacity
            self.last = now


class UplinkShaper:
    def __init__(self, policy: Optional[CapturePolicy] = None) -> None:
        self._lock = threading.RLock()
        self._policy = policy or CapturePolicy()
        self._snapshot = _Bucket()
        self._backfill = _Bucket()
        self._window_start = 0.0
        self._window_bytes = 0
        self._window_seconds = 0.0
        self._window_target_weight = 0.0
        self._has_sample = False
        self._tier = 0
        self._available_kbps = 0.0
        self._congested = False
        self._low_streak = 0
        self._last_tier_change = 0.0
        self._pool_kbps = 0
        self._video_kbps = 0
        self._snapshot_burst_kbps = 0
        self._snapshot_mean_kbps = 0
        self._backfill_kbps = 0
        self._backfill_send_kbps = 0
        self._backfill_cap_kbps = 0
        self._recompute(time.time())

    # ---------------- 策略 ----------------

    def update_policy(self, policy: CapturePolicy) -> None:
        with self._lock:
            self._policy = policy
            self._recompute(time.time())

    # ---------------- 窗口与档位 ----------------

    def tick(self, now: Optional[float] = None) -> None:
        now = time.time() if now is None else now
        with self._lock:
            if self._window_start <= 0.0:
                self._window_start = now
            self._evaluate_window(now)
            self._snapshot.refill(now)
            self._backfill.refill(now)

    def _evaluate_window(self, now: float) -> None:
        if not self._has_sample or now - self._window_start < WINDOW_SEC:
            return
        policy = self._policy
        achieved = (self._window_bytes * 8.0 / 1000.0 / self._window_seconds
                    if self._window_seconds > 0.05 else 0.0)
        target = (self._window_target_weight / self._window_bytes
                  if self._window_bytes > 0 else 0.0)
        congested = target > 0.0 and achieved < CONGESTION_RATIO * target
        self._congested = congested
        if achieved <= 0.0:
            self._available_kbps = policy.uplink_total_kbps / POOL_RATIO
        elif congested:
            self._available_kbps = achieved
        else:
            self._available_kbps = max(policy.uplink_total_kbps / POOL_RATIO, achieved)

        desired = self._tier_for(self._available_kbps)
        if desired > self._tier:
            self._low_streak += 1
            if self._low_streak >= 2 and now - self._last_tier_change >= MIN_TIER_DWELL_SEC:
                self._tier += 1
                self._last_tier_change = now
                self._low_streak = 0
        elif desired < self._tier:
            if now - self._last_tier_change >= MIN_TIER_DWELL_SEC:
                self._tier -= 1  # 逐级回退，每级至少停留一个窗口
                self._last_tier_change = now
            self._low_streak = 0
        else:
            self._low_streak = 0

        self._window_start = now
        self._window_bytes = 0
        self._window_seconds = 0.0
        self._window_target_weight = 0.0
        self._has_sample = False
        self._recompute(now)

    @staticmethod
    def _tier_for(available_kbps: float) -> int:
        for index, lower in enumerate(TIER_LOWER_KBPS):
            if available_kbps >= lower:
                return index
        return len(TIER_LOWER_KBPS) - 1

    def _recompute(self, now: float) -> None:
        policy = self._policy
        uplink = policy.uplink_total_kbps or 10000
        available = self._available_kbps if self._available_kbps > 0 else uplink / POOL_RATIO
        self._pool_kbps = int(min(uplink, available * POOL_RATIO))

        video_cap = policy.video_rate_limit_kbps or 5000
        self._video_kbps = min(TIER_VIDEO_KBPS[min(self._tier, len(TIER_VIDEO_KBPS) - 1)], video_cap)

        remaining = max(0, self._pool_kbps - self._video_kbps)
        burst = policy.snapshot_burst_kbps or 5000
        self._snapshot_burst_kbps = max(MIN_KBPS, min(burst, max(self._pool_kbps, MIN_KBPS)))
        # P2 均值 = 突发额度 / 5（每 5 秒一个桶），受剩余额度约束但保留 64kbps 地板
        mean = min(burst // SNAPSHOT_BUCKET_SECONDS, remaining)
        mean = max(MIN_KBPS, min(mean, self._snapshot_burst_kbps))
        self._snapshot_mean_kbps = mean

        self._backfill_cap_kbps = policy.backfill_rate_limit_kbps or 3000
        tier_backfill = 0
        if self._tier == 0:
            tier_backfill = self._backfill_cap_kbps
        elif self._tier == 1:
            tier_backfill = min(self._backfill_cap_kbps, 1000)
        self._backfill_kbps = min(tier_backfill, max(0, remaining - mean))
        upload_limit = policy.upload_rate_limit_kbps or 700
        # 不放大既有全量包产能：实际速率取补传额度与 upload_rate_limit_kbps 的较小值
        self._backfill_send_kbps = min(self._backfill_kbps, upload_limit)

        self._snapshot.configure(_kbps_to_bytes(self._snapshot_burst_kbps),
                                 _kbps_to_bytes(self._snapshot_mean_kbps), now)
        self._backfill.configure(_kbps_to_bytes(self._backfill_send_kbps),
                                 _kbps_to_bytes(self._backfill_send_kbps), now)

    # ---------------- 采集侧参数 ----------------

    def full_capture_allowed(self) -> bool:
        with self._lock:
            return self._tier < 4  # <2Mbps 只保留事件帧

    def sample_capture_allowed(self) -> bool:
        with self._lock:
            return self._tier < 4

    def snapshot_interval_factor(self) -> int:
        with self._lock:
            return 2 if self._tier >= 3 else 1

    def snapshot_tier(self, policy_tier: str) -> str:
        """2~4Mbps 降到 720p（原档已是 640p 时保持 640p）。"""
        with self._lock:
            if self._tier >= 3:
                return "640p" if TIER_HEIGHT.get(policy_tier, 1080) <= 640 else "720p"
            return policy_tier

    # ---------------- P2 抓拍 ----------------

    def snapshot_wait_seconds(self, nbytes: int, now: Optional[float] = None) -> float:
        now = time.time() if now is None else now
        with self._lock:
            if self._snapshot.capacity <= 0.0:
                return 3600.0
            self._snapshot.refill(now)
            required = min(float(max(0, nbytes)), self._snapshot.capacity)
            need = required - self._snapshot.tokens
            if need <= 0.0:
                return 0.0
            if self._snapshot.rate <= 0.0:
                return 3600.0
            return need / self._snapshot.rate

    def consume_snapshot(self, nbytes: int, now: Optional[float] = None) -> None:
        now = time.time() if now is None else now
        with self._lock:
            self._snapshot.refill(now)
            self._snapshot.tokens = max(0.0, self._snapshot.tokens - float(max(0, nbytes)))

    def refund_snapshot(self, nbytes: int) -> None:
        with self._lock:
            self._snapshot.tokens = min(self._snapshot.capacity,
                                        self._snapshot.tokens + float(max(0, nbytes)))

    def snapshot_rate_bps(self) -> float:
        with self._lock:
            return _kbps_to_bytes(self._snapshot_burst_kbps)

    # ---------------- P3 补传 ----------------

    def backfill_admitted(self) -> bool:
        with self._lock:
            if self._tier > 1:
                return False  # 4Mbps 以下暂停补传
            if self._backfill_send_kbps <= 0:
                return False
            business70 = int((self._policy.uplink_total_kbps or 10000) * POOL_RATIO)
            return self._video_kbps + self._snapshot_mean_kbps < business70

    def backfill_wait_seconds(self, nbytes: int, now: Optional[float] = None) -> float:
        now = time.time() if now is None else now
        with self._lock:
            if self._backfill.capacity <= 0.0:
                return 3600.0
            self._backfill.refill(now)
            required = min(float(max(0, nbytes)), self._backfill.capacity)
            need = required - self._backfill.tokens
            if need <= 0.0:
                return 0.0
            if self._backfill.rate <= 0.0:
                return 3600.0
            return need / self._backfill.rate

    def consume_backfill(self, nbytes: int, now: Optional[float] = None) -> None:
        now = time.time() if now is None else now
        with self._lock:
            self._backfill.refill(now)
            self._backfill.tokens = max(0.0, self._backfill.tokens - float(max(0, nbytes)))

    def refund_backfill(self, nbytes: int) -> None:
        with self._lock:
            self._backfill.tokens = min(self._backfill.capacity,
                                        self._backfill.tokens + float(max(0, nbytes)))

    def backfill_rate_bps(self) -> float:
        with self._lock:
            return _kbps_to_bytes(self._backfill_send_kbps)

    # ---------------- 实测样本 ----------------

    def note_transfer(self, nbytes: int, seconds: float, target_kbps: float,
                      now: Optional[float] = None) -> None:
        if nbytes <= 0 or seconds is None or seconds <= 0.05:
            return  # 样本太短，测速不可靠
        now = time.time() if now is None else now
        with self._lock:
            if self._window_start <= 0.0:
                self._window_start = now
            if self._has_sample and now - self._window_start >= WINDOW_SEC:
                self._evaluate_window(now)
            self._window_bytes += int(nbytes)
            self._window_seconds += float(seconds)
            if target_kbps and target_kbps > 0:
                self._window_target_weight += float(target_kbps) * float(nbytes)
            self._has_sample = True

    # ---------------- 可观测 ----------------

    def state(self, now: Optional[float] = None) -> Dict[str, Any]:
        now = time.time() if now is None else now
        with self._lock:
            self._snapshot.refill(now)
            self._backfill.refill(now)
            return {
                "tier": self._tier,
                "tier_name": TIER_NAMES[min(self._tier, len(TIER_NAMES) - 1)],
                "available_kbps": int(self._available_kbps),
                "congested": self._congested,
                "pool_kbps": self._pool_kbps,
                "video_kbps": self._video_kbps,
                "snapshot_burst_kbps": self._snapshot_burst_kbps,
                "snapshot_mean_kbps": self._snapshot_mean_kbps,
                "backfill_kbps": self._backfill_send_kbps,
                "backfill_cap_kbps": self._backfill_cap_kbps,
                "upload_limit_kbps": self._policy.upload_rate_limit_kbps,
                "backfill_allowed": self.backfill_admitted(),
                "full_capture_allowed": self._tier < 4,
                "sample_capture_allowed": self._tier < 4,
                "snapshot_interval_factor": 2 if self._tier >= 3 else 1,
                "snapshot_tier": self.snapshot_tier(self._policy.full.resolution_tier),
                "snapshot_tokens_bytes": int(self._snapshot.tokens),
                "backfill_tokens_bytes": int(self._backfill.tokens),
            }
