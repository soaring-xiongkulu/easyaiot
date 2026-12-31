"""
媒体栈管理：统一走 media_deployer.py（docker API 主路径），compose 仅作回退。

- apply / stop / status / verify 均由 media_deployer.py 承担，与规范 11 号"部署入口唯一"一致；
- media_deployer.py 缺失或不可执行时，回退到旧的 docker compose 路径（兼容存量盒子）。
"""
import logging
import os
import shutil
import subprocess
from typing import Any, Dict, List

logger = logging.getLogger('easyaiot-node-agent.media')

MEDIA_CLUSTER_ROOT = os.environ.get('MEDIA_CLUSTER_ROOT', '/opt/easyaiot/media-cluster')
COMPOSE_FILE = os.path.join(MEDIA_CLUSTER_ROOT, 'docker-compose.media-node.yml')
DEPLOYER = os.path.join(MEDIA_CLUSTER_ROOT, 'media_deployer.py')

STACK_PROFILES = {
    'srs_live': {'MEDIA_NODE_TYPE': 'srs_live', 'service': 'srs'},
    'srs_ai': {'MEDIA_NODE_TYPE': 'srs_ai', 'service': 'srs'},
    'zlm': {'MEDIA_NODE_TYPE': 'zlm', 'service': 'zlm'},
}


def deployer_available() -> bool:
    return os.path.isfile(DEPLOYER)


def resolve_compose_cmd() -> List[str]:
    """返回 compose 命令；未安装时返回空列表（不再抛异常，交由调用方回退）。"""
    try:
        proc = subprocess.run(['docker', 'compose', 'version'], capture_output=True, text=True)
        if proc.returncode == 0:
            return ['docker', 'compose']
    except Exception:
        pass
    if shutil.which('docker-compose'):
        return ['docker-compose']
    return []


class MediaStackManager:
    def __init__(self):
        self._running: Dict[str, str] = {}

    def _run_deployer(self, action: str, env: Dict[str, str], extra: List[str] = None):
        cmd = ['python3', DEPLOYER, action] + (extra or [])
        logger.info('媒体栈 deployer 执行: %s', ' '.join(cmd))
        return subprocess.run(cmd, cwd=MEDIA_CLUSTER_ROOT, env=env, capture_output=True, text=True)

    def _ensure_rendered_configs(self, env: Dict[str, str]) -> None:
        install_script = os.path.join(MEDIA_CLUSTER_ROOT, 'install_media_stack.sh')
        if not os.path.isfile(install_script):
            srs_conf = os.path.join(MEDIA_CLUSTER_ROOT, 'conf', 'docker.conf')
            zlm_conf = os.path.join(MEDIA_CLUSTER_ROOT, 'conf', 'config.ini')
            raise FileNotFoundError(
                f'未找到 install_media_stack.sh，且缺少渲染配置 {srs_conf} / {zlm_conf}'
            )
        render_env = dict(env)
        render_env.setdefault('MEDIA_NODE_NAME', f"node-{render_env.get('NODE_ID', 'media')}")
        render_env.setdefault('MEDIA_NODE_HOST', os.environ.get('POD_IP', '127.0.0.1'))
        render_env['MEDIA_RENDER_CONFIGS_ONLY'] = '1'
        logger.info('渲染媒体栈配置（节点 tags 端口）: bash %s', install_script)
        proc = subprocess.run(
            ['bash', install_script],
            cwd=MEDIA_CLUSTER_ROOT,
            env=render_env,
            capture_output=True,
            text=True,
        )
        if proc.returncode != 0:
            raise RuntimeError(proc.stderr or proc.stdout or 'install_media_stack.sh 渲染配置失败')

    def deploy(self, spec: Dict[str, Any]) -> Dict[str, Any]:
        stack_type = spec.get('stackType') or spec.get('mediaType')
        if stack_type not in STACK_PROFILES:
            raise ValueError(f'不支持的媒体栈类型: {stack_type}')

        node_id = str(spec.get('nodeId') or os.environ.get('NODE_ID', 'media-node'))
        env = os.environ.copy()
        env.update({k: str(v) for k, v in (spec.get('env') or {}).items() if v is not None})
        env.setdefault('MEDIA_NODE_NAME', f'node-{node_id}')
        env['MEDIA_NODE_TYPE'] = STACK_PROFILES[stack_type]['MEDIA_NODE_TYPE']
        env.setdefault('MEDIA_SCHEDULER_HOST', os.environ.get('CONTROL_PLANE_HOST', '127.0.0.1'))
        env.setdefault('SRS_CANDIDATE_IP', os.environ.get('POD_IP', ''))
        env.setdefault('ZLM_HTTP_PORT', '6080')
        env.setdefault('MEDIA_CLUSTER_ROOT', MEDIA_CLUSTER_ROOT)
        # 现场未挂 NFS 时，录像目录与现场保持一致（走本地媒体目录），避免误建 /mnt 空目录
        env.setdefault('MEDIA_RECORDING_ROOT', os.environ.get('MEDIA_RECORDING_ROOT') or MEDIA_CLUSTER_ROOT)

        self._ensure_rendered_configs(env)

        if deployer_available():
            # 容器名前缀由 deployer 决定（显式环境变量优先，否则按既有容器反推），
            # 避免平台用数字 ID 触发时新建 "1002-srs" 之类与现场不一致的容器名。
            proc = self._run_deployer('apply', env, ['--backend', 'docker'])
            output = ((proc.stdout or '') + (proc.stderr or '')).strip()
            if proc.returncode != 0:
                raise RuntimeError(output or f'media_deployer.py apply 失败: {proc.returncode}')
            self._running[stack_type] = node_id
            return {
                'stackType': stack_type,
                'nodeId': node_id,
                'status': 'running',
                'deployer': 'media_deployer.py',
                'output': output[-2000:],
            }

        if not os.path.isfile(COMPOSE_FILE):
            raise FileNotFoundError(f'未找到 compose 文件: {COMPOSE_FILE}，且 media_deployer.py 不可用')
        compose = resolve_compose_cmd()
        if not compose:
            raise RuntimeError('未找到 docker compose / docker-compose，且 media_deployer.py 不可用')

        service = STACK_PROFILES[stack_type].get('service')
        env['MEDIA_NODE_ID'] = f'{node_id}-{service or "media"}'
        cmd = compose + ['-f', COMPOSE_FILE, 'up', '-d']
        if service:
            cmd.append(service)

        logger.info('启动媒体栈 %s: %s', stack_type, ' '.join(cmd))
        proc = subprocess.run(cmd, cwd=MEDIA_CLUSTER_ROOT, env=env, capture_output=True, text=True)
        if proc.returncode != 0:
            raise RuntimeError(proc.stderr or proc.stdout or f'docker compose 失败: {proc.returncode}')

        self._running[stack_type] = node_id
        return {'stackType': stack_type, 'nodeId': node_id, 'status': 'running', 'deployer': 'compose'}

    def stop(self, stack_type: str) -> bool:
        if stack_type not in STACK_PROFILES:
            return False
        service = STACK_PROFILES[stack_type].get('service')

        if deployer_available():
            env = os.environ.copy()
            env.setdefault('MEDIA_CLUSTER_ROOT', MEDIA_CLUSTER_ROOT)
            extra = ['--service', service] if service else []
            proc = self._run_deployer('stop', env, extra)
            self._running.pop(stack_type, None)
            return proc.returncode == 0

        if not os.path.isfile(COMPOSE_FILE):
            return False
        compose = resolve_compose_cmd()
        if not compose:
            return False
        cmd = compose + ['-f', COMPOSE_FILE, 'stop']
        if service:
            cmd.append(service)
        subprocess.run(cmd, cwd=MEDIA_CLUSTER_ROOT, capture_output=True, text=True)
        self._running.pop(stack_type, None)
        return True

    def verify(self) -> Dict[str, Any]:
        """媒体栈健康自检（平台可据此判定是否具备 srs_live 能力）。"""
        env = os.environ.copy()
        env.setdefault('MEDIA_CLUSTER_ROOT', MEDIA_CLUSTER_ROOT)
        env.setdefault('MEDIA_RECORDING_ROOT', os.environ.get('MEDIA_RECORDING_ROOT') or MEDIA_CLUSTER_ROOT)
        if deployer_available():
            proc = self._run_deployer('verify', env)
            output = ((proc.stdout or '') + (proc.stderr or '')).strip()
            return {'ok': proc.returncode == 0, 'deployer': 'media_deployer.py', 'output': output[-2000:]}
        return {'ok': False, 'deployer': 'compose', 'output': 'media_deployer.py 不可用'}

    def status(self) -> Dict[str, Any]:
        env = os.environ.copy()
        env.setdefault('MEDIA_CLUSTER_ROOT', MEDIA_CLUSTER_ROOT)
        env.setdefault('MEDIA_RECORDING_ROOT', os.environ.get('MEDIA_RECORDING_ROOT') or MEDIA_CLUSTER_ROOT)
        if deployer_available():
            proc = self._run_deployer('status', env)
            output = ((proc.stdout or '') + (proc.stderr or '')).strip()
            return {'ok': proc.returncode == 0, 'deployer': 'media_deployer.py', 'output': output[-4000:]}
        return {'ok': False, 'deployer': 'compose', 'output': 'media_deployer.py 不可用'}