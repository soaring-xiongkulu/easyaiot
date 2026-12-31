#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""端侧算法管线统一入口（方案 B）。

职责边界（不重写推理）：
  1. 读取外置的 pipeline.json（或由 multi.conf 兼容转换而来）；
  2. 按描述渲染出既有二进制所需的 multi.conf，保持与旧管线二进制契约不变；
  3. 管理取流进程（gst 管道）与 FIFO；
  4. 监督推理进程，异常退出按退避重启；
  5. 按 sinks 转发事件（stdout 直通 / http / platform-event）。

设计原则：配置外置（不再硬编码源地址）、生命周期统一（由平台任务拉起）、
后端可选（deepstream / acl-ascend / bmrt / rknn 通过 runtime.bin 指定）。

用法：
  python3 run_pipeline.py --config pipeline.json --dry-run
  python3 run_pipeline.py --config pipeline.json
  python3 run_pipeline.py --from-multi-conf /opt/easyaiot/GPU-PIPELINE/multi.conf \
      --url hk76=rtsp://... --dry-run

输入形态（inputs[].type）：
  rtsp/usb  常驻取流，runtime.mode 缺省 live（推理进程异常退出按退避重启）；
  image     由 filesrc 读单图写入 FIFO，通常配合 runtime.mode=offline（跑完即退出）。
  仅降频不改类型：保持 rtsp，调大 inputs[].infer_every（如 25fps、infer_every=5 ≈ 5fps 推理）。
"""
from __future__ import annotations

import argparse
import json
import os
import shlex
import shutil
import signal
import subprocess
import sys
import threading
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

STOP = {"flag": False}
# 当前推理后端子进程（心跳判定控制面失联 / 平台要求停止时需要主动结束它）
BACKEND = {"proc": None}

# 平台心跳（由平台下发 URL；standalone 运行不配置即不上报）
HEARTBEAT = {
    "url": "",
    "task_id": "",
    "node_id": "",
    "mode": "live",
    "interval": 10,
    "failures": 6,
    "fail_streak": 0,
}

# 取流模板是 GStreamer 管道文本；首 token 不是可执行文件时自动补 gst-launch-1.0
GST_LAUNCH = os.environ.get("GST_LAUNCH_BIN", "gst-launch-1.0")

# 帧格式必须与既有推理二进制契约一致（对齐旧 run_multi.sh：NV12）
IMAGE_GST = (
    "filesrc location={path} ! jpegparse ! nvv4l2decoder mjpeg=1 ! nvvidconv ! "
    "video/x-raw,format=NV12,width={width},height={height} ! "
    "filesink location={fifo}"
)


def log(level, msg):
    print("[%s] %s" % (level, msg))
    sys.stdout.flush()


def on_signal(signum, frame):
    STOP["flag"] = True
    log("INFO", "收到信号 %s，准备退出" % signum)
    terminate_backend()


def terminate_backend():
    """结束推理后端子进程（幂等）。"""
    proc = BACKEND.get("proc")
    if proc is not None and proc.poll() is None:
        try:
            proc.terminate()
            log("INFO", "已请求结束推理后端 pid=%s" % proc.pid)
        except Exception:
            pass


def load_doc(args):
    if args.from_multi_conf:
        from multi_conf_to_pipeline import convert, DEFAULT_BIN
        urls = {}
        for item in args.url or []:
            k, v = item.split("=", 1)
            urls[k.strip()] = v.strip()
        doc, warnings = convert(args.from_multi_conf, urls, args.node_id or "",
                                args.bin or DEFAULT_BIN, args.run_dir or "/run/easyaiot",
                                mode=args.mode or "live")
        for w in warnings:
            log("WARN", w)
        return doc
    with open(args.config, "r", encoding="utf-8") as f:
        return json.load(f)


INPUT_TYPES = ("rtsp", "usb", "image")
MODES = ("live", "offline")


def runtime_mode(doc):
    return str((doc.get("runtime") or {}).get("mode") or "live").strip().lower()


def validate(doc):
    problems = []
    names = []
    rt = doc.get("runtime") or {}
    mode = runtime_mode(doc)
    if mode not in MODES:
        problems.append("runtime.mode 非法（仅 live|offline）: %s" % mode)
    for item in doc.get("inputs") or []:
        name = item.get("name")
        if not name:
            problems.append("input 缺少 name")
        if not item.get("fifo"):
            problems.append("input %s 缺少 fifo" % name)
        kind = str(item.get("type") or "rtsp").strip().lower()
        if kind not in INPUT_TYPES:
            problems.append("input %s 的 type 非法（仅 %s）: %s" % (name, "|".join(INPUT_TYPES), kind))
        if kind == "image" and not (item.get("path") or item.get("url")):
            problems.append("image 输入 %s 缺少 path" % name)
        names.append(name)
    if len(set(names)) != len(names):
        problems.append("input name 重复")
    for m in doc.get("models") or []:
        if m.get("input") not in names:
            problems.append("model 引用了不存在的 input: %s" % m.get("input"))
        if not m.get("engine"):
            problems.append("model(%s) 缺少 engine" % m.get("input"))
    if not rt.get("bin"):
        problems.append("runtime.bin 未配置")
    if not rt.get("run_dir"):
        problems.append("runtime.run_dir 未配置")
    return problems


def render_multi_conf(doc):
    lines = ["# 由 run_pipeline.py 从 pipeline 描述生成，请勿手工修改"]
    for item in doc.get("inputs") or []:
        publish = (item.get("publish") or {}).get("url") or "-"
        lines.append("stream %s %s %s %s %s %s %s" % (
            item["name"], item.get("width", 704), item.get("height", 576),
            item.get("fps", 25), item.get("infer_every", 3), item["fifo"], publish))
    for m in doc.get("models") or []:
        lines.append("model %s %s:%s:%s:%s:%s" % (
            m["input"], m.get("engine", ""), m.get("labels", ""),
            m.get("conf", 0.35), m.get("nms", 0.45), ",".join(m.get("tags") or [])))
    return "\n".join(lines) + "\n"


def _as_command(pipeline):
    """把模板文本转成可执行命令：首 token 不是可执行文件时视为 GStreamer 管道，自动补 gst-launch。"""
    tokens = shlex.split(pipeline)
    if not tokens:
        return []
    first = tokens[0]
    if "/" in first or shutil.which(first):
        return tokens
    return [GST_LAUNCH] + tokens


def source_cmd(item):
    template = item.get("gst") or ""
    kind = (item.get("type") or "rtsp").lower()
    if kind == "image":
        path = item.get("path") or item.get("url") or ""
        if not path:
            return None
        cmd = (template or IMAGE_GST).format(
            path=path, url=path, width=item.get("width", 1280),
            height=item.get("height", 720), fifo=item["fifo"])
        return _as_command(cmd)
    if not template:
        return None
    if not item.get("url"):
        return None
    cmd = template.format(url=item["url"], width=item.get("width", 704),
                          height=item.get("height", 576), fifo=item["fifo"])
    return _as_command(cmd)


def ensure_runtime(doc):
    rt = doc.get("runtime") or {}
    run_dir = rt.get("run_dir") or "/run/easyaiot"
    os.makedirs(run_dir, exist_ok=True)
    for item in doc.get("inputs") or []:
        fifo = item.get("fifo")
        if fifo and os.path.lexists(fifo) and not os.path.exists(fifo):
            os.unlink(fifo)
        if fifo and not os.path.exists(fifo):
            os.mkfifo(fifo)
    conf_out = rt.get("conf_out") or os.path.join(run_dir, "pipeline.multi.conf")
    with open(conf_out, "w", encoding="utf-8") as f:
        f.write(render_multi_conf(doc))
    return run_dir, conf_out


def start_sources(doc):
    procs = []
    for item in doc.get("inputs") or []:
        cmd = source_cmd(item)
        if not cmd:
            log("INFO", "输入 %s 无取流地址，视为外部写入 FIFO" % item.get("name"))
            continue
        log("OK", "启动取流 %s: %s" % (item.get("name"), " ".join(cmd)))
        procs.append((item.get("name"), subprocess.Popen(cmd)))
    return procs


def stop_all(procs):
    for name, p in procs:
        if p.poll() is None:
            p.terminate()
    for name, p in procs:
        try:
            p.wait(timeout=5)
        except Exception:
            p.kill()
            log("WARN", "强制结束 %s" % name)


def post_event(sink, payload):
    url = sink.get("url")
    if not url:
        return
    headers = {"Content-Type": "application/json"}
    if sink.get("token"):
        headers["Authorization"] = "Bearer %s" % sink["token"]
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            r.read(64)
    except Exception as exc:
        log("WARN", "事件转发失败(%s): %s" % (url, exc))


def report_heartbeat(status, **extra):
    """上报一次心跳，返回 (ok, stop_requested)。未配置心跳地址时视为不需要上报。"""
    url = HEARTBEAT["url"]
    if not url:
        return (True, False)
    payload = {
        "taskId": HEARTBEAT["task_id"],
        "nodeId": HEARTBEAT["node_id"],
        "pid": os.getpid(),
        "mode": HEARTBEAT["mode"],
        "status": status,
    }
    payload.update(extra)
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(url, data=data,
                                 headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            body = resp.read(4096).decode("utf-8", "replace")
    except Exception as exc:
        log("WARN", "心跳上报失败(%s): %s" % (status, exc))
        return (False, False)
    try:
        parsed = json.loads(body)
    except Exception:
        return (True, False)
    return (True, bool((parsed.get("data") or {}).get("stop")))


def heartbeat_worker():
    """常驻模式心跳：连续失败达阈值或平台要求停止时收尾退出，避免孤儿进程。"""
    log("INFO", "心跳线程启动 url=%s interval=%ss" % (HEARTBEAT["url"], HEARTBEAT["interval"]))
    while not STOP["flag"]:
        ok, stop_requested = report_heartbeat("running")
        if ok:
            HEARTBEAT["fail_streak"] = 0
        else:
            HEARTBEAT["fail_streak"] += 1
            if HEARTBEAT["fail_streak"] >= HEARTBEAT["failures"]:
                log("FAIL", "连续 %d 次心跳失败，平台不可达，管线退出" % HEARTBEAT["fail_streak"])
                STOP["flag"] = True
                terminate_backend()
                return
        if stop_requested:
            log("INFO", "平台要求停止管线")
            STOP["flag"] = True
            terminate_backend()
            return
        for _ in range(max(1, HEARTBEAT["interval"])):
            if STOP["flag"]:
                return
            time.sleep(1)


def is_native_image(doc):
    """offline + 单张图片：走后端原生 --image-file，无需 FIFO/取流进程。"""
    rt = doc.get("runtime") or {}
    inputs = doc.get("inputs") or []
    if str(rt.get("mode") or "live").strip().lower() != "offline" or len(inputs) != 1:
        return False
    item = inputs[0]
    return (str(item.get("type") or "rtsp").strip().lower() == "image"
            and bool(item.get("path") or item.get("url")))


def native_image_cmd(doc):
    item = doc["inputs"][0]
    rt = doc.get("runtime") or {}
    cmd = [rt["bin"],
           "--width", str(item.get("width", 1280)),
           "--height", str(item.get("height", 720)),
           "--fps", str(item.get("fps") or rt.get("fps") or 25)]
    for m in doc.get("models") or []:
        if m.get("input") and m["input"] != item.get("name"):
            continue
        spec = "%s:%s:%s:%s" % (m.get("engine"), m.get("labels") or "",
                                m.get("conf", 0.35), m.get("nms", 0.45))
        tags = m.get("tags") or []
        if tags:
            spec += ":" + (tags[0] if isinstance(tags, list) else str(tags))
        cmd += ["--model", spec]
    cmd += ["--image-file", item.get("path") or item.get("url"), "--json-out", "--no-rtmp"]
    return cmd


def run_once(doc, conf_out):
    rt = doc.get("runtime") or {}
    cmd = native_image_cmd(doc) if is_native_image(doc) else [rt["bin"], "--streams", conf_out]
    sinks = doc.get("sinks") or [{"type": "stdout"}]
    remote_sinks = [s for s in sinks if s.get("type") in ("http", "platform-event")]
    pipe_stdout = bool(remote_sinks)
    log("OK", "启动推理后端: %s" % " ".join(cmd))
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE if pipe_stdout else None)
    BACKEND["proc"] = proc
    try:
        if pipe_stdout:
            for raw in iter(proc.stdout.readline, b""):
                line = raw.decode("utf-8", "replace").strip()
                if not line:
                    continue
                try:
                    payload = json.loads(line)
                except Exception:
                    log("WARN", "非 JSON 输出，已忽略: %s" % line[:120])
                    continue
                for sink in remote_sinks:
                    post_event(sink, payload)
            proc.wait()
        else:
            proc.wait()
    finally:
        BACKEND["proc"] = None
    return proc.returncode


def main(argv):
    ap = argparse.ArgumentParser(description="端侧算法管线统一入口")
    ap.add_argument("--config", default="", help="pipeline.json 路径")
    ap.add_argument("--from-multi-conf", default="", help="兼容模式：直接读旧 multi.conf")
    ap.add_argument("--url", action="append", default=[], help="兼容模式下的 name=rtsp://...")
    ap.add_argument("--node-id", default="")
    ap.add_argument("--mode", default=None, choices=["live", "offline"], help="覆盖 runtime.mode")
    ap.add_argument("--bin", default="")
    ap.add_argument("--run-dir", default="")
    ap.add_argument("--heartbeat-url", default=os.environ.get("GPU_PIPELINE_HEARTBEAT_URL", ""),
                    help="平台心跳地址（缺省读 GPU_PIPELINE_HEARTBEAT_URL，空表示不上报）")
    ap.add_argument("--task-id", default=os.environ.get("GPU_PIPELINE_TASK_ID", ""))
    ap.add_argument("--heartbeat-interval", type=int,
                    default=int(os.environ.get("GPU_PIPELINE_HEARTBEAT_INTERVAL", "10") or 10))
    ap.add_argument("--heartbeat-failures", type=int,
                    default=int(os.environ.get("GPU_PIPELINE_HEARTBEAT_FAILURES", "6") or 6))
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    if not args.config and not args.from_multi_conf:
        log("FAIL", "必须指定 --config 或 --from-multi-conf")
        return 1
    try:
        doc = load_doc(args)
    except Exception as exc:
        log("FAIL", "读取配置失败: %s" % exc)
        return 1

    rt = doc.get("runtime") or {}
    if args.bin:
        rt["bin"] = args.bin
    if args.run_dir:
        rt["run_dir"] = args.run_dir
        rt["conf_out"] = os.path.join(args.run_dir, "pipeline.multi.conf")
    if args.mode:
        rt["mode"] = args.mode
    rt["mode"] = str(rt.get("mode") or "live").strip().lower()
    doc["runtime"] = rt

    node = doc.get("node") or {}
    if not str(node.get("id") or "").strip():
        from multi_conf_to_pipeline import resolve_node_id
        node["id"] = resolve_node_id(args.node_id)
        log("WARN", "node.id 未配置，已回退为 %s（可用 --node-id 或 NODE_NAME 显式指定）" % node["id"])
    doc["node"] = node

    problems = validate(doc)
    if problems:
        for p in problems:
            log("FAIL", p)
        return 1

    if args.dry_run:
        print("== pipeline 概要 ==")
        print("node        : %s" % (doc.get("node") or {}).get("id"))
        print("mode        : %s" % runtime_mode(doc))
        print("backend bin : %s" % rt.get("bin"))
        print("run_dir     : %s" % rt.get("run_dir"))
        print("conf_out    : %s" % (rt.get("conf_out") or os.path.join(rt.get("run_dir", "/run/easyaiot"), "pipeline.multi.conf")))
        print("sinks       : %s" % json.dumps(doc.get("sinks") or []))
        for item in doc.get("inputs") or []:
            kind = str(item.get("type") or "rtsp").strip().lower()
            print("input %-8s type=%-5s url=%s fifo=%s publish=%s" % (
                item.get("name"), kind,
                item.get("path") or item.get("url") or "<external>", item.get("fifo"),
                (item.get("publish") or {}).get("url") or "-"))
            cmd = source_cmd(item)
            print("  source: %s" % (" ".join(cmd) if cmd else "<skip>"))
        for m in doc.get("models") or []:
            print("model %-8s %s conf=%s tags=%s" % (m.get("input"), m.get("engine"), m.get("conf"), ",".join(m.get("tags") or [])))
        print("== 将写入的 multi.conf ==")
        print(render_multi_conf(doc))
        if is_native_image(doc):
            print("== 后端命令（原生单图，不启取流） ==")
            print(" ".join(native_image_cmd(doc)))
        else:
            print("== 后端命令 ==")
            print("%s --streams %s" % (rt.get("bin"), rt.get("conf_out") or os.path.join(rt.get("run_dir", "/run/easyaiot"), "pipeline.multi.conf")))
        log("OK", "dry-run 完成（未启动任何进程）")
        return 0

    signal.signal(signal.SIGTERM, on_signal)
    signal.signal(signal.SIGINT, on_signal)

    mode = runtime_mode(doc)
    HEARTBEAT["url"] = (args.heartbeat_url or "").strip()
    HEARTBEAT["task_id"] = str(args.task_id or "").strip() or str((doc.get("node") or {}).get("id") or "")
    HEARTBEAT["node_id"] = str((doc.get("node") or {}).get("id") or "")
    HEARTBEAT["mode"] = mode
    HEARTBEAT["interval"] = max(2, int(args.heartbeat_interval))
    HEARTBEAT["failures"] = max(1, int(args.heartbeat_failures))

    run_dir, conf_out = ensure_runtime(doc)
    log("OK", "模式 %s，运行目录 %s，已渲染 %s" % (mode, run_dir, conf_out))
    if HEARTBEAT["url"]:
        log("INFO", "平台心跳地址 %s（task=%s node=%s）" % (
            HEARTBEAT["url"], HEARTBEAT["task_id"], HEARTBEAT["node_id"]))
    sources = [] if is_native_image(doc) else start_sources(doc)
    backoff = int(rt.get("restart_backoff_sec") or 5)
    rc = 0
    try:
        if mode == "offline":
            rc = run_once(doc, conf_out)
            log("INFO", "offline 模式推理结束(rc=%s)，不进入重启守护" % rc)
        else:
            if HEARTBEAT["url"]:
                threading.Thread(target=heartbeat_worker, daemon=True).start()
            while not STOP["flag"]:
                rc = run_once(doc, conf_out)
                if STOP["flag"]:
                    break
                log("WARN", "推理后端退出(rc=%s)，%ss 后重启" % (rc, backoff))
                time.sleep(backoff)
    finally:
        stop_all(sources)
        terminate_backend()
        log("INFO", "已停止取流进程")
        final_status = "stopped" if mode != "offline" else ("completed" if rc == 0 else "failed")
        report_heartbeat(final_status, exitCode=rc)
    return 0 if rc == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))