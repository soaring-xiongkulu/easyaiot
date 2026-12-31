"""取帧：ONVIF 快照 URI 优先，RTSP 单帧兜底，按画质档位缩放。

ONVIF 相机走一次 HTTP GET（零解码），这是带宽受限（业务承载 10Mbps 与视频流共享）/ Orin Nano 场景的首选；
非 ONVIF 由 RUNTIME 的 C++ capture task 负责，本模块的 RTSP 分支只作 ONVIF 解析失败兜底。
"""
from __future__ import annotations

import base64
import hashlib
import json
import logging
import os
import subprocess
import time
import urllib.error
import urllib.request
from typing import Dict, Optional, Tuple
from urllib.parse import urlsplit, urlunsplit

from .settings import TIER_HEIGHT, CameraSpec

LOG = logging.getLogger("easyaiot.snap_capture.capture")

JPEG_MAGIC = b"\xff\xd8"
DEFAULT_HTTP_TIMEOUT = 12.0
DEFAULT_FFMPEG_TIMEOUT = 20.0


def tier_height(tier: str) -> int:
    return TIER_HEIGHT.get(str(tier or "1080p").lower(), 1080)


def sha256_file(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def is_jpeg(path: str) -> bool:
    try:
        with open(path, "rb") as handle:
            return handle.read(2) == JPEG_MAGIC
    except OSError:
        return False


def _http_get(url: str, username: str, password: str, timeout: float) -> bytes:
    """GET 一次快照：支持 URL 内嵌凭证 / Basic / Digest 三种鉴权形态。"""
    parts = urlsplit(url)
    user = username
    secret = password
    if parts.username and not user:
        user = urllib.request.unquote(parts.username)
        secret = urllib.request.unquote(parts.password or "")
    host = parts.hostname or ""
    netloc = host if not parts.port else "%s:%d" % (host, parts.port)
    clean_url = urlunsplit((parts.scheme, netloc, parts.path, parts.query, parts.fragment))

    manager = urllib.request.HTTPPasswordMgrWithDefaultRealm()
    if user:
        manager.add_password(None, clean_url, user, secret or "")
    opener = urllib.request.build_opener(
        urllib.request.HTTPDigestAuthHandler(manager),
        urllib.request.HTTPBasicAuthHandler(manager),
        urllib.request.HTTPRedirectHandler(),
    )
    request = urllib.request.Request(clean_url, method="GET")
    if user:
        raw = ("%s:%s" % (user, secret or "")).encode("utf-8")
        request.add_header("Authorization", "Basic " + base64.b64encode(raw).decode("ascii"))
    with opener.open(request, timeout=timeout) as response:
        if response.status < 200 or response.status >= 300:
            raise RuntimeError("快照 HTTP 状态异常: %s" % response.status)
        return response.read()


def _scale_with_pil(src: str, dst: str, target_height: int) -> bool:
    try:
        from PIL import Image  # type: ignore
    except Exception:
        return False
    try:
        with Image.open(src) as image:
            if image.height <= target_height:
                if os.path.abspath(src) != os.path.abspath(dst):
                    image.save(dst, format="JPEG", quality=90)
                return True
            ratio = float(target_height) / float(image.height)
            width = max(2, int(round(image.width * ratio)))
            resized = image.resize((width, target_height), Image.LANCZOS)
            resized.save(dst, format="JPEG", quality=90)
        return True
    except Exception as exc:  # pragma: no cover - 依赖 PIL 的现场分支
        LOG.warning("PIL 缩放失败，回退 ffmpeg: %s", exc)
        return False


def _scale_with_ffmpeg(ffmpeg: str, src: str, dst: str, target_height: int, timeout: float) -> bool:
    filter_expr = "scale=-2:%d:force_original_aspect_ratio=decrease" % int(target_height)
    command = [ffmpeg, "-nostdin", "-loglevel", "error", "-y", "-i", src,
               "-vf", filter_expr, "-q:v", "3", dst]
    try:
        done = subprocess.run(command, capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.SubprocessError) as exc:
        LOG.warning("ffmpeg 缩放失败: %s", exc)
        return False
    return done.returncode == 0 and os.path.isfile(dst) and os.path.getsize(dst) > 0


class FrameFetcher:
    """按策略取一帧并落到 out_path，返回耗时/字节/校验和。"""

    def __init__(self, ffmpeg_path: str = "", cache_path: str = "",
                 http_timeout: float = DEFAULT_HTTP_TIMEOUT,
                 ffmpeg_timeout: float = DEFAULT_FFMPEG_TIMEOUT):
        self.ffmpeg_path = ffmpeg_path or os.getenv("FFMPEG_BIN") or "ffmpeg"
        self.http_timeout = http_timeout
        self.ffmpeg_timeout = ffmpeg_timeout
        self._snapshot_cache: Dict[str, str] = {}
        self._cache_path = cache_path
        if cache_path and os.path.isfile(cache_path):
            try:
                with open(cache_path, "r", encoding="utf-8") as handle:
                    self._snapshot_cache = json.load(handle) or {}
            except (OSError, ValueError):
                self._snapshot_cache = {}

    # ---------- 快照 URI ----------

    def _remember(self, device_id: str, uri: str) -> None:
        self._snapshot_cache[device_id] = uri
        if not self._cache_path:
            return
        try:
            os.makedirs(os.path.dirname(os.path.abspath(self._cache_path)), exist_ok=True)
            with open(self._cache_path, "w", encoding="utf-8") as handle:
                json.dump(self._snapshot_cache, handle, ensure_ascii=False, indent=2)
        except OSError as exc:  # 缓存失败不影响采集
            LOG.warning("快照 URI 缓存写入失败: %s", exc)

    def resolve_snapshot_uri(self, camera: CameraSpec) -> str:
        """策略直给优先；否则用本机 ONVIF（onvif-zeep）解析一次并缓存。"""
        if camera.snapshot_url:
            return camera.snapshot_url
        cached = self._snapshot_cache.get(camera.device_id)
        if cached:
            return cached
        uri = self._probe_onvif_snapshot(camera)
        if uri:
            self._remember(camera.device_id, uri)
        return uri

    def _probe_onvif_snapshot(self, camera: CameraSpec) -> str:
        try:
            from onvif import ONVIFCamera  # type: ignore
        except Exception:
            LOG.info("未安装 onvif-zeep，跳过 ONVIF 快照解析: %s", camera.device_id)
            return ""
        host, port = _host_port(camera.rtsp_main or camera.rtsp_sub)
        if not host:
            return ""
        try:
            cam = ONVIFCamera(host, port or 80, camera.username, camera.password, adjust_time=False)
            media = cam.create_media_service()
            profiles = media.GetProfiles()
            if not profiles:
                return ""
            uri = media.GetSnapshotUri({"ProfileToken": profiles[0].token}).Uri
            if camera.username:
                parts = urlsplit(uri)
                netloc = parts.netloc
                if "@" not in netloc:
                    user = urllib.request.quote(camera.username, safe="")
                    secret = urllib.request.quote(camera.password or "", safe="")
                    netloc = "%s:%s@%s" % (user, secret, netloc)
                    uri = urlunsplit((parts.scheme, netloc, parts.path, parts.query, parts.fragment))
            return uri
        except Exception as exc:
            LOG.warning("ONVIF 快照 URI 解析失败 device=%s: %s", camera.device_id, exc)
            return ""

    # ---------- 取帧 ----------

    def fetch(self, camera: CameraSpec, stream: str, tier: str, out_path: str) -> Dict[str, object]:
        """返回 {ok, fetch_ms, bytes, sha256, via, error}。不抛异常，失败由调用方记缺帧。"""
        started = time.time()
        os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
        raw_path = out_path + ".raw"
        via = ""
        error = ""
        try:
            if stream == "snapshot" and camera.onvif:
                uri = self.resolve_snapshot_uri(camera)
                if uri:
                    via = "onvif-snapshot"
                    self._fetch_http(uri, camera, raw_path)
                else:
                    via = "rtsp-fallback"
                    self._fetch_rtsp(camera, "main", raw_path, tier_height(tier))
            else:
                via = "rtsp"
                self._fetch_rtsp(camera, "sub" if stream == "sub" else "main", raw_path, tier_height(tier))
            if not is_jpeg(raw_path):
                raise RuntimeError("取到的数据不是有效 JPEG")
            self._apply_tier(raw_path, out_path, tier)
        except Exception as exc:
            error = str(exc)
            LOG.warning("抓拍失败 device=%s via=%s: %s", camera.device_id, via or "unknown", exc)
            _safe_unlink(raw_path)
            _safe_unlink(out_path)
            return {"ok": False, "fetch_ms": int((time.time() - started) * 1000),
                    "bytes": 0, "sha256": "", "via": via or "unknown", "error": error}

        _safe_unlink(raw_path)
        size = os.path.getsize(out_path)
        return {
            "ok": True,
            "fetch_ms": int((time.time() - started) * 1000),
            "bytes": size,
            "sha256": sha256_file(out_path),
            "via": via,
            "error": "",
        }

    def _fetch_http(self, uri: str, camera: CameraSpec, raw_path: str) -> None:
        data = _http_get(uri, camera.username, camera.password, self.http_timeout)
        if not data:
            raise RuntimeError("快照返回空响应")
        with open(raw_path, "wb") as handle:
            handle.write(data)

    def _fetch_rtsp(self, camera: CameraSpec, want: str, raw_path: str, height: int) -> None:
        url = camera.rtsp_url(want)
        if not url:
            raise RuntimeError("设备未配置可用的 RTSP 地址")
        filter_expr = "scale=-2:%d:force_original_aspect_ratio=decrease" % int(height)
        command = [
            self.ffmpeg_path, "-nostdin", "-loglevel", "error", "-y",
            "-rtsp_transport", "tcp", "-i", url,
            "-frames:v", "1", "-vf", filter_expr, "-q:v", "3", raw_path,
        ]
        try:
            done = subprocess.run(command, capture_output=True, text=True, timeout=self.ffmpeg_timeout)
        except FileNotFoundError as exc:
            raise RuntimeError("节点未安装 ffmpeg，无法走 RTSP 兜底") from exc
        except subprocess.SubprocessError as exc:
            raise RuntimeError("RTSP 取帧超时/失败: %s" % exc) from exc
        if done.returncode != 0 or not os.path.isfile(raw_path):
            detail = (done.stderr or "").strip().splitlines()
            raise RuntimeError("RTSP 取帧失败: %s" % (detail[-1][:300] if detail else "ffmpeg 无输出"))

    def _apply_tier(self, raw_path: str, out_path: str, tier: str) -> None:
        target = tier_height(tier)
        if target >= 1080 and tier == "1080p":
            # 1080p 档位：ONVIF 快照若本来就是主码流分辨率，直接复用，避免二次编码
            if _scale_with_pil(raw_path, out_path, target):
                return
            os.replace(raw_path, out_path)
            return
        if _scale_with_pil(raw_path, out_path, target):
            return
        if _scale_with_ffmpeg(self.ffmpeg_path, raw_path, out_path, target, self.ffmpeg_timeout):
            return
        LOG.warning("缩放不可用（缺 PIL/ffmpeg），保留原始分辨率 tier=%s", tier)
        os.replace(raw_path, out_path)


def _host_port(url: str) -> Tuple[str, int]:
    if not url:
        return "", 0
    try:
        parts = urlsplit(url)
    except ValueError:
        return "", 0
    port = parts.port or 0
    if not port and parts.scheme == "https":
        port = 443
    return parts.hostname or "", port


def _safe_unlink(path: str) -> None:
    try:
        os.unlink(path)
    except OSError:
        pass