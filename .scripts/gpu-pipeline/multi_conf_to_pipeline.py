#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""multi.conf → pipeline.json 兼容转换器（方案 B 的迁移薄壳）。

旧自研管线用 multi.conf 描述路数与模型，取流地址却硬编码在 run_multi.sh 里；
本转换器把"路数/模型"转成统一的 pipeline 描述，取流地址通过 --url 显式注入，
从而把配置从脚本里彻底外置。

用法：
  python3 multi_conf_to_pipeline.py /opt/easyaiot/GPU-PIPELINE/multi.conf \
      --url hk76=rtsp://admin:pass@192.168.113.103:554/Streaming/Channels/102 \
      --node-id box-nano-170 -o /opt/easyaiot/GPU-PIPELINE/pipeline.json
"""
from __future__ import annotations

import argparse
import json
import os
import socket
import sys

DEFAULT_GST = (
    "rtspsrc location={url} protocols=tcp latency=100 ! rtph264depay ! h264parse ! "
    "nvv4l2decoder ! nvvidconv ! video/x-raw,format=NV12,width={width},height={height} ! "
    "filesink location={fifo}"
)

DEFAULT_BIN = "/opt/easyaiot/GPU-PIPELINE/build/gpu_pipeline.multi"


def resolve_node_id(explicit=""):
    """节点标识回退链：显式入参 > NODE_NAME/NODE_ID/EASYAIOT_NODE_NAME > 主机名。

    禁止留空：node.id 为空会让平台侧无法归属事件，兼容转换必须落一个确定值。
    """
    value = (explicit or "").strip()
    if value:
        return value
    for key in ("NODE_NAME", "NODE_ID", "EASYAIOT_NODE_NAME"):
        env_value = (os.environ.get(key) or "").strip()
        if env_value:
            return env_value
    return socket.gethostname().strip() or "unknown-node"


def parse_multi_conf(path):
    """解析 multi.conf，返回 (inputs, models, warnings)。"""
    inputs = []
    models = []
    warnings = []
    with open(path, "r", encoding="utf-8") as f:
        for idx, raw in enumerate(f, start=1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            kind = parts[0]
            if kind == "stream":
                if len(parts) < 7:
                    warnings.append("第 %d 行 stream 字段不足，已跳过: %s" % (idx, line))
                    continue
                name, w, h, fps, every, fifo = parts[1:7]
                publish = parts[7] if len(parts) > 7 else "-"
                mode = "rtmp" if publish and publish != "-" else "none"
                inputs.append({
                    "name": name,
                    "url": "",
                    "width": int(w),
                    "height": int(h),
                    "fps": int(fps),
                    "infer_every": int(every),
                    "fifo": fifo,
                    "gst": DEFAULT_GST,
                    "publish": {"mode": mode, "url": "" if mode == "none" else publish},
                })
            elif kind == "model":
                if len(parts) < 3:
                    warnings.append("第 %d 行 model 字段不足，已跳过: %s" % (idx, line))
                    continue
                bits = parts[2].split(":")
                models.append({
                    "input": parts[1],
                    "engine": bits[0],
                    "labels": bits[1] if len(bits) > 1 else "",
                    "conf": float(bits[2]) if len(bits) > 2 and bits[2] else 0.35,
                    "nms": float(bits[3]) if len(bits) > 3 and bits[3] else 0.45,
                    "tags": bits[4].split(",") if len(bits) > 4 and bits[4] else [],
                })
            else:
                warnings.append("第 %d 行未知指令 %s，已忽略" % (idx, kind))
    return inputs, models, warnings


def build_doc(inputs, models, node_id="", backend="deepstream", bin_path="", run_dir="/run/easyaiot",
              conf_out="", sinks=None, legacy=None, mode="live"):
    return {
        "version": 1,
        "node": {"id": resolve_node_id(node_id), "backend": backend},
        "runtime": {
            "mode": mode,
            "bin": bin_path,
            "run_dir": run_dir,
            "conf_out": conf_out or os.path.join(run_dir, "pipeline.multi.conf"),
            "restart_backoff_sec": 5,
        },
        "inputs": inputs,
        "models": models,
        "sinks": sinks or [{"type": "stdout", "events": "jsonl"}],
        "legacy": legacy or {},
    }


def convert(conf_path, urls=None, node_id="", bin_path="", run_dir="/run/easyaiot", conf_out="",
            mode="live"):
    inputs, models, warnings = parse_multi_conf(conf_path)
    urls = urls or {}
    for item in inputs:
        if item["name"] in urls:
            item["url"] = urls[item["name"]]
        elif not item["url"]:
            warnings.append("输入 %s 未提供取流地址（--url %s=rtsp://...），运行时会跳过取流" % (item["name"], item["name"]))
    names = set(i["name"] for i in inputs)
    for m in models:
        if m["input"] not in names:
            warnings.append("模型引用了不存在的输入 %s" % m["input"])
    return build_doc(inputs, models, node_id=node_id, bin_path=bin_path, run_dir=run_dir,
                     conf_out=conf_out, legacy={"multi_conf": conf_path}, mode=mode), warnings


def main(argv):
    ap = argparse.ArgumentParser(description="multi.conf → pipeline.json")
    ap.add_argument("conf")
    ap.add_argument("-o", "--out", default="")
    ap.add_argument("--url", action="append", default=[], help="name=rtsp://...，可多次")
    ap.add_argument("--node-id", default="", help="缺省按 NODE_NAME/NODE_ID/主机名回退")
    ap.add_argument("--mode", default="live", choices=["live", "offline"], help="运行模式，写入 runtime.mode")
    ap.add_argument("--bin", default=DEFAULT_BIN)
    ap.add_argument("--run-dir", default="/run/easyaiot")
    ap.add_argument("--conf-out", default="")
    args = ap.parse_args(argv)

    urls = {}
    for item in args.url:
        if "=" not in item:
            print("[FAIL] --url 需要 name=url 格式: %s" % item, file=sys.stderr)
            return 1
        k, v = item.split("=", 1)
        urls[k.strip()] = v.strip()

    doc, warnings = convert(args.conf, urls, args.node_id, args.bin, args.run_dir, args.conf_out,
                            args.mode)
    for w in warnings:
        print("[WARN] %s" % w, file=sys.stderr)
    text = json.dumps(doc, ensure_ascii=False, indent=2)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(text + "\n")
        print("[OK] 已生成 %s（%d 路输入 / %d 个模型）" % (args.out, len(doc["inputs"]), len(doc["models"])))
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))