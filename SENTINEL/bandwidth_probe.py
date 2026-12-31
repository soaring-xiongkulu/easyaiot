"""端侧带宽指标采集（V1）：容量 / 实际发送 / 应用层整形额度 / 补传积压。

全部只读、无特权依赖，任一项取不到就返回 None，绝不影响心跳主链路：

- 容量：`/etc/easyaiot/uplink-shaper.env` 的 `UPLINK_TOTAL`（= tc root rate）与 `UPLINK_DEV`
- 实际发送：`/sys/class/net/<dev>/statistics/tx_bytes` 差分（模块内缓存上一次样本）
- 应用层额度：RUNTIME capture-agent 定时落盘的 `state/status.json`（tier / available / pool / P2 均值 / P3 速率）
- 补传积压：上述 status.json 的 `queued_bytes`（spool 未上传字节）

字段语义见 docs/开发规范/端侧限流技术实现-专题文档.md。
"""
from __future__ import annotations

import json
import os
import time
from typing import Any, Dict, Optional

DEFAULT_ENV_FILE = '/etc/easyaiot/uplink-shaper.env'
DEFAULT_STATUS_FILE = '/var/lib/easyaiot/snap-capture/state/status.json'
DEFAULT_SYS_NET = '/sys/class/net'

_TX_CACHE: Dict[str, Any] = {'dev': '', 'bytes': -1, 'ts': 0.0}


def _paths() -> tuple:
    return (
        os.environ.get('UPLINK_ENV_FILE') or DEFAULT_ENV_FILE,
        os.environ.get('CAPTURE_STATUS_FILE') or DEFAULT_STATUS_FILE,
        os.environ.get('SYS_CLASS_NET') or DEFAULT_SYS_NET,
    )


def _read_env(path: str) -> Dict[str, str]:
    values: Dict[str, str] = {}
    try:
        with open(path, 'r', encoding='utf-8') as handle:
            for line in handle:
                line = line.strip()
                if not line or line.startswith('#') or '=' not in line:
                    continue
                key, _, value = line.partition('=')
                values[key.strip()] = value.strip().strip('"').strip("'")
    except OSError:
        return {}
    return values


def _parse_kbit(raw: Optional[str]) -> Optional[int]:
    """'12300kbit' / '12300' / '12.3mbit' → kbps 整数。"""
    if not raw:
        return None
    text = str(raw).strip().lower()
    scale = 1.0
    for suffix, factor in (('gbit', 1e6), ('mbit', 1e3), ('kbit', 1.0), ('k', 1.0), ('bit', 1e-3)):
        if text.endswith(suffix):
            text = text[: -len(suffix)].strip()
            scale = factor
            break
    try:
        return int(round(float(text) * scale))
    except (TypeError, ValueError):
        return None


def _read_json(path: str) -> Dict[str, Any]:
    try:
        with open(path, 'r', encoding='utf-8') as handle:
            data = json.load(handle)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _default_dev(sys_net: str) -> str:
    try:
        with open('/proc/net/route', 'r', encoding='utf-8') as handle:
            for line in handle.readlines()[1:]:
                fields = line.split()
                if len(fields) > 2 and fields[1] == '00000000':
                    return fields[0]
    except OSError:
        pass
    return ''


def _tx_kbps(dev: str, sys_net: str) -> Optional[int]:
    """tx_bytes 差分换算 kbps；首次调用或计数器回退（重启）返回 None。"""
    if not dev:
        return None
    counter = os.path.join(sys_net, dev, 'statistics', 'tx_bytes')
    try:
        with open(counter, 'r', encoding='utf-8') as handle:
            total = int(handle.read().strip())
    except (OSError, ValueError):
        return None
    now = time.time()
    previous = dict(_TX_CACHE)  # 必须先拷贝：下面 update 会就地改同一对象
    _TX_CACHE.update({'dev': dev, 'bytes': total, 'ts': now})
    if previous['dev'] != dev or previous['bytes'] < 0 or previous['ts'] <= 0.0:
        return None
    elapsed = max(0.001, now - previous['ts'])
    delta = total - previous['bytes']
    if delta < 0:  # 计数器被重置（重启网卡）：丢弃该样本
        return None
    return int(round(delta * 8.0 / 1000.0 / elapsed))


def _int_or_none(value: Any) -> Optional[int]:
    try:
        if value is None:
            return None
        return int(value)
    except (TypeError, ValueError):
        return None


def collect_bandwidth() -> Dict[str, Any]:
    env_file, status_file, sys_net = _paths()
    env_values = _read_env(env_file)
    dev = env_values.get('UPLINK_DEV') or _default_dev(sys_net)
    status = _read_json(status_file)
    bandwidth = status.get('bandwidth') if isinstance(status.get('bandwidth'), dict) else {}

    uplink_total = _parse_kbit(env_values.get('UPLINK_TOTAL'))

    return {
        # 容量（tc root rate，= 实测瓶颈 × 0.85~0.9）
        'uplinkTotalKbps': uplink_total,
        'uplinkDev': dev or None,
        # 实际发送（eth0 tx_bytes 差分，含所有业务）
        'txKbps': _tx_kbps(dev, sys_net),
        # 应用层整形额度（来自 RUNTIME capture-agent 的 status.json）
        'availableKbps': _int_or_none(bandwidth.get('available_kbps')),
        'tier': _int_or_none(bandwidth.get('tier')),
        'tierName': bandwidth.get('tier_name'),
        'poolKbps': _int_or_none(bandwidth.get('pool_kbps')),
        'p2MeanKbps': _int_or_none(bandwidth.get('snapshot_mean_kbps')),
        'p3RateKbps': _int_or_none(bandwidth.get('backfill_kbps')),
        'congested': bandwidth.get('congested'),
        'backfillAllowed': bandwidth.get('backfill_allowed'),
        # 补传积压（spool 未上传字节）
        'backfillBytes': _int_or_none(status.get('queued_bytes')),
        'updatedAt': int(time.time()),
    }


if __name__ == '__main__':
    print(json.dumps(collect_bandwidth(), ensure_ascii=False, indent=2))
