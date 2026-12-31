"""
RUNTIME (C++) 配置生成与二进制路径解析。

VIDEO 仍负责编排；本模块在 executor=cpp 时写出 ini 并供 Daemon / 远程 Agent 拉起 RUNTIME。
支持 realtime / snap / patrol（本机与集群节点）。

本地 IDEA / run.py 启动时：若本机尚无 RUNTIME 二进制，默认自动触发
`RUNTIME/install_linux.sh install`（与 export 包一致，可用 RUNTIME_AUTO_INSTALL=0 或
EASYAIOT_RUNTIME_SKIP=1 关闭）。容器内不自动编译（期望宿主机挂载）。
"""
from __future__ import annotations

import itertools
import json
import logging
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, FrozenSet, List, Optional, Tuple
from urllib.parse import parse_qs, urlencode, urlparse, urlunparse

from models import AlgorithmTask, Device, DeviceDetectionRegion
from app.utils.gb28181_source import (
    resolve_gb28181_alternate_pull_url,
    resolve_gb28181_source,
)
from app.utils.algorithm_task_identity import rewrite_task_stream_url
from app.utils.service_urls import resolve_video_service_base_url

logger = logging.getLogger(__name__)

_AUTO_BUILD_LOCK = threading.Lock()
_AUTO_BUILD_DONE = set()

RUNTIME_TARGET_AUTO = 'auto'
RUNTIME_TARGET_GENERIC = 'generic'
RUNTIME_TARGET_RK3568 = 'rk3568'
RUNTIME_TARGET_RK3576 = 'rk3576'
RUNTIME_TARGET_RK3588 = 'rk3588'
ROCKCHIP_RUNTIME_TARGETS = (RUNTIME_TARGET_RK3568, RUNTIME_TARGET_RK3576, RUNTIME_TARGET_RK3588)
RUNTIME_TARGET_BM1684 = 'bm1684'
RUNTIME_TARGET_BM1688 = 'bm1688'
SOPHON_RUNTIME_TARGETS = (RUNTIME_TARGET_BM1684, RUNTIME_TARGET_BM1688)
RUNTIME_TARGET_NVIDIA = 'nvidia'
RUNTIME_TARGET_AMD = 'amd'
RUNTIME_TARGET_AMD_NPU = 'amd-npu'
AMD_RUNTIME_TARGETS = (RUNTIME_TARGET_AMD, RUNTIME_TARGET_AMD_NPU)
RUNTIME_TARGET_ASCEND_310B = 'ascend310b'
RUNTIME_TARGET_ASCEND_310P = 'ascend310p'
RUNTIME_TARGET_ASCEND_300V = 'ascend300v'
RUNTIME_TARGET_ASCEND_300I_DUO = 'ascend300iduo'
ASCEND_RUNTIME_TARGETS = (
    RUNTIME_TARGET_ASCEND_310B, RUNTIME_TARGET_ASCEND_310P,
    RUNTIME_TARGET_ASCEND_300V, RUNTIME_TARGET_ASCEND_300I_DUO,
)
_ASCEND_RUNTIME_IDENTITIES = {
    RUNTIME_TARGET_ASCEND_310B: ('RUNTIME-ASCEND-310B', 'RUNTIME_ASCEND_310B'),
    RUNTIME_TARGET_ASCEND_310P: ('RUNTIME-ASCEND-310P', 'RUNTIME_ASCEND_310P'),
    # Atlas 300V uses Ascend310P4 and shares the runtime module with 310P.
    RUNTIME_TARGET_ASCEND_300V: ('RUNTIME-ASCEND-310P', 'RUNTIME_ASCEND_310P'),
    RUNTIME_TARGET_ASCEND_300I_DUO: ('RUNTIME-ASCEND-300I-DUO', 'RUNTIME_ASCEND_300I_DUO'),
}
_LEGACY_ASCEND_TARGET = 'ascend'
RUNTIME_TARGET_HI3519DV500 = 'hi3519dv500'
RUNTIME_TARGET_HI3516DV500 = 'hi3516dv500'
HISI_RUNTIME_TARGETS = (RUNTIME_TARGET_HI3519DV500, RUNTIME_TARGET_HI3516DV500)
_HISI_RUNTIME_IDENTITIES = {
    RUNTIME_TARGET_HI3519DV500: ('RUNTIME-HI3519DV500', 'RUNTIME_HI3519DV500'),
    RUNTIME_TARGET_HI3516DV500: ('RUNTIME-HI3516DV500', 'RUNTIME_HI3516DV500'),
}
_LEGACY_HISI_TARGET = 'hisi'
RUNTIME_TARGET_SUNRISE5 = 'sunrise5'
SUNRISE5_RUNTIME_TARGETS = (RUNTIME_TARGET_SUNRISE5,)
HARDWARE_RUNTIME_TARGETS = (
    *ROCKCHIP_RUNTIME_TARGETS, *SOPHON_RUNTIME_TARGETS, RUNTIME_TARGET_NVIDIA,
    *AMD_RUNTIME_TARGETS, *ASCEND_RUNTIME_TARGETS, *HISI_RUNTIME_TARGETS,
    *SUNRISE5_RUNTIME_TARGETS,
)
REALTIME_ONLY_RUNTIME_TARGETS = (
    *SOPHON_RUNTIME_TARGETS, RUNTIME_TARGET_NVIDIA, *AMD_RUNTIME_TARGETS, *ASCEND_RUNTIME_TARGETS,
    *HISI_RUNTIME_TARGETS, *SUNRISE5_RUNTIME_TARGETS,
)
LABELLED_RUNTIME_TARGETS = (
    *ASCEND_RUNTIME_TARGETS, *HISI_RUNTIME_TARGETS, *SUNRISE5_RUNTIME_TARGETS,
)
_ASCEND_SOC = re.compile(r'\b(?:ascend[\s_-]*)?(310[bp])[0-9]*\b', re.IGNORECASE)
_ASCEND_ATLAS_300V = re.compile(r'\bAtlas\s*300V\b', re.IGNORECASE)
_ASCEND_ATLAS_300I_DUO = re.compile(r'\bAtlas\s*300I\s*Duo\b', re.IGNORECASE)
_ASCEND_NPU_ID = re.compile(r'\bNPU\s*ID\s*:\s*(\d+)\b', re.IGNORECASE)

# Rockchip 的 /proc/device-tree 是 sysfs 的符号链接；容器里通常只能看到 sysfs，
# 因此设备树探测必须同时覆盖两种布局。
_HOST_CHIP_PROBE_PATHS = (
    '/proc/device-tree/compatible',
    '/proc/device-tree/model',
    '/sys/firmware/devicetree/base/compatible',
    '/sys/firmware/devicetree/base/model',
    '/proc/cpuinfo',
)
_RUNTIME_TARGET_ALIASES = {
    'rk3568': RUNTIME_TARGET_RK3568,
    'rk3576': RUNTIME_TARGET_RK3576,
    'rknn-rk3568': RUNTIME_TARGET_RK3568,
    'rknn-rk3576': RUNTIME_TARGET_RK3576,
    'runtime-rk3568': RUNTIME_TARGET_RK3568,
    'runtime-rk3576': RUNTIME_TARGET_RK3576,
    'rockchip-rk3568': RUNTIME_TARGET_RK3568,
    'rockchip-rk3576': RUNTIME_TARGET_RK3576,
    'rk3588': RUNTIME_TARGET_RK3588,
    'rknn-rk3588': RUNTIME_TARGET_RK3588,
    'runtime-rk3588': RUNTIME_TARGET_RK3588,
    'rockchip-rk3588': RUNTIME_TARGET_RK3588,
    'bm1684': RUNTIME_TARGET_BM1684,
    'sophon-bm1684': RUNTIME_TARGET_BM1684,
    'runtime-bm1684': RUNTIME_TARGET_BM1684,
    'sophgo-bm1684': RUNTIME_TARGET_BM1684,
    'bm1688': RUNTIME_TARGET_BM1688,
    'sophon-bm1688': RUNTIME_TARGET_BM1688,
    'runtime-bm1688': RUNTIME_TARGET_BM1688,
    'sophgo-bm1688': RUNTIME_TARGET_BM1688,
    'nvidia': RUNTIME_TARGET_NVIDIA,
    'runtime-nvidia': RUNTIME_TARGET_NVIDIA,
    'tensorrt': RUNTIME_TARGET_NVIDIA,
    'nvdec': RUNTIME_TARGET_NVIDIA,
    'amd': RUNTIME_TARGET_AMD,
    'runtime-amd': RUNTIME_TARGET_AMD,
    'rocm': RUNTIME_TARGET_AMD,
    'hip': RUNTIME_TARGET_AMD,
    'amdgpu': RUNTIME_TARGET_AMD,
    'migraphx': RUNTIME_TARGET_AMD,
    'amd-gpu': RUNTIME_TARGET_AMD,
    'runtime-amd-gpu': RUNTIME_TARGET_AMD,
    'amd-npu': RUNTIME_TARGET_AMD_NPU,
    'runtime-amd-npu': RUNTIME_TARGET_AMD_NPU,
    'ryzenai': RUNTIME_TARGET_AMD_NPU,
    'ryzen-ai': RUNTIME_TARGET_AMD_NPU,
    'vitisai': RUNTIME_TARGET_AMD_NPU,
    'xdna': RUNTIME_TARGET_AMD_NPU,
    'ascend': _LEGACY_ASCEND_TARGET,
    'runtime-ascend': _LEGACY_ASCEND_TARGET,
    '300v': RUNTIME_TARGET_ASCEND_300V,
    'ascend300v': RUNTIME_TARGET_ASCEND_300V,
    'ascend-300v': RUNTIME_TARGET_ASCEND_300V,
    'runtime-ascend-300v': RUNTIME_TARGET_ASCEND_300V,
    'atlas300v': RUNTIME_TARGET_ASCEND_300V,
    'atlas-300v': RUNTIME_TARGET_ASCEND_300V,
    '300i': RUNTIME_TARGET_ASCEND_300I_DUO,
    '300iduo': RUNTIME_TARGET_ASCEND_300I_DUO,
    '300i-duo': RUNTIME_TARGET_ASCEND_300I_DUO,
    'ascend300i': RUNTIME_TARGET_ASCEND_300I_DUO,
    'ascend-300i': RUNTIME_TARGET_ASCEND_300I_DUO,
    'ascend300iduo': RUNTIME_TARGET_ASCEND_300I_DUO,
    'ascend-300iduo': RUNTIME_TARGET_ASCEND_300I_DUO,
    'ascend-300i-duo': RUNTIME_TARGET_ASCEND_300I_DUO,
    'runtime-ascend-300i': RUNTIME_TARGET_ASCEND_300I_DUO,
    'runtime-ascend-300iduo': RUNTIME_TARGET_ASCEND_300I_DUO,
    'runtime-ascend-300i-duo': RUNTIME_TARGET_ASCEND_300I_DUO,
    'atlas300i': RUNTIME_TARGET_ASCEND_300I_DUO,
    'atlas-300i': RUNTIME_TARGET_ASCEND_300I_DUO,
    'atlas300iduo': RUNTIME_TARGET_ASCEND_300I_DUO,
    'atlas-300iduo': RUNTIME_TARGET_ASCEND_300I_DUO,
    'atlas-300i-duo': RUNTIME_TARGET_ASCEND_300I_DUO,
    'hisi': _LEGACY_HISI_TARGET,
    'hisilicon': _LEGACY_HISI_TARGET,
    'runtime-hisi': _LEGACY_HISI_TARGET,
    'svp': _LEGACY_HISI_TARGET,
    'hi3519dv500': RUNTIME_TARGET_HI3519DV500,
    'hi3519': RUNTIME_TARGET_HI3519DV500,
    'hi3519dv500-svp': RUNTIME_TARGET_HI3519DV500,
    'runtime-hi3519dv500': RUNTIME_TARGET_HI3519DV500,
    'hisi-hi3519dv500': RUNTIME_TARGET_HI3519DV500,
    'hisilicon-hi3519dv500': RUNTIME_TARGET_HI3519DV500,
    'hi3516dv500': RUNTIME_TARGET_HI3516DV500,
    'hi3516': RUNTIME_TARGET_HI3516DV500,
    'hi3516dv500-svp': RUNTIME_TARGET_HI3516DV500,
    'runtime-hi3516dv500': RUNTIME_TARGET_HI3516DV500,
    'hisi-hi3516dv500': RUNTIME_TARGET_HI3516DV500,
    'hisilicon-hi3516dv500': RUNTIME_TARGET_HI3516DV500,
    'sunrise5': RUNTIME_TARGET_SUNRISE5,
    'sunrise-5': RUNTIME_TARGET_SUNRISE5,
    'runtime-sunrise5': RUNTIME_TARGET_SUNRISE5,
    'runtime-sunrise-5': RUNTIME_TARGET_SUNRISE5,
    'rdk-x5': RUNTIME_TARGET_SUNRISE5,
    'rdkx5': RUNTIME_TARGET_SUNRISE5,
    'rdk-x5-module': RUNTIME_TARGET_SUNRISE5,
    'd-robotics-x5': RUNTIME_TARGET_SUNRISE5,
    'generic': RUNTIME_TARGET_GENERIC,
    'runtime': RUNTIME_TARGET_GENERIC,
    'onnx': RUNTIME_TARGET_GENERIC,
    'cpu': RUNTIME_TARGET_GENERIC,
    'cuda': RUNTIME_TARGET_GENERIC,
}


def _repo_root() -> Path:
    """Best-effort monorepo root (host) or VIDEO parent."""
    video_root = Path(__file__).resolve().parents[2]
    modules = (
        'RUNTIME', 'RUNTIME-AMD-GPU', 'RUNTIME-AMD-NPU',
        'RUNTIME-HI3519DV500', 'RUNTIME-HI3516DV500', 'RUNTIME-SUNRISE5',
    )
    if any((video_root.parent / module).is_dir() for module in modules):
        return video_root.parent
    # Docker/独立安装目录可以只包含选中的芯片模块。
    opt = Path('/opt/easyaiot')
    if any((opt / module).is_dir() for module in modules):
        return opt
    return video_root.parent


def _host_is_rockchip(target: str) -> bool:
    """只做芯片识别，不把普通 aarch64 误判成 Rockchip 盒子。"""
    probes = []
    for path in _HOST_CHIP_PROBE_PATHS:
        try:
            probes.append(Path(path).read_bytes().decode('utf-8', errors='ignore'))
        except OSError:
            continue
    return target in '\n'.join(probes).lower()


def _host_is_rk3588() -> bool:
    return _host_is_rockchip(RUNTIME_TARGET_RK3588)


def _host_is_bm1684() -> bool:
    # PCIe cards cannot be identified by the host device tree. Use an explicit
    # target for those hosts, then let BMLib verify the selected device ID.
    for path in _HOST_CHIP_PROBE_PATHS:
        try:
            signature = Path(path).read_bytes().decode('utf-8', errors='ignore')
        except OSError:
            continue
        if re.search(r'\bbm1684\b', signature, re.IGNORECASE):
            return True
    return False


def _host_is_bm1688() -> bool:
    probes = []
    for path in _HOST_CHIP_PROBE_PATHS:
        try:
            probes.append(Path(path).read_bytes().decode('utf-8', errors='ignore'))
        except OSError:
            continue
    signature = '\n'.join(probes).lower()
    return 'bm1688' in signature or ('sophon' in signature and '1688' in signature)


def _host_is_nvidia() -> bool:
    """识别真正可见的 NVIDIA GPU/Jetson，不把仅装 CUDA 工具包的主机算作盒子。"""
    if Path('/proc/driver/nvidia/gpus').is_dir() or Path('/dev/nvidiactl').exists():
        return True
    probes = []
    for path in _HOST_CHIP_PROBE_PATHS:
        try:
            probes.append(Path(path).read_bytes().decode('utf-8', errors='ignore'))
        except OSError:
            continue
    signature = '\n'.join(probes).lower()
    return ('nvidia,tegra' in signature or 'jetson' in signature) and (
        Path('/dev/nvhost-ctrl-gpu').exists() or Path('/dev/nvmap').exists()
    )


_AMD_KFD_DEVICE = Path('/dev/kfd')
_AMD_DRI_DIR = Path('/dev/dri')
_AMD_DRM_ROOT = Path('/sys/class/drm')
_AMD_PCI_ROOT = Path('/sys/bus/pci/devices')
_AMD_PCI_VENDOR = '0x1002'


def _host_is_amd() -> bool:
    """识别可见的 AMD GPU：/dev/kfd + DRM render 节点，或 sysfs 中 AMD PCI vendor。"""
    try:
        if _AMD_KFD_DEVICE.exists() and any(_AMD_DRI_DIR.glob('renderD*')):
            return True
    except OSError:
        pass
    for root, pattern in ((_AMD_DRM_ROOT, 'card*/device/vendor'), (_AMD_PCI_ROOT, '*/vendor')):
        try:
            candidates = list(root.glob(pattern))
        except OSError:
            continue
        for vendor in candidates:
            try:
                if vendor.read_text(encoding='ascii', errors='ignore').strip().lower() == _AMD_PCI_VENDOR:
                    return True
            except OSError:
                continue
    return False


def _host_hisi_targets() -> FrozenSet[str]:
    found = set()
    for path in _HOST_CHIP_PROBE_PATHS:
        try:
            text = (
                Path(path).read_bytes().decode('ascii', errors='ignore')
                .lower().replace('\x00', ' ')
            )
        except OSError:
            continue
        if 'hi3519dv500' in text:
            found.add(RUNTIME_TARGET_HI3519DV500)
        if 'hi3516dv500' in text:
            found.add(RUNTIME_TARGET_HI3516DV500)
    return frozenset(found)


def _host_is_sunrise5() -> bool:
    """识别地瓜 RDK X5 / Sunrise 5 设备树，不把普通 aarch64 当作 Sunrise 5。"""
    probes = []
    for path in _HOST_CHIP_PROBE_PATHS:
        try:
            probes.append(
                Path(path).read_bytes().decode('utf-8', errors='ignore')
                .replace('\x00', ' ')
            )
        except OSError:
            continue
    signature = '\n'.join(probes).lower()
    return bool(
        re.search(r'(?:d-robotics|horizon)[^\n]*\bx5\b', signature)
        or re.search(r'\bsunrise[\s_-]*5\b', signature)
        or re.search(r'\brdk[\s_-]*x5\b', signature)
    )


def _host_ascend_atlas_targets(smi: str) -> FrozenSet[str]:
    """300V(Ascend310P4) / 300I Duo(Ascend310P3) 同属 310P 系列，需按 NPU 产品类型区分，且 NPU ID 不一定是 0。"""
    try:
        listing = subprocess.run(
            [smi, 'info', '-l'], capture_output=True, text=True, timeout=3, check=True,
        )
    except (OSError, subprocess.SubprocessError):
        return frozenset()
    npu_ids = list(dict.fromkeys(_ASCEND_NPU_ID.findall(listing.stdout)))
    if not npu_ids:
        try:
            mapped = subprocess.run(
                [smi, 'info', '-m'], capture_output=True, text=True, timeout=3, check=True,
            )
        except (OSError, subprocess.SubprocessError):
            return frozenset()
        npu_ids = list(dict.fromkeys(
            match.group(1)
            for match in re.finditer(
                r'^\s*(\d+)\s+\d+\s+\d+\s+.*310p', mapped.stdout, re.IGNORECASE | re.MULTILINE,
            )
        ))
    targets = set()
    for npu_id in npu_ids:
        try:
            product = subprocess.run(
                [smi, 'info', '-t', 'product', '-i', npu_id],
                capture_output=True, text=True, timeout=3, check=True,
            )
        except (OSError, subprocess.SubprocessError):
            continue
        if _ASCEND_ATLAS_300I_DUO.search(product.stdout):
            targets.add(RUNTIME_TARGET_ASCEND_300I_DUO)
        elif _ASCEND_ATLAS_300V.search(product.stdout):
            targets.add(RUNTIME_TARGET_ASCEND_300V)
    return frozenset(targets)


def _host_ascend_is_atlas_300v(smi: str) -> bool:
    return RUNTIME_TARGET_ASCEND_300V in _host_ascend_atlas_targets(smi)


@lru_cache(maxsize=1)
def _host_ascend_targets() -> FrozenSet[str]:
    smi = shutil.which('npu-smi')
    if not smi or not any(re.fullmatch(r'davinci[0-9]+', p.name) for p in Path('/dev').glob('davinci*')):
        return frozenset()
    try:
        result = subprocess.run([smi, 'info'], capture_output=True, text=True, timeout=3, check=True)
    except (OSError, subprocess.SubprocessError):
        return frozenset()
    chips = {f'ascend{chip.lower()}' for chip in _ASCEND_SOC.findall(result.stdout)}
    if 'ascend310p' in chips:
        products = set()
        if _ASCEND_ATLAS_300I_DUO.search(result.stdout):
            products.add(RUNTIME_TARGET_ASCEND_300I_DUO)
        if _ASCEND_ATLAS_300V.search(result.stdout):
            products.add(RUNTIME_TARGET_ASCEND_300V)
        if not products:
            products.update(_host_ascend_atlas_targets(smi))
        if products:
            chips.discard('ascend310p')
            chips.update(products)
    return frozenset(chips)


def _runtime_target_alias(raw: str) -> Optional[str]:
    chip = re.fullmatch(
        r'(?:(?:runtime-)?ascend-?)?(?:((?:310[bp])[0-9]*)|(300v)|(300i(?:-?duo)?))', raw,
    )
    if chip:
        if chip[1]:
            return f'ascend{chip[1][:4].lower()}'
        if chip[2]:
            return RUNTIME_TARGET_ASCEND_300V
        if chip[3]:
            return RUNTIME_TARGET_ASCEND_300I_DUO
    return _RUNTIME_TARGET_ALIASES.get(raw)


def parse_runtime_target(value) -> str:
    """校验外部传入的运行时目标；未知芯片必须显式失败，不能静默改成 auto。"""
    raw = str(value or RUNTIME_TARGET_AUTO).strip().lower().replace('_', '-')
    if raw in ('', RUNTIME_TARGET_AUTO):
        return RUNTIME_TARGET_AUTO
    target = _runtime_target_alias(raw)
    if target is None:
        raise ValueError(
            f'不支持的芯片算法运行时: {value}。可选: auto / rk3568 / rk3576 / rk3588 / bm1684 / bm1688 / nvidia / amd / amd-npu / ascend310b / ascend310p / ascend300v / ascend300iduo / hi3519dv500 / hi3516dv500 / sunrise5 / generic'
        )
    return target


def normalize_runtime_target(value) -> str:
    """兼容历史库值与环境变量别名；未知值回退 auto 以便旧任务继续启动。"""
    raw = str(value or RUNTIME_TARGET_AUTO).strip().lower().replace('_', '-')
    if raw == RUNTIME_TARGET_AUTO:
        return RUNTIME_TARGET_AUTO
    return _runtime_target_alias(raw) or RUNTIME_TARGET_AUTO


def resolve_runtime_target(task: Optional[AlgorithmTask] = None, requested: Optional[str] = None) -> str:
    """解析算法任务下层运行时；上层任务协议保持统一。"""
    raw = requested
    if raw is None and task is not None:
        raw = getattr(task, 'runtime_target', None)
    target = normalize_runtime_target(raw)
    if target in (RUNTIME_TARGET_AUTO, _LEGACY_ASCEND_TARGET):
        configured = normalize_runtime_target(os.getenv('EASYAIOT_RUNTIME_TARGET') or os.getenv('RUNTIME_TARGET'))
        if target == RUNTIME_TARGET_AUTO or configured in ASCEND_RUNTIME_TARGETS:
            target = configured
    if target in (RUNTIME_TARGET_AUTO, _LEGACY_HISI_TARGET):
        configured = normalize_runtime_target(os.getenv('EASYAIOT_RUNTIME_TARGET') or os.getenv('RUNTIME_TARGET'))
        if target == _LEGACY_HISI_TARGET and configured in HISI_RUNTIME_TARGETS:
            target = configured
    if target == RUNTIME_TARGET_AUTO:
        if _host_is_rockchip(RUNTIME_TARGET_RK3568):
            return RUNTIME_TARGET_RK3568
        if _host_is_rockchip(RUNTIME_TARGET_RK3576):
            return RUNTIME_TARGET_RK3576
        if _host_is_rk3588():
            return RUNTIME_TARGET_RK3588
        if _host_is_bm1684():
            return RUNTIME_TARGET_BM1684
        if _host_is_bm1688():
            return RUNTIME_TARGET_BM1688
        if _host_is_nvidia():
            return RUNTIME_TARGET_NVIDIA
        if _host_is_amd():
            root = _repo_root()
            if not (root / 'RUNTIME-AMD-GPU').is_dir() and (root / 'RUNTIME-AMD-NPU').is_dir():
                return RUNTIME_TARGET_AMD_NPU
            return RUNTIME_TARGET_AMD
        if _host_is_sunrise5():
            return RUNTIME_TARGET_SUNRISE5
        hisi = _host_hisi_targets()
        if len(hisi) == 1:
            return next(iter(hisi))
        if len(hisi) > 1:
            raise ValueError('检测到两种海思芯片，请明确选择 hi3519dv500 或 hi3516dv500')
    if target in (RUNTIME_TARGET_AUTO, _LEGACY_ASCEND_TARGET):
        detected = _host_ascend_targets()
        if len(detected) == 1:
            return next(iter(detected))
        if detected or target == _LEGACY_ASCEND_TARGET:
            raise ValueError('请明确选择昇腾运行时 ascend310b、ascend310p、ascend300v 或 ascend300iduo')
        return RUNTIME_TARGET_GENERIC
    if target == _LEGACY_HISI_TARGET:
        hisi = _host_hisi_targets()
        if len(hisi) == 1:
            return next(iter(hisi))
        if len(hisi) > 1:
            raise ValueError('检测到两种海思芯片，请明确选择 hi3519dv500 或 hi3516dv500')
        raise ValueError('请明确选择海思运行时 hi3519dv500 或 hi3516dv500')
    return target


def resolve_placement_runtime_target(requested: Optional[str], schedule_policy: Optional[str]) -> str:
    target = normalize_runtime_target(requested)
    if (schedule_policy or 'local') == 'local':
        return resolve_runtime_target(requested=target)
    if target == _LEGACY_ASCEND_TARGET:
        raise ValueError('请为远程节点明确选择昇腾运行时 ascend310b、ascend310p、ascend300v 或 ascend300iduo')
    if target == _LEGACY_HISI_TARGET:
        raise ValueError('请明确选择海思运行时 hi3519dv500 或 hi3516dv500')
    # 自动调度的节点池采用通用 RUNTIME。芯片任务需要明确选择目标节点。
    return RUNTIME_TARGET_GENERIC if target == RUNTIME_TARGET_AUTO else target


def resolve_remote_runtime_target(task: AlgorithmTask) -> str:
    policy = getattr(task, 'schedule_policy', None) or 'auto'
    target = resolve_placement_runtime_target(getattr(task, 'runtime_target', None), policy)
    validate_runtime_task_policy(target, getattr(task, 'task_type', None) or 'realtime', policy)
    return target


def validate_runtime_model_contract(runtime_target, model_ids: Any) -> str:
    """创建/更新任务时尽早校验芯片与模型契约，避免启动时才失败。"""
    target = resolve_runtime_target(None, runtime_target)
    if target not in HARDWARE_RUNTIME_TARGETS:
        return target

    if isinstance(model_ids, str):
        try:
            raw_ids = json.loads(model_ids) if model_ids.strip() else []
        except Exception:
            raw_ids = []
    else:
        raw_ids = list(model_ids or [])
    if not isinstance(raw_ids, list):
        raise ValueError('芯片任务的模型 ID 必须为列表')
    parsed: List[int] = []
    for value in raw_ids:
        try:
            parsed.append(int(value))
        except (TypeError, ValueError):
            continue
    if not parsed or len(parsed) != len(raw_ids) or 0 in parsed:
        raise ValueError(
            f'{runtime_module_name(target)} 算法任务必须选择至少一个芯片模型'
        )
    if target in SUNRISE5_RUNTIME_TARGETS and len(parsed) != len(set(parsed)):
        raise ValueError('RUNTIME-SUNRISE5 任务业务模型 ID 不可重复')
    if target in ASCEND_RUNTIME_TARGETS and len(parsed) > 16:
        raise ValueError('昇腾任务最多支持 16 个模型，模型 ID 必须为已登记的 OM 模型或内置 yolov8n(-2)')
    unsupported = sorted({model_id for model_id in parsed if model_id < 0 and model_id != -2})
    if unsupported:
        raise ValueError(
            f'{runtime_module_name(target)} 不支持这些内置模型: {unsupported}。'
            f'芯片专用内置模型仅提供 yolov8n(-2)，其他模型请上传对应硬件权重'
        )
    return target


def runtime_module_name(target: Optional[str] = None) -> str:
    resolved = resolve_runtime_target(None, target)
    if resolved in (*ROCKCHIP_RUNTIME_TARGETS, *SOPHON_RUNTIME_TARGETS):
        return f'RUNTIME-{resolved.upper()}'
    if resolved == RUNTIME_TARGET_NVIDIA:
        return 'RUNTIME-NVIDIA'
    if resolved == RUNTIME_TARGET_AMD:
        return 'RUNTIME-AMD-GPU'
    if resolved == RUNTIME_TARGET_AMD_NPU:
        return 'RUNTIME-AMD-NPU'
    if resolved in ASCEND_RUNTIME_TARGETS:
        return _ASCEND_RUNTIME_IDENTITIES[resolved][0]
    if resolved in HISI_RUNTIME_TARGETS:
        return _HISI_RUNTIME_IDENTITIES[resolved][0]
    if resolved in SUNRISE5_RUNTIME_TARGETS:
        return 'RUNTIME-SUNRISE5'
    return 'RUNTIME'


def validate_runtime_task_policy(target: str, task_type: str, schedule_policy: Optional[str]) -> None:
    if (schedule_policy or 'local') not in ('local', 'auto', 'node'):
        raise ValueError('无效的调度策略')
    if target == _LEGACY_ASCEND_TARGET:
        target = resolve_runtime_target(requested=target)
    if target in REALTIME_ONLY_RUNTIME_TARGETS and task_type != 'realtime':
        raise ValueError(f'{runtime_module_name(target)} 当前只开放实时 C++ 任务')
    if target in HARDWARE_RUNTIME_TARGETS and (schedule_policy or 'local') not in ('local', 'node'):
        raise ValueError(
            f'{runtime_module_name(target)} 硬件运行时需要本机部署或指定节点'
        )


def _ascend_env_prefix(target: str) -> str:
    identity = _ASCEND_RUNTIME_IDENTITIES.get(target)
    if identity:
        return identity[1]
    return f'RUNTIME_ASCEND_{target[-4:].upper()}'


def _hisi_env_prefix(target: str) -> str:
    return _HISI_RUNTIME_IDENTITIES[target][1]


def _hisi_install_dir_env_key(target: str) -> str:
    return f'{_hisi_env_prefix(target).replace("RUNTIME_", "EASYAIOT_", 1)}_INSTALL_DIR'


_ASCEND_300I_DUO_DEFAULT_DEVICE_COUNT = 2
_ascend_device_counter = itertools.count()


def _ascend_device_count(target: str) -> int:
    env_key = f'{_ascend_env_prefix(target)}_DEVICE_COUNT'
    raw = (os.getenv(env_key) or os.getenv('RUNTIME_ASCEND_DEVICE_COUNT') or '').strip()
    if raw:
        if not raw.isascii() or not raw.isdecimal():
            raise ValueError(f'{env_key} 必须为正整数')
        count = int(raw)
        if count < 1 or count > 16:
            raise ValueError(f'{env_key} 必须在 1–16 之间')
        return count
    if target == RUNTIME_TARGET_ASCEND_300I_DUO:
        return _ASCEND_300I_DUO_DEFAULT_DEVICE_COUNT
    return 1


def _next_ascend_device_id(target: str) -> int:
    env_key = f'{_ascend_env_prefix(target)}_DEVICE_ID'
    explicit = (os.getenv(env_key) or os.getenv('RUNTIME_ASCEND_DEVICE_ID') or '').strip()
    if explicit:
        if not explicit.isascii() or not explicit.isdecimal() or int(explicit) > 255:
            raise ValueError(f'{env_key} 必须是 0–255 的整数')
        return int(explicit)
    count = _ascend_device_count(target)
    if count <= 1:
        return 0
    return next(_ascend_device_counter) % count


def _runtime_module_name(target: str) -> str:
    return runtime_module_name(target)


def runtime_bin_env_key(target: Optional[str] = None) -> str:
    resolved = resolve_runtime_target(None, target)
    if resolved in (*ROCKCHIP_RUNTIME_TARGETS, *SOPHON_RUNTIME_TARGETS):
        return f'RUNTIME_{resolved.upper()}_BIN'
    if resolved == RUNTIME_TARGET_NVIDIA:
        return 'RUNTIME_NVIDIA_BIN'
    if resolved == RUNTIME_TARGET_AMD:
        return 'RUNTIME_AMD_BIN'
    if resolved == RUNTIME_TARGET_AMD_NPU:
        return 'RUNTIME_AMD_NPU_BIN'
    if resolved in ASCEND_RUNTIME_TARGETS:
        return f'{_ascend_env_prefix(resolved)}_BIN'
    if resolved in HISI_RUNTIME_TARGETS:
        return f'{_hisi_env_prefix(resolved)}_BIN'
    if resolved in SUNRISE5_RUNTIME_TARGETS:
        return 'RUNTIME_SUNRISE5_BIN'
    return 'RUNTIME_BIN'


def _remember_runtime_bin(target: str, bin_path: str) -> None:
    """只写目标自己的 env 键，避免芯片二进制污染通用 RUNTIME_BIN。"""
    key = runtime_bin_env_key(target)
    os.environ.setdefault(key, bin_path)
    if target in ROCKCHIP_RUNTIME_TARGETS:
        shared = (os.environ.get('RUNTIME_BIN') or '').strip()
        if shared and runtime_module_name(target) in shared:
            os.environ.setdefault(key, shared)
    elif target == RUNTIME_TARGET_BM1688:
        shared = (os.environ.get('RUNTIME_BIN') or '').strip()
        if shared and 'RUNTIME-BM1688' in shared:
            os.environ.setdefault('RUNTIME_BM1688_BIN', shared)
    elif target == RUNTIME_TARGET_NVIDIA:
        shared = (os.environ.get('RUNTIME_BIN') or '').strip()
        if shared and 'RUNTIME-NVIDIA' in shared:
            os.environ.setdefault('RUNTIME_NVIDIA_BIN', shared)
    elif target == RUNTIME_TARGET_AMD:
        shared = (os.environ.get('RUNTIME_BIN') or '').strip()
        if shared and ('RUNTIME-AMD-GPU' in shared or '/RUNTIME-AMD/' in shared):
            os.environ.setdefault('RUNTIME_AMD_BIN', shared)
    elif target == RUNTIME_TARGET_AMD_NPU:
        shared = (os.environ.get('RUNTIME_BIN') or '').strip()
        if shared and 'RUNTIME-AMD-NPU' in shared:
            os.environ.setdefault('RUNTIME_AMD_NPU_BIN', shared)
    elif target in HISI_RUNTIME_TARGETS:
        shared = (os.environ.get('RUNTIME_BIN') or '').strip()
        if shared and runtime_module_name(target) in shared:
            os.environ.setdefault(key, shared)
    elif target in SUNRISE5_RUNTIME_TARGETS:
        shared = (os.environ.get('RUNTIME_BIN') or '').strip()
        if shared and 'RUNTIME-SUNRISE5' in shared:
            os.environ.setdefault(key, shared)


def remote_runtime_bin(target: Optional[str] = None) -> str:
    """远程 iot-node 运行时目录布局（Rockchip 安装器为 bin/RUNTIME）。"""
    resolved = resolve_runtime_target(None, target)
    return f'/opt/easyaiot/{_runtime_module_name(resolved)}/bin/RUNTIME'


def remote_runtime_work_dir(target: Optional[str] = None) -> str:
    resolved = resolve_runtime_target(None, target)
    return f'/opt/easyaiot/{_runtime_module_name(resolved)}'


def remote_runtime_config_dir(target: Optional[str] = None) -> str:
    resolved = resolve_runtime_target(None, target)
    return f'/opt/easyaiot/{_runtime_module_name(resolved)}/config'


def _amd_gufo_library_paths(gufo_dir: str) -> List[str]:
    root = Path(gufo_dir)
    if not root.is_dir():
        return []
    paths: List[str] = []
    for pattern in (
        '*hipblaslt-gfx1150-gfx1151*', '*yaml-cpp*', '*openmp-24.0.0-rocm*',
        '*fmt-*', '*gflags-*', '*-gcc-16.2.0-lib', '*-gcc-16.2.0-libgcc',
    ):
        for directory in sorted(root.glob(pattern)):
            lib_dir = directory / 'lib'
            if lib_dir.is_dir():
                paths.append(str(lib_dir))
    return paths


def _amd_npu_ryzenai_root() -> str:
    for key in ('EASYAIOT_AMD_NPU_RYZENAI_ROOT', 'RYZEN_AI_INSTALLATION_PATH'):
        value = (os.getenv(key) or '').strip()
        if value:
            return value
    deps_dir = (os.getenv('EASYAIOT_AMD_NPU_DEPS_DIR') or '/opt/easyaiot/RUNTIME-AMD-NPU/deps').strip()
    return os.path.join(deps_dir, 'ryzenai')


def remote_runtime_library_path(target: Optional[str] = None) -> str:
    resolved = resolve_runtime_target(None, target)
    if resolved in SOPHON_RUNTIME_TARGETS:
        return (
            f'/opt/easyaiot/{runtime_module_name(resolved)}/lib:'
            '/opt/sophon/libsophon-current/lib:/opt/sophon/libsophon-current/lib64:'
            '/opt/sophon/sophon-opencv-latest/lib:/opt/sophon/sophon-ffmpeg-latest/lib:'
            '/usr/lib/x86_64-linux-gnu:/usr/lib/aarch64-linux-gnu'
        )
    if resolved in ROCKCHIP_RUNTIME_TARGETS:
        return f'/opt/easyaiot/{runtime_module_name(resolved)}/lib:/usr/lib/aarch64-linux-gnu'
    if resolved == RUNTIME_TARGET_NVIDIA:
        return '/opt/easyaiot/RUNTIME-NVIDIA/lib:/usr/local/cuda/lib64:/usr/lib/x86_64-linux-gnu:/usr/lib/aarch64-linux-gnu'
    if resolved == RUNTIME_TARGET_AMD:
        gufo_dir = (os.getenv('EASYAIOT_AMD_GUFO_RUNTIME') or '/opt/easyaiot/gufo-runtime').strip()
        parts = [
            '/opt/easyaiot/RUNTIME-AMD-GPU/lib',
            '/opt/easyaiot/rtamd-deps/ort/lib',
            '/opt/easyaiot/rtamd-deps/rocm/lib',
            '/opt/easyaiot/rtamd-deps/rocm/lib/migraphx/lib',
            '/opt/easyaiot/rtamd-deps/miopen/lib',
            *_amd_gufo_library_paths(gufo_dir),
            '/usr/lib/x86_64-linux-gnu',
        ]
        return ':'.join(dict.fromkeys(parts))
    if resolved == RUNTIME_TARGET_AMD_NPU:
        return (
            '/opt/easyaiot/RUNTIME-AMD-NPU/lib:/opt/easyaiot/ryzenai-deps/deployment/lib:'
            '/opt/easyaiot/ryzenai-deps/deployment/lib64:/opt/easyaiot/ryzenai-deps/lib:'
            '/opt/xilinx/xrt/lib:/opt/easyaiot/RUNTIME-AMD-NPU/deps/rocm/lib:'
            '/usr/lib/x86_64-linux-gnu'
        )
    if resolved in ASCEND_RUNTIME_TARGETS:
        return f'/opt/easyaiot/{runtime_module_name(resolved)}/lib:/usr/lib/aarch64-linux-gnu'
    if resolved in HISI_RUNTIME_TARGETS:
        return (
            f'/opt/easyaiot/{runtime_module_name(resolved)}/lib:'
            '/opt/easyaiot/hisi-deps:/opt/easyaiot/hisi-deps/lib:'
            '/usr/lib/aarch64-linux-gnu'
        )
    if resolved in SUNRISE5_RUNTIME_TARGETS:
        return (
            f'/opt/easyaiot/{runtime_module_name(resolved)}/lib:'
            '/usr/hobot/lib:/usr/lib/aarch64-linux-gnu'
        )
    return REMOTE_RUNTIME_LD_LIBRARY_PATH


def _running_in_docker() -> bool:
    raw = (os.getenv('RUNNING_IN_DOCKER') or os.getenv('VIDEO_IN_DOCKER') or '').strip().lower()
    if raw in ('1', 'true', 'yes', 'on'):
        return True
    return Path('/.dockerenv').is_file()


def _amd_container_paths_active(target: str) -> bool:
    # 挂载的 deploy.env 包含宿主机绝对路径，容器由 Compose 注入模块路径。
    return bool(_running_in_docker() and os.getenv(runtime_bin_env_key(target)))


def _hisi_container_paths_active(target: str) -> bool:
    return bool(_running_in_docker() and os.getenv(runtime_bin_env_key(target)))


def _container_paths_active(target: str) -> bool:
    if target in AMD_RUNTIME_TARGETS:
        return _amd_container_paths_active(target)
    if target in (*HISI_RUNTIME_TARGETS, *SUNRISE5_RUNTIME_TARGETS):
        return _hisi_container_paths_active(target)
    return False


def _runtime_auto_install_enabled() -> bool:
    if (os.getenv('EASYAIOT_RUNTIME_SKIP') or '').strip() == '1':
        return False
    raw = (os.getenv('RUNTIME_AUTO_INSTALL') or '1').strip().lower()
    return raw in ('1', 'true', 'yes', 'on')


def apply_runtime_deploy_env(target: Optional[str] = None) -> None:
    """把目标运行时 deploy.env 合并进当前进程（不覆盖显式变量）。"""
    resolved = resolve_runtime_target(None, target)
    if _container_paths_active(resolved):
        return
    deploy_env = _repo_root() / _runtime_module_name(resolved) / 'deploy.env'
    if not deploy_env.is_file():
        return
    try:
        for line in deploy_env.read_text(encoding='utf-8', errors='ignore').splitlines():
            line = line.strip()
            if not line or line.startswith('#') or '=' not in line:
                continue
            key, _, value = line.partition('=')
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if not key:
                continue
            if resolved in (*AMD_RUNTIME_TARGETS, *HISI_RUNTIME_TARGETS, *SUNRISE5_RUNTIME_TARGETS) and key in ('LD_LIBRARY_PATH', 'EASYAIOT_RUNTIME_TARGET'):
                # 每个任务单独选择推理库和目标。
                continue
            if key in os.environ and str(os.environ.get(key) or '').strip():
                continue
            os.environ[key] = value
    except Exception as e:
        logger.warning('读取 %s/deploy.env 失败: %s', _runtime_module_name(resolved), e)


def _matches_amd_module(path: str, target: str) -> bool:
    other = RUNTIME_TARGET_AMD if target == RUNTIME_TARGET_AMD_NPU else RUNTIME_TARGET_AMD_NPU
    return runtime_module_name(other) not in Path(path).parts


def resolve_runtime_bin(task: Optional[AlgorithmTask] = None, *, runtime_target: Optional[str] = None) -> str:
    target = resolve_runtime_target(task, runtime_target)
    apply_runtime_deploy_env(target)
    if task is not None and target not in (*ASCEND_RUNTIME_TARGETS, RUNTIME_TARGET_BM1684):
        custom = (getattr(task, 'runtime_bin_path', None) or '').strip()
        if custom and os.path.isfile(custom) and os.access(custom, os.X_OK):
            if target not in AMD_RUNTIME_TARGETS or _matches_amd_module(custom, target):
                return custom
    env_bin = (os.getenv(runtime_bin_env_key(target)) or '').strip()
    if not env_bin and target in ROCKCHIP_RUNTIME_TARGETS:
        shared_bin = (os.getenv('RUNTIME_BIN') or '').strip()
        if runtime_module_name(target) in shared_bin:
            env_bin = shared_bin
    if not env_bin and target == RUNTIME_TARGET_BM1688:
        shared_bin = (os.getenv('RUNTIME_BIN') or '').strip()
        if 'RUNTIME-BM1688' in shared_bin:
            env_bin = shared_bin
    if not env_bin and target == RUNTIME_TARGET_NVIDIA:
        shared_bin = (os.getenv('RUNTIME_BIN') or '').strip()
        if 'RUNTIME-NVIDIA' in shared_bin:
            env_bin = shared_bin
    if not env_bin and target == RUNTIME_TARGET_AMD:
        shared_bin = (os.getenv('RUNTIME_BIN') or '').strip()
        if 'RUNTIME-AMD-GPU' in shared_bin or '/RUNTIME-AMD/' in shared_bin:
            env_bin = shared_bin
    if not env_bin and target == RUNTIME_TARGET_AMD_NPU:
        legacy_bin = (os.getenv('RUNTIME_AMD_BIN') or '').strip()
        if 'RUNTIME-AMD-NPU' in legacy_bin:
            env_bin = legacy_bin
        if not env_bin:
            shared_bin = (os.getenv('RUNTIME_BIN') or '').strip()
            if 'RUNTIME-AMD-NPU' in shared_bin:
                env_bin = shared_bin
    if not env_bin and target in HISI_RUNTIME_TARGETS:
        shared_bin = (os.getenv('RUNTIME_BIN') or '').strip()
        if runtime_module_name(target) in shared_bin:
            env_bin = shared_bin
    if not env_bin and target in SUNRISE5_RUNTIME_TARGETS:
        shared_bin = (os.getenv('RUNTIME_BIN') or '').strip()
        if 'RUNTIME-SUNRISE5' in shared_bin:
            env_bin = shared_bin
    if env_bin and target in AMD_RUNTIME_TARGETS and not _matches_amd_module(env_bin, target):
        env_bin = ''
    if env_bin and os.path.isfile(env_bin) and os.access(env_bin, os.X_OK):
        return str(Path(env_bin).resolve()) if target in ASCEND_RUNTIME_TARGETS else env_bin

    root = _repo_root()
    module = _runtime_module_name(target)
    candidates = [
        Path('/opt/easyaiot') / module / 'bin' / 'RUNTIME',
        Path('/opt/easyaiot') / module / 'build' / 'RUNTIME',
        root / module / 'build' / 'RUNTIME',
        root / module / 'build' / 'Release' / 'RUNTIME',
        root / module / 'build' / 'Debug' / 'RUNTIME',
    ]
    if target in AMD_RUNTIME_TARGETS:
        prefix_key = 'EASYAIOT_AMD_NPU_INSTALL_DIR' if target == RUNTIME_TARGET_AMD_NPU else 'EASYAIOT_AMD_INSTALL_DIR'
        prefix = os.getenv(prefix_key)
        if prefix:
            candidates[0] = Path(prefix) / 'bin' / 'RUNTIME'
        candidates.append(root / module / 'bin' / 'RUNTIME')
    if target == RUNTIME_TARGET_AMD:
        candidates.extend([
            Path('/opt/easyaiot/RUNTIME-AMD/bin/RUNTIME'),
            Path('/opt/easyaiot/RUNTIME-AMD/build/RUNTIME'),
            root / 'RUNTIME-AMD' / 'build' / 'RUNTIME',
        ])
    if target in HISI_RUNTIME_TARGETS:
        prefix = os.getenv(_hisi_install_dir_env_key(target)) or os.getenv('EASYAIOT_HISI_INSTALL_DIR')
        if prefix:
            candidates[0] = Path(prefix) / 'bin' / 'RUNTIME'
        candidates.append(root / module / 'bin' / 'RUNTIME')
    if target in SUNRISE5_RUNTIME_TARGETS:
        prefix = os.getenv('EASYAIOT_SUNRISE5_INSTALL_DIR')
        if prefix:
            candidates[0] = Path(prefix) / 'bin' / 'RUNTIME'
        candidates.append(root / module / 'bin' / 'RUNTIME')
    for path in candidates:
        if path.is_file() and os.access(path, os.X_OK):
            return str(path)
    return str(candidates[2] if (root / module).is_dir() else candidates[0])


def runtime_launch_command(runtime_bin: str, ini_path: str, target: str) -> List[str]:
    if target in (*AMD_RUNTIME_TARGETS, *HISI_RUNTIME_TARGETS, *SUNRISE5_RUNTIME_TARGETS) and not _container_paths_active(target):
        # 宿主机从安装目录或模块自己的 deps 加载依赖。
        module_dir = Path(runtime_bin).parent.parent
        env_file = module_dir / 'env.sh'
        if not env_file.is_file():
            env_file = module_dir / 'deps' / 'env.sh'
        if env_file.is_file() and module_dir.name == runtime_module_name(target):
            return [
                'bash', '-c', 'set -e; source "$1"; shift; exec "$@"',
                target, str(env_file), runtime_bin, ini_path,
            ]
    if target not in ASCEND_RUNTIME_TARGETS:
        return [runtime_bin, ini_path]
    module = runtime_module_name(target)
    candidates = (
        Path(runtime_bin).parent / 'cann_env.sh',
        _repo_root() / module / 'scripts' / 'cann_env.sh',
        Path('/opt/easyaiot') / module / 'scripts' / 'cann_env.sh',
    )
    script = next((candidate for candidate in candidates if candidate.is_file()), None)
    if script is None:
        raise ValueError(f'找不到 {module} 的 cann_env.sh，请安装完整的运行时')
    return [
        'bash', '-c', 'set -e; source "$1"; load_cann_env; shift; exec "$@"',
        target, str(script), runtime_bin, ini_path,
    ]


def _runtime_bin_exists(
    task: Optional[AlgorithmTask] = None, *, runtime_target: Optional[str] = None
) -> Optional[str]:
    path = resolve_runtime_bin(task, runtime_target=runtime_target)
    if path and os.path.isfile(path) and os.access(path, os.X_OK):
        return path
    return None


def try_auto_build_runtime(*, reason: str = '', runtime_target: Optional[str] = None) -> bool:
    """本机缺失目标运行时时自动编译。Rockchip 只 build，不启动独立清单服务。"""
    target = resolve_runtime_target(None, runtime_target)
    module = _runtime_module_name(target)
    existing = _runtime_bin_exists(None, runtime_target=target)
    if existing:
        _remember_runtime_bin(target, existing)
        return True

    if not _runtime_auto_install_enabled():
        logger.info(
            '%s 二进制不存在，且已关闭自动编译（RUNTIME_AUTO_INSTALL=0 / EASYAIOT_RUNTIME_SKIP=1）',
            module,
        )
        return False

    if sys.platform != 'linux':
        logger.warning(
            '当前系统 %s 非 Linux：跳过 %s 自动编译。', sys.platform, module,
        )
        return False

    if _running_in_docker():
        logger.warning(
            '容器内未找到 %s 二进制，跳过自动编译（请在宿主机执行 '
            'VIDEO/scripts/ensure_runtime_cpp.sh）', module,
        )
        return False

    # Flask debug reloader：父进程不编译
    if os.environ.get('WERKZEUG_RUN_MAIN') == 'false':
        return False

    root = _repo_root()
    install_sh = root / module / 'install_linux.sh'
    if not install_sh.is_file():
        logger.warning('未找到 %s，无法自动编译 %s', install_sh, module)
        return False

    with _AUTO_BUILD_LOCK:
        if target in _AUTO_BUILD_DONE:
            return bool(_runtime_bin_exists(None, runtime_target=target))
        existing = _runtime_bin_exists(None, runtime_target=target)
        if existing:
            _remember_runtime_bin(target, existing)
            _AUTO_BUILD_DONE.add(target)
            return True

        why = f'（{reason}）' if reason else ''
        action = 'build' if target in HARDWARE_RUNTIME_TARGETS else 'install'
        logger.info('未检测到 %s 二进制%s，自动执行: bash %s %s …', module, why, install_sh, action)
        print(
            f'[VIDEO] 未检测到 {module}，开始自动编译（可能需数分钟）…\n'
            f'        bash {install_sh} {action}\n'
            f'        关闭: RUNTIME_AUTO_INSTALL=0 或 EASYAIOT_RUNTIME_SKIP=1',
            flush=True,
        )
        try:
            completed = subprocess.run(
                ['bash', str(install_sh), action],
                cwd=str(install_sh.parent),
                check=False,
            )
        except Exception as e:
            logger.error('自动编译 %s 启动失败: %s', module, e, exc_info=True)
            _AUTO_BUILD_DONE.add(target)
            return False

        apply_runtime_deploy_env(target)
        ready = _runtime_bin_exists(None, runtime_target=target)
        _AUTO_BUILD_DONE.add(target)
        if completed.returncode != 0 or not ready:
            logger.warning(
                '%s 自动编译失败（exit=%s），对应芯片任务不可用。手工执行: bash %s %s',
                module,
                completed.returncode,
                install_sh,
                action,
            )
            return False

        _remember_runtime_bin(target, ready)
        lib = runtime_library_path_env(target)
        if lib and target not in (*AMD_RUNTIME_TARGETS, *HISI_RUNTIME_TARGETS, *SUNRISE5_RUNTIME_TARGETS):
            os.environ['LD_LIBRARY_PATH'] = lib
        logger.info('%s 自动编译完成: %s', module, ready)
        print(f'[VIDEO] {module} 就绪: {ready}', flush=True)
        return True


def ensure_runtime_on_video_startup() -> None:
    """VIDEO 启动时软检查：已有则加载 env；缺失则尝试自动编译（失败只告警）。"""
    target = resolve_runtime_target(None)
    module = _runtime_module_name(target)
    apply_runtime_deploy_env(target)
    existing = _runtime_bin_exists(None, runtime_target=target)
    if existing:
        _remember_runtime_bin(target, existing)
        lib = runtime_library_path_env(target)
        if lib and target not in (*AMD_RUNTIME_TARGETS, *HISI_RUNTIME_TARGETS, *SUNRISE5_RUNTIME_TARGETS):
            os.environ['LD_LIBRARY_PATH'] = lib
        logger.info('%s 已就绪: %s', module, existing)
        return

    if not _runtime_auto_install_enabled():
        logger.info('本机未找到 %s，自动编译已关闭，硬件算法任务需先手工编译', module)
        return

    ok = try_auto_build_runtime(reason='VIDEO 本地启动', runtime_target=target)
    if not ok and (os.getenv('EASYAIOT_RUNTIME_REQUIRED') or '').strip() == '1':
        raise RuntimeError(
            f'EASYAIOT_RUNTIME_REQUIRED=1 且 {module} 不可用，终止启动。'
        )


def ensure_runtime_bin_ready(
    task: Optional[AlgorithmTask] = None, *, runtime_target: Optional[str] = None
) -> str:
    """Resolve and validate RUNTIME binary; raise ValueError if missing."""
    target = resolve_runtime_target(task, runtime_target)
    module = _runtime_module_name(target)
    path = _runtime_bin_exists(task, runtime_target=target)
    if not path:
        if try_auto_build_runtime(reason='算法任务启动', runtime_target=target):
            path = _runtime_bin_exists(task, runtime_target=target)
    if not path:
        expected = resolve_runtime_bin(task, runtime_target=target)
        if target in ASCEND_RUNTIME_TARGETS:
            raise ValueError(
                f'{module} 二进制不存在: {expected}。请在昇腾设备执行 '
                f'bash {module}/install_linux.sh build，或设置 {runtime_bin_env_key(target)}'
            )
        raise ValueError(
            f'{module} 二进制不存在: {expected}。'
            f'请先执行 VIDEO/scripts/ensure_runtime_cpp.sh，'
            f'并确认 EASYAIOT_RUNTIME_TARGET={target}'
        )
    if not os.access(path, os.X_OK):
        raise ValueError(f'RUNTIME 二进制不可执行: {path}')
    return path


def _parse_version_file(path: Path) -> dict:
    data = {}
    if not path.is_file():
        return data
    try:
        for line in path.read_text(encoding='utf-8', errors='ignore').splitlines():
            line = line.strip()
            if not line or line.startswith('#') or '=' not in line:
                continue
            key, _, value = line.partition('=')
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key:
                data[key] = value
    except Exception as e:
        logger.warning('解析 VERSION 失败 %s: %s', path, e)
    return data


def read_runtime_version_info(
    task: Optional[AlgorithmTask] = None, *, runtime_target: Optional[str] = None
) -> dict:
    """读取本机 RUNTIME 版本信息（VERSION 文件 / deploy.env / 二进制旁）。"""
    target = resolve_runtime_target(task, runtime_target)
    module = _runtime_module_name(target)
    apply_runtime_deploy_env(target)
    bin_path = _runtime_bin_exists(task, runtime_target=target)
    root = _repo_root()
    candidates = []
    if bin_path:
        bin_p = Path(bin_path)
        candidates.append(bin_p.parent / 'VERSION')
        # /opt/easyaiot/RUNTIME/bin/RUNTIME → /opt/easyaiot/RUNTIME/VERSION
        if bin_p.parent.name == 'bin':
            candidates.append(bin_p.parent.parent / 'VERSION')
    candidates.extend([
        root / module / 'build' / 'VERSION',
        root / module / 'VERSION',
        Path('/opt/easyaiot') / module / 'VERSION',
        Path('/opt/easyaiot') / module / 'build' / 'VERSION',
    ])

    parsed = {}
    version_file = None
    for cand in candidates:
        parsed = _parse_version_file(cand)
        if parsed.get('version'):
            version_file = str(cand)
            break

    version = (
        parsed.get('version')
        or (os.getenv('RUNTIME_VERSION') or '').strip()
        or None
    )
    return {
        'ready': bool(bin_path),
        'target': target,
        'module': module,
        'hardwareOnly': target in HARDWARE_RUNTIME_TARGETS,
        'binPath': bin_path,
        'version': version,
        'git': parsed.get('git') or (os.getenv('RUNTIME_GIT') or '').strip() or None,
        'builtAt': parsed.get('built_at') or (os.getenv('RUNTIME_BUILT_AT') or '').strip() or None,
        'arch': parsed.get('arch'),
        'buildMode': parsed.get('build_mode'),
        'ort': parsed.get('ort'),
        'source': parsed.get('source'),
        'versionFile': version_file,
    }


def _task_devices(task: AlgorithmTask) -> List[Device]:
    return list(getattr(task, 'devices', None) or [])


def _resolve_rtsp_url(device: Device) -> str:
    for attr in ('source', 'rtsp_direct'):
        val = (getattr(device, attr, None) or '').strip()
        if val.startswith('rtsp://') or val.startswith('rtsps://') or val.startswith('rtmp://'):
            return val
    source = (device.source or '').strip()
    if source.lower().startswith('gb28181://'):
        return resolve_gb28181_source(source, logger=logger) or ''
    return source


def _device_has_active_cpp_realtime_algo(device_id: str) -> bool:
    """设备是否绑定启用的 cpp realtime 算法任务（forward 需改拉子码流）。"""
    if not device_id:
        return False
    try:
        tasks = (
            AlgorithmTask.query
            .filter(
                AlgorithmTask.is_enabled.is_(True),
                AlgorithmTask.task_type == 'realtime',
            )
            .all()
        )
    except Exception as e:
        logger.warning('query algo for forward substream failed device=%s: %s', device_id, e)
        return False
    for task in tasks:
        if normalize_executor(getattr(task, 'executor', None)) != 'cpp':
            continue
        for bound in (getattr(task, 'devices', None) or []):
            if getattr(bound, 'id', None) == device_id:
                return True
    return False


def _is_substream_rtsp_url(url: str) -> bool:
    u = (url or '').strip()
    if not u:
        return False
    m = re.search(r'/Streaming/Channels/(\d+)(?:\?|$)', u, re.I)
    if m:
        return int(m.group(1)) % 10 >= 2
    qs = parse_qs(urlparse(u).query, keep_blank_values=True)
    for key in ('subtype',):
        for val in qs.get(key) or []:
            try:
                if int(val) >= 1:
                    return True
            except (TypeError, ValueError):
                pass
    if re.search(r'/\d+/2(?:/|$|\?)', u):
        return True
    if re.search(r'/media/video2(?:/|$|\?)', u, re.I):
        return True
    if re.search(r'/stream2(?:/|$|&|\?)', u, re.I):
        return True
    return False


def _derive_substream_rtsp_url(main_url: str) -> Optional[str]:
    """从主码流 URL 推导子码流 URL；无法识别时返回 None。"""
    u = (main_url or '').strip()
    if not u or _is_substream_rtsp_url(u):
        return u or None

    m = re.search(r'(/Streaming/Channels/)(\d+)(\b)', u, re.I)
    if m:
        sid = int(m.group(2))
        if sid % 10 == 1:
            return u[:m.start(2)] + str(sid + 1) + u[m.end(2):]
        return u

    parsed = urlparse(u)
    qs = parse_qs(parsed.query, keep_blank_values=True)
    if 'subtype' in qs:
        try:
            subtype = int((qs['subtype'] or ['0'])[0])
        except (TypeError, ValueError):
            return None
        if subtype == 0:
            qs['subtype'] = ['1']
            pairs = [(k, v) for k, vals in qs.items() for v in vals]
            return urlunparse(parsed._replace(query=urlencode(pairs)))
        return u

    m2 = re.search(r'^(rtsp://[^/]+/\d+)/1(\?.*)?$', u, re.I)
    if m2:
        return f'{m2.group(1)}/2' + (m2.group(2) or '')

    if re.search(r'/media/video1\b', u, re.I):
        return re.sub(r'/media/video1\b', '/media/video2', u, flags=re.I)

    if re.search(r'/stream1\b', u, re.I):
        return re.sub(r'/stream1\b', '/stream2', u, flags=re.I)

    return None


def resolve_algo_rtsp_url(device: Device) -> str:
    """
    算法 realtime（AI ai/）RTSP：与 VIDEO 一致使用主码流，保证叠框清晰、坐标准确。
    forward copy 与 AI 解码争用主码流时，NVR 通常可承受单路双连接。
    """
    url = _resolve_rtsp_url(device)
    source = (getattr(device, 'source', None) or '').strip()
    if (
        source.lower().startswith('gb28181://')
        and url.lower().startswith(('rtmp://', 'rtmps://'))
    ):
        rtsp_url = resolve_gb28181_alternate_pull_url(
            source,
            url,
            prefer_schemes=('rtsp', 'rtsps'),
            logger=logger,
        )
        if rtsp_url:
            return rtsp_url
    return url


def _resolve_available_device_urls(
    devices: List[Device],
) -> Tuple[List[Device], Dict[str, str]]:
    available: List[Device] = []
    resolved: Dict[str, str] = {}
    for device in devices:
        url = resolve_algo_rtsp_url(device)
        if not url:
            logger.warning(
                '跳过无可用视频流的设备 device_id=%s name=%s',
                getattr(device, 'id', None),
                getattr(device, 'name', None),
            )
            continue
        available.append(device)
        resolved[str(device.id)] = url
    return available, resolved


def resolve_forward_rtsp_url(device: Device) -> str:
    """
    推流转发（原画 live/）RTSP：始终主码流，保证预览 OSD 最低延迟。
    有 AI 任务时由算法走子码流，避免双拉主码流。
    """
    return _resolve_rtsp_url(device)


def _default_builtin_model_name(model_id: int) -> Optional[str]:
    """Align with VIDEO realtime defaults: -1 yolo11n, -2 yolov8n, -3 yolo26n."""
    return {
        -1: 'yolo11n',
        -2: 'yolov8n',
        -3: 'yolo26n',
    }.get(int(model_id))


def _ensure_onnx_script() -> Path:
    script = _repo_root() / 'RUNTIME' / 'scripts' / 'ensure_onnx_model.py'
    if script.is_file():
        return script
    return Path(__file__).resolve().parents[2] / 'scripts' / 'ensure_onnx_model.py'


def _python_for_export() -> str:
    """Prefer a Python that has ultralytics (VIDEO/base conda), not bare system python."""
    for key in ('RUNTIME_PYTHON', 'EASYAIOT_PYTHON', 'VIDEO_PYTHON'):
        cand = (os.getenv(key) or '').strip()
        if cand and Path(cand).is_file():
            return cand
    for cand in (
        '/home/ubuntu/miniconda3/bin/python',
        str(Path.home() / 'miniconda3' / 'bin' / 'python'),
        str(Path.home() / 'anaconda3' / 'bin' / 'python'),
        '/opt/conda/bin/python',
        sys.executable or '',
        'python3',
    ):
        if not cand:
            continue
        p = Path(cand) if cand.startswith('/') else None
        if p is not None and not p.is_file():
            continue
        return cand
    return 'python3'


def _export_pt_to_onnx(pt_path: Path, onnx_path: Path, *, force: bool = False) -> Optional[Path]:
    """使用独立 Python 进程导出 ONNX，避免向 VIDEO 进程加载推理库。"""
    script = _ensure_onnx_script()
    if not script.is_file():
        logger.warning('ensure_onnx_model.py missing: %s', script)
        return onnx_path if onnx_path.is_file() else None
    if onnx_path.is_file() and not force:
        try:
            if (not pt_path.is_file()) or onnx_path.stat().st_mtime >= pt_path.stat().st_mtime:
                return onnx_path
        except OSError:
            pass
    py = _python_for_export()
    cmd = [
        py,
        str(script),
        '--input', str(pt_path if pt_path.is_file() else pt_path.name),
        '--output', str(onnx_path),
    ]
    if force:
        cmd.append('--force')
    logger.info('RUNTIME model export: %s', ' '.join(cmd))
    try:
        completed = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=int(os.getenv('RUNTIME_ONNX_EXPORT_TIMEOUT', '600') or '600'),
            check=False,
        )
        if completed.stdout:
            logger.info('ensure_onnx stdout: %s', completed.stdout.strip()[-2000:])
        if completed.returncode != 0:
            logger.error(
                'ensure_onnx failed rc=%s stderr=%s',
                completed.returncode,
                (completed.stderr or '')[-2000:],
            )
            return onnx_path if onnx_path.is_file() else None
    except Exception as e:
        logger.error('ensure_onnx exception: %s', e)
        return onnx_path if onnx_path.is_file() else None
    return onnx_path if onnx_path.is_file() else None


def _pick_names(onnx_path: Path, fallback: Path) -> str:
    sibling = onnx_path.with_suffix('.names')
    if sibling.is_file():
        return str(sibling)
    if fallback.is_file():
        return str(fallback)
    remote = Path('/opt/easyaiot/RUNTIME/models/coco.names')
    if remote.is_file():
        return str(remote)
    return str(fallback)


def _resolve_builtin_onnx(stem: str, model_dir: Optional[Path] = None) -> Tuple[str, str]:
    """Resolve built-in yolo11n / yolov8n / yolo26n to onnx (+ names)."""
    root = _repo_root()
    video_root = Path(__file__).resolve().parents[2]
    default_names = (model_dir or root / 'RUNTIME' / 'models') / 'coco.names'
    search_dirs = [default_names.parent, video_root, video_root / 'data' / 'models' / 'builtin']
    if model_dir is None:
        search_dirs.insert(1, Path('/opt/easyaiot/RUNTIME/models'))
    # Prefer existing onnx
    for d in search_dirs:
        cand = d / f'{stem}.onnx'
        if cand.is_file():
            return str(cand), _pick_names(cand, default_names)
    # Export from .pt if present (or let ultralytics download by name)
    runtime_models_dir = default_names.parent
    if model_dir is not None or not runtime_models_dir.is_dir() or not os.access(runtime_models_dir, os.W_OK):
        # 容器内 RUNTIME 以只读方式挂载时，导出到可写的 VIDEO 数据目录
        runtime_models_dir = video_root / 'data' / 'models' / 'builtin'
    onnx_out = runtime_models_dir / f'{stem}.onnx'
    onnx_out.parent.mkdir(parents=True, exist_ok=True)
    pt_candidates = []
    for d in search_dirs:
        pt_candidates.append(d / f'{stem}.pt')
    pt_candidates.append(Path(f'{stem}.pt'))  # bare name → ultralytics download
    pt_src = next((p for p in pt_candidates if p.is_file()), Path(f'{stem}.pt'))
    exported = _export_pt_to_onnx(pt_src, onnx_out)
    if exported and exported.is_file():
        return str(exported), _pick_names(exported, default_names)
    # Last resort: historical default
    legacy = default_names.parent / 'yolov11n.onnx'
    if legacy.is_file():
        logger.warning('builtin %s onnx missing, fallback %s', stem, legacy)
        return str(legacy), _pick_names(legacy, default_names)
    raise ValueError(f'无法解析内置模型 {stem} 的 ONNX（请安装 ultralytics 并允许导出）')


def _resolve_custom_model_dir(model_id: int, prefer_cluster: bool) -> Optional[Path]:
    root = _repo_root()
    video_root = Path(__file__).resolve().parents[2]
    candidates: List[Path] = []
    if prefer_cluster:
        try:
            lib = str((root / '.scripts' / 'lib').resolve())
            if lib not in sys.path:
                sys.path.insert(0, lib)
            from model_resolver import get_model_cluster_dir  # type: ignore
            candidates.append(Path(get_model_cluster_dir(model_id)))
        except Exception as e:
            logger.debug('cluster model dir unavailable: %s', e)
    candidates.append(video_root / 'data' / 'models' / str(model_id))
    candidates.append(Path('/opt/easyaiot/VIDEO/data/models') / str(model_id))
    for d in candidates:
        if d.is_dir():
            return d
    return candidates[0] if candidates else None


def _resolve_dir_to_onnx(model_dir: Path, default_names: Path) -> Optional[Tuple[str, str]]:
    if not model_dir.is_dir():
        # Still allow canonical remote path for Agent nodes
        canonical = model_dir / 'model.onnx'
        return str(canonical), _pick_names(canonical, default_names)

    onnx_matches = sorted(model_dir.glob('*.onnx')) + sorted(model_dir.glob('*.ONNX'))
    # Prefer model.onnx
    preferred = [p for p in onnx_matches if p.name.lower() == 'model.onnx']
    if preferred:
        return str(preferred[0]), _pick_names(preferred[0], default_names)
    if onnx_matches:
        return str(onnx_matches[0]), _pick_names(onnx_matches[0], default_names)

    pt_matches = sorted(model_dir.glob('*.pt')) + sorted(model_dir.glob('*.PT'))
    preferred_pt = [p for p in pt_matches if p.name.lower() in ('model.pt', 'best.pt', 'weights.pt')]
    pt = preferred_pt[0] if preferred_pt else (pt_matches[0] if pt_matches else None)
    if pt is None:
        return None
    onnx_out = model_dir / 'model.onnx'
    exported = _export_pt_to_onnx(pt, onnx_out)
    if exported and exported.is_file():
        return str(exported), _pick_names(exported, default_names)
    return None


_EXPORT_BUCKET = 'export-bucket'
# 模型权重允许存放的桶：上传入口固定 models，导出入口固定 export-bucket/exports
_KNOWN_MODEL_BUCKETS = frozenset({'models', _EXPORT_BUCKET, 'exports'})


def _fetch_model_record(model_id: int) -> Optional[dict]:
    """获取模型注册信息（含 ONNX / RKNN / BModel 权重与类别）。

    优先调用模型服务 HTTP API（标准/集群形态即 AI 模块；edge 形态回环本机
    VIDEO 自己的 /model/{id}），失败时回退 VIDEO 库本地 model 表（edge 种子）。
    """
    import requests
    from app.utils.service_urls import resolve_model_service_base_url

    base_url = resolve_model_service_base_url().rstrip('/')
    try:
        resp = requests.get(
            f'{base_url}/model/{int(model_id)}',
            headers={'X-Authorization': f'Bearer {os.getenv("JWT_TOKEN", "")}'},
            timeout=5,
        )
        if resp.status_code == 200:
            payload = resp.json() or {}
            data = payload.get('data') or {}
            if payload.get('code') == 0 and data:
                return data
        logger.warning('模型注册信息获取失败 model_id=%s http=%s', model_id, resp.status_code)
    except Exception as e:
        logger.warning('模型注册信息 HTTP 获取异常 model_id=%s: %s', model_id, e)

    try:
        from models import AiModel
        row = AiModel.query.get(int(model_id))
        if row is not None:
            return {
                'id': row.id,
                'name': row.name,
                'model_path': row.model_path,
                'onnx_model_path': row.onnx_model_path,
                'rknn_model_path': getattr(row, 'rknn_model_path', None),
                'bmodel_path': getattr(row, 'bmodel_path', None),
                'tensorrt_model_path': row.tensorrt_model_path,
                'class_names': row.class_names,
                'selected_class_names': row.selected_class_names,
            }
    except Exception as e:
        logger.debug('本地 model 表回退查询失败 model_id=%s: %s', model_id, e)
    return None


def _record_class_names(record: dict) -> List[str]:
    """取模型完整类别（按训练索引顺序）；缺失时退回选中类别。"""
    raw = record.get('class_names')
    if not raw:
        raw = record.get('selected_class_names')
    if isinstance(raw, str):
        try:
            raw = json.loads(raw)
        except Exception:
            raw = None
    if isinstance(raw, dict):
        try:
            raw = [raw[k] for k in sorted(raw, key=lambda x: int(x))]
        except Exception:
            raw = list(raw.values())
    if isinstance(raw, (list, tuple)):
        return [str(x).strip() for x in raw if str(x).strip()]
    return []


def _write_names_file(model_dir: Path, record: dict) -> Optional[Path]:
    """按模型类别写 model.names（与 model.onnx 同名配对，供 RUNTIME classes_path）。"""
    names = _record_class_names(record)
    if not names:
        return None
    names_path = model_dir / 'model.names'
    try:
        names_path.write_text('\n'.join(names) + '\n', encoding='utf-8')
        return names_path
    except OSError as e:
        logger.warning('写入 %s 失败: %s', names_path, e)
        return None


def _resolve_object_ref_candidates(ref: str) -> List[Tuple[str, str]]:
    """把模型注册的权重路径解析为候选 (bucket, key) 列表。

    支持 /api/v1/buckets/{bucket}/objects/download?prefix={key} 完整 URL 与
    bucket/key 相对路径；exports/ 前缀按 AI 导出约定映射到 export-bucket。
    首段不是已知模型桶名的相对路径（如手工登记的 yolo/yolov8/onnx/x.onnx
    纯对象键）默认归 models 桶，并保留按桶名解释的候选兜底。
    """
    ref = (ref or '').strip()
    if not ref:
        return []
    if '/buckets/' in ref:
        parsed = urlparse(ref)
        parts = parsed.path.split('/')
        if len(parts) >= 5 and parts[3] == 'buckets':
            query = parse_qs(parsed.query)
            key = query.get('prefix', [None])[0]
            if key:
                from urllib.parse import unquote
                return [(parts[4], unquote(key))]
        return []
    if ref.startswith('/') or ref.startswith('http'):
        return []
    if ref.startswith('exports/'):
        # AI 模型导出固定上传 export-bucket，onnx_model_path 仅存相对 object key
        return [(_EXPORT_BUCKET, ref), ('exports', ref.split('/', 1)[1])]
    if '/' not in ref:
        return [('models', ref)]
    bucket, key = ref.split('/', 1)
    if bucket in _KNOWN_MODEL_BUCKETS:
        return [(bucket, key)]
    return [('models', ref), (bucket, key)]


def _materialize_model_files(
    model_id: int, model_dir: Path, default_names: Path
) -> Optional[Tuple[str, str]]:
    """本地目录缺权重时，从模型注册表自动拉取，训练完即可直接建任务。

    优先拉 onnx_model_path（AI「模型导出」产物，存于 export-bucket）；
    没有则拉 model_path 的 .pt 并现场导出 ONNX。下载经 ModelService，
    RustFS/MinIO（S3）与 mini 本地存储两种形态均可用。
    返回 (onnx_path, names_path)；失败返回 None（沿用原错误提示路径）。
    """
    record = _fetch_model_record(model_id)
    if not record:
        logger.warning('模型 %s 无注册信息，无法自动拉取权重', model_id)
        return None

    try:
        model_dir.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        logger.warning('模型目录创建失败 %s: %s', model_dir, e)
        return None

    # 类别文件先落盘：model.onnx 会自动配对同名 model.names
    _write_names_file(model_dir, record)

    def _try_download(ref: str, dest: Path) -> bool:
        try:
            from app.services.minio_service import ModelService
        except Exception as e:
            logger.warning('对象存储服务不可用，跳过拉取: %s', e)
            return False
        for bucket, key in _resolve_object_ref_candidates(ref):
            try:
                ok, err = ModelService.download_from_minio(bucket, key, str(dest))
            except Exception as e:
                ok, err = False, str(e)
            if ok and dest.is_file() and dest.stat().st_size > 0:
                logger.info('模型权重已自动拉取: %s/%s -> %s', bucket, key, dest)
                return True
            if dest.exists():
                try:
                    dest.unlink()
                except OSError:
                    pass
            if ok:
                return False
            logger.info('权重候选 %s/%s 拉取失败: %s', bucket, key, err)
        return False

    onnx_ref = (record.get('onnx_model_path') or '').strip()
    onnx_out = model_dir / 'model.onnx'
    if onnx_ref and _try_download(onnx_ref, onnx_out):
        return str(onnx_out), _pick_names(onnx_out, default_names)

    pt_ref = (record.get('model_path') or '').strip()
    pt_out = model_dir / 'model.pt'
    if pt_ref and pt_ref.lower().endswith('.pt') and _try_download(pt_ref, pt_out):
        exported = _export_pt_to_onnx(pt_out, onnx_out)
        if exported and exported.is_file():
            return str(exported), _pick_names(exported, default_names)

    logger.warning('模型 %s 未能从注册表拉取到可用权重 (onnx=%s pt=%s)', model_id, onnx_ref, pt_ref)
    return None


def _resolve_single_model_path(
    mid_int: int, *, prefer_cluster: bool, default_names: Path, model_dir: Optional[Path] = None
) -> Optional[Tuple[str, str]]:
    """Resolve one model id → (onnx_path, names_path); None if unresolvable."""
    root = _repo_root()
    builtin = _default_builtin_model_name(mid_int)
    if builtin:
        if prefer_cluster:
            remote_models = model_dir or Path('/opt/easyaiot/RUNTIME/models')
            return str(remote_models / f'{builtin}.onnx'), str(remote_models / 'coco.names')
        try:
            return _resolve_builtin_onnx(builtin, model_dir)
        except Exception as e:
            logger.warning('builtin model %s resolve failed: %s', builtin, e)
            return None

    if mid_int <= 0:
        return None

    # cluster resolver may return a file path directly
    if prefer_cluster:
        try:
            lib = str((root / '.scripts' / 'lib').resolve())
            if lib not in sys.path:
                sys.path.insert(0, lib)
            from model_resolver import try_resolve_cluster_model_path  # type: ignore
            found = try_resolve_cluster_model_path(mid_int)
            if found:
                found_p = Path(found)
                if found_p.suffix.lower() == '.onnx' and found_p.is_file():
                    return str(found_p), _pick_names(found_p, default_names)
                if found_p.suffix.lower() == '.pt' and found_p.is_file():
                    onnx_out = found_p.with_suffix('.onnx')
                    exported = _export_pt_to_onnx(found_p, onnx_out)
                    if exported and exported.is_file():
                        return str(exported), _pick_names(exported, default_names)
        except Exception as e:
            logger.debug('cluster file resolve skip: %s', e)

    model_dir = _resolve_custom_model_dir(mid_int, prefer_cluster=prefer_cluster)
    if model_dir is not None:
        if model_dir.is_dir():
            resolved = _resolve_dir_to_onnx(model_dir, default_names)
            if resolved:
                return resolved
        # 本地目录缺失或无权重：从模型注册表自动拉取（集群走 sync-to-cluster 预同步）
        if not prefer_cluster:
            materialized = _materialize_model_files(mid_int, model_dir, default_names)
            if materialized:
                return materialized
        if not model_dir.is_dir():
            # Still allow canonical remote path for Agent nodes
            canonical = model_dir / 'model.onnx'
            return str(canonical), _pick_names(canonical, default_names)
    return None


def _resolve_models_with_ids(
    task: AlgorithmTask, prefer_cluster: bool = False, *, model_dir: Optional[Path] = None
) -> List[Tuple[Optional[int], str, str]]:
    """Resolve task.model_ids → [(business_model_id, onnx_path, names_path), ...].

    Supports:
      - builtin ids: -1 yolo11n, -2 yolov8n, -3 yolo26n (.pt auto-exported to onnx)
      - custom positive ids: cluster/local dir, prefer .onnx else export .pt
    Returns at least one model; unresolvable ids are skipped (首个模型即 [ai] 主模型，
    其余按 model_path_<i> / classes_path_<i> 写入，RUNTIME 内多模型聚合推理）。
    """
    root = _repo_root()
    default_names = (model_dir or root / 'RUNTIME' / 'models') / 'coco.names'
    remote_default_names = default_names if model_dir else Path('/opt/easyaiot/RUNTIME/models/coco.names')
    env_model = (os.getenv('RUNTIME_MODEL_PATH') or '').strip()
    env_names = (os.getenv('RUNTIME_CLASSES_PATH') or '').strip()

    model_ids: list = []
    raw = task.model_ids
    if raw:
        try:
            model_ids = json.loads(raw) if isinstance(raw, str) else list(raw)
        except Exception:
            model_ids = []

    parsed_model_ids: List[int] = []
    resolved: List[Tuple[Optional[int], str, str]] = []
    for mid in model_ids:
        try:
            mid_int = int(mid)
        except Exception:
            continue
        parsed_model_ids.append(mid_int)
        pair = _resolve_single_model_path(
            mid_int, prefer_cluster=prefer_cluster, default_names=default_names, model_dir=model_dir,
        )
        if pair:
            resolved.append((mid_int, pair[0], pair[1]))

    if resolved:
        return resolved

    if parsed_model_ids:
        raise ValueError(f'任务模型均无法解析: {parsed_model_ids}')

    if prefer_cluster:
        remote_default_onnx = remote_default_names.parent / 'yolo11n.onnx'
        if not remote_default_onnx.is_file():
            remote_default_onnx = remote_default_names.parent / 'yolov11n.onnx'
        if remote_default_onnx.is_file():
            names = str(remote_default_names if remote_default_names.is_file() else (env_names or remote_default_names))
            fallback_id = parsed_model_ids[0] if parsed_model_ids else None
            return [(fallback_id, str(remote_default_onnx), names)]

    if env_model:
        p = Path(env_model)
        if p.suffix.lower() == '.pt':
            exported = _export_pt_to_onnx(p, p.with_suffix('.onnx'))
            if exported and exported.is_file():
                fallback_id = parsed_model_ids[0] if parsed_model_ids else None
                return [(fallback_id, str(exported), (env_names or _pick_names(exported, default_names)))]
        fallback_id = parsed_model_ids[0] if parsed_model_ids else None
        return [(fallback_id, env_model, (env_names or str(default_names)))]

    # Final fallback: ensure yolo11n onnx exists
    try:
        path, names = _resolve_builtin_onnx('yolo11n', model_dir)
        fallback_id = parsed_model_ids[0] if parsed_model_ids else None
        return [(fallback_id, path, names)]
    except Exception:
        pass
    default_onnx = default_names.parent / 'yolo11n.onnx'
    if not default_onnx.is_file():
        legacy = default_names.parent / 'yolov11n.onnx'
        if legacy.is_file():
            default_onnx = legacy
    fallback_id = parsed_model_ids[0] if parsed_model_ids else None
    return [(fallback_id, str(default_onnx), env_names or str(default_names))]


def _rknn_names_path(model_path: Path, default_names: Path) -> str:
    for suffix in ('.names', '.txt'):
        candidate = model_path.with_suffix(suffix)
        if candidate.is_file():
            return str(candidate)
    sibling = model_path.parent / 'model.names'
    return str(sibling if sibling.is_file() else default_names)


def _resolve_rknn_models_with_ids(
    task: AlgorithmTask, prefer_cluster: bool = False, *, target: str
) -> List[Tuple[Optional[int], str, str]]:
    """按芯片解析 RKNN 专用模型；绝不接受 ONNX/PT，也不做 CPU 回退。"""
    from app.services.runtime_placement_service import local_cached_models, resolve_local_native_model

    root = _repo_root()
    module = runtime_module_name(target)
    module_root = root / module
    model_name = f'yolov8n-{target}-int8.rknn'
    default_names = module_root / 'models' / 'coco.names'
    env_names = (os.getenv(f'RUNTIME_{target.upper()}_CLASSES_PATH') or os.getenv('RUNTIME_CLASSES_PATH') or '').strip()
    if env_names:
        default_names = Path(env_names)

    raw = getattr(task, 'model_ids', None)
    try:
        model_ids = json.loads(raw) if isinstance(raw, str) else list(raw or [])
    except Exception:
        model_ids = []

    resolved: List[Tuple[Optional[int], str, str]] = []
    unresolved: List[int] = []
    for value in model_ids:
        try:
            model_id = int(value)
        except (TypeError, ValueError):
            continue
        if model_id < 0:
            # RKNN 默认模型契约明确对应 YOLOv8n；其它内置 ONNX 模型不能冒充兼容。
            if model_id != -2:
                unresolved.append(model_id)
                continue
            env_model = (os.getenv(f'RUNTIME_{target.upper()}_MODEL_PATH') or '').strip()
            candidates = [
                Path(env_model) if env_model and (prefer_cluster or Path(env_model).is_file()) else None,
                Path('/opt/easyaiot') / module / 'models' / model_name,
                module_root / 'models' / model_name,
            ]
            model_path = next((path for path in candidates if path and (prefer_cluster or path.is_file())), None)
            if model_path is None:
                unresolved.append(model_id)
                continue
            resolved.append((model_id, str(model_path), _rknn_names_path(model_path, default_names)))
            continue

        if model_id <= 0:
            unresolved.append(model_id)
            continue
        model_dir = _resolve_custom_model_dir(model_id, prefer_cluster=prefer_cluster)
        if model_dir is None:
            unresolved.append(model_id)
            continue
        if not prefer_cluster:
            materialized = resolve_local_native_model(model_id, target, model_dir, default_names)
            if materialized:
                resolved.append((model_id, materialized[0], materialized[1]))
                continue
        elif (model_path := next(local_cached_models(model_dir, target), None)) is not None:
            resolved.append((model_id, str(model_path), _rknn_names_path(model_path, default_names)))
            continue
        if prefer_cluster:
            resolved.append((model_id, str(model_dir / 'model.rknn'), str(model_dir / 'model.names')))
            continue
        unresolved.append(model_id)

    if unresolved:
        raise ValueError(
            f'{target.upper()} 任务模型不可用: {unresolved}。只接受 Rockchip 优化版 YOLOv8n INT8 .rknn；'
            f'内置模型请选择 yolov8n，业务模型请上传 .rknn 权重'
        )
    if resolved:
        return resolved

    env_model = (os.getenv(f'RUNTIME_{target.upper()}_MODEL_PATH') or '').strip()
    if env_model and env_model.lower().endswith('.rknn'):
        model_path = Path(env_model)
        if prefer_cluster or model_path.is_file():
            return [(None, str(model_path), _rknn_names_path(model_path, default_names))]
    raise ValueError(f'{target.upper()} 算法任务必须选择至少一个可用的 .rknn 模型，不提供 ONNX/CPU 回退')


def _bmodel_names_path(model_path: Path, default_names: Path) -> str:
    for suffix in ('.names', '.txt'):
        candidate = model_path.with_suffix(suffix)
        if candidate.is_file():
            return str(candidate)
    sibling = model_path.parent / 'model.names'
    return str(sibling if sibling.is_file() else default_names)


def _resolve_bmodel_models_with_ids(
    task: AlgorithmTask, prefer_cluster: bool = False, *, target: str = RUNTIME_TARGET_BM1688
) -> List[Tuple[Optional[int], str, str]]:
    """解析与 Sophon 运行时对应的 BModel，最终由目标芯片的 BMRuntime 校验权重。"""
    from app.services.runtime_placement_service import local_cached_models, resolve_local_native_model

    chip = target.upper()
    module = runtime_module_name(target)
    module_root = _repo_root() / module
    builtin_name = {
        RUNTIME_TARGET_BM1684: 'yolov8n-bm1684.bmodel',
        RUNTIME_TARGET_BM1688: 'yolov8n-bm1688-int8-4b.bmodel',
    }[target]
    default_names = module_root / 'models' / 'coco.names'
    env_names = (
        os.getenv(f'RUNTIME_{chip}_CLASSES_PATH')
        or (os.getenv('RUNTIME_CLASSES_PATH') if target == RUNTIME_TARGET_BM1688 else None)
        or ''
    ).strip()
    if env_names:
        default_names = Path(env_names)

    raw = getattr(task, 'model_ids', None)
    try:
        model_ids = json.loads(raw) if isinstance(raw, str) else list(raw or [])
    except Exception:
        model_ids = []

    resolved: List[Tuple[Optional[int], str, str]] = []
    unresolved: List[int] = []
    for value in model_ids:
        try:
            model_id = int(value)
        except (TypeError, ValueError):
            continue
        if model_id < 0:
            if model_id != -2:
                unresolved.append(model_id)
                continue
            env_model = (os.getenv(f'RUNTIME_{chip}_MODEL_PATH') or '').strip()
            candidates = [
                Path(env_model) if env_model and (prefer_cluster or Path(env_model).is_file()) else None,
                Path('/opt/easyaiot') / module / 'models' / builtin_name,
                module_root / 'models' / builtin_name,
            ]
            model_path = next(
                (path for path in candidates if path and (prefer_cluster or path.is_file())),
                None,
            )
            if model_path is None:
                unresolved.append(model_id)
                continue
            resolved.append((model_id, str(model_path), _bmodel_names_path(model_path, default_names)))
            continue

        if model_id <= 0:
            unresolved.append(model_id)
            continue
        model_dir = _resolve_custom_model_dir(model_id, prefer_cluster=prefer_cluster)
        if model_dir is None:
            unresolved.append(model_id)
            continue
        if not prefer_cluster:
            materialized = resolve_local_native_model(model_id, target, model_dir, default_names)
            if materialized:
                resolved.append((model_id, materialized[0], materialized[1]))
                continue
        elif (model_path := next(local_cached_models(model_dir, target), None)) is not None:
            resolved.append((model_id, str(model_path), _bmodel_names_path(model_path, default_names)))
            continue
        if prefer_cluster:
            resolved.append((model_id, str(model_dir / 'model.bmodel'), str(model_dir / 'model.names')))
            continue
        unresolved.append(model_id)

    if unresolved:
        raise ValueError(
            f'{chip} 任务模型不可用: {unresolved}。请上传由目标芯片编译的 .bmodel；'
            '内置模型请选择 yolov8n，业务模型请上传 .bmodel 权重'
        )
    if resolved:
        return resolved

    env_model = (os.getenv(f'RUNTIME_{chip}_MODEL_PATH') or '').strip()
    if env_model.lower().endswith('.bmodel'):
        model_path = Path(env_model)
        if prefer_cluster or model_path.is_file():
            return [(None, str(model_path), _bmodel_names_path(model_path, default_names))]
    raise ValueError(f'{chip} 算法任务必须选择至少一个可用的 .bmodel 模型，不提供 ONNX/CPU 回退')


def _tensorrt_names_path(model_path: Path, default_names: Path) -> str:
    for suffix in ('.names', '.txt'):
        candidate = model_path.with_suffix(suffix)
        if candidate.is_file():
            return str(candidate)
    sibling = model_path.parent / 'model.names'
    return str(sibling if sibling.is_file() else default_names)


def _resolve_tensorrt_models_with_ids(
    task: AlgorithmTask, prefer_cluster: bool = False
) -> List[Tuple[Optional[int], str, str]]:
    """解析 NVIDIA 专用静态 engine；不接受 ONNX/PT，也不进行现场构建。"""
    from app.services.runtime_placement_service import local_cached_models, resolve_local_native_model

    module_root = _repo_root() / 'RUNTIME-NVIDIA'
    default_names = module_root / 'models' / 'coco.names'
    env_names = (
        os.getenv('RUNTIME_NVIDIA_CLASSES_PATH')
        or os.getenv('RUNTIME_CLASSES_PATH')
        or ''
    ).strip()
    if env_names:
        default_names = Path(env_names)
    raw = getattr(task, 'model_ids', None)
    try:
        model_ids = json.loads(raw) if isinstance(raw, str) else list(raw or [])
    except Exception:
        model_ids = []
    resolved: List[Tuple[Optional[int], str, str]] = []
    unresolved: List[int] = []
    for value in model_ids:
        try:
            model_id = int(value)
        except (TypeError, ValueError):
            continue
        if model_id < 0:
            if model_id != -2:
                unresolved.append(model_id)
                continue
            env_model = (os.getenv('RUNTIME_NVIDIA_MODEL_PATH') or '').strip()
            candidates = [
                Path(env_model) if env_model and (prefer_cluster or Path(env_model).is_file()) else None,
                Path('/opt/easyaiot/RUNTIME-NVIDIA/models/yolov8n-nvidia-fp16.engine'),
                module_root / 'models' / 'yolov8n-nvidia-fp16.engine',
            ]
            model_path = next(
                (candidate for candidate in candidates
                 if candidate and (prefer_cluster or candidate.is_file())),
                None,
            )
            if model_path is None:
                unresolved.append(model_id)
                continue
            resolved.append((model_id, str(model_path),
                             _tensorrt_names_path(model_path, default_names)))
            continue
        if model_id <= 0:
            unresolved.append(model_id)
            continue
        model_dir = _resolve_custom_model_dir(model_id, prefer_cluster=prefer_cluster)
        if model_dir is None:
            unresolved.append(model_id)
            continue
        if not prefer_cluster:
            materialized = resolve_local_native_model(model_id, RUNTIME_TARGET_NVIDIA, model_dir, default_names)
            if materialized:
                resolved.append((model_id, materialized[0], materialized[1]))
                continue
        elif (model_path := next(local_cached_models(model_dir, RUNTIME_TARGET_NVIDIA), None)) is not None:
            resolved.append((model_id, str(model_path), _tensorrt_names_path(model_path, default_names)))
            continue
        unresolved.append(model_id)
    if unresolved:
        raise ValueError(
            f'NVIDIA 任务模型不可用: {unresolved}。只接受在目标盒子构建的静态 '
            '.engine/.plan；内置模型请选择 yolov8n，业务模型请登记 TensorRT engine'
        )
    if resolved:
        return resolved
    env_model = (os.getenv('RUNTIME_NVIDIA_MODEL_PATH') or '').strip()
    if Path(env_model).suffix.lower() in ('.engine', '.plan'):
        model_path = Path(env_model)
        if prefer_cluster or model_path.is_file():
            return [(None, str(model_path), _tensorrt_names_path(model_path, default_names))]
    raise ValueError(
        'NVIDIA 算法任务必须选择至少一个可用的 .engine/.plan，不提供 ONNX/CPU 回退'
    )


def _resolve_amd_models_with_ids(
    task: AlgorithmTask, prefer_cluster: bool = False,
    runtime_target: str = RUNTIME_TARGET_AMD,
) -> List[Tuple[Optional[int], str, str]]:
    """AMD RUNTIME 使用 ONNX：复用通用 ONNX 解析（含内置 yolov8n 导出）。"""
    target = runtime_target if runtime_target in AMD_RUNTIME_TARGETS else RUNTIME_TARGET_AMD
    validate_runtime_model_contract(target, getattr(task, 'model_ids', None))
    module_dir = _repo_root() / runtime_module_name(target)
    if prefer_cluster or not module_dir.is_dir():
        module_dir = Path(remote_runtime_work_dir(target))
    model_dir = module_dir / 'models'
    models = _resolve_models_with_ids(task, prefer_cluster=prefer_cluster, model_dir=model_dir)
    env_key = 'RUNTIME_AMD_NPU_CLASSES_PATH' if target == RUNTIME_TARGET_AMD_NPU else 'RUNTIME_AMD_CLASSES_PATH'
    fallback_names = (os.getenv(env_key) or '').strip()
    if prefer_cluster:
        return models
    if not fallback_names or not os.path.isfile(fallback_names):
        fallback_names = str(model_dir / 'coco.names')
    resolved: List[Tuple[Optional[int], str, str]] = []
    for model_id, model_path, names_path in models:
        if not names_path or not os.path.isfile(names_path) or names_path == str(model_dir / 'coco.names'):
            names_path = fallback_names
        resolved.append((model_id, model_path, names_path))
    return resolved


def _resolve_ascend_model(
    model_id: int, model_dir: Path, target: str = RUNTIME_TARGET_ASCEND_310B,
) -> Tuple[str, str]:
    from app.services.runtime_placement_service import resolve_local_native_model

    resolved = resolve_local_native_model(model_id, target, model_dir)
    if resolved:
        return resolved
    raise ValueError(f'昇腾模型 {model_id} 不可用，请登记与设备型号匹配的 ATC .om 模型和类别标签')


def _resolve_ascend_models_with_ids(task: AlgorithmTask, target: str) -> List[Tuple[int, str, str]]:
    raw = getattr(task, 'model_ids', None)
    validate_runtime_model_contract(target, raw)
    model_ids = json.loads(raw) if isinstance(raw, str) else raw
    module_name = runtime_module_name(target)
    module = _repo_root() / module_name
    if not module.is_dir():
        module = Path('/opt/easyaiot') / module_name
    key = _ascend_env_prefix(target)
    resolved = []
    for value in model_ids:
        model_id = int(value)
        if model_id == -2:
            model = Path(os.getenv(f'{key}_MODEL_PATH') or module / 'models' / 'yolov8n.om')
            names = Path(os.getenv(f'{key}_CLASSES_PATH') or module / 'models' / 'coco.names')
            if model.suffix != '.om' or not model.is_file() or not model.stat().st_size:
                raise ValueError(f'请先为 {module_name} 转换内置 YOLOv8n 的 OM 模型，或配置 {key}_MODEL_PATH')
            if not names.is_file() or not names.stat().st_size:
                raise ValueError(f'内置昇腾模型缺少类别文件，请检查 {key}_CLASSES_PATH')
            resolved.append((model_id, str(model.resolve()), str(names.resolve())))
        else:
            model_dir = _resolve_custom_model_dir(model_id, prefer_cluster=False)
            if model_dir is None:
                raise ValueError(f'无法定位昇腾模型 {model_id} 的本地模型目录')
            model_path, names_path = _resolve_ascend_model(model_id, model_dir, target)
            resolved.append((model_id, str(Path(model_path).resolve()), str(Path(names_path).resolve())))
    return resolved


def _resolve_hisi_model(
    model_id: int, model_dir: Path, target: str = RUNTIME_TARGET_HI3519DV500,
) -> Tuple[str, str]:
    from app.services.runtime_placement_service import resolve_local_native_model

    resolved = resolve_local_native_model(model_id, target, model_dir)
    if resolved:
        return resolved
    raise ValueError(f'海思模型 {model_id} 不可用，请登记与设备型号匹配的 SVP ATC .om 模型和类别标签')


def _resolve_hisi_models_with_ids(task: AlgorithmTask, target: str) -> List[Tuple[int, str, str]]:
    raw = getattr(task, 'model_ids', None)
    validate_runtime_model_contract(target, raw)
    model_ids = json.loads(raw) if isinstance(raw, str) else raw
    module_name = runtime_module_name(target)
    module = _repo_root() / module_name
    if not module.is_dir():
        module = Path('/opt/easyaiot') / module_name
    key = _hisi_env_prefix(target)
    resolved = []
    for value in model_ids:
        model_id = int(value)
        if model_id == -2:
            model = Path(os.getenv(f'{key}_MODEL_PATH') or module / 'models' / 'yolov8n.om')
            names = Path(os.getenv(f'{key}_CLASSES_PATH') or module / 'models' / 'coco.names')
            if model.suffix != '.om' or not model.is_file() or not model.stat().st_size:
                raise ValueError(f'请先为 {module_name} 转换内置 YOLOv8n 的 SVP OM 模型，或配置 {key}_MODEL_PATH')
            if not names.is_file() or not names.stat().st_size:
                raise ValueError(f'内置海思模型缺少类别文件，请检查 {key}_CLASSES_PATH')
            resolved.append((model_id, str(model.resolve()), str(names.resolve())))
        else:
            model_dir = _resolve_custom_model_dir(model_id, prefer_cluster=False)
            if model_dir is None:
                raise ValueError(f'无法定位海思模型 {model_id} 的本地模型目录')
            model_path, names_path = _resolve_hisi_model(model_id, model_dir, target)
            resolved.append((model_id, str(Path(model_path).resolve()), str(Path(names_path).resolve())))
    return resolved


def _resolve_sunrise5_model(
    model_id: int, model_dir: Path, target: str = RUNTIME_TARGET_SUNRISE5,
) -> Tuple[str, str]:
    from app.services.runtime_placement_service import resolve_local_native_model

    resolved = resolve_local_native_model(model_id, target, model_dir)
    if resolved:
        return resolved
    raise ValueError(f'RDK X5 模型 {model_id} 不可用，请登记与 RDK X5 BPU 匹配的 .bin 模型和类别标签')


def _resolve_sunrise5_models_with_ids(
    task: AlgorithmTask, target: str = RUNTIME_TARGET_SUNRISE5,
) -> List[Tuple[int, str, str]]:
    raw = getattr(task, 'model_ids', None)
    validate_runtime_model_contract(target, raw)
    model_ids = json.loads(raw) if isinstance(raw, str) else raw
    module_name = runtime_module_name(target)
    module = _repo_root() / module_name
    if not module.is_dir():
        module = Path('/opt/easyaiot') / module_name
    builtin_name = 'yolov8_640x640_nv12.bin'
    env_model = (os.getenv('RUNTIME_SUNRISE5_MODEL_PATH') or '').strip()
    env_names = (os.getenv('RUNTIME_SUNRISE5_CLASSES_PATH') or '').strip()
    resolved = []
    for value in model_ids:
        model_id = int(value)
        if model_id == -2:
            if env_model:
                model = Path(env_model)
            else:
                candidates = (
                    module / 'models' / builtin_name,
                    Path('/opt/easyaiot') / module_name / 'models' / builtin_name,
                    Path('/opt/hobot/model/x5/basic') / builtin_name,
                )
                model = next((path for path in candidates if path.is_file()), candidates[0])
            if env_names:
                names = Path(env_names)
            else:
                names = next(
                    (
                        path for path in (
                            module / 'models' / 'coco.names',
                            Path('/opt/easyaiot') / module_name / 'models' / 'coco.names',
                        )
                        if path.is_file()
                    ),
                    module / 'models' / 'coco.names',
                )
            if model.suffix.lower() != '.bin' or not model.is_file() or not model.stat().st_size:
                raise ValueError(
                    f'请先在 RDK X5 上准备内置 {builtin_name}，或配置 RUNTIME_SUNRISE5_MODEL_PATH'
                )
            if not names.is_file() or not names.stat().st_size:
                raise ValueError('内置 RDK X5 模型缺少类别文件，请检查 RUNTIME_SUNRISE5_CLASSES_PATH')
            resolved.append((model_id, str(model.resolve()), str(names.resolve())))
        else:
            model_dir = _resolve_custom_model_dir(model_id, prefer_cluster=False)
            if model_dir is None:
                raise ValueError(f'无法定位 RDK X5 模型 {model_id} 的本地模型目录')
            model_path, names_path = _resolve_sunrise5_model(model_id, model_dir, target)
            resolved.append((model_id, str(Path(model_path).resolve()), str(Path(names_path).resolve())))
    return resolved


def _resolve_model_paths(task: AlgorithmTask, prefer_cluster: bool = False) -> List[Tuple[str, str]]:
    """兼容旧调用方，仅返回模型文件和类别文件；业务模型 ID 由生成器单独透传。"""
    return [
        (onnx_path, names_path)
        for _model_id, onnx_path, names_path in _resolve_models_with_ids(
            task, prefer_cluster=prefer_cluster
        )
    ]


def _control_port(task: AlgorithmTask) -> int:
    custom = getattr(task, 'runtime_control_port', None)
    if custom and 8000 <= int(custom) <= 9000:
        return int(custom)
    return 8000 + (int(task.id) % 1000)


def _realtime_device_control_port(task_id: int, device_index: int) -> int:
    """realtime 多路：每设备独立控制端口（8000–9000）。"""
    # 与 stream_forward 错开：8200 段起，每任务最多 10 路（device_index % 10）
    port = 8200 + (int(task_id) % 70) * 10 + (int(device_index) % 10)
    return max(8000, min(9000, port))


def runtime_config_dir(target: Optional[str] = None) -> Path:
    resolved = resolve_runtime_target(None, target)
    module = _runtime_module_name(resolved)
    if resolved in ROCKCHIP_RUNTIME_TARGETS:
        env_dir = (os.getenv(f'RUNTIME_{resolved.upper()}_CONFIG_DIR') or '').strip()
        if not env_dir:
            shared = (os.getenv('RUNTIME_CONFIG_DIR') or '').strip()
            if shared and module in shared:
                env_dir = shared
    elif resolved in SOPHON_RUNTIME_TARGETS:
        env_dir = (os.getenv(f'RUNTIME_{resolved.upper()}_CONFIG_DIR') or '').strip()
        if not env_dir and resolved == RUNTIME_TARGET_BM1688:
            shared = (os.getenv('RUNTIME_CONFIG_DIR') or '').strip()
            if shared and 'RUNTIME-BM1688' in shared:
                env_dir = shared
    elif resolved == RUNTIME_TARGET_NVIDIA:
        env_dir = (os.getenv('RUNTIME_NVIDIA_CONFIG_DIR') or '').strip()
        if not env_dir:
            shared = (os.getenv('RUNTIME_CONFIG_DIR') or '').strip()
            if shared and 'RUNTIME-NVIDIA' in shared:
                env_dir = shared
    elif resolved == RUNTIME_TARGET_AMD:
        env_dir = (os.getenv('RUNTIME_AMD_CONFIG_DIR') or '').strip()
        if not env_dir:
            shared = (os.getenv('RUNTIME_CONFIG_DIR') or '').strip()
            if shared and ('RUNTIME-AMD-GPU' in shared or '/RUNTIME-AMD/' in shared):
                env_dir = shared
    elif resolved == RUNTIME_TARGET_AMD_NPU:
        env_dir = (os.getenv('RUNTIME_AMD_NPU_CONFIG_DIR') or '').strip()
        if not env_dir:
            legacy_dir = (os.getenv('RUNTIME_AMD_CONFIG_DIR') or '').strip()
            if 'RUNTIME-AMD-NPU' in legacy_dir:
                env_dir = legacy_dir
        if not env_dir:
            shared = (os.getenv('RUNTIME_CONFIG_DIR') or '').strip()
            if shared and 'RUNTIME-AMD-NPU' in shared:
                env_dir = shared
    elif resolved in ASCEND_RUNTIME_TARGETS:
        env_dir = (os.getenv(f'{_ascend_env_prefix(resolved)}_CONFIG_DIR') or '').strip()
    elif resolved in HISI_RUNTIME_TARGETS:
        env_dir = (os.getenv(f'{_hisi_env_prefix(resolved)}_CONFIG_DIR') or '').strip()
        if not env_dir:
            shared = (os.getenv('RUNTIME_CONFIG_DIR') or '').strip()
            if shared and module in shared:
                env_dir = shared
    elif resolved in SUNRISE5_RUNTIME_TARGETS:
        env_dir = (os.getenv('RUNTIME_SUNRISE5_CONFIG_DIR') or '').strip()
        if not env_dir:
            shared = (os.getenv('RUNTIME_CONFIG_DIR') or '').strip()
            if shared and module in shared:
                env_dir = shared
    else:
        env_dir = (os.getenv('RUNTIME_CONFIG_DIR') or '').strip()

    if env_dir:
        path = Path(env_dir)
    else:
        candidates = [
            _repo_root() / module / 'config',
            Path('/opt/easyaiot') / module / 'config',
        ]
        path = next(
            (candidate for candidate in candidates if candidate.parent.is_dir()),
            candidates[0],
        )
    path.mkdir(parents=True, exist_ok=True)
    return path.resolve() if resolved in ASCEND_RUNTIME_TARGETS else path


def _regions_ini_block(devices: List[Device], task_id: int) -> str:
    lines: List[str] = []
    for device in devices:
        try:
            regions = DeviceDetectionRegion.query.filter_by(
                device_id=device.id, task_id=task_id, is_enabled=True
            ).order_by(DeviceDetectionRegion.sort_order.asc()).all()
        except Exception as e:
            logger.warning('load regions for %s failed: %s', device.id, e)
            continue
        for region in regions:
            try:
                pts = json.loads(region.points) if region.points else []
            except Exception:
                pts = []
            if not pts or len(pts) < 3:
                continue
            # Keep normalized 0-1 coords as JSON array
            key = f'{device.id}_{region.region_name or region.id}'.replace(' ', '_')
            lines.append(f'{key}={json.dumps(pts, ensure_ascii=False)}')
    return '\n'.join(lines)


def _devices_json(
    devices: List[Device],
    resolved_urls: Optional[Dict[str, str]] = None,
) -> str:
    items = []
    for d in devices:
        url = (resolved_urls or {}).get(str(d.id)) or resolve_algo_rtsp_url(d)
        if not url:
            continue
        items.append({
            'device_id': d.id,
            'device_name': d.name or d.id,
            'rtsp_url': url,
        })
    return json.dumps(items, ensure_ascii=False)


def _heartbeat_url(task_type: str, video_base: str) -> str:
    base = video_base.rstrip('/')
    if task_type == 'patrol':
        return f'{base}/video/algorithm/heartbeat/patrol'
    return f'{base}/video/algorithm/heartbeat/realtime'


def _hook_task_type(task_type: str) -> str:
    """Value written to ini / sent in alerts (snap -> snapshot for hook compat)."""
    if task_type == 'snap':
        return 'snapshot'
    return task_type or 'realtime'


def _is_live_preview_rtmp(url: str) -> bool:
    """True if URL looks like SRS/ZLM preview live/ path (must not be used for AI overlay)."""
    u = (url or '').strip().lower()
    if not u:
        return False
    return '/live/' in u or u.rstrip('/').endswith('/live')


def _resolve_ai_rtmp_url(device: Device, task: AlgorithmTask) -> str:
    """
    Resolve dedicated AI detection RTMP URL (ai/ app), never preview live/.

    Priority: device.ai_rtmp_stream → task.rtmp_output_url → generate via media pool / local SRS.
    Persists generated ai_rtmp/ai_http onto the device when missing.
    """
    for raw in (
        (getattr(device, 'ai_rtmp_stream', None) or '').strip(),
        (getattr(task, 'rtmp_output_url', None) or '').strip(),
    ):
        if not raw:
            continue
        if _is_live_preview_rtmp(raw):
            logger.warning(
                '拒绝将预览 live/ 地址用作 AI 推流 device_id=%s url=%s',
                getattr(device, 'id', None),
                raw,
            )
            continue
        return rewrite_task_stream_url(raw, task.id, device.id) or ''

    try:
        from app.services.camera_service import _default_stream_urls

        _, _, ai_rtmp, ai_http = _default_stream_urls(device.id)
        ai_rtmp = (ai_rtmp or '').strip()
        ai_http = (ai_http or '').strip()
        if not ai_rtmp or _is_live_preview_rtmp(ai_rtmp):
            return ''
        # Backfill device so WEB can play ai_http_stream later
        dirty = False
        if not (getattr(device, 'ai_rtmp_stream', None) or '').strip():
            device.ai_rtmp_stream = ai_rtmp
            dirty = True
        if ai_http and not (getattr(device, 'ai_http_stream', None) or '').strip():
            device.ai_http_stream = ai_http
            dirty = True
        if dirty:
            try:
                from models import db

                db.session.add(device)
                db.session.commit()
                logger.info(
                    '已回写设备 AI 流地址 device_id=%s ai_rtmp=%s',
                    device.id,
                    ai_rtmp,
                )
            except Exception as e:
                logger.warning('回写 device.ai_rtmp_stream 失败 device_id=%s: %s', device.id, e)
                try:
                    from models import db

                    db.session.rollback()
                except Exception:
                    pass
        return rewrite_task_stream_url(ai_rtmp, task.id, device.id) or ''
    except Exception as e:
        logger.warning('生成 ai_rtmp 失败 device_id=%s: %s', getattr(device, 'id', None), e)
        return ''


def _build_runtime_ini_text(
    task: AlgorithmTask,
    *,
    task_type: str,
    device: Device,
    devices_for_json: List[Device],
    rtsp_url: str,
    rtmp_out: str,
    enable_rtmp: bool,
    models: List[Tuple[Optional[int], str, str]],
    log_path: str,
    alert_image_dir: str,
    control_port: int,
    frame_skip: int,
    conf: float,
    cooldown: int,
    algo_name: str,
    prefer_gpu: bool,
    force_cpu: bool,
    gpu_device_id: int,
    cron: str,
    patrol_mode: str,
    patrol_interval: int,
    patrol_pool: int,
    hook_tt: str,
    mqtt_broker_urls: str,
    mqtt_username: str,
    mqtt_password: str,
    mqtt_client_id: str,
    mqtt_tenant: str,
    algo_bus_transport: str,
    alert_hook_url: str,
    compute_node_id: str,
    resolved_urls: Dict[str, str],
    heartbeat_url: str,
    runtime_target: str,
    write_local: bool = True,
) -> str:
    devices_json_one_line = _devices_json(devices_for_json, resolved_urls).replace('\n', '')
    regions_block = _regions_ini_block(devices_for_json, task.id)
    device_name = (device.name or device.id or '').replace('\n', ' ')
    from app.utils.alert_class_filter import parse_alert_class_names
    alert_class_names = parse_alert_class_names(getattr(task, 'alert_class_names', None))
    alert_class_names_ini = json.dumps(alert_class_names, ensure_ascii=False, separators=(',', ':'))
    # RUNTIME 人脸链路桥：仅 realtime 且启用人脸匹配且配置了人脸库时开启，
    # C++ 在 MQTT/InferEvent 告警路径下会额外向 alert_hook_url 投递 face_feed_only 告警
    face_matching_ini = 'true' if (
        task_type == 'realtime'
        and bool(getattr(task, 'face_matching_enabled', False))
        and AlgorithmTask._parse_library_ids(getattr(task, 'face_library_ids', None))
    ) else 'false'
    # RUNTIME 车牌链路桥：仅 realtime 且启用车牌匹配且配置了车牌库时开启，
    # C++ 在 MQTT/InferEvent 告警路径下会额外向 alert_hook_url 投递 plate_feed_only 告警
    plate_matching_ini = 'true' if (
        task_type == 'realtime'
        and bool(getattr(task, 'plate_matching_enabled', False))
        and AlgorithmTask._parse_library_ids(getattr(task, 'plate_library_ids', None))
    ) else 'false'
    # 多模型：首模型写 model_path/classes_path，其余写 model_path_<i>/classes_path_<i>
    ai_model_lines: List[str] = []
    for i, (business_model_id, onnx_path, names_path) in enumerate(models):
        prefix = 'model_path' if i == 0 else f'model_path_{i}'
        class_prefix = 'classes_path' if i == 0 else f'classes_path_{i}'
        id_prefix = 'model_id' if i == 0 else f'model_id_{i}'
        ai_model_lines.append(f'{prefix}={onnx_path}')
        ai_model_lines.append(f'{class_prefix}={names_path}')
        if business_model_id is not None:
            ai_model_lines.append(f'{id_prefix}={business_model_id}')
    ai_model_block = '\n'.join(ai_model_lines)
    def _int_env(name: str, default: int, minimum: int = 1, maximum: int = 16) -> int:
        try:
            return max(minimum, min(maximum, int((os.getenv(name) or str(default)).strip())))
        except (TypeError, ValueError):
            return default

    try:
        nvidia_infer_streams = max(
            1, min(16, int((os.getenv('RUNTIME_NVIDIA_INFER_STREAMS') or '2').strip()))
        )
    except (TypeError, ValueError):
        nvidia_infer_streams = 2
    video_geometry_block = """width=1920
height=1080
fps=25
"""
    if runtime_target in ROCKCHIP_RUNTIME_TARGETS:
        workers = {RUNTIME_TARGET_RK3568: 1, RUNTIME_TARGET_RK3576: 2, RUNTIME_TARGET_RK3588: 3}[runtime_target]
        ai_runtime_block = f"""threads={workers}
frame_skip={frame_skip}"""
        hardware_block = f"""
[{runtime_target}]
npu_workers={workers}
task_queue_depth=2
frame_pool_size=6
mpp_buffer_count=8
use_sram={'false' if runtime_target == RUNTIME_TARGET_RK3568 else 'true'}
enable_perf_query=false
"""
    elif runtime_target in SOPHON_RUNTIME_TARGETS:
        bm1684 = runtime_target == RUNTIME_TARGET_BM1684
        workers = 1 if bm1684 else 2
        core_ids = '0' if bm1684 else '0,1'
        device_id = 0
        if bm1684:
            raw_device = (os.getenv('RUNTIME_BM1684_DEVICE_ID') or '0').strip()
            if not re.fullmatch(r'[0-9]+', raw_device):
                raise ValueError('RUNTIME_BM1684_DEVICE_ID 必须为非负整数')
            device_id = int(raw_device)
        ai_runtime_block = f"""threads={workers}
frame_skip={frame_skip}"""
        hardware_block = f"""
[{runtime_target}]
device_id={device_id}
tpu_workers={workers}
core_ids={core_ids}
decode_queue_depth=8
infer_queue_depth=4
result_queue_depth=64
preallocate=true
zero_copy=true
use_vpp=true
decoder=h264_bm,hevc_bm
"""
    elif runtime_target == RUNTIME_TARGET_NVIDIA:
        ai_runtime_block = f"""threads={nvidia_infer_streams}
frame_skip={frame_skip}"""
        hardware_block = f"""
[nvidia]
cuda_device={gpu_device_id}
infer_streams={nvidia_infer_streams}
decoder_surfaces=16
decode_queue_depth=8
infer_queue_depth=4
result_queue_depth=64
zero_copy=true
preallocate=true
cuda_graph=true
require_nvdec=true
require_nvenc=false
decoder=h264_cuvid,hevc_cuvid,av1_cuvid
"""
    elif runtime_target in AMD_RUNTIME_TARGETS:
        video_geometry_block = ''
        amd_infer_streams = _int_env('RUNTIME_AMD_INFER_STREAMS', 1)
        amd_gop = _int_env('RUNTIME_AMD_GOP', 50, 1, 1000)
        amd_vaapi_device = (os.getenv('RUNTIME_AMD_VAAPI_DEVICE') or '/dev/dri/renderD128').strip()
        npu_block = ''
        if runtime_target == RUNTIME_TARGET_AMD_NPU:
            npu_config_dir = (
                str(runtime_config_dir(runtime_target)) if write_local else remote_runtime_config_dir(runtime_target)
            )
            amd_npu_config = ((os.getenv('RUNTIME_AMD_NPU_CONFIG_FILE') if write_local else None) or
                              f'{npu_config_dir}/vaiml_config.json').strip()
            amd_npu_cache = ((os.getenv('RUNTIME_AMD_NPU_CACHE_DIR') if write_local else None) or
                             f'{npu_config_dir}/.vitisai-cache').strip()
            amd_npu_device = ((os.getenv('RUNTIME_AMD_NPU_DEVICE') if write_local else None) or '/dev/accel/accel0').strip()
            npu_block = f"""[npu]
config_file={amd_npu_config}
cache_dir={amd_npu_cache}
device={amd_npu_device}
require_npu=true

"""
        ai_runtime_block = f"""threads={amd_infer_streams}
frame_skip={frame_skip}"""
        hardware_block = f"""
{npu_block}[amd]
hip_device={gpu_device_id}
vaapi_device={amd_vaapi_device}
infer_streams={amd_infer_streams}
decoder_surfaces=16
decode_queue_depth=8
infer_queue_depth=4
result_queue_depth=64
encode_queue_depth=4
preallocate=true
require_vaapi=true
require_rocm=true
require_vaapi_encode=true
encoder=h264_vaapi
gop={amd_gop}
draw_overlay=true
"""
    elif runtime_target in SUNRISE5_RUNTIME_TARGETS:
        ai_runtime_block = f"""frame_skip={frame_skip}"""
        hardware_block = ''
    elif runtime_target in HISI_RUNTIME_TARGETS:
        hisi_infer_streams = _int_env('RUNTIME_HISI_INFER_STREAMS', 1)
        hisi_output_width = _int_env('RUNTIME_HISI_OUTPUT_WIDTH', 1280, 2, 8192) & ~1
        hisi_output_height = _int_env('RUNTIME_HISI_OUTPUT_HEIGHT', 720, 2, 8192) & ~1
        hisi_bitrate_kbps = _int_env('RUNTIME_HISI_BITRATE_KBPS', 3500, 100, 100000)
        hisi_gop = _int_env('RUNTIME_HISI_GOP', 50, 1, 1000)
        ai_runtime_block = f"""threads={hisi_infer_streams}
frame_skip={frame_skip}"""
        hardware_block = f"""
[hisi]
device_id={gpu_device_id}
infer_streams={hisi_infer_streams}
decoder_surfaces=16
decode_queue_depth=8
infer_queue_depth=4
result_queue_depth=64
encode_queue_depth=4
preallocate=true
require_vdec=true
require_svp=true
require_venc=true
encoder=h264_venc
decoder=h264_vdec,hevc_vdec
output_width={hisi_output_width}
output_height={hisi_output_height}
bitrate_kbps={hisi_bitrate_kbps}
gop={hisi_gop}
draw_overlay=true
"""
    else:
        ai_runtime_block = f"""threads=2
frame_skip={frame_skip}
prefer_gpu={'true' if prefer_gpu else 'false'}
force_cpu={'true' if force_cpu else 'false'}
gpu_device_id={gpu_device_id}
prefer_hwaccel={'true' if (prefer_gpu and not force_cpu) else 'false'}
force_soft_av={'true' if (force_cpu or not prefer_gpu) else 'false'}
hwaccel_device_id={gpu_device_id}
nvenc_preset={(os.getenv('RUNTIME_NVENC_PRESET') or os.getenv('REALTIME_NVENC_PRESET') or 'p3').strip() or 'p3'}"""
        hardware_block = ''
    return f"""# Auto-generated by VIDEO for executor=cpp target={runtime_target} — do not edit while running
[video]
rtsp_url={rtsp_url}
rtmp_url={rtmp_out}
{video_geometry_block}
[ai]
enable=true
{ai_model_block}
{ai_runtime_block}
{hardware_block}

[alarm]
enable={'true' if task.alert_event_enabled else 'false'}
confidence_threshold={conf}
cooldown_time={cooldown}
image_dir={alert_image_dir}
alert_hook_url={alert_hook_url}
alert_class_names={alert_class_names_ini}

[task]
id={task.id}
target={runtime_target}
control_port={control_port}

[video_task]
device_id={device.id}
device_name={device_name}
task_type={hook_tt}
algorithm_name={algo_name}
heartbeat_url={heartbeat_url}
heartbeat_interval_sec={'15' if task_type == 'patrol' else '10'}
log_path={log_path}
alert_image_dir={alert_image_dir}
face_matching_enabled={face_matching_ini}
plate_matching_enabled={plate_matching_ini}
algo_bus_transport={algo_bus_transport}
alert_hook_url={alert_hook_url}
mqtt_broker_urls={mqtt_broker_urls}
mqtt_username={mqtt_username}
mqtt_password={mqtt_password}
mqtt_client_id={mqtt_client_id}
mqtt_tenant={mqtt_tenant}
compute_node_id={compute_node_id}
headless=true
frame_skip={frame_skip}
cron_expression={cron}
patrol_mode={patrol_mode}
patrol_interval_sec={patrol_interval}
patrol_pool_size={patrol_pool}
devices_json={devices_json_one_line}

[mqtt]
broker_urls={mqtt_broker_urls}
username={mqtt_username}
password={mqtt_password}
client_id={mqtt_client_id}
tenant={mqtt_tenant}
transport={algo_bus_transport}

[features]
enable_rtmp={'true' if (enable_rtmp and runtime_target != RUNTIME_TARGET_NVIDIA) else 'false'}
enable_draw=true
enable_alarm={'true' if task.alert_event_enabled else 'false'}

[regions]
{regions_block}
"""


def _build_ascend_runtime_ini(
    task: AlgorithmTask, device: Device, source: str, models: List[Tuple[int, str, str]],
    control_port: int, frame_skip: int, confidence: float, cooldown: int,
    heartbeat_url: str, alert_hook_url: str, algorithm_name: str, runtime_target: str,
) -> str:
    from app.utils.alert_class_filter import parse_alert_class_names

    model_lines = []
    for index, (model_id, model_path, names_path) in enumerate(models):
        suffix = f'_{index}' if index else ''
        model_lines.extend((
            f'model_path{suffix}={model_path}',
            f'classes_path{suffix}={names_path}',
            f'model_id{suffix}={model_id}',
        ))
    device_id = _next_ascend_device_id(runtime_target)
    if frame_skip > 1000:
        raise ValueError('昇腾任务的推理帧间隔不能超过 1000')
    labels = json.dumps(parse_alert_class_names(getattr(task, 'alert_class_names', None)), ensure_ascii=False)
    model_block = '\n'.join(model_lines)
    device_name = ' '.join(str(device.name or device.id).splitlines())
    return f"""[video]
rtsp_url={source}

[ai]
{model_block}
frame_skip={frame_skip}

[ascend]
device_id={device_id}
vdec_channel=auto

[task]
id={task.id}
target={runtime_target}
control_port={control_port}

[video_task]
task_type=realtime
device_id={device.id}
device_name={device_name}
algorithm_name={' '.join(algorithm_name.splitlines())}
heartbeat_url={heartbeat_url}

[alarm]
enable={'true' if task.alert_event_enabled else 'false'}
alert_hook_url={alert_hook_url}
alert_class_names={labels}
confidence_threshold={confidence}
cooldown_time={cooldown}

[features]
enable_rtmp=false
"""


def generate_runtime_inis(
    task: AlgorithmTask,
    log_path: str,
    *,
    prefer_cluster_model: bool = False,
    write_local: bool = True,
    only_device_ids: Optional[List[str]] = None,
    force_per_device: bool = False,
    remote_ini_dir: Optional[str] = None,
    heartbeat_url: Optional[str] = None,
    compute_node_id: Optional[str] = None,
    mqtt_broker_urls: Optional[str] = None,
    runtime_target: Optional[str] = None,
    resolved_models: Optional[List[Tuple[int, str, str]]] = None,
    output_contents: Optional[List[str]] = None,
) -> List[str]:
    """生成 RUNTIME ini 路径列表。

    - realtime：每路摄像头一份 ini / 一个进程（推各自 ai/{{device_id}}）
    - snap / patrol：仍为一份 ini（进程内多路调度）
    - only_device_ids：仅生成指定设备（集群分片）
    - force_per_device：分片场景下即使单路也使用 task_{id}_{deviceId}.ini
    - remote_ini_dir：远程节点上的 ini 目录（write_local=False 时用于路径）
    - compute_node_id：远程部署时传入目标节点 id（默认取本机环境变量）
    - mqtt_broker_urls：远程部署时传入控制面可达的告警总线地址（默认取本机环境变量）
    """
    task_type = (getattr(task, 'task_type', None) or 'realtime').strip().lower()
    if task_type == 'snapshot':
        task_type = 'snap'
    if task_type not in ('realtime', 'snap', 'patrol'):
        raise ValueError(f'executor=cpp 不支持任务类型: {task_type}')

    all_devices = _task_devices(task)
    if not all_devices:
        raise ValueError(f'任务 {task.id} 未绑定设备，无法生成 RUNTIME 配置')

    device_index_map = {str(d.id): i for i, d in enumerate(all_devices)}
    if only_device_ids:
        by_id = {str(d.id): d for d in all_devices}
        devices: List[Device] = []
        for raw_id in only_device_ids:
            did = str(raw_id)
            if did not in by_id:
                raise ValueError(f'任务 {task.id} 未绑定设备 {did}，无法生成分片配置')
            devices.append(by_id[did])
    else:
        devices = list(all_devices)

    devices, resolved_urls = _resolve_available_device_urls(devices)
    if not devices:
        raise ValueError(f'任务 {task.id} 的设备均无可用 RTSP/source 地址')

    runtime_target = resolve_runtime_target(task, runtime_target)
    if runtime_target in REALTIME_ONLY_RUNTIME_TARGETS and task_type != 'realtime':
        raise ValueError(f'{runtime_module_name(runtime_target)} 当前只开放 realtime 任务')
    if runtime_target in HARDWARE_RUNTIME_TARGETS:
        from app.services.runtime_placement_service import HARDWARE_MODELS

        required_suffixes = HARDWARE_MODELS[runtime_target].suffixes
        if resolved_models is not None:
            models = resolved_models
        elif not write_local:
            raise ValueError('生成远程芯片配置前需要解析目标节点的模型')
        elif runtime_target in ROCKCHIP_RUNTIME_TARGETS:
            models = _resolve_rknn_models_with_ids(task, target=runtime_target)
        elif runtime_target in SOPHON_RUNTIME_TARGETS:
            models = _resolve_bmodel_models_with_ids(task, target=runtime_target)
        elif runtime_target == RUNTIME_TARGET_NVIDIA:
            models = _resolve_tensorrt_models_with_ids(task)
        elif runtime_target in AMD_RUNTIME_TARGETS:
            models = _resolve_amd_models_with_ids(
                task, prefer_cluster=prefer_cluster_model, runtime_target=runtime_target,
            )
        elif runtime_target in HISI_RUNTIME_TARGETS:
            models = _resolve_hisi_models_with_ids(task, runtime_target)
        elif runtime_target in SUNRISE5_RUNTIME_TARGETS:
            models = _resolve_sunrise5_models_with_ids(task, runtime_target)
        else:
            models = _resolve_ascend_models_with_ids(task, runtime_target)
    else:
        models = _resolve_models_with_ids(task, prefer_cluster=prefer_cluster_model)
        required_suffixes = ('.onnx',)
    for _business_model_id, model_path, _names_path in models:
        if write_local and not os.path.isfile(model_path):
            raise ValueError(f'{runtime_target} 模型文件不存在: {model_path}')
        if not str(model_path).lower().endswith(required_suffixes):
            raise ValueError(
                f'{runtime_target} 运行时只接受 {"/".join(required_suffixes)} 模型，当前为: {model_path}'
            )

    conf = float(task.detect_conf if task.detect_conf is not None else 0.5)
    cooldown = int(task.alert_event_suppress_time or 30)
    algo_name = (task.model_names or 'detection').split(',')[0].strip() or 'detection'

    frame_skip = int(getattr(task, 'extract_interval', None) or getattr(task, 'frame_skip', None) or 8)
    if frame_skip <= 0:
        frame_skip = 8

    cron = (getattr(task, 'cron_expression', None) or '').strip()
    patrol_mode = (getattr(task, 'patrol_mode', None) or 'pool').strip() or 'pool'
    patrol_interval = max(3, int(getattr(task, 'patrol_interval_sec', None) or 10))
    patrol_pool = max(1, min(int(getattr(task, 'patrol_pool_size', None) or 4), 16))

    log_dir = log_path if log_path else str(runtime_config_dir(runtime_target))
    alert_image_dir = (os.getenv('ALERT_IMAGES_DIR') or '').strip() or os.path.join(log_dir, 'alerts')
    if write_local:
        os.makedirs(alert_image_dir, exist_ok=True)

    # 远程部署时控制面显式传入可达地址（如 192.168.1.10:1883）；
    # 未传时回退控制面环境变量，最后兜底回环（仅适用于本机 RUNTIME）
    mqtt_broker_urls = (
        (mqtt_broker_urls or '').strip()
        or (os.getenv('MQTT_BROKER_URLS') or '').strip()
        or '127.0.0.1:1883'
    )
    mqtt_username = (os.getenv('MQTT_ALGO_USERNAME') or '').strip()
    mqtt_password = (os.getenv('MQTT_ALGO_PASSWORD') or '').strip()
    mqtt_tenant = (os.getenv('MQTT_ALGO_TENANT') or 'default').strip()
    algo_bus_transport = (os.getenv('ALGO_BUS_TRANSPORT') or 'mqtt').strip() or 'mqtt'
    if runtime_target in (*ASCEND_RUNTIME_TARGETS, *SUNRISE5_RUNTIME_TARGETS):
        algo_bus_transport = 'http'
    alert_hook_url = ''
    # RUNTIME 人脸/车牌链路桥：realtime + 启用人脸/车牌匹配 + 配置对应库 → C++ 需向 VIDEO hook
    # 补投 face_feed_only / plate_feed_only 告警（MQTT/InferEvent 路径下 hook 不参与主告警流），
    # 始终填 hook 地址
    face_matching_enabled = bool(
        task_type == 'realtime'
        and getattr(task, 'face_matching_enabled', False)
        and AlgorithmTask._parse_library_ids(getattr(task, 'face_library_ids', None))
    )
    plate_matching_enabled = bool(
        task_type == 'realtime'
        and getattr(task, 'plate_matching_enabled', False)
        and AlgorithmTask._parse_library_ids(getattr(task, 'plate_library_ids', None))
    )
    matching_enabled = face_matching_enabled or plate_matching_enabled
    # edge：无 EMQX/iot-sink，强制 HTTP → VIDEO /video/alert/hook 直连落库
    try:
        from app.utils.service_urls import is_edge_deploy_profile, resolve_alert_hook_url
        if is_edge_deploy_profile() and algo_bus_transport.lower() in (
            'off', '0', 'false', 'no', 'mqtt', '',
        ):
            algo_bus_transport = 'http'
        if algo_bus_transport.lower() in ('http', 'off'):
            alert_hook_url = resolve_alert_hook_url()
        elif matching_enabled:
            alert_hook_url = resolve_alert_hook_url()
    except Exception:
        if algo_bus_transport.lower() in ('http', 'off'):
            alert_hook_url = f'{resolve_video_service_base_url().rstrip("/")}/video/alert/hook'
        elif matching_enabled:
            alert_hook_url = f'{resolve_video_service_base_url().rstrip("/")}/video/alert/hook'
    compute_node_id = (
        (compute_node_id or '').strip()
        or (os.getenv('COMPUTE_NODE_ID') or os.getenv('NODE_ID') or '').strip()
    )

    hook_tt = _hook_task_type(task_type)
    resolved_heartbeat_url = (heartbeat_url or '').strip() or _heartbeat_url(
        task_type,
        resolve_video_service_base_url().rstrip('/'),
    )

    if runtime_target in (*ASCEND_RUNTIME_TARGETS, *SUNRISE5_RUNTIME_TARGETS):
        # 昇腾 / RDK X5 的告警通过 HTTP 上报。远程任务沿用心跳的中心入口与网关前缀。
        if heartbeat_url and '/algorithm/heartbeat/' in resolved_heartbeat_url:
            alert_hook_url = resolved_heartbeat_url.rsplit('/algorithm/heartbeat/', 1)[0] + '/alert/hook'
        elif not alert_hook_url:
            from app.utils.service_urls import resolve_alert_hook_url
            alert_hook_url = resolve_alert_hook_url()

    use_gpu_env = (os.getenv('USE_GPU') or '').strip().lower()
    force_cpu_env = (os.getenv('RUNTIME_FORCE_CPU') or '').strip().lower()
    prefer_gpu = True
    force_cpu = False
    if force_cpu_env in ('1', 'true', 'yes', 'on'):
        prefer_gpu = False
        force_cpu = True
    elif use_gpu_env in ('false', '0', 'no', 'off'):
        prefer_gpu = False
    prefer_gpu_env = (os.getenv('RUNTIME_PREFER_GPU') or '').strip().lower()
    if prefer_gpu_env in ('false', '0', 'no', 'off'):
        prefer_gpu = False
    elif prefer_gpu_env in ('true', '1', 'yes', 'on'):
        prefer_gpu = True
    if hasattr(task, 'prefer_gpu') and task.prefer_gpu is not None:
        prefer_gpu = bool(task.prefer_gpu)
        if not prefer_gpu:
            force_cpu = True
    try:
        gpu_device_id = int(os.getenv('RUNTIME_GPU_DEVICE_ID') or '0')
    except Exception:
        gpu_device_id = 0
    if gpu_device_id < 0:
        gpu_device_id = 0

    # realtime：一路一进程；snap/patrol：单进程多设备（分片时仅包含 only_device_ids）
    targets: List[Tuple[Device, int, List[Device]]]
    if task_type == 'realtime':
        targets = [
            (d, device_index_map.get(str(d.id), i), [d])
            for i, d in enumerate(devices)
        ]
    else:
        primary_index = device_index_map.get(str(devices[0].id), 0)
        targets = [(devices[0], primary_index, devices)]

    per_device = force_per_device or (task_type == 'realtime' and (
        len(all_devices) > 1 or bool(only_device_ids)
    ))
    # snap/patrol 分片：单 ini，但需独立端口/文件名，避免同节点多 workload 冲突
    shard_mode = bool(only_device_ids) and task_type in ('snap', 'patrol')
    ini_base = Path(remote_ini_dir) if remote_ini_dir else runtime_config_dir(runtime_target)

    paths: List[str] = []
    contents: List[str] = []
    for device, device_index, devices_for_json in targets:
        rtsp_url = resolved_urls[str(device.id)]
        enable_rtmp = False
        if runtime_target in ASCEND_RUNTIME_TARGETS:
            rtmp_out = ''
            if not rtsp_url.startswith(('rtsp://', 'rtsps://')):
                input_file = Path(rtsp_url)
                if not input_file.is_file():
                    raise ValueError(f'昇腾设备 {device.id} 需要 RTSP/RTSPS 输入或本地视频文件')
                rtsp_url = str(input_file.resolve())
        else:
            rtmp_out = _resolve_ai_rtmp_url(device, task)
            enable_rtmp = bool(rtmp_out)
            if task_type == 'realtime' and not enable_rtmp and runtime_target not in SUNRISE5_RUNTIME_TARGETS:
                raise ValueError(
                    f'realtime 任务 {task.id} 无法解析 AI 推流地址（ai_rtmp）。'
                    f'请为设备 {device.id} 配置 ai_rtmp_stream，或确保 SRS/媒体节点可用以便自动生成 rtmp://…/ai/{device.id}'
                )

        if task_type == 'realtime' and per_device:
            control_port = _realtime_device_control_port(int(task.id), device_index)
            ini_path = ini_base / f'task_{task.id}_{device.id}.ini'
            device_log = os.path.join(log_dir, f'runtime_{device.id}')
            if write_local:
                os.makedirs(device_log, exist_ok=True)
            mqtt_client_id = (
                os.getenv('MQTT_ALGO_CLIENT_ID') or f'algo-runtime-{task.id}-{device.id}'
            ).strip()
        elif shard_mode:
            shard_key = '_'.join(str(d.id) for d in devices_for_json[:3])
            if len(devices_for_json) > 3:
                shard_key = f'{shard_key}_n{len(devices_for_json)}'
            control_port = _realtime_device_control_port(int(task.id), device_index)
            ini_path = ini_base / f'task_{task.id}_shard_{shard_key}.ini'
            device_log = os.path.join(log_dir, f'runtime_shard_{shard_key}')
            if write_local:
                os.makedirs(device_log, exist_ok=True)
            mqtt_client_id = (
                os.getenv('MQTT_ALGO_CLIENT_ID') or f'algo-runtime-{task.id}-shard-{shard_key}'
            ).strip()
        else:
            control_port = _control_port(task)
            ini_path = ini_base / f'task_{task.id}.ini'
            device_log = log_path
            mqtt_client_id = (os.getenv('MQTT_ALGO_CLIENT_ID') or f'algo-runtime-{task.id}').strip()

        if task_type == 'realtime':
            logger.info(
                'RUNTIME realtime 推检测流 task_id=%s device_id=%s rtmp_url=%s enable_rtmp=%s port=%s',
                task.id,
                device.id,
                rtmp_out,
                enable_rtmp,
                control_port,
            )

        if runtime_target in ASCEND_RUNTIME_TARGETS:
            content = _build_ascend_runtime_ini(
                task, device, rtsp_url, models, control_port, frame_skip, conf, cooldown,
                resolved_heartbeat_url, alert_hook_url, algo_name, runtime_target,
            )
        else:
            content = _build_runtime_ini_text(
                task,
                task_type=task_type,
                device=device,
                devices_for_json=devices_for_json,
                rtsp_url=rtsp_url,
                rtmp_out=rtmp_out or '',
                enable_rtmp=enable_rtmp,
                models=models,
                log_path=device_log,
                alert_image_dir=alert_image_dir,
                control_port=control_port,
                frame_skip=frame_skip,
                conf=conf,
                cooldown=cooldown,
                algo_name=algo_name,
                prefer_gpu=prefer_gpu,
                force_cpu=force_cpu,
                gpu_device_id=gpu_device_id,
                cron=cron,
                patrol_mode=patrol_mode,
                patrol_interval=patrol_interval,
                patrol_pool=patrol_pool,
                hook_tt=hook_tt,
                mqtt_broker_urls=mqtt_broker_urls,
                mqtt_username=mqtt_username,
                mqtt_password=mqtt_password,
                mqtt_client_id=mqtt_client_id,
                mqtt_tenant=mqtt_tenant,
                algo_bus_transport=algo_bus_transport,
                alert_hook_url=alert_hook_url,
                compute_node_id=compute_node_id,
                resolved_urls=resolved_urls,
                heartbeat_url=resolved_heartbeat_url,
                runtime_target=runtime_target,
                write_local=write_local,
            )
        contents.append(content)
        if write_local:
            ini_path.parent.mkdir(parents=True, exist_ok=True)
            ini_path.write_text(content, encoding='utf-8')
            logger.info(
                '已生成 RUNTIME 配置: %s (task_id=%s, type=%s, device=%s)',
                ini_path, task.id, task_type, device.id,
            )
        paths.append(str(ini_path))

    if output_contents is not None:
        output_contents.extend(contents)
    generate_runtime_inis.last_contents = contents  # type: ignore[attr-defined]
    generate_runtime_ini.last_ini_paths = paths  # type: ignore[attr-defined]
    if contents:
        generate_runtime_ini.last_content = contents[0]  # type: ignore[attr-defined]
    return paths


def generate_runtime_ini(
    task: AlgorithmTask,
    log_path: str,
    *,
    prefer_cluster_model: bool = False,
    write_local: bool = True,
    remote_ini_path: Optional[str] = None,
    heartbeat_url: Optional[str] = None,
    compute_node_id: Optional[str] = None,
    mqtt_broker_urls: Optional[str] = None,
    runtime_target: Optional[str] = None,
) -> str:
    """Generate RUNTIME ini；realtime 多路时写多份并返回第一路路径（完整列表见 generate_runtime_inis）。"""
    if remote_ini_path and write_local is False:
        # 远程单文件兼容：仍按旧逻辑生成「主设备」一份内容
        paths = generate_runtime_inis(
            task,
            log_path,
            prefer_cluster_model=prefer_cluster_model,
            write_local=False,
            heartbeat_url=heartbeat_url,
            compute_node_id=compute_node_id,
            mqtt_broker_urls=mqtt_broker_urls,
            runtime_target=runtime_target,
        )
        # 覆盖远程路径名（调用方指定）
        generate_runtime_ini.last_content = (  # type: ignore[attr-defined]
            getattr(generate_runtime_inis, 'last_contents', ['']) or ['']
        )[0]
        return remote_ini_path
    paths = generate_runtime_inis(
        task,
        log_path,
        prefer_cluster_model=prefer_cluster_model,
        write_local=write_local,
        heartbeat_url=heartbeat_url,
        compute_node_id=compute_node_id,
        mqtt_broker_urls=mqtt_broker_urls,
        runtime_target=runtime_target,
    )
    return paths[0]


def generate_runtime_ini_content(
    task: AlgorithmTask,
    log_path: str,
    *,
    prefer_cluster_model: bool = True,
    remote_ini_path: Optional[str] = None,
    only_device_ids: Optional[List[str]] = None,
    force_per_device: bool = False,
    heartbeat_url: Optional[str] = None,
    compute_node_id: Optional[str] = None,
    mqtt_broker_urls: Optional[str] = None,
    runtime_target: Optional[str] = None,
    resolved_models: Optional[List[Tuple[int, str, str]]] = None,
) -> Tuple[str, str]:
    """Return (remote_ini_path, ini_content) without requiring local model file.

    远程多路时返回第一路内容；完整列表见 generate_runtime_inis.last_contents。
    """
    remote_dir = None
    if remote_ini_path:
        remote_dir = os.path.dirname(remote_ini_path) or None
    contents: List[str] = []
    paths = generate_runtime_inis(
        task,
        log_path,
        prefer_cluster_model=prefer_cluster_model,
        write_local=False,
        only_device_ids=only_device_ids,
        force_per_device=force_per_device,
        remote_ini_dir=remote_dir,
        heartbeat_url=heartbeat_url,
        compute_node_id=compute_node_id,
        mqtt_broker_urls=mqtt_broker_urls,
        runtime_target=runtime_target,
        resolved_models=resolved_models,
        output_contents=contents,
    )
    if not contents:
        raise ValueError('生成 RUNTIME ini 内容失败')
    path = remote_ini_path or paths[0]
    generate_runtime_ini.last_content = contents[0]  # type: ignore[attr-defined]
    return path, contents[0]


def generate_runtime_inis_content(
    task: AlgorithmTask,
    log_path: str,
    *,
    prefer_cluster_model: bool = True,
    only_device_ids: Optional[List[str]] = None,
    force_per_device: bool = False,
    remote_ini_dir: Optional[str] = None,
    heartbeat_url: Optional[str] = None,
    compute_node_id: Optional[str] = None,
    mqtt_broker_urls: Optional[str] = None,
    runtime_target: Optional[str] = None,
    resolved_models: Optional[List[Tuple[int, str, str]]] = None,
) -> List[Tuple[str, str]]:
    """返回 [(ini_path, content), ...]，供远程分片多路部署。"""
    contents: List[str] = []
    paths = generate_runtime_inis(
        task,
        log_path,
        prefer_cluster_model=prefer_cluster_model,
        write_local=False,
        only_device_ids=only_device_ids,
        force_per_device=force_per_device,
        remote_ini_dir=remote_ini_dir,
        heartbeat_url=heartbeat_url,
        compute_node_id=compute_node_id,
        mqtt_broker_urls=mqtt_broker_urls,
        runtime_target=runtime_target,
        resolved_models=resolved_models,
        output_contents=contents,
    )
    if len(contents) != len(paths):
        raise ValueError('生成 RUNTIME ini 内容数量与路径不一致')
    return list(zip(paths, contents))


def _stream_forward_control_port(task_id: int, device_index: int) -> int:
    port = 8000 + (int(task_id) % 100) * 10 + (int(device_index) % 10)
    return max(8000, min(9000, port))


def _stream_forward_runtime_ini_content(
    task,
    device: Device,
    rtsp_url: str,
    rtmp_url: str,
    log_path: str,
    *,
    device_index: int = 0,
) -> str:
    heartbeat_env = (os.getenv('VIDEO_HEARTBEAT_URL') or '').strip()
    if heartbeat_env:
        heartbeat = heartbeat_env
    else:
        video_base = resolve_video_service_base_url().rstrip('/')
        heartbeat = f'{video_base}/video/stream-forward/heartbeat'
    control_port = _stream_forward_control_port(int(task.id), device_index)
    log_dir = os.path.dirname(log_path) if log_path else str(runtime_config_dir())
    device_log = os.path.join(log_dir, f'forward_{device.id}')
    device_name = (device.name or device.id or '').replace('\n', ' ')
    return f"""# Auto-generated by VIDEO stream-forward executor=cpp
[video]
rtsp_url={rtsp_url}
rtmp_url={rtmp_url}

[task]
id={task.id}_{device.id}
control_port={control_port}

[video_task]
device_id={device.id}
device_name={device_name}
task_type=forward
heartbeat_url={heartbeat}
heartbeat_interval_sec=10
log_path={device_log}
headless=true

[features]
enable_rtmp=true
enable_draw=false
enable_alarm=false

[ai]
enable=false
"""


def generate_stream_forward_runtime_ini(
    task,
    device: Device,
    rtsp_url: str,
    rtmp_url: str,
    log_path: str,
    *,
    device_index: int = 0,
    write_local: bool = True,
    remote_ini_path: Optional[str] = None,
) -> str:
    """Generate RUNTIME forward-only ini for stream forward task (executor=cpp)."""
    if not (rtsp_url or '').strip():
        rtsp_url = resolve_forward_rtsp_url(device)
    content = _stream_forward_runtime_ini_content(
        task, device, rtsp_url, rtmp_url, log_path, device_index=device_index,
    )
    if remote_ini_path:
        ini_path = Path(remote_ini_path)
    else:
        ini_path = runtime_config_dir() / f'forward_task_{task.id}_{device.id}.ini'
    if write_local:
        ini_path.parent.mkdir(parents=True, exist_ok=True)
        ini_path.write_text(content, encoding='utf-8')
        os.makedirs(os.path.dirname(log_path) if log_path else str(runtime_config_dir()), exist_ok=True)
    return str(ini_path)


def generate_stream_forward_runtime_ini_content(
    task,
    device: Device,
    rtsp_url: str,
    rtmp_url: str,
    log_path: str,
    *,
    device_index: int = 0,
    remote_ini_path: Optional[str] = None,
) -> Tuple[str, str]:
    """Return (ini_path, content) for remote node upload."""
    content = _stream_forward_runtime_ini_content(
        task, device, rtsp_url, rtmp_url, log_path, device_index=device_index,
    )
    if remote_ini_path:
        path = str(remote_ini_path)
    else:
        path = str(runtime_config_dir() / f'forward_task_{task.id}_{device.id}.ini')
    return path, content


REMOTE_RUNTIME_BIN = '/opt/easyaiot/RUNTIME/bin/RUNTIME'
REMOTE_RUNTIME_LD_LIBRARY_PATH = (
    '/opt/easyaiot/RUNTIME/lib:/usr/local/cuda/lib64:/usr/local/cuda/lib'
    ':/usr/lib/x86_64-linux-gnu:/usr/lib/aarch64-linux-gnu'
)


def normalize_executor(value) -> str:
    if value is None or str(value).strip() == '':
        return 'cpp'
    v = str(value).strip().lower()
    if v in ('cpp', 'c++', 'runtime', 'cxx'):
        return 'cpp'
    if v in ('python', 'py'):
        return 'python'
    return 'cpp'


def _deploy_env_library_paths(target: Optional[str] = None) -> List[str]:
    """从目标运行时 deploy.env 读取库目录（不依赖进程 env，避免被 nvidia 路径抢先占位）。"""
    resolved = resolve_runtime_target(None, target)
    module = _runtime_module_name(resolved)
    deploy_env = _repo_root() / module / 'deploy.env'
    if not deploy_env.is_file() and resolved in (*AMD_RUNTIME_TARGETS, *HISI_RUNTIME_TARGETS, *SUNRISE5_RUNTIME_TARGETS):
        deploy_env = _repo_root() / module / 'env.sh'
        if not deploy_env.is_file():
            deploy_env = Path(remote_runtime_work_dir(resolved)) / 'env.sh'
    if not deploy_env.is_file():
        return []
    kv: Dict[str, str] = {}
    try:
        for line in deploy_env.read_text(encoding='utf-8', errors='ignore').splitlines():
            line = line.strip()
            if not line or line.startswith('#') or '=' not in line:
                continue
            key, _, value = line.partition('=')
            key = key.strip().removeprefix("export ")
            value = value.strip().strip('"').strip("'")
            if key:
                kv[key] = value
    except Exception as e:
        logger.warning('解析 %s/deploy.env 库路径失败: %s', module, e)
        return []

    paths: List[str] = []
    for key in (
        'RUNTIME_CONDA_LIB_HOST',
        'RUNTIME_ORT_LIB_HOST',
        'RUNTIME_CUDA_LIB_HOST',
    ):
        raw = (kv.get(key) or '').strip()
        if not raw:
            continue
        for segment in raw.split(':'):
            segment = segment.strip()
            if segment and os.path.isdir(segment):
                paths.append(segment)

    ld = (kv.get('LD_LIBRARY_PATH') or '').strip()
    if ld:
        for segment in ld.split(':'):
            segment = segment.strip()
            if segment and os.path.isdir(segment):
                paths.append(segment)
    return paths


_GENERIC_LIBRARY_MARKERS = (
    '/RUNTIME/lib',
    'runtime-conda-lib',
    '/ort-lib',
    'onnxruntime-linux',
    '/cuda-lib',
)


def runtime_library_path_env(target: Optional[str] = None) -> str:
    """Build LD_LIBRARY_PATH for the resolved runtime target.

    专用芯片运行时不加载 ONNX Runtime；NVIDIA 只加载 CUDA/TensorRT/NVCodec 系统库。
    """
    resolved = resolve_runtime_target(None, target)
    apply_runtime_deploy_env(resolved)
    parts: List[str] = []
    if resolved in (
        *ROCKCHIP_RUNTIME_TARGETS, *SOPHON_RUNTIME_TARGETS, *ASCEND_RUNTIME_TARGETS,
        *HISI_RUNTIME_TARGETS, *SUNRISE5_RUNTIME_TARGETS,
    ):
        parts.extend(_deploy_env_library_paths(resolved))
        module = _runtime_module_name(resolved)
        for lib_dir in (
            f'/opt/easyaiot/{module}/lib',
            str(_repo_root() / module / 'lib'),
        ):
            if os.path.isdir(lib_dir):
                parts.append(lib_dir)
        if resolved in HISI_RUNTIME_TARGETS:
            for lib_dir in ('/opt/easyaiot/hisi-deps', '/opt/easyaiot/hisi-deps/lib'):
                if not os.path.isdir(lib_dir):
                    continue
                parts.append(lib_dir)
        if resolved in SUNRISE5_RUNTIME_TARGETS:
            for lib_dir in ('/usr/hobot/lib',):
                if os.path.isdir(lib_dir):
                    parts.append(lib_dir)
        existing = (os.getenv('LD_LIBRARY_PATH') or '').strip()
        for segment in existing.split(':'):
            segment = segment.strip()
            if not segment or any(marker in segment for marker in _GENERIC_LIBRARY_MARKERS):
                continue
            parts.append(segment)
        for sys_path in ('/usr/local/lib', '/usr/lib/aarch64-linux-gnu'):
            if os.path.isdir(sys_path):
                parts.append(sys_path)
    elif resolved == RUNTIME_TARGET_NVIDIA:
        parts.extend(_deploy_env_library_paths(resolved))
        for sys_path in (
            '/usr/local/cuda/lib64',
            '/usr/lib/x86_64-linux-gnu',
            '/usr/lib/aarch64-linux-gnu',
            '/usr/local/lib',
        ):
            if os.path.isdir(sys_path):
                parts.append(sys_path)
        existing = (os.getenv('LD_LIBRARY_PATH') or '').strip()
        for segment in existing.split(':'):
            segment = segment.strip()
            if not segment or 'onnxruntime' in segment.lower() or '/ort-lib' in segment:
                continue
            parts.append(segment)
    elif resolved in AMD_RUNTIME_TARGETS:
        if not _amd_container_paths_active(resolved):
            parts.extend(_deploy_env_library_paths(resolved))
        if resolved == RUNTIME_TARGET_AMD_NPU:
            npu_root = Path(_amd_npu_ryzenai_root())
            deps = Path(os.getenv('EASYAIOT_AMD_NPU_DEPS_DIR') or npu_root.parent)
            xrt = Path(os.getenv('XILINX_XRT') or '/opt/xilinx/xrt')
            for directory in (
                npu_root / 'deployment/lib', npu_root / 'deployment/lib64', npu_root / 'lib',
                xrt / 'lib', deps / 'rocm/lib',
            ):
                if directory.is_dir():
                    parts.append(str(directory))
        else:
            deps_dir = (os.getenv('EASYAIOT_AMD_DEPS_DIR') or '/opt/easyaiot/rtamd-deps').strip()
            for lib_dir in (
                os.path.join(deps_dir, 'ort', 'lib'),
                os.path.join(deps_dir, 'rocm', 'lib'),
                os.path.join(deps_dir, 'rocm', 'lib', 'migraphx', 'lib'),
                os.path.join(deps_dir, 'miopen', 'lib'),
            ):
                if os.path.isdir(lib_dir):
                    parts.append(lib_dir)
            gufo_dir = (os.getenv('EASYAIOT_AMD_GUFO_RUNTIME') or '/opt/easyaiot/gufo-runtime').strip()
            parts.extend(_amd_gufo_library_paths(gufo_dir))
        existing = (os.getenv('LD_LIBRARY_PATH') or '').strip()
        for segment in existing.split(':'):
            segment = segment.strip()
            if not segment or 'onnxruntime' in segment.lower() or '/ort-lib' in segment:
                continue
            if resolved == RUNTIME_TARGET_AMD_NPU:
                gpu_deps = os.getenv('EASYAIOT_AMD_DEPS_DIR') or '/opt/easyaiot/rtamd-deps'
                if segment.startswith(gpu_deps.rstrip('/') + '/') or '/migraphx/' in segment:
                    continue
            elif 'ryzenai-deps/' in segment or '/ryzenai/' in segment:
                continue
            parts.append(segment)
        for sys_path in ('/usr/lib/x86_64-linux-gnu', '/usr/local/lib'):
            if os.path.isdir(sys_path):
                parts.append(sys_path)
    else:
        # deploy.env 中的 OpenCV/ORT 路径优先（须在 nvidia pip 库之前）
        parts.extend(_deploy_env_library_paths(resolved))
        for mounted in (
            '/opt/easyaiot/runtime-conda-lib',
            '/opt/easyaiot/ort-lib',
            '/opt/easyaiot/cuda-lib',
            '/opt/easyaiot/RUNTIME/lib',
        ):
            if os.path.isdir(mounted):
                parts.append(mounted)
        conda = (os.getenv('CONDA_PREFIX') or '').strip()
        if conda:
            parts.append(os.path.join(conda, 'lib'))
        # common local ORT layout (gpu preferred)
        root = _repo_root()
        runtime_bundle_lib = root / 'RUNTIME' / 'lib'
        if runtime_bundle_lib.is_dir():
            parts.append(str(runtime_bundle_lib))
        for arch in ('x64', 'aarch64'):
            for name in (
                f'onnxruntime-linux-{arch}-gpu-1.23.2',
                f'onnxruntime-linux-{arch}-1.23.2',
            ):
                ort = root / '.deps' / name / 'lib'
                if ort.is_dir():
                    parts.append(str(ort))
                    break
            else:
                continue
            break
        existing = (os.getenv('LD_LIBRARY_PATH') or '').strip()
        if existing:
            for segment in existing.split(':'):
                segment = segment.strip()
                if segment:
                    parts.append(segment)
        for cuda_path in (
            '/usr/local/cuda/lib64',
            '/usr/local/cuda/lib',
            '/usr/lib/x86_64-linux-gnu',
            '/usr/lib/aarch64-linux-gnu',
        ):
            if os.path.isdir(cuda_path):
                parts.append(cuda_path)
    # dedupe preserve order
    seen = set()
    out = []
    for p in parts:
        if p and p not in seen:
            seen.add(p)
            out.append(p)
    return ':'.join(out)
