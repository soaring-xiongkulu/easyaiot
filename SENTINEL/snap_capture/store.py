"""本地 SQLite 缓冲（WAL）：帧登记 + 上传队列 + 运行态统计。

设计取舍：
- 帧表只做“窗口内待打包”的短期索引（最长一个窗口 1 小时），打包完成即删；
- 上传队列表是唯一的持久化队列，断网/重启后按行重试，等价于包级“断点续传”
  （S3 预签名 PUT 不支持包内续传，包 ≤52MB 整体重传即可）。
"""
from __future__ import annotations

import os
import sqlite3
import threading
import time
from typing import Any, Dict, List, Optional

KIND_FULL = "full"
KIND_EVENT = "event"
KIND_SAMPLE = "sample"
KINDS = (KIND_FULL, KIND_EVENT, KIND_SAMPLE)

STATUS_PENDING = "pending"      # 已落本地、等待上传窗口
STATUS_UPLOADING = "uploading"
STATUS_SENT = "sent"
STATUS_FAILED = "failed"
STATUS_DROPPED = "dropped"      # drop_oldest / 超配额
STATUS_EXPIRED = "expired"      # 超出保留天数


class SnapStore:
    def __init__(self, root: str, db_path: Optional[str] = None):
        self.root = os.path.abspath(os.path.expanduser(root))
        os.makedirs(self.root, exist_ok=True)
        self.db_path = db_path or os.path.join(self.root, "state", "snap-capture.db")
        db_dir = os.path.dirname(os.path.abspath(self.db_path))
        if db_dir:
            os.makedirs(db_dir, exist_ok=True)
        self._lock = threading.RLock()
        self._init_schema()

    # ---------------- 基础 ----------------

    def connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, timeout=30)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA synchronous=NORMAL")
        return conn

    def _init_schema(self) -> None:
        with self._lock, self.connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS snap_frame (
                    device_id TEXT NOT NULL,
                    slot_ts INTEGER NOT NULL,
                    path TEXT NOT NULL,
                    bytes INTEGER NOT NULL,
                    actual_ts REAL,
                    fetch_ms INTEGER,
                    sha256 TEXT,
                    created_at REAL NOT NULL,
                    PRIMARY KEY (device_id, slot_ts)
                )
                """
            )
            conn.execute("CREATE INDEX IF NOT EXISTS idx_snap_frame_slot ON snap_frame(slot_ts)")
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS snap_package (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    kind TEXT NOT NULL,
                    node_id INTEGER NOT NULL,
                    device_id TEXT NOT NULL,
                    object_key TEXT NOT NULL UNIQUE,
                    manifest_key TEXT,
                    window_start INTEGER,
                    window_end INTEGER,
                    local_path TEXT NOT NULL,
                    manifest_path TEXT,
                    bytes INTEGER NOT NULL DEFAULT 0,
                    expected INTEGER NOT NULL DEFAULT 0,
                    actual INTEGER NOT NULL DEFAULT 0,
                    status TEXT NOT NULL DEFAULT 'pending',
                    attempts INTEGER NOT NULL DEFAULT 0,
                    last_error TEXT,
                    next_attempt_at REAL NOT NULL DEFAULT 0,
                    upload_ms INTEGER,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_snap_pkg_queue "
                "ON snap_package(status, next_attempt_at, window_end)"
            )
            conn.execute("CREATE INDEX IF NOT EXISTS idx_snap_pkg_device ON snap_package(device_id, window_end)")
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS agent_state (
                    key TEXT PRIMARY KEY,
                    value TEXT
                )
                """
            )

    # ---------------- 帧 ----------------

    def record_frame(self, device_id: str, slot_ts: int, path: str, bytes_: int,
                     actual_ts: float, fetch_ms: int, sha256: str) -> bool:
        """登记一帧；同设备同槽位重复登记返回 False（幂等）。"""
        with self._lock, self.connect() as conn:
            try:
                conn.execute(
                    "INSERT INTO snap_frame(device_id, slot_ts, path, bytes, actual_ts, fetch_ms, "
                    "sha256, created_at) VALUES (?,?,?,?,?,?,?,?)",
                    (device_id, int(slot_ts), path, int(bytes_), float(actual_ts),
                     int(fetch_ms), sha256, time.time()),
                )
                return True
            except sqlite3.IntegrityError:
                return False

    def frames_between(self, device_id: str, start_ts: int, end_ts: int) -> List[sqlite3.Row]:
        with self.connect() as conn:
            return conn.execute(
                "SELECT * FROM snap_frame WHERE device_id=? AND slot_ts>=? AND slot_ts<? "
                "ORDER BY slot_ts",
                (device_id, int(start_ts), int(end_ts)),
            ).fetchall()

    def delete_frames_between(self, device_id: str, start_ts: int, end_ts: int) -> None:
        with self._lock, self.connect() as conn:
            conn.execute(
                "DELETE FROM snap_frame WHERE device_id=? AND slot_ts>=? AND slot_ts<?",
                (device_id, int(start_ts), int(end_ts)),
            )

    def prune_frames(self, before_ts: int) -> int:
        """清掉过期未被任何包引用的帧（例如打包失败/窗口被跳过）。"""
        with self._lock, self.connect() as conn:
            cursor = conn.execute("DELETE FROM snap_frame WHERE slot_ts < ?", (int(before_ts),))
            return int(cursor.rowcount or 0)

    def frame_count(self, device_id: str, start_ts: int, end_ts: int) -> int:
        with self.connect() as conn:
            row = conn.execute(
                "SELECT COUNT(*) FROM snap_frame WHERE device_id=? AND slot_ts>=? AND slot_ts<?",
                (device_id, int(start_ts), int(end_ts)),
            ).fetchone()
            return int(row[0]) if row else 0

    # ---------------- 上传队列 ----------------

    def enqueue(self, kind: str, node_id: int, device_id: str, object_key: str,
                local_path: str, window_start: Optional[int] = None,
                window_end: Optional[int] = None, bytes_: int = 0,
                expected: int = 0, actual: int = 0,
                manifest_key: Optional[str] = None,
                manifest_path: Optional[str] = None) -> Optional[int]:
        now_iso = _iso_now()
        with self._lock, self.connect() as conn:
            try:
                cursor = conn.execute(
                    "INSERT INTO snap_package(kind, node_id, device_id, object_key, manifest_key, "
                    "window_start, window_end, local_path, manifest_path, bytes, expected, actual, "
                    "status, created_at, updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,'pending',?,?)",
                    (kind, int(node_id), device_id, object_key, manifest_key,
                     _maybe_int(window_start), _maybe_int(window_end), local_path, manifest_path,
                     int(bytes_), int(expected), int(actual), now_iso, now_iso),
                )
                return int(cursor.lastrowid)
            except sqlite3.IntegrityError:
                return None

    def next_upload(self, now: Optional[float] = None, kinds: Optional[List[str]] = None) -> Optional[sqlite3.Row]:
        """取下一个待上传项：事件/抽样优先（抢占），全量按窗口“最新优先”（新鲜度优先）。"""
        now = time.time() if now is None else now
        kinds = kinds or list(KINDS)
        placeholders = ",".join("?" for _ in kinds)
        with self.connect() as conn:
            rows = conn.execute(
                "SELECT * FROM snap_package WHERE status=? AND next_attempt_at<=? "
                "AND kind IN (%s) ORDER BY window_end DESC, id DESC" % placeholders,
                tuple([STATUS_PENDING, now] + list(kinds)),
            ).fetchall()
        if not rows:
            return None
        for kind in (KIND_EVENT, KIND_SAMPLE):
            for row in rows:
                if row["kind"] == kind:
                    return row
        return rows[0]

    def has_pending_high_priority(self) -> bool:
        with self.connect() as conn:
            row = conn.execute(
                "SELECT COUNT(*) FROM snap_package WHERE status IN (?,?) "
                "AND kind IN (?,?)",
                (STATUS_PENDING, STATUS_UPLOADING, KIND_EVENT, KIND_SAMPLE),
            ).fetchone()
            return bool(row and int(row[0]) > 0)

    def mark_status(self, package_id: int, status: str, error: Optional[str] = None,
                    retry_at: Optional[float] = None, upload_ms: Optional[int] = None) -> None:
        with self._lock, self.connect() as conn:
            conn.execute(
                "UPDATE snap_package SET status=?, last_error=?, next_attempt_at=?, upload_ms=?, "
                "updated_at=? WHERE id=?",
                (status, error[:1000] if error else None,
                 float(retry_at if retry_at is not None else 0.0),
                 upload_ms, _iso_now(), int(package_id)),
            )

    def mark_failed(self, package_id: int, error: str, attempts: int) -> float:
        delay = min(300.0, float(2 ** min(max(attempts, 1), 8)))
        retry_at = time.time() + delay
        with self._lock, self.connect() as conn:
            conn.execute(
                "UPDATE snap_package SET status=?, attempts=attempts+1, last_error=?, "
                "next_attempt_at=?, updated_at=? WHERE id=?",
                (STATUS_FAILED, error[:1000], retry_at, _iso_now(), int(package_id)),
            )
        return retry_at

    def fail_candidates(self, now: Optional[float] = None, limit: int = 20) -> List[sqlite3.Row]:
        now = time.time() if now is None else now
        with self.connect() as conn:
            return conn.execute(
                "SELECT * FROM snap_package WHERE status=? AND next_attempt_at<=? "
                "ORDER BY window_end DESC LIMIT ?",
                (STATUS_FAILED, now, limit),
            ).fetchall()

    def reset_uploading(self) -> int:
        """进程异常退出会把行留在 uploading，next_upload 只取 pending：启动时统一恢复。"""
        with self._lock, self.connect() as conn:
            cursor = conn.execute(
                "UPDATE snap_package SET status=?, next_attempt_at=0, updated_at=? WHERE status=?",
                (STATUS_PENDING, _iso_now(), STATUS_UPLOADING),
            )
            return int(cursor.rowcount or 0)

    def revive_failed(self, package_id: int) -> None:
        with self._lock, self.connect() as conn:
            conn.execute(
                "UPDATE snap_package SET status=?, updated_at=? WHERE id=?",
                (STATUS_PENDING, _iso_now(), int(package_id)),
            )

    def pending_stats(self) -> Dict[str, int]:
        stats = {kind: 0 for kind in KINDS}
        with self.connect() as conn:
            for row in conn.execute(
                "SELECT kind, COUNT(*) AS c FROM snap_package WHERE status IN (?,?,?) GROUP BY kind",
                (STATUS_PENDING, STATUS_FAILED, STATUS_UPLOADING),
            ):
                stats[row["kind"]] = int(row["c"])
        return stats

    def oldest_pending(self, kinds: Optional[List[str]] = None) -> Optional[sqlite3.Row]:
        kinds = kinds or list(KINDS)
        placeholders = ",".join("?" for _ in kinds)
        with self.connect() as conn:
            return conn.execute(
                "SELECT * FROM snap_package WHERE status IN (?,?) AND kind IN (%s) "
                "ORDER BY window_end ASC, id ASC LIMIT 1" % placeholders,
                tuple([STATUS_PENDING, STATUS_FAILED] + list(kinds)),
            ).fetchone()

    def expired_packages(self, cutoff_ts: int, kinds: Optional[List[str]] = None) -> List[sqlite3.Row]:
        kinds = kinds or list(KINDS)
        placeholders = ",".join("?" for _ in kinds)
        with self.connect() as conn:
            return conn.execute(
                "SELECT * FROM snap_package WHERE status IN (?,?) AND window_end IS NOT NULL "
                "AND window_end < ? AND kind IN (%s)" % placeholders,
                tuple([STATUS_PENDING, STATUS_FAILED, int(cutoff_ts)] + list(kinds)),
            ).fetchall()

    def queued_bytes(self) -> int:
        with self.connect() as conn:
            row = conn.execute(
                "SELECT COALESCE(SUM(bytes),0) FROM snap_package WHERE status IN (?,?,?)",
                (STATUS_PENDING, STATUS_UPLOADING, STATUS_FAILED),
            ).fetchone()
            return int(row[0]) if row else 0

    def recent_upload_ms(self) -> Optional[int]:
        with self.connect() as conn:
            row = conn.execute(
                "SELECT upload_ms FROM snap_package WHERE status=? AND upload_ms IS NOT NULL "
                "ORDER BY id DESC LIMIT 1",
                (STATUS_SENT,),
            ).fetchone()
            return int(row[0]) if row and row[0] is not None else None

    # ---------------- 运行态 ----------------

    def state_get(self, key: str, default: Optional[str] = None) -> Optional[str]:
        with self.connect() as conn:
            row = conn.execute("SELECT value FROM agent_state WHERE key=?", (key,)).fetchone()
            return row[0] if row else default

    def state_set(self, key: str, value: str) -> None:
        with self._lock, self.connect() as conn:
            conn.execute(
                "INSERT INTO agent_state(key, value) VALUES (?,?) "
                "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                (key, str(value)),
            )

    def frame_span(self, device_id: str) -> Optional[tuple]:
        with self.connect() as conn:
            row = conn.execute(
                "SELECT MIN(slot_ts), MAX(slot_ts) FROM snap_frame WHERE device_id=?",
                (device_id,),
            ).fetchone()
            if not row or row[0] is None:
                return None
            return int(row[0]), int(row[1])

    def has_package(self, object_key: str) -> bool:
        with self.connect() as conn:
            row = conn.execute("SELECT 1 FROM snap_package WHERE object_key=?", (object_key,)).fetchone()
            return row is not None

    def status(self) -> Dict[str, Any]:
        pending = self.pending_stats()
        return {
            "queued_bytes": self.queued_bytes(),
            "pending": pending,
            "pending_total": sum(pending.values()),
            "recent_upload_ms": self.recent_upload_ms(),
            "database": self.db_path,
        }


def _iso_now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S%z")


def _maybe_int(value: Optional[int]) -> Optional[int]:
    return None if value is None else int(value)