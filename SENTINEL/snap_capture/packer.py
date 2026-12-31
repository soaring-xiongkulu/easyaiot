"""打包：zip -0（STORED，JPEG 不再压缩）+ manifest.json，写盘后原子改名。

对象布局（第 7 章）：
- 全量包  snap-full/box{N}/{device}/{YYYYMMDD}/{HHMM}.zip + 同名 .manifest.json
- 事件帧  snap-event/box{N}/{device}/{YYYYMMDD}/{YYYYMMDDHHMMSS}_{seq}.jpg
- 抽样帧  snap-sample/box{N}/{device}/{YYYYMMDD}/{YYYYMMDDHHMMSS}.jpg
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import time
import zipfile
from typing import Any, Dict, Iterable, List, Optional

from .settings import CameraSpec

LOG = logging.getLogger("easyaiot.snap_capture.packer")

SCHEMA = "snap_package.v1"
SPACE_FULL = "snap-full"
SPACE_EVENT = "snap-event"
SPACE_SAMPLE = "snap-sample"


def _local(ts: float) -> time.struct_time:
    return time.localtime(ts)


def date_dir(ts: float) -> str:
    return time.strftime("%Y%m%d", _local(ts))


def slot_dir_name(ts: float) -> str:
    """窗口结束时刻的 HHMM，例：23:50 → 2350。"""
    return time.strftime("%H%M", _local(ts))


def iso_local(ts: float) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S%z", _local(ts))


def frame_member_name(slot_ts: float) -> str:
    return time.strftime("%Y%m%d%H%M%S", _local(slot_ts)) + ".jpg"


def object_key_for_package(node_id: int, device_id: str, window_end: int) -> str:
    return "%s/box%d/%s/%s/%s.zip" % (
        SPACE_FULL, int(node_id), device_id, date_dir(window_end), slot_dir_name(window_end),
    )


def manifest_key_for(object_key: str) -> str:
    return object_key[:-4] + ".manifest.json" if object_key.endswith(".zip") else object_key + ".manifest.json"


def object_key_for_image(space: str, node_id: int, device_id: str, ts: float, seq: Optional[int] = None) -> str:
    stamp = time.strftime("%Y%m%d%H%M%S", _local(ts))
    suffix = "" if seq is None else "_%03d" % int(seq)
    return "%s/box%d/%s/%s/%s%s.jpg" % (space, int(node_id), device_id, date_dir(ts), stamp, suffix)


def build_package(node_id: int, camera: CameraSpec, frames: Iterable[Any],
                  window_start: int, window_end: int, capture_interval_sec: int,
                  resolution_tier: str, out_dir: str,
                  max_package_bytes: int = 0) -> Dict[str, Any]:
    """frames 需含 slot_ts/path/bytes/fetch_ms/actual_ts/sha256 字段（sqlite Row 或 dict）。"""
    frames = sorted(list(frames), key=lambda row: int(_get(row, "slot_ts")))
    os.makedirs(out_dir, exist_ok=True)
    object_key = object_key_for_package(node_id, camera.device_id, window_end)
    zip_tmp = os.path.join(out_dir, os.path.basename(object_key) + ".tmp")
    zip_path = os.path.join(out_dir, os.path.basename(object_key))

    entries: List[Dict[str, Any]] = []
    written = 0
    for row in frames:
        path = str(_get(row, "path"))
        slot_ts = int(_get(row, "slot_ts"))
        if not os.path.isfile(path):
            LOG.warning("帧文件已丢失，跳过 device=%s slot=%s", camera.device_id, slot_ts)
            continue
        member = frame_member_name(slot_ts)
        try:
            with zipfile.ZipFile(zip_tmp, "a", compression=zipfile.ZIP_STORED) as archive:
                archive.write(path, arcname=member)
        except OSError as exc:
            LOG.warning("写 zip 失败 device=%s slot=%s: %s", camera.device_id, slot_ts, exc)
            continue
        entries.append({
            "name": member,
            "slot_ts": iso_local(slot_ts),
            "actual_ts": iso_local(float(_get(row, "actual_ts") or slot_ts)),
            "fetch_ms": int(_get(row, "fetch_ms") or 0),
            "bytes": int(_get(row, "bytes") or 0),
            "sha256": str(_get(row, "sha256") or ""),
            "missing": False,
        })
        written += int(_get(row, "bytes") or 0)

    if not entries:
        _safe_unlink(zip_tmp)
        return {"ok": False, "reason": "empty-window", "object_key": object_key}

    # zipfile 追加模式需要先有文件；空包时上面的循环不会创建它
    if not os.path.isfile(zip_tmp):
        with zipfile.ZipFile(zip_tmp, "w", compression=zipfile.ZIP_STORED) as archive:
            archive.writestr("README.txt", b"empty window")

    os.replace(zip_tmp, zip_path)
    package_bytes = os.path.getsize(zip_path)
    expected = max(1, int((window_end - window_start) // max(1, capture_interval_sec)))
    captured_slots = {int(_get(row, "slot_ts")) for row in frames}
    missing_slots = []
    cursor = int(window_start)
    while cursor < int(window_end):
        if cursor not in captured_slots:
            missing_slots.append(iso_local(cursor))
        cursor += int(capture_interval_sec)

    manifest = {
        "schema": SCHEMA,
        "node_id": int(node_id),
        "device_id": camera.device_id,
        "space_code": SPACE_FULL,
        "window_start": iso_local(window_start),
        "window_end": iso_local(window_end),
        "capture_interval_sec": int(capture_interval_sec),
        "resolution_tier": resolution_tier,
        "expected": expected,
        "actual": len(entries),
        "package_bytes": package_bytes,
        "sha256": _sha256_file(zip_path),
        "entries": entries,
        "missing_slots": missing_slots,
    }
    if max_package_bytes and package_bytes > max_package_bytes:
        manifest["oversize"] = True
        LOG.warning("单包超出上限 device=%s bytes=%s limit=%s（策略校验应已拦截）",
                    camera.device_id, package_bytes, max_package_bytes)

    manifest_path = zip_path[:-4] + ".manifest.json"
    _write_json_atomic(manifest_path, manifest)
    return {
        "ok": True,
        "object_key": object_key,
        "manifest_key": manifest_key_for(object_key),
        "zip_path": zip_path,
        "manifest_path": manifest_path,
        "bytes": package_bytes,
        "expected": expected,
        "actual": len(entries),
        "manifest": manifest,
        "captured_bytes": written,
    }


def _get(row: Any, key: str) -> Any:
    try:
        return row[key]
    except (IndexError, KeyError, TypeError):
        return getattr(row, key, None)


def _sha256_file(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _write_json_atomic(path: str, payload: Dict[str, Any]) -> None:
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
    os.replace(tmp, path)


def _safe_unlink(path: str) -> None:
    try:
        os.unlink(path)
    except OSError:
        pass