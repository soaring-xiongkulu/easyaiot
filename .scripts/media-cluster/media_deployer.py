#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""媒体栈声明式部署器（主路径：直接调用 docker API/CLI）。

设计要点：
1. 主路径不依赖 docker compose 插件：用 `docker create/start/rm` 完成幂等部署；
2. compose 仅作可选后端：探测到插件且显式指定 --backend compose 时才走 compose；
3. 容器打 compose 语义标签（com.docker.compose.project/service），便于 `docker ps` 阅读与将来切换；
4. 幂等：配置签名（image/env/volumes/command/...）一致且健康则跳过；
5. 失败回滚：新容器健康检查不通过时恢复旧容器；
6. 状态落盘：${MEDIA_RECORDING_ROOT}/.state/media-stack-state.json，供平台巡检。

用法：
  python3 media_deployer.py status            # 查看现状（含 compose 可用性探测）
  python3 media_deployer.py apply             # 幂等应用（默认 docker 后端）
  python3 media_deployer.py apply --dry-run   # 只输出差异
  python3 media_deployer.py apply --service edge      # 只部署指定服务（如控制面按需回源边缘）
  python3 media_deployer.py apply --backend compose   # 兼容层：走 compose
  python3 media_deployer.py verify            # 只做健康自检
  python3 media_deployer.py stop              # 停止媒体栈（--service srs 只停单个）

服务开关（profile 中 services[].requires）：
  未满足依赖的服务会被跳过，因此同一份 profile 既能用于盒子（srs/zlm），
  也能用于控制面（edge，需要 MEDIA_EDGE_ORIGIN）。
站点参数可写入本目录 media-cluster.env（KEY=VALUE），部署器启动时自动加载。

退出码：0 成功；1 失败；3 dry-run 且存在差异。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DEF_PROFILE = os.path.join(HERE, "media-profile.json")
ENV_FILE = os.path.join(HERE, "media-cluster.env")
SIG_LABEL = "ai.easyaiot.media.sig"
PROJECT_LABEL = "com.docker.compose.project"
SERVICE_LABEL = "com.docker.compose.service"
VAR_RE = re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}")


def log(level, msg):
    print("[%s] %s" % (level, msg))
    sys.stdout.flush()


def sh(cmd):
    try:
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    except OSError as exc:
        # 命令不存在（如未安装 compose 插件）属于预期分支，返回 127 而不是抛异常
        return 127, "command not found: %s (%s)" % (cmd[0], exc.strerror or exc)
    out, _ = p.communicate()
    return p.returncode, (out or b"").decode("utf-8", "replace").strip()


def expand(value, env):
    if isinstance(value, str):
        def _sub(m):
            return env.get(m.group(1), "")
        out = VAR_RE.sub(_sub, value)
        return out
    if isinstance(value, list):
        return [expand(v, env) for v in value]
    if isinstance(value, dict):
        return dict((k, expand(v, env)) for k, v in value.items())
    return value


def _discover_node_id(project):
    """按既有媒体容器名反推节点前缀，避免平台用数字 ID 触发时新建同名不同前缀的重复容器。"""
    rc, out = sh(["docker", "ps", "-a", "--filter",
                  "label=%s=%s" % (PROJECT_LABEL, project), "--format", "{{.Names}}"])
    if rc != 0:
        return ""
    for name in (out or "").splitlines():
        name = name.strip()
        if name.endswith("-srs"):
            return name[:-4]
        if name.endswith("-zlm"):
            return name[:-4]
    return ""


def build_env(profile):
    env = dict(os.environ)
    # 站点参数文件：低于显式环境变量、高于 profile 默认值
    site_env = load_env_file(ENV_FILE)
    for k, v in site_env.items():
        env.setdefault(k, v)
    if site_env:
        log("INFO", "已加载站点参数 %s（%d 项）" % (ENV_FILE, len(site_env)))
    # 容器名前缀优先级：显式 env > 既有容器反推 > profile 默认 > 主机名
    if not env.get("MEDIA_NODE_ID"):
        discovered = _discover_node_id(profile.get("project", "easyaiot-media"))
        if discovered:
            env["MEDIA_NODE_ID"] = discovered
            log("INFO", "复用既有容器前缀 MEDIA_NODE_ID=%s" % discovered)
    for k, v in (profile.get("defaults") or {}).items():
        env.setdefault(k, v)
    env.setdefault("MEDIA_CLUSTER_ROOT", HERE)
    env.setdefault("MEDIA_RECORDING_ROOT", profile.get("data_root_default", "/mnt/easyaiot-media"))
    if not env.get("MEDIA_NODE_ID"):
        rc, host = sh(["hostname"])
        env["MEDIA_NODE_ID"] = host if rc == 0 and host else "media-node"
    for k in list(env.keys()):
        if k == "MEDIA_CLUSTER_ROOT" and env[k] == ".":
            env[k] = HERE
    return env


def load_env_file(path):
    """加载站点参数文件（KEY=VALUE，支持 # 注释），不覆盖已有环境变量。"""
    if not path or not os.path.isfile(path):
        return {}
    loaded = {}
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            key = key.strip()
            val = val.split(" #", 1)[0].strip().strip('"').strip("'")
            if key:
                loaded[key] = val
    return loaded


def required_rendered_configs(svc):
    """服务依赖的已渲染配置（docker.conf / config.ini），由 install_media_stack.sh 产物提供。"""
    return [
        v["host"] for v in (svc.get("volumes") or [])
        if os.path.basename(v.get("host", "")) in ("docker.conf", "config.ini")
    ]


def service_enabled(svc, env):
    """services[].requires 声明的变量都必须有值，否则该服务不参与本次部署。"""
    missing = [k for k in (svc.get("requires") or []) if not str(env.get(k) or "").strip()]
    return (not missing), missing


def render_templates(svc, env, write=False, dry_run=False):
    """渲染 services[].templates（模板 -> 目标文件），返回渲染内容摘要用于签名。

    模板中的 ${VAR} 与 profile 其余字段使用同一套变量展开规则；
    摘要参与服务签名，因此只改模板内容也会触发容器重建。
    """
    parts = []
    for tpl in svc.get("templates") or []:
        src = expand(tpl.get("source", ""), env)
        dst = expand(tpl.get("target", ""), env)
        try:
            with open(src, "r", encoding="utf-8") as f:
                body = expand(f.read(), env)
        except OSError as exc:
            log("FAIL", "读取配置模板失败 %s: %s" % (src, exc))
            return None
        digest = hashlib.sha256(body.encode("utf-8")).hexdigest()[:16]
        parts.append("%s=%s" % (os.path.basename(dst), digest))
        if write and not dry_run:
            try:
                current = ""
                if os.path.isfile(dst):
                    with open(dst, "r", encoding="utf-8") as f:
                        current = f.read()
                if current != body:
                    os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
                    with open(dst, "w", encoding="utf-8") as f:
                        f.write(body)
                    log("OK", "已渲染配置 %s" % dst)
            except OSError as exc:
                log("FAIL", "写入配置失败 %s: %s" % (dst, exc))
                return None
    return ",".join(parts)


def compose_available():
    rc, out = sh(["docker", "compose", "version"])
    if rc == 0:
        return True, out.splitlines()[0] if out else "docker compose"
    rc2, out2 = sh(["docker-compose", "version"])
    if rc2 == 0:
        return True, out2.splitlines()[0] if out2 else "docker-compose"
    return False, ""


def service_signature(svc, extra=""):
    body = {
        "image": svc.get("image"),
        "network": svc.get("network", "host"),
        "restart": svc.get("restart", "always"),
        "workdir": svc.get("workdir", ""),
        "env": svc.get("env", {}),
        "command": svc.get("command", []),
        "volumes": svc.get("volumes", []),
    }
    # 仅在存在模板产物时参与签名，避免给既有 srs/zlm 造成签名漂移
    if extra:
        body["rendered"] = extra
    if svc.get("log"):
        body["log"] = svc.get("log")
    raw = json.dumps(body, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()[:16]


def inspect(container):
    rc, out = sh(["docker", "inspect", container])
    if rc != 0:
        return None
    try:
        data = json.loads(out)[0]
    except Exception:
        return None
    labels = (data.get("Config") or {}).get("Labels") or {}
    state = data.get("State") or {}
    return {
        "name": data.get("Name", "").lstrip("/"),
        "image": (data.get("Config") or {}).get("Image", ""),
        "status": state.get("Status", ""),
        "running": bool(state.get("Running")),
        "sig": labels.get(SIG_LABEL, ""),
        "project": labels.get(PROJECT_LABEL, ""),
        "service": labels.get(SERVICE_LABEL, ""),
    }


def tcp_ok(port, timeout=3):
    for host in ("127.0.0.1",):
        try:
            s = socket.create_connection((host, int(port)), timeout=timeout)
            s.close()
            return True
        except Exception:
            continue
    return False


def http_ok(url, timeout=5):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "easyaiot-media-deployer"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            r.read(256)
            return 200 <= r.status < 400
    except Exception:
        return False


def probe_service(svc):
    detail = []
    ok = True
    health = svc.get("health") or {}
    for port in health.get("tcp") or []:
        if tcp_ok(port):
            detail.append("tcp:%s ok" % port)
        else:
            ok = False
            detail.append("tcp:%s FAIL" % port)
    for url in health.get("http") or []:
        if http_ok(url):
            detail.append("http ok")
        else:
            ok = False
            detail.append("http FAIL %s" % url)
    return ok, "; ".join(detail) if detail else "no probe"


def wait_healthy(svc, timeout_sec=None):
    timeout = int(timeout_sec or (svc.get("health") or {}).get("timeout_sec") or 40)
    deadline = time.time() + timeout
    while time.time() < deadline:
        ok, _ = probe_service(svc)
        if ok:
            return True
        time.sleep(2)
    return False


def ensure_data_dirs(env, profile):
    root = env["MEDIA_RECORDING_ROOT"]
    created = []
    for sub in profile.get("data_dirs") or []:
        path = os.path.join(root, sub)
        if not os.path.isdir(path):
            os.makedirs(path, exist_ok=True)
            created.append(path)
    return root, created


def check_disk(root, min_gb):
    try:
        usage = shutil.disk_usage(root)
    except Exception as exc:
        return False, "无法读取磁盘信息: %s" % exc
    free_gb = usage.free / float(1024 ** 3)
    return free_gb >= float(min_gb), "剩余 %.1fG（阈值 %sG）" % (free_gb, min_gb)


def state_path(env):
    return os.path.join(env["MEDIA_RECORDING_ROOT"], ".state", "media-stack-state.json")


def write_state(env, payload):
    path = state_path(env)
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        return path
    except Exception as exc:
        log("WARN", "状态落盘失败: %s" % exc)
        return ""


def create_container(svc, svc_sig, project, env):
    name = svc["container"]
    cmd = ["docker", "create", "--name", name,
           "--label", "%s=%s" % (PROJECT_LABEL, project),
           "--label", "%s=%s" % (SERVICE_LABEL, svc["name"]),
           "--label", "%s=%s" % (SIG_LABEL, svc_sig),
           "--network", svc.get("network", "host"),
           "--restart", svc.get("restart", "always")]
    for k, v in (svc.get("log") or {}).items():
        cmd += ["--log-opt", "%s=%s" % (k, v)]
    for k, v in (svc.get("env") or {}).items():
        cmd += ["-e", "%s=%s" % (k, v)]
    for vol in svc.get("volumes") or []:
        host = vol["host"]
        os.makedirs(host, exist_ok=True) if vol.get("mode", "rw").startswith("rw") else None
        cmd += ["-v", "%s:%s:%s" % (host, vol["container"], vol.get("mode", "rw"))]
    if svc.get("workdir"):
        cmd += ["-w", svc["workdir"]]
    cmd.append(svc["image"])
    cmd += svc.get("command") or []
    return sh(cmd)


def apply_docker(profile, env, dry_run, only=None):
    project = profile.get("project", "easyaiot-media")
    data_root, created = ensure_data_dirs(env, profile)
    if created:
        log("OK", "创建数据目录: %s" % ", ".join(created))
    disk_ok, disk_msg = check_disk(data_root, profile.get("min_free_gb", 5))
    if not disk_ok:
        log("FAIL", "磁盘余量不足 %s" % disk_msg)
        return 1
    log("OK", "磁盘检查 %s" % disk_msg)

    changed = 0
    failed = 0
    for svc in profile.get("services") or []:
        if only and svc["name"] not in only:
            continue
        enabled, missing = service_enabled(svc, env)
        if not enabled:
            log("SKIP", "%s 未启用（缺少 %s）" % (svc["name"], ",".join(missing)))
            continue
        name = svc["container"]
        rendered = render_templates(svc, env, write=True, dry_run=dry_run)
        if rendered is None:
            failed += 1
            continue
        sig = service_signature(svc, rendered)
        cur = inspect(name)
        if cur and cur["sig"] == sig and cur["running"]:
            ok, detail = probe_service(svc)
            if ok:
                log("SKIP", "%s 已是最新且健康（sig=%s）" % (name, sig))
                continue
            log("WARN", "%s 配置一致但探测未通过（%s），重建" % (name, detail))
        elif cur and cur["sig"] == sig and not cur["running"]:
            log("INFO", "%s 配置一致但未运行，直接启动" % name)
            if dry_run:
                changed += 1
                continue
            sh(["docker", "start", name])
            if wait_healthy(svc):
                log("OK", "%s 已启动且健康" % name)
                continue
            log("WARN", "%s 启动后不健康，转入重建" % name)

        diff_reason = "不存在" if not cur else ("缺失签名" if not cur["sig"] else "配置变更 sig %s -> %s" % (cur["sig"] or "-", sig))
        log("DIFF", "%s 需要重建（%s）" % (name, diff_reason))
        changed += 1
        if dry_run:
            continue

        backup = "%s.bak-%d" % (name, int(time.time()))
        if cur:
            sh(["docker", "stop", name])
            rc, out = sh(["docker", "rename", name, backup])
            if rc != 0:
                log("FAIL", "%s 旧容器重命名失败: %s" % (name, out))
                failed += 1
                continue
        rc, out = create_container(svc, sig, project, env)
        if rc != 0:
            log("FAIL", "%s 创建失败: %s" % (name, out))
            if cur:
                sh(["docker", "rename", backup, name])
                sh(["docker", "start", name])
                log("WARN", "%s 已回滚到旧容器" % name)
            failed += 1
            continue
        sh(["docker", "start", name])
        if wait_healthy(svc):
            log("OK", "%s 已重建并健康（sig=%s）" % (name, sig))
            if cur:
                sh(["docker", "rm", "-f", backup])
        else:
            ok, detail = probe_service(svc)
            log("FAIL", "%s 重建后健康检查未通过（%s）" % (name, detail))
            sh(["docker", "rm", "-f", name])
            if cur:
                sh(["docker", "rename", backup, name])
                sh(["docker", "start", name])
                log("WARN", "%s 已回滚到旧容器" % name)
            failed += 1

    services_state = {}
    for svc in profile.get("services") or []:
        enabled, _ = service_enabled(svc, env)
        cur = inspect(svc["container"])
        services_state[svc["name"]] = {
            "container": svc["container"],
            "image": svc.get("image"),
            "enabled": enabled,
            "sig": service_signature(svc, render_templates(svc, env) or ""),
            "running": bool(cur and cur["running"]),
            "status": (cur or {}).get("status", "missing") if enabled else "disabled",
        }
    if not dry_run:
        path = write_state(env, {
            "applied_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "backend": "docker",
            "compose_available": compose_available()[0],
            "project": project,
            "services": services_state,
        })
        if path:
            log("OK", "状态已写入 %s" % path)

    if failed:
        return 1
    if dry_run and changed:
        return 3
    return 0


def apply_compose(profile, env, dry_run, only=None):
    compose_file = os.path.join(HERE, "docker-compose.media-node.yml")
    ok, ver = compose_available()
    if not ok:
        log("WARN", "未探测到 compose 插件，回退到 docker 后端")
        return apply_docker(profile, env, dry_run, only=only)
    if only:
        log("WARN", "compose 后端不支持 --service 过滤，将按整栈应用")
    log("OK", "使用 compose 后端（%s）" % ver)
    if not os.path.isfile(compose_file):
        log("FAIL", "缺少 compose 模板: %s" % compose_file)
        return 1
    missing = []
    for rel in ("conf/docker.conf", "conf/config.ini"):
        if not os.path.isfile(os.path.join(HERE, rel)):
            missing.append(rel)
    if missing:
        log("FAIL", "缺少已渲染配置 %s，请先执行 install_media_stack.sh 渲染模板" % ", ".join(missing))
        return 1
    if dry_run:
        log("DIFF", "compose 后端将执行 up -d（dry-run 不执行）")
        return 3
    cmd = ["docker", "compose", "-f", compose_file, "up", "-d", "--remove-orphans"]
    rc, out = sh(cmd)
    if rc != 0:
        log("FAIL", "compose up 失败: %s" % out)
        return 1
    log("OK", "compose up 完成")
    return 0


def cmd_status(profile, env):
    print("media-profile: %s" % DEF_PROFILE)
    print("project      : %s" % profile.get("project"))
    print("data root    : %s" % env["MEDIA_RECORDING_ROOT"])
    ok, ver = compose_available()
    print("compose 探测 : %s" % (("可用（%s）" % ver) if ok else "不可用（不影响主路径）"))
    print("backend      : %s" % ("docker（主路径）" if not ok else "docker（主路径，compose 可选）"))
    print("")
    print("%-22s %-12s %-10s %-18s %-8s" % ("container", "state", "sig", "service_sig", "match"))
    for svc in profile.get("services") or []:
        enabled, missing = service_enabled(svc, env)
        if not enabled:
            print("%-22s %-12s %s" % (svc["container"], "disabled", "缺少 %s" % ",".join(missing)))
            continue
        name = svc["container"]
        sig = service_signature(svc, render_templates(svc, env) or "")
        cur = inspect(name)
        state = (cur or {}).get("status", "missing")
        csig = (cur or {}).get("sig", "-") or "-"
        match = "yes" if cur and csig == sig else "no"
        print("%-22s %-12s %-10s %-18s %-8s" % (name, state, csig, sig, match))
    return 0


def cmd_verify(profile, env, only=None):
    failed = 0
    root, _ = ensure_data_dirs(env, profile)
    disk_ok, disk_msg = check_disk(root, profile.get("min_free_gb", 5))
    if disk_ok:
        log("OK", "磁盘 %s" % disk_msg)
    else:
        log("FAIL", "磁盘 %s" % disk_msg)
        failed += 1
    dvr = os.path.join(root, "playbacks")
    try:
        probe_file = os.path.join(dvr, ".write-probe")
        with open(probe_file, "w") as f:
            f.write("ok")
        os.remove(probe_file)
        log("OK", "录像目录可写 %s" % dvr)
    except Exception as exc:
        log("FAIL", "录像目录不可写 %s: %s" % (dvr, exc))
        failed += 1
    for svc in profile.get("services") or []:
        if only and svc["name"] not in only:
            continue
        enabled, _ = service_enabled(svc, env)
        if not enabled:
            continue
        missing_conf = [h for h in required_rendered_configs(svc) if not os.path.isfile(h)]
        if missing_conf:
            log("SKIP", "%s 未在本机渲染配置（%s），跳过自检" % (svc["container"], missing_conf[0]))
            continue
        cur = inspect(svc["container"])
        if not cur or not cur["running"]:
            log("FAIL", "%s 未运行" % svc["container"])
            failed += 1
            continue
        ok, detail = probe_service(svc)
        if ok:
            log("OK", "%s %s" % (svc["container"], detail))
        else:
            log("FAIL", "%s %s" % (svc["container"], detail))
            failed += 1
    return 1 if failed else 0


def cmd_stop(profile, env, only=None, dry_run=False):
    failed = 0
    for svc in profile.get("services") or []:
        name = svc["container"]
        if only and svc["name"] not in only:
            continue
        cur = inspect(name)
        if not cur:
            log("SKIP", "%s 不存在" % name)
            continue
        if dry_run:
            log("DIFF", "将停止 %s" % name)
            continue
        rc, out = sh(["docker", "stop", name])
        if rc == 0:
            log("OK", "%s 已停止" % name)
        else:
            log("FAIL", "%s 停止失败: %s" % (name, out))
            failed += 1
    if not dry_run:
        services_state = {}
        for svc in profile.get("services") or []:
            cur = inspect(svc["container"])
            services_state[svc["name"]] = {
                "container": svc["container"],
                "image": svc.get("image"),
                "sig": service_signature(svc),
                "running": bool(cur and cur["running"]),
                "status": (cur or {}).get("status", "missing"),
            }
        path = write_state(env, {
            "applied_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "backend": "docker",
            "mode": "stop",
            "project": profile.get("project", "easyaiot-media"),
            "services": services_state,
        })
        if path:
            log("OK", "状态已写入 %s" % path)
    return 1 if failed else 0


def main(argv):
    ap = argparse.ArgumentParser(description="EasyAIoT 边缘媒体栈声明式部署器")
    ap.add_argument("action", choices=["status", "apply", "verify", "stop"])
    ap.add_argument("--profile", default=DEF_PROFILE)
    ap.add_argument("--backend", default=None, choices=["auto", "docker", "compose"])
    ap.add_argument("--service", action="append", default=[],
                    help="只处理指定服务（apply/stop 均支持，可重复；如 srs/zlm/edge）")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    if not os.path.isfile(args.profile):
        log("FAIL", "找不到 profile: %s" % args.profile)
        return 1
    with open(args.profile, "r", encoding="utf-8") as f:
        raw = json.load(f)

    env = build_env(raw)
    profile = expand(raw, env)
    for svc in profile.get("services") or []:
        if args.service and svc["name"] not in args.service:
            continue
        enabled, _ = service_enabled(svc, env)
        if not enabled:
            continue
        vol_hosts = [v["host"] for v in svc.get("volumes") or []]
        for host in vol_hosts:
            # 只校验渲染产物（docker.conf / config.ini），数据目录由部署器自动创建
            if os.path.basename(host) in ("docker.conf", "config.ini"):
                if not os.path.isfile(host):
                    if args.action in ("status", "verify"):
                        log("WARN", "%s 缺少已渲染配置 %s（本机可能不部署该服务）" % (svc["name"], host))
                        continue
                    log("FAIL", "缺少已渲染配置 %s，请先执行 install_media_stack.sh 渲染模板" % host)
                    return 1

    backend = args.backend or profile.get("backend") or "auto"
    if args.action == "status":
        return cmd_status(profile, env)
    if args.action == "verify":
        return cmd_verify(profile, env, only=args.service or None)
    if args.action == "stop":
        return cmd_stop(profile, env, only=args.service or None, dry_run=args.dry_run)
    if backend == "compose":
        return apply_compose(profile, env, args.dry_run, only=args.service or None)
    return apply_docker(profile, env, args.dry_run, only=args.service or None)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))