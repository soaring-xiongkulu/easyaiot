"""算法任务的运行时探测和模型可用性，以任务执行位置为准。"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import re
import shlex
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import unquote, urlparse

from app.services import runtime_config_service as config
from app.utils import node_client

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class HardwareModel:
    suffixes: tuple[str, ...]
    fields: tuple[str, ...]


_BMODEL_FIELDS = ('bmodel_path', 'model_path', 'onnx_model_path')
HARDWARE_MODELS = {
    'rk3568': HardwareModel(('.rknn',), ('rknn_model_path', 'model_path', 'onnx_model_path')),
    'rk3576': HardwareModel(('.rknn',), ('rknn_model_path', 'model_path', 'onnx_model_path')),
    'rk3588': HardwareModel(('.rknn',), ('rknn_model_path', 'model_path', 'onnx_model_path')),
    'bm1684': HardwareModel(('.bmodel',), _BMODEL_FIELDS),
    'bm1688': HardwareModel(('.bmodel',), _BMODEL_FIELDS),
    'nvidia': HardwareModel(('.engine', '.plan'), ('tensorrt_model_path', 'model_path')),
    'amd': HardwareModel(('.onnx',), ('onnx_model_path', 'model_path')),
    'amd-npu': HardwareModel(('.onnx',), ('onnx_model_path', 'model_path')),
    'ascend310b': HardwareModel(('.om',), ('model_path',)),
    'ascend310p': HardwareModel(('.om',), ('model_path',)),
    'ascend300v': HardwareModel(('.om',), ('model_path',)),
    'ascend300iduo': HardwareModel(('.om',), ('model_path',)),
    'hi3519dv500': HardwareModel(('.om',), ('model_path',)),
    'hi3516dv500': HardwareModel(('.om',), ('model_path',)),
    'sunrise5': HardwareModel(('.bin',), ('model_path',)),
}


def registered_artifacts(record, target):
    """识别登记的原生权重，兼容相对对象键与 MinIO 下载链接。"""
    profile = HARDWARE_MODELS[target]
    exported = exported_artifact(record, target)
    references = (exported,) if exported else (record.get(field) for field in profile.fields)
    for value in references:
        ref = str(value or '').strip()
        if not ref:
            continue
        keys = config._resolve_object_ref_candidates(ref)
        filename = keys[0][1] if keys else unquote(urlparse(ref).path)
        suffix = Path(filename).suffix.lower()
        if suffix in profile.suffixes:
            yield ref, suffix, keys


def exported_artifact(record, target):
    exports = record.get('runtime_artifacts')
    return exports.get(target) if isinstance(exports, dict) else None


def check_node_runtime(node_id, target, model_ids=()):
    """旧节点接口的通用结果仍可用，芯片必须返回对应模块的探测结果。"""
    try:
        if target == 'generic':
            check = node_client.check_runtime_cpp_ready(int(node_id))
        else:
            check = node_client.check_runtime_cpp_ready(int(node_id), target, model_ids)
    except Exception:
        logger.warning('运行时探测失败 node_id=%s target=%s', node_id, target, exc_info=True)
        return {'message': '无法检测目标节点运行时，请检查节点连接和 SSH 配置'}
    if target != 'generic' and check.get('runtimeTarget') != target:
        return {'message': '节点服务未返回所选芯片的探测结果，请升级节点服务'}
    if target in HARDWARE_MODELS:
        expected = Path(config.remote_runtime_bin(target))
        allowed = (str(expected), str(expected.parent.parent / 'build' / 'RUNTIME'))
        if check.get('runtimeReady') and check.get('runtimePath') not in allowed:
            return {'message': '目标节点返回的运行时路径与所选芯片不匹配'}
    return check


def _local_runtime_status(target):
    status = {**config.read_runtime_version_info(runtime_target=target), 'scope': 'local'}
    if target not in HARDWARE_MODELS or not status.get('ready'):
        return status
    try:
        args = config.runtime_launch_command(status['binPath'], '--version', target)
        env = {**os.environ, 'LD_LIBRARY_PATH': config.runtime_library_path_env(target)}
        result = subprocess.run(args, env=env, capture_output=True, text=True, timeout=5, check=True)
        if target == 'amd':
            prefixes = (status['module'], 'RUNTIME-AMD-GPU', 'RUNTIME-AMD')
        elif target == 'amd-npu':
            prefixes = (status['module'], 'RUNTIME-AMD-NPU')
        else:
            prefixes = (status['module'],)
        version = next(line.split(maxsplit=1)[1] for line in result.stdout.splitlines()
                       if any(line.startswith(prefix + ' ') for prefix in prefixes)
                       and len(line.split(maxsplit=1)) == 2)
        status['version'] = status.get('version') or version
    except (OSError, ValueError, StopIteration, subprocess.SubprocessError):
        status.update(ready=False, message='本机运行时无法执行，请检查芯片运行时和驱动库')
    return status


def runtime_status(target, policy, node_id, model_ids=()):
    if policy == 'auto':
        return {'target': target, 'module': config.runtime_module_name(target), 'scope': 'auto',
                'message': ('芯片运行时需要本机部署或指定节点' if target in HARDWARE_MODELS
                            else '启动时由调度器选择节点并检查运行时')}
    if policy != 'node':
        status = _local_runtime_status(target)
        if model_ids:
            status['models'] = model_availability(target, model_ids)
        return status
    status = {'target': target, 'module': config.runtime_module_name(target), 'scope': 'node',
              'nodeId': node_id, 'ready': False}
    if not node_id:
        return {**status, 'message': '请选择执行节点'}
    check = check_node_runtime(node_id, target, model_ids)
    return {**status, 'ready': check.get('runtimeReady') is True, 'binPath': check.get('runtimePath'),
            'version': check.get('version'), 'message': check.get('message'),
            'models': model_availability(target, model_ids, node_id=node_id, check=check)}


def _remote_cached_model(check, model_id, target):
    cached = (check.get('models') or {}).get(str(model_id)) or {}
    weight = cached.get('weight')
    if not weight or Path(weight).suffix.lower() not in HARDWARE_MODELS[target].suffixes:
        return None
    return weight, cached.get('labels')


def local_cached_models(directory, target):
    if directory and directory.is_dir():
        candidates = sorted(directory.iterdir(), key=lambda path: (path.stem.lower() != 'model', path.name))
        for path in candidates:
            if path.suffix.lower() in HARDWARE_MODELS[target].suffixes and path.is_file() and path.stat().st_size:
                yield path


def _local_labels(weight):
    for label in (weight.with_suffix('.names'), weight.with_suffix('.txt'), weight.parent / 'model.names'):
        if label.is_file() and label.stat().st_size:
            return label
    return None


def _cached_export(directory, target, default_labels=None):
    if directory is None:
        return None
    target_dir = directory / target
    try:
        key = (target_dir / '.active-export').read_text(encoding='ascii').strip()
    except (OSError, UnicodeError):
        return None
    if not re.fullmatch(r'[0-9a-f]{24}', key):
        return None
    for weight in local_cached_models(target_dir / key, target):
        labels = _local_labels(weight) or default_labels
        if labels:
            return str(weight), str(labels)
    return None


def materialize_registered_model(model_id, target, directory, default_labels=None, *, record=None):
    from app.services.minio_service import ModelService

    if record is None:
        record = config._fetch_model_record(model_id) or {}
    exported = exported_artifact(record, target)
    if exported:
        key_id = hashlib.sha256(exported.encode()).hexdigest()[:24]
        directory = directory / target / key_id
    directory.mkdir(parents=True, exist_ok=True)
    labels = config._write_names_file(directory, record)
    for ref, suffix, keys in registered_artifacts(record, target):
        path = Path(ref)
        if path.is_absolute() and path.is_file() and path.stat().st_size:
            names = labels or _local_labels(path) or default_labels
            if names:
                return str(path), str(names)
        if not keys or not (labels or default_labels):
            continue
        destination = directory / f'model{suffix}'
        if exported and destination.is_file() and destination.stat().st_size:
            return str(destination), str(labels or default_labels)
        for bucket, key in keys:
            with tempfile.TemporaryDirectory(dir=directory) as staging:
                download = Path(staging) / destination.name
                ok, _ = ModelService.download_from_minio(bucket, key, str(download))
                if ok and download.is_file() and download.stat().st_size:
                    download.replace(destination)
                    return str(destination), str(labels or default_labels)
    return None


def resolve_local_native_model(model_id, target, directory, default_labels=None):
    record = config._fetch_model_record(model_id) or {}
    target_dir = directory / target
    active_export = target_dir / '.active-export'
    if exported_artifact(record, target):
        result = materialize_registered_model(model_id, target, directory, default_labels, record=record)
        if result and Path(result[0]).parent.parent == target_dir:
            try:
                with tempfile.TemporaryDirectory(dir=target_dir) as staging:
                    marker = Path(staging) / active_export.name
                    marker.write_text(Path(result[0]).parent.name, encoding='ascii')
                    marker.replace(active_export)
            except OSError:
                logger.warning('无法记录本地模型缓存 model_id=%s target=%s', model_id, target, exc_info=True)
        return result
    if 'runtime_artifacts' in record:
        # The registry can explicitly remove a target export.
        try:
            active_export.unlink(missing_ok=True)
        except OSError:
            logger.warning('无法清除本地模型缓存记录 model_id=%s target=%s', model_id, target, exc_info=True)
    else:
        cached = _cached_export(directory, target, default_labels)
        if cached:
            return cached
    # Keep legacy on-disk deployments usable when no explicit export is registered.
    for path in local_cached_models(directory, target):
        labels = _local_labels(path) or default_labels
        if labels:
            return str(path), str(labels)
    return materialize_registered_model(model_id, target, directory, default_labels, record=record)


def _local_model_exists(model_id, target, *, allow_cached_export=False):
    directory = config._resolve_custom_model_dir(model_id, prefer_cluster=False)
    if allow_cached_export and _cached_export(directory, target):
        return True
    return any(target not in config.LABELLED_RUNTIME_TARGETS or _local_labels(path)
               for path in local_cached_models(directory, target))


def model_availability(target, model_ids, *, node_id=None, check=None):
    """只检查已选模型，网页和任务保存共用，避免全量扫描或写入缓存。"""
    if target not in HARDWARE_MODELS or target in config.AMD_RUNTIME_TARGETS:
        return {}
    result = {}
    probe_completed = (check or {}).get('modelCacheChecked') is True
    for model_id in dict.fromkeys(model_ids):
        if model_id == -2:
            cached = _remote_cached_model(check or {}, model_id, target)
            if cached or not node_id:
                result[model_id] = 'builtin'
            else:
                result[model_id] = 'missing' if probe_completed else 'unverified'
            continue
        if model_id <= 0:
            result[model_id] = 'missing'
            continue
        record = config._fetch_model_record(model_id) or {}
        exported = exported_artifact(record, target)
        cached = _remote_cached_model(check or {}, model_id, target)
        if not exported and ((cached and (cached[1] or target not in config.LABELLED_RUNTIME_TARGETS)) or (
            not node_id and _local_model_exists(model_id, target, allow_cached_export='runtime_artifacts' not in record)
        )):
            result[model_id] = 'cached'
            continue
        has_labels = target not in config.LABELLED_RUNTIME_TARGETS or config._record_class_names(record)
        registered = any(
            (keys and has_labels) or (
                not node_id and Path(ref).is_absolute() and Path(ref).is_file() and
                (has_labels or _local_labels(Path(ref)))
            )
            for ref, _, keys in registered_artifacts(record, target)
        )
        if registered:
            result[model_id] = 'registered'
        else:
            result[model_id] = 'unverified' if node_id and not probe_completed else 'missing'
    return result


def validate_task_runtime(target, task_type, policy, node_id, model_ids):
    config.validate_runtime_task_policy(target, task_type, policy)
    if policy == 'node' and (not node_id or int(node_id) < 1):
        raise ValueError('指定节点调度必须选择目标节点')
    config.validate_runtime_model_contract(target, model_ids)
    if target not in HARDWARE_MODELS or target in config.AMD_RUNTIME_TARGETS:
        return
    check = check_node_runtime(node_id, target, model_ids) if policy == 'node' else None
    status = model_availability(target, model_ids, node_id=node_id if policy == 'node' else None, check=check)
    unverified = [mid for mid, state in status.items() if state == 'unverified' and mid > 0]
    if unverified:
        raise ValueError(f'无法检查目标节点上的模型 {unverified}。请检查节点的 SSH 状态或登记对应芯片的权重')
    missing = [mid for mid, state in status.items() if state == 'missing' and mid != -2]
    if missing:
        suffix = '/'.join(HARDWARE_MODELS[target].suffixes)
        raise ValueError(f'模型 {missing} 缺少 {target} 可用的 {suffix} 权重，请登记对应芯片的权重或检查执行节点的模型缓存和标签')


def _remote_models(target, model_ids, check):
    module_labels = str(Path(config.remote_runtime_work_dir(target)) / 'models' / 'coco.names')
    model_root = Path(os.getenv('NODE_REMOTE_VIDEO_ROOT', '/opt/easyaiot/VIDEO')) / 'data' / 'models'
    models, artifacts = [], []
    for model_id in model_ids:
        record = (config._fetch_model_record(model_id) or {}) if model_id > 0 else {}
        cached = _remote_cached_model(check, model_id, target)
        if not exported_artifact(record, target) and cached and (cached[1] or target not in config.LABELLED_RUNTIME_TARGETS):
            weight, labels = cached
            models.append((model_id, weight, labels or module_labels))
            continue
        if model_id == -2:
            raise ValueError(f'目标节点缺少 {config.runtime_module_name(target)} 的内置模型或类别文件')
        labels = config._record_class_names(record)
        if target in config.LABELLED_RUNTIME_TARGETS and not labels:
            raise ValueError(f'{config.runtime_module_name(target)} 模型 {model_id} 缺少按训练索引登记的类别标签')
        for ref, suffix, keys in registered_artifacts(record, target):
            if not keys:
                continue
            key_id = hashlib.sha256(ref.encode()).hexdigest()[:24]
            directory = model_root / str(model_id) / target / key_id
            weight = str(directory / f'model{suffix}')
            names = str(directory / 'model.names') if labels else module_labels
            artifacts.append({'path': weight, 'objects': keys,
                              'labelsPath': names if labels else None, 'labels': labels,
                              'modelId': model_id})
            models.append((model_id, weight, names))
            break
        else:
            raise ValueError(f'模型 {model_id} 在目标节点没有可用的 {target} 权重，且模型库没有登记对应权重')
    return models, artifacts


def prepare_remote_runtime(task, target, node_id, host):
    if target in HARDWARE_MODELS:
        raw_ids = task.model_ids
        config.validate_runtime_model_contract(target, raw_ids)
        model_ids = list(map(int, json.loads(raw_ids) if isinstance(raw_ids, str) else raw_ids))
    else:
        model_ids = []
    check = check_node_runtime(node_id, target, model_ids)
    if check.get('runtimeReady') is not True:
        module = config.runtime_module_name(target)
        detail = check.get('message') or '请在节点安装对应的运行时'
        raise RuntimeError(f'节点 {host} 的 {module} 未就绪。{detail}')
    runtime_bin = check.get('runtimePath') or config.remote_runtime_bin(target)
    if target not in HARDWARE_MODELS:
        return runtime_bin, None, []
    models, artifacts = _remote_models(target, model_ids, check)
    return runtime_bin, models, artifacts


def remote_runtime_command(runtime_bin, ini_paths, target, models=None):
    checks = []
    if models:
        paths = dict.fromkeys(path for _, weight, labels in models for path in (weight, labels))
        checks = [f'test -r {shlex.quote(path)} && test -s {shlex.quote(path)}'
                  f' || {{ echo {shlex.quote("缺少模型文件 " + path)} >&2; exit 1; }}'
                  for path in paths]

    if target in HARDWARE_MODELS:
        env_file = shlex.quote(config.remote_runtime_work_dir(target) + '/env.sh')
        if target in config.AMD_RUNTIME_TARGETS:
            installed_env = (
                '/etc/easyaiot/runtime-amd/runtime.env'
                if target == config.RUNTIME_TARGET_AMD
                else '/etc/easyaiot/runtime-amd-npu/runtime.env'
            )
            checks.append(
                f'if [ -r {shlex.quote(installed_env)} ]; then set -a; source {shlex.quote(installed_env)}; set +a; fi'
            )
        elif target in config.HISI_RUNTIME_TARGETS:
            installed_env = f'/etc/easyaiot/runtime-{target}/runtime.env'
            checks.append(
                f'if [ -r {shlex.quote(installed_env)} ]; then set -a; source {shlex.quote(installed_env)}; set +a; fi'
            )
        elif target in config.SUNRISE5_RUNTIME_TARGETS:
            installed_env = '/etc/easyaiot/runtime-sunrise5/runtime.env'
            checks.append(
                f'if [ -r {shlex.quote(installed_env)} ]; then set -a; source {shlex.quote(installed_env)}; set +a; fi'
            )
        checks.append(f'if [ -r {env_file} ]; then source {env_file}; fi')

    if target in config.ASCEND_RUNTIME_TARGETS:
        sidecar = shlex.quote(str(Path(runtime_bin).parent / 'cann_env.sh'))
        installed = shlex.quote(config.remote_runtime_work_dir(target) + '/scripts/cann_env.sh')
        checks.append(f'if [ -r {sidecar} ]; then source {sidecar}; else source {installed}; fi')
        checks.append('load_cann_env')

    if len(ini_paths) == 1:
        command = [runtime_bin, ini_paths[0]]
        if not checks:
            return command
        return ['/bin/bash', '-c', '; '.join(['set -e', *checks, 'exec ' + shlex.join(command)])]
    script = '; '.join([
        'set -e', *checks, 'pids=()',
        'trap \'kill "${pids[@]}" 2>/dev/null || true\' EXIT TERM INT',
        'for ini in ' + shlex.join(ini_paths) +
        f'; do {shlex.quote(runtime_bin)} "$ini" & pids+=($!); done',
        'wait',
    ])
    return ['/bin/bash', '-c', script]
