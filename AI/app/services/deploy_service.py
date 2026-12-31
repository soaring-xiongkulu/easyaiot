"""
模型部署服务业务逻辑
@author 翱翔的雄库鲁
@email andywebjava@163.com
@wechat EasyAIoT2025
"""
import json
import os
import socket
import uuid
import logging
from datetime import datetime
from urllib.parse import urlparse

from db_models import db, Model, AIService, beijing_now
from app.utils.node_remote_python import resolve_ai_bundle_python
from .deploy_daemon import DeployServiceDaemon

logger = logging.getLogger(__name__)

WORKLOAD_TYPE_AI = 'ai_service'


# 保存当前正在运行的所有守护进程对象
_deploy_daemons: dict[int, DeployServiceDaemon] = {}


def _ai_api_base() -> str:
    """自研引擎/推理服务回连 AI 模块的地址；禁止把 localhost 下发到边缘节点。"""
    explicit = (os.getenv('AI_SERVICE_API') or os.getenv('AI_PUBLIC_URL') or '').strip()
    if explicit:
        return explicit.rstrip('/')
    host = (os.getenv('EASYAIOT_PLATFORM_HOST') or '').strip()
    if not host:
        for key in ('GATEWAY_URL', 'JAVA_BACKEND_URL'):
            raw = (os.getenv(key) or '').strip()
            if raw:
                host = urlparse(raw).hostname or ''
                if host:
                    break
    port = (os.getenv('AI_SERVICE_PORT') or '5000').strip() or '5000'
    if host and host not in ('127.0.0.1', 'localhost'):
        return 'http://%s:%s' % (host, port)
    return 'http://127.0.0.1:%s' % port


def _deploy_script_name(model_format: str) -> str:
    """TensorRT 自研引擎走契约壳 run_trt_deploy.py，其余走通用推理服务 run_deploy.py。"""
    normalized = (model_format or '').strip().lower()
    if normalized in ('tensorrt', 'trt', 'engine', 'plan'):
        return 'run_trt_deploy.py'
    return 'run_deploy.py'


def _resolve_deploy_python(ai_root_remote: str, model_format: str) -> str:
    """TensorRT 契约壳只依赖标准库，直接用节点系统 Python，
    不必等 AI bundle 的第三方环境安装完成。"""
    normalized = (model_format or '').strip().lower()
    if normalized in ('tensorrt', 'trt', 'engine', 'plan'):
        explicit = (os.getenv('NODE_REMOTE_PYTHON_TRT') or '').strip()
        return explicit or '/usr/bin/python3'
    return resolve_ai_bundle_python(ai_root_remote)


def _get_log_file_path(service_id: int) -> str:
    """获取日志文件路径（按日期）"""
    service = AIService.query.get(service_id)
    ai_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    log_base_dir = os.path.join(ai_root, 'logs')
    
    if service and service.log_path:
        log_dir = service.log_path
    else:
        log_dir = os.path.join(log_base_dir, str(service_id))
        os.makedirs(log_dir, exist_ok=True)
    
    # 按日期创建日志文件
    log_filename = datetime.now().strftime('%Y-%m-%d.log')
    return os.path.join(log_dir, log_filename)


def _get_service(service_id: int) -> AIService:
    """获取服务对象"""
    service = AIService.query.get(service_id)
    if not service:
        raise ValueError(f'服务[{service_id}]不存在')
    return service


def _get_model(model_id: int) -> Model:
    """获取模型对象"""
    model = Model.query.get(model_id)
    if not model:
        raise ValueError(f'模型[{model_id}]不存在')
    return model


def _get_local_ip():
    """获取本地IP地址"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('8.8.8.8', 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return '127.0.0.1'


def _get_mac_address():
    """获取MAC地址"""
    try:
        mac = uuid.getnode()
        return ':'.join(['{:02x}'.format((mac >> elements) & 0xff) for elements in range(0, 2 * 6, 2)][::-1])
    except:
        return 'unknown'


def _check_port_available(host, port):
    """检查端口是否可用"""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.bind((host, port))
        sock.close()
        return True
    except OSError:
        return False
    finally:
        try:
            sock.close()
        except:
            pass


def _find_available_port(start_port=8000, max_attempts=100, exclude_ports=None):
    """查找可用端口
    
    Args:
        start_port: 起始端口
        max_attempts: 最大尝试次数
        exclude_ports: 要排除的端口集合（用于避免与已有实例端口冲突）
    """
    if exclude_ports is None:
        exclude_ports = set()
    
    for i in range(max_attempts):
        port = start_port + i
        # 检查端口是否在排除列表中
        if port in exclude_ports:
            continue
        # 检查端口是否可用
        if _check_port_available('0.0.0.0', port):
            return port
    return None


def _download_model_to_local(model_path: str, model_id: int) -> tuple[str | None, str | None]:
    """下载模型文件到本地（如果是MinIO URL）
    
    Args:
        model_path: 模型文件路径（可能是MinIO URL或本地路径）
        model_id: 模型ID（用于创建存储目录）
    
    Returns:
        tuple: (local_path: str | None, error_message: str | None)
               - 成功时返回 (本地路径, None)
               - 失败时返回 (None, 错误信息)
    """
    # 获取AI模块根目录
    ai_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    
    # 如果不是MinIO URL，处理本地路径
    if not model_path.startswith('/api/v1/buckets/'):
        # 如果是相对路径，转换为绝对路径（相对于AI模块根目录）
        if not os.path.isabs(model_path):
            model_path = os.path.join(ai_root, model_path)
        else:
            model_path = os.path.abspath(model_path)
        
        if os.path.exists(model_path):
            logger.info(f'模型文件已存在（本地路径）: {model_path}')
            return model_path, None
        else:
            error_msg = f'模型文件不存在: {model_path}'
            logger.warning(error_msg)
            return None, error_msg
    
    # 解析MinIO URL
    import urllib.parse
    try:
        parsed = urllib.parse.urlparse(model_path)
        path_parts = parsed.path.split('/')
        
        # 提取bucket名称: /api/v1/buckets/{bucket_name}/objects/...
        if len(path_parts) >= 5 and path_parts[3] == 'buckets':
            bucket_name = path_parts[4]
        else:
            error_msg = f'URL格式不正确，无法提取bucket名称: {model_path}'
            logger.warning(error_msg)
            return None, error_msg
        
        # 提取object_key
        query_params = urllib.parse.parse_qs(parsed.query)
        object_key = query_params.get('prefix', [None])[0]
        
        if not object_key:
            error_msg = f'URL中缺少prefix参数: {model_path}'
            logger.warning(error_msg)
            return None, error_msg
        
        # 创建模型存储目录（集群模式下使用 CephFS 共享缓存）
        try:
            from cluster_storage import get_ai_models_dir
            model_storage_dir = os.path.join(get_ai_models_dir(), str(model_id))
        except ImportError:
            model_storage_dir = os.path.join(ai_root, 'data', 'models', str(model_id))
        os.makedirs(model_storage_dir, exist_ok=True)
        
        # 从object_key中提取文件名
        filename = os.path.basename(object_key) or f"model_{model_id}"
        local_path = os.path.join(model_storage_dir, filename)
        
        # 如果文件已存在，直接返回（避免重复下载）
        if os.path.exists(local_path):
            file_size = os.path.getsize(local_path)
            logger.info(f'模型文件已存在，跳过下载: {local_path}, 大小: {file_size} 字节')
            return local_path, None
        
        # 下载文件
        logger.info(f'开始从MinIO下载模型文件...')
        logger.info(f'  Bucket: {bucket_name}')
        logger.info(f'  Object: {object_key}')
        logger.info(f'  目标路径: {local_path}')
        
        from app.services.minio_service import ModelService
        success, error_msg = ModelService.download_from_minio(
            bucket_name, object_key, local_path
        )
        
        if success:
            file_size = os.path.getsize(local_path)
            logger.info(f'模型文件下载成功: {local_path}, 大小: {file_size} 字节')
            return local_path, None
        else:
            # 生成友好的错误提示
            if error_msg and ('InvalidAccessKeyId' in error_msg or 'InvalidAccessKey' in error_msg or 'Access Key' in error_msg):
                friendly_msg = f'模型文件下载失败：MinIO访问密钥配置错误，请检查MinIO配置（bucket: {bucket_name}）。提示：请确认MINIO_ACCESS_KEY和MINIO_SECRET_KEY配置正确。'
            elif error_msg and '不存在' in error_msg or 'NoSuchKey' in error_msg:
                friendly_msg = f'模型文件不存在于MinIO存储中（bucket: {bucket_name}）'
            else:
                friendly_msg = f'模型文件下载失败：{error_msg}（bucket: {bucket_name}）'
            
            logger.warning(friendly_msg)
            return None, friendly_msg
            
    except Exception as e:
        error_msg = f'下载模型文件异常: {str(e)}'
        logger.error(error_msg, exc_info=True)
        return None, error_msg


def _get_ai_root() -> str:
    return os.path.dirname(os.path.dirname(os.path.dirname(__file__)))


def _local_trt_backend_missing() -> str | None:
    """本机 TensorRT 服务依赖 GPU-PIPELINE 二进制（run_trt_deploy.py 会拉起它）。

    缺失时返回可操作的错误文案；可用时返回 None。
    注意：即使二进制存在，盒子（arm64/Jetson）构建的 .engine 也无法在 x86 控制面加载。
    """
    candidates = []
    env_bin = (os.getenv('GPU_PIPELINE_BIN') or '').strip()
    if env_bin:
        candidates.append(env_bin)
    candidates.extend([
        os.path.join(_get_ai_root(), 'GPU-PIPELINE', 'build', 'gpu_pipeline'),
        '/opt/easyaiot/GPU-PIPELINE/build/gpu_pipeline',
        '/home/nvidia/easyaiot/GPU-PIPELINE/build/gpu_pipeline',
    ])
    for path in candidates:
        if os.path.isfile(path) and os.access(path, os.X_OK):
            return None
    return (
        '本机（控制面）不支持 TensorRT 服务模式部署：未找到 GPU-PIPELINE 推理后端'
        '（已尝试 %s）。可选做法：①改用带 ONNX/PyTorch 权重的模型部署；'
        '②把该 TensorRT 模型部署到已安装 GPU-PIPELINE 的 GPU 节点；'
        '③图片分析不需要部署服务，直接在分析弹窗里选带 ONNX/PT 权重的模型即可。'
        % '、'.join(candidates)
    )


def _assert_engine_artifact_match(model: Model, requirement: dict | None) -> dict | None:
    """TensorRT 远程部署前强制校验 engine 制品命中（A 方案第 4 项从严）。

    规则（任一不满足即显式失败，不回退、不猜测）：
    1. 该模型必须已登记 engine 制品，否则一律拒绝部署；
    2. 部署请求必须携带目标设备元数据（先做「盒子环境预检」），否则无法证明命中；
    3. 已提供字段必须与制品逐项一致，不匹配时列出字段级原因。

    :return: 命中的制品 dict（含 object_key/md5），供调用方按目标设备选对引擎文件
    """
    from db_models import ENGINE_METADATA_FIELDS, ModelEngineArtifact
    from app.services.engine_artifact_service import find_best_match, metadata_field_labels

    total = ModelEngineArtifact.query.filter_by(model_id=model.id).count()
    if not total:
        raise ValueError(
            f'模型「{model.name}」尚未登记 TensorRT engine 制品，禁止远程部署。'
            f'请在目标盒子上用 build_engine.sh 构建后自动上报，'
            f'或调用 POST /model/{model.id}/engine_artifacts/upload 登记制品'
        )

    req = {k: v for k, v in (requirement or {}).items() if str(v or '').strip()}
    if not req:
        raise ValueError(
            '部署请求未携带目标设备元数据，无法校验 engine 制品命中：'
            '请选择「指定节点」并先点击「盒子环境预检」采集 TRT/CUDA/GPU 架构/精度'
        )

    result = find_best_match(model.id, req)
    if not result.get('hit'):
        raise ValueError(
            f"{result.get('reason') or 'engine 制品与目标设备不匹配'}；"
            '请在目标盒子上重新构建 engine 并登记制品，平台不会回退到 CPU 推理'
        )

    labels = metadata_field_labels()
    unverified = [labels.get(f, f) for f in ENGINE_METADATA_FIELDS if f not in req]
    if unverified:
        logger.warning(
            'engine 制品命中，但以下元数据未参与校验（设备侧未提供）：%s', '、'.join(unverified),
        )
    return result.get('artifact')


def _engine_artifact_deploy_path(artifact: dict | None) -> str | None:
    """把命中制品的 object_key 转成 MinIO 下载 URL；非对象存储路径返回 None。"""
    if not artifact:
        return None
    from app.services import artifact_store

    bucket, key = artifact_store.split_bucket_key(artifact.get('object_key'))
    if not bucket or not key:
        return None
    return f"/api/v1/buckets/{bucket}/objects/download?prefix={key}"


def _use_remote_deploy(target_node_id: int | None, auto_schedule: bool) -> bool:
    from app.utils.node_client import is_remote_deploy_enabled
    if not is_remote_deploy_enabled():
        return False
    return target_node_id is not None or auto_schedule


def _build_deploy_env(
    ai_service: AIService,
    model: Model,
    model_path: str,
    model_format: str,
    server_ip: str,
    start_port: int,
    ai_root: str,
) -> dict:
    env = {}
    for key in (
        'DATABASE_URL', 'NACOS_SERVER', 'NACOS_NAMESPACE', 'NACOS_USERNAME', 'NACOS_PASSWORD',
        'MINIO_ENDPOINT', 'MINIO_ACCESS_KEY', 'MINIO_SECRET_KEY', 'MINIO_SECURE',
        'KAFKA_BOOTSTRAP_SERVERS', 'MODEL_AI_PUSH_URL', 'CUDA_VISIBLE_DEVICES',
        'USE_GPU', 'NVIDIA_VISIBLE_DEVICES', 'ORT_EXECUTION_PROVIDERS', 'AI_ENV',
        'JAVA_BACKEND_URL',
        'CLUSTER_MODE', 'MEDIA_HOST_DATA_ROOT', 'AI_DATASETS_DIR', 'AI_MODELS_DIR',
    ):
        val = os.getenv(key)
        if val:
            env[key] = val
    env['AI_ROOT'] = ai_root
    env['AI_SERVICE_API'] = _ai_api_base()
    # 自研 TensorRT 引擎契约：TRT_ENGINE_* / TRT_PIPELINE_* 由控制面统一配置后原样下发到节点
    for key, val in os.environ.items():
        if (key.startswith('TRT_ENGINE_') or key.startswith('TRT_PIPELINE_')) and val:
            env[key] = val
    env['MODEL_ID'] = str(ai_service.model_id)
    env['MODEL_PATH'] = model_path
    env['SERVICE_ID'] = str(ai_service.id)
    env['SERVICE_NAME'] = ai_service.service_name
    env['PORT'] = str(ai_service.port or start_port)
    env['START_PORT'] = str(start_port)
    env['SERVER_IP'] = server_ip
    env['POD_IP'] = server_ip
    env['MODEL_VERSION'] = ai_service.model_version or model.version or 'V1.0.0'
    env['MODEL_FORMAT'] = ai_service.format or model_format
    env['LOG_PATH'] = ai_service.log_path or ''

    # pipeline 模式：一路流 + 一组引擎 + 画框推流，仍复用 run_trt_deploy.py 契约壳
    if (ai_service.engine_mode or 'trt_service').strip().lower() == 'pipeline':
        spec_raw = (ai_service.engine_spec or '').strip()
        spec = {}
        if spec_raw:
            try:
                spec = json.loads(spec_raw) or {}
            except (ValueError, TypeError):
                logger.warning('engine_spec 不是合法 JSON，按空配置下发 service_id=%s', ai_service.id)
                spec = {}
        env['TRT_PIPELINE_MODE'] = '1'
        env['TRT_PIPELINE_SPEC'] = spec_raw
        env['TRT_PIPELINE_INPUT'] = (ai_service.input_source or '').strip()
        env['TRT_PIPELINE_OUTPUT'] = (ai_service.push_url or '').strip()
        env['TRT_PIPELINE_BIN'] = os.getenv(
            'TRT_PIPELINE_BIN', '/opt/easyaiot/GPU-PIPELINE/build/gpu_pipeline'
        )
        env['TRT_PIPELINE_WIDTH'] = str(spec.get('width') or 704)
        env['TRT_PIPELINE_HEIGHT'] = str(spec.get('height') or 576)
        env['TRT_PIPELINE_FPS'] = str(spec.get('fps') or 25)
        env['TRT_PIPELINE_INFER_EVERY'] = str(spec.get('infer_every') or 2)
    return env


def _deploy_on_remote_node(
    ai_service: AIService,
    model: Model,
    model_path: str,
    model_format: str,
    start_port: int,
    target_node_id: int | None,
    auto_schedule: bool,
    prefer_gpu: bool | None = None,
) -> dict:
    from app.utils import node_client

    allocation = node_client.allocate_node(
        WORKLOAD_TYPE_AI,
        str(ai_service.id),
        capabilities=['ai_inference'],
        target_node_id=target_node_id,
        prefer_gpu=prefer_gpu,
        sticky=True,
    )
    node_id = allocation['nodeId']
    host = allocation['host']
    gpu_ids = allocation.get('gpuIds')

    ai_root_remote = os.getenv('NODE_REMOTE_AI_ROOT', '/opt/easyaiot/AI')
    work_dir = os.path.join(ai_root_remote, 'services', 'ai_service')
    log_dir = os.path.join(ai_root_remote, 'logs', str(ai_service.id))
    python_exec = _resolve_deploy_python(ai_root_remote, model_format)
    deploy_script = os.path.join(work_dir, _deploy_script_name(model_format))
    command = [python_exec, deploy_script]

    ai_service.log_path = log_dir
    env = _build_deploy_env(ai_service, model, model_path, model_format, host, start_port, ai_root_remote)

    result = node_client.deploy_workload(
        node_id=node_id,
        workload_type=WORKLOAD_TYPE_AI,
        workload_id=str(ai_service.id),
        command=command,
        work_dir=work_dir,
        log_dir=log_dir,
        env=env,
        gpu_ids=gpu_ids,
    )

    port = int(env.get('PORT', ai_service.port or start_port))
    ai_service.node_id = node_id
    ai_service.server_ip = host
    ai_service.port = port
    ai_service.inference_endpoint = f'http://{host}:{port}/inference'
    ai_service.status = 'offline'
    db.session.commit()

    logger.info(
        '远程部署已下发 node_id=%s host=%s pid=%s service_id=%s',
        node_id, host, result.get('pid'), ai_service.id,
    )
    return {
        'code': 0,
        'msg': f'已下发到节点 {host}，服务正在启动中',
        'data': ai_service.to_dict(),
        'remote': True,
    }


def _stop_remote_service(service: AIService) -> None:
    if not service.node_id:
        return
    from app.utils import node_client
    try:
        node_client.stop_workload(service.node_id, WORKLOAD_TYPE_AI, str(service.id))
    except Exception as e:
        logger.warning('远程停止服务失败 service_id=%s: %s', service.id, e)


def _infer_model_format(model: Model, model_path: str) -> str:
    """推断模型格式"""
    model_path_lower = model_path.lower()
    if model_path_lower.endswith('.onnx') or 'onnx' in model_path_lower:
        return 'onnx'
    elif model_path_lower.endswith(('.pt', '.pth')) or 'pytorch' in model_path_lower or 'torch' in model_path_lower:
        return 'pytorch'
    elif 'openvino' in model_path_lower:
        return 'openvino'
    elif 'tensorrt' in model_path_lower or model_path_lower.endswith(('.trt', '.engine', '.plan')):
        return 'tensorrt'
    elif model_path_lower.endswith('.tflite'):
        return 'tflite'
    elif 'coreml' in model_path_lower or model_path_lower.endswith('.mlmodel'):
        return 'coreml'
    else:
        # 根据路径字段判断
        if model.onnx_model_path:
            return 'onnx'
        elif model.torchscript_model_path:
            return 'torchscript'
        elif model.tensorrt_model_path:
            return 'tensorrt'
        elif model.openvino_model_path:
            return 'openvino'
        else:
            return 'pytorch'  # 默认


def deploy_model(
    model_id: int,
    start_port: int = 8000,
    target_node_id: int | None = None,
    auto_schedule: bool = False,
    prefer_gpu: bool | None = None,
    engine_spec: str | None = None,
    input_source: str | None = None,
    push_url: str | None = None,
    engine_mode: str | None = None,
    service_name: str | None = None,
    engine_requirement: dict | None = None,
    deploy_format: str | None = None,
) -> dict:
    """部署模型服务（支持本机或远程节点）"""
    logger.info(
        '========== 开始部署模型服务 ========== model_id=%s start_port=%s '
        'target_node_id=%s auto_schedule=%s prefer_gpu=%s engine_mode=%s service_name=%s',
        model_id, start_port, target_node_id, auto_schedule, prefer_gpu, engine_mode, service_name,
    )
    
    try:
        model = _get_model(model_id)
        logger.info(f'模型信息: {model.name}, 版本: {model.version}')

        # 检查模型路径
        # 部署格式口径：显式 deploy_format 优先；否则远程节点上的服务模式（非管线）默认用
        # TensorRT 引擎（模型已登记 engine 制品时），本机部署与管线模式保持原有路径选择。
        remote_target = _use_remote_deploy(target_node_id, auto_schedule)
        pipeline_mode = (engine_mode or '').strip().lower() == 'pipeline'
        format_key = (deploy_format or '').strip().lower()
        if format_key:
            format_paths = {
                'tensorrt': model.tensorrt_model_path,
                'engine': model.tensorrt_model_path,
                'pytorch': model.model_path,
                'onnx': model.onnx_model_path,
                'torchscript': model.torchscript_model_path,
                'openvino': model.openvino_model_path,
            }
            if format_key not in format_paths:
                raise ValueError(f'不支持的部署格式：{deploy_format}')
            model_path = format_paths.get(format_key)
            if not model_path:
                raise ValueError(f'模型没有 {deploy_format} 格式的权重文件，无法按该格式部署')
            logger.info('按显式部署格式选择权重: format=%s', format_key)
        elif remote_target and not pipeline_mode and model.tensorrt_model_path:
            model_path = model.tensorrt_model_path
            logger.info('服务模式远程部署默认使用 TensorRT 引擎权重')
        else:
            model_path = (model.model_path or model.onnx_model_path or
                          model.torchscript_model_path or model.tensorrt_model_path or
                          model.openvino_model_path)
        if not model_path:
            logger.error('模型没有可用的模型文件路径')
            raise ValueError('模型没有可用的模型文件路径')
        
        logger.info(f'模型路径: {model_path}')
        
        # 推断模型格式
        model_format = _infer_model_format(model, model_path)
        logger.info(f'推断模型格式: {model_format}')
        
        # 生成服务名称：model_modelid_format_version
        # 格式：model_{model_id}_{format}_{model.version}
        base_service_name = f"model_{model_id}_{model_format}_{model.version}"
        
        # 服务名称：优先使用调用方指定的名称（部署弹窗的"服务名"输入框），未指定时按默认规则生成。
        # 同一个服务名称可以有多个实例（副本），列表页按服务名聚合为一张卡片。
        custom_service_name = (service_name or '').strip()
        if custom_service_name:
            # 服务名仅用于展示、分组与状态上报（日志目录最终按服务 ID 命名，容器名/工作负载用服务 ID），
            # 因此允许中文与空格；仍禁止路径分隔符等会破坏文件名/环境变量的字符。
            if len(custom_service_name) > 64 or any(
                    not (ch.isalnum() or ch in '_.- ') for ch in custom_service_name):
                raise ValueError('服务名只能包含字母、数字、汉字、下划线、点和短横线，不能包含路径分隔符，长度 1-64')
            service_name = custom_service_name
        else:
            service_name = base_service_name
        logger.info(f'服务名称: {service_name}')
        
        # 检查是否已有相同服务名称的实例
        existing_services = AIService.query.filter_by(service_name=service_name).all()
        if existing_services:
            logger.info(f'发现已有 {len(existing_services)} 个相同服务名称的实例，将创建新实例（副本）')
        
        # 查找可用端口（需要避免与已有实例的端口冲突）
        logger.info(f'查找可用端口，起始端口: {start_port}')
        used_ports = {s.port for s in existing_services if s.port}
        port = _find_available_port(start_port, exclude_ports=used_ports)
        if not port:
            logger.error(f'无法找到可用端口（从{start_port}开始尝试了100个端口）')
            raise ValueError(f'无法找到可用端口（从{start_port}开始尝试了100个端口）')
        logger.info(f'找到可用端口: {port}')
        
        # 创建新的服务实例（副本）
        ai_service = None
        
        remote_deploy = _use_remote_deploy(target_node_id, auto_schedule)

        # 本机 TensorRT 服务预检：缺少 GPU-PIPELINE 时直接报错，避免“提示启动成功但永远 offline”
        if not remote_deploy and model_format == 'tensorrt' \
                and (engine_mode or 'service').strip().lower() != 'pipeline':
            missing_reason = _local_trt_backend_missing()
            if missing_reason:
                raise ValueError(missing_reason)

        # TensorRT 制品命中校验：未命中显式报错并列出字段级原因，不静默回退
        engine_artifact = None
        if remote_deploy and model_format == 'tensorrt':
            engine_artifact = _assert_engine_artifact_match(model, engine_requirement)
            # 命中的制品按目标设备（JetPack/精度）各存一份，部署必须用命中的那一份，
            # 不能沿用模型上单一路径（否则会给 5.1.4 盒子下发 5.1.1 构建的 engine）
            artifact_path = _engine_artifact_deploy_path(engine_artifact)
            if artifact_path and artifact_path != model_path:
                logger.info('按命中制品覆盖部署引擎路径: %s -> %s', model_path, artifact_path)
                model_path = artifact_path
                logger.info(f'模型路径（命中制品）: {model_path}')

        # 获取服务器信息（远程部署时先占位，分配节点后更新）
        server_ip = _get_local_ip()
        mac_address = _get_mac_address()
        logger.info(f'服务器信息: IP={server_ip}, MAC={mac_address}, remote={remote_deploy}')

        ai_root = _get_ai_root()
        log_base_dir = os.path.join(ai_root, 'logs')
        
        if not ai_service:
            # 创建新服务记录
            # 临时使用服务名称，稍后会更新为服务ID
            temp_log_dir = os.path.join(log_base_dir, service_name)
            os.makedirs(temp_log_dir, exist_ok=True)
            logger.info(f'临时日志目录: {temp_log_dir}')
            
            # 创建部署服务记录
            logger.info('创建部署服务记录...')
            ai_service = AIService(
                model_id=model_id,
                service_name=service_name,
                server_ip=server_ip,
                port=port,
                inference_endpoint=f"http://{server_ip}:{port}/inference",
                status='offline',
                mac_address=mac_address,
                deploy_time=beijing_now(),
                log_path=temp_log_dir,  # 临时路径，稍后更新
                model_version=model.version,
                format=model_format,
                engine_spec=engine_spec or None,
                input_source=input_source or None,
                push_url=push_url or None,
                engine_mode=(engine_mode or 'trt_service').strip() or 'trt_service',
            )
            db.session.add(ai_service)
            db.session.commit()
            logger.info(f'服务记录已创建，服务ID: {ai_service.id}')
        else:
            # 更新已有服务记录的信息
            ai_service.server_ip = server_ip
            ai_service.mac_address = mac_address
            if engine_mode:
                ai_service.engine_mode = engine_mode.strip() or 'trt_service'
            if engine_spec is not None:
                ai_service.engine_spec = engine_spec or None
            if input_source is not None:
                ai_service.input_source = input_source or None
            if push_url is not None:
                ai_service.push_url = push_url or None
            db.session.commit()
            logger.info(f'服务记录已更新，服务ID: {ai_service.id}')
        
        # 使用服务ID创建正确的日志目录
        log_dir = os.path.join(log_base_dir, str(ai_service.id))
        os.makedirs(log_dir, exist_ok=True)
        
        # 如果创建了新服务记录，处理临时目录
        if not ai_service.log_path or ai_service.log_path != log_dir:
            # 如果临时目录存在且不同，可以删除或保留（保留以防万一）
            if 'temp_log_dir' in locals() and temp_log_dir != log_dir and os.path.exists(temp_log_dir):
                # 可以选择删除临时目录或保留
                pass
            # 更新服务记录的日志路径
            ai_service.log_path = log_dir
            db.session.commit()
        logger.info(f'日志目录: {log_dir}')
        
        # 检查部署脚本是否存在
        deploy_service_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'services', 'ai_service')
        deploy_script = os.path.join(deploy_service_dir, 'run_deploy.py')
        logger.info(f'检查部署脚本: {deploy_script}')
        
        if not remote_deploy and not os.path.exists(deploy_script):
            logger.warning(f'部署脚本不存在: {deploy_script}')
            return {
                'code': 0,
                'msg': '服务记录已创建，但部署脚本不存在，请检查部署服务目录',
                'data': ai_service.to_dict()
            }

        if remote_deploy:
            return _deploy_on_remote_node(
                ai_service, model, model_path, model_format, start_port,
                target_node_id, auto_schedule, prefer_gpu,
            )

        # 本机部署：下载模型到本地
        local_model_path, download_error = _download_model_to_local(model_path, model_id)
        
        # 如果模型下载失败，返回友好提示
        if local_model_path is None:
            logger.warning(f'模型文件下载失败，但继续创建服务记录')
            ai_service.status = 'error'
            db.session.commit()
            return {
                'code': 0,
                'msg': download_error or '模型文件下载失败，请检查模型文件路径和MinIO配置',
                'data': ai_service.to_dict(),
                'warning': True  # 标记为警告，不是错误
            }
        
        # 启动守护进程（传入所有必要参数，不需要数据库连接）
        logger.info(f'启动守护进程，服务ID: {ai_service.id}')
        _deploy_daemons[ai_service.id] = DeployServiceDaemon(
            service_id=ai_service.id,
            service_name=ai_service.service_name,
            log_path=ai_service.log_path,
            model_id=ai_service.model_id,
            model_path=local_model_path,  # 已经是本地路径
            port=ai_service.port,
            server_ip=ai_service.server_ip,
            model_version=ai_service.model_version or model.version or 'V1.0.0',
            model_format=ai_service.format or model_format
        )
        ai_service.status = 'offline'  # 初始状态，等待心跳上报后变为running
        db.session.commit()
        
        logger.info(f'部署成功，服务ID: {ai_service.id}, 服务名称: {service_name}, 端口: {port}')
        logger.info(f'========== 模型服务部署完成 ==========')
        
        return {
            'code': 0,
            'msg': '部署成功，服务正在启动中，请稍后查看服务状态',
            'data': ai_service.to_dict()
        }
    except Exception as e:
        logger.error(f'部署模型服务失败: {str(e)}', exc_info=True)
        raise


def start_service(service_id: int) -> dict:
    """启动服务"""
    logger.info(f'========== 启动服务 ==========')
    logger.info(f'服务ID: {service_id}')
    
    try:
        service = _get_service(service_id)
        logger.info(f'服务信息: {service.service_name}, 当前状态: {service.status}')
        
        # 检查模型id是否存在
        if not service.model_id:
            logger.error('服务未关联模型，无法启动')
            raise ValueError('服务未关联模型，无法启动')
        
        model = _get_model(service.model_id)
        logger.info(f'模型信息: {model.name}, 版本: {model.version}')
        
        # 检查模型路径
        model_path = (model.model_path or model.onnx_model_path or 
                     model.torchscript_model_path or model.tensorrt_model_path or 
                     model.openvino_model_path)
        if not model_path:
            logger.error('模型没有可用的模型文件路径')
            raise ValueError('模型没有可用的模型文件路径')
        
        logger.info(f'模型路径: {model_path}')
        
        # 检查端口是否可用
        if service.port and not _check_port_available('0.0.0.0', service.port):
            logger.warning(f'端口 {service.port} 已被占用，查找新端口...')
            new_port = _find_available_port(service.port)
            if new_port:
                logger.info(f'找到新端口: {new_port}')
                service.port = new_port
                service.inference_endpoint = f"http://{service.server_ip}:{new_port}/inference"
            else:
                logger.error('无法找到可用端口')
                raise ValueError('无法找到可用端口')
        elif not service.port:
            logger.info('服务未设置端口，查找可用端口...')
            port = _find_available_port(8000)
            if not port:
                logger.error('无法找到可用端口')
                raise ValueError('无法找到可用端口')
            logger.info(f'找到可用端口: {port}')
            service.port = port
            service.inference_endpoint = f"http://{service.server_ip}:{port}/inference"
        else:
            logger.info(f'使用现有端口: {service.port}')
        
        # 确保日志目录存在（按服务ID）
        if not service.log_path:
            ai_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
            log_base_dir = os.path.join(ai_root, 'logs')
            log_path = os.path.join(log_base_dir, str(service.id))
            os.makedirs(log_path, exist_ok=True)
            service.log_path = log_path
            logger.info(f'创建日志目录: {log_path}')
        else:
            # 确保日志目录使用服务ID（如果路径不正确，更新它）
            ai_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
            log_base_dir = os.path.join(ai_root, 'logs')
            expected_log_path = os.path.join(log_base_dir, str(service.id))
            if service.log_path != expected_log_path:
                # 迁移到新的日志目录结构
                if os.path.exists(service.log_path):
                    # 可以选择迁移旧日志或保留
                    pass
                service.log_path = expected_log_path
                os.makedirs(service.log_path, exist_ok=True)
                db.session.commit()
                logger.info(f'更新日志目录: {service.log_path}')
            else:
                logger.info(f'使用现有日志目录: {service.log_path}')
        
        # 检查是否已有守护进程在运行
        if service_id in _deploy_daemons:
            daemon = _deploy_daemons[service_id]
            # 检查守护进程是否还在运行（通过检查进程状态）
            if daemon._running:
                logger.info('服务已在运行中')
                service.status = 'offline'  # 等待心跳上报
                db.session.commit()
                return {
                    'code': 0,
                    'msg': '服务已在运行中',
                    'data': service.to_dict()
                }
            else:
                logger.info('守护进程已停止，重新启动...')
        
        if service.node_id:
            model_format = service.format or _infer_model_format(model, model_path)
            return _deploy_on_remote_node(
                service, model, model_path, model_format,
                service.port or 8000, service.node_id, False,
            )

        local_model_path, download_error = _download_model_to_local(model_path, service.model_id)
        if local_model_path is None:
            logger.warning('模型文件下载失败，无法启动服务')
            service.status = 'error'
            db.session.commit()
            return {
                'code': 0,
                'msg': download_error or '模型文件下载失败，请检查模型文件路径和MinIO配置',
                'data': service.to_dict(),
                'warning': True,
            }

        # 本机 TensorRT 服务预检：缺少 GPU-PIPELINE 时直接报错，不进入“启动成功但永远 offline”的状态
        if not service.node_id and (service.format or '').strip().lower() == 'tensorrt' \
                and (service.engine_mode or 'service').strip().lower() != 'pipeline':
            missing_reason = _local_trt_backend_missing()
            if missing_reason:
                raise ValueError(missing_reason)

        logger.info('启动守护进程...')
        _deploy_daemons[service_id] = DeployServiceDaemon(
            service_id=service.id,
            service_name=service.service_name,
            log_path=service.log_path,
            model_id=service.model_id,
            model_path=local_model_path,  # 已经是本地路径
            port=service.port,
            server_ip=service.server_ip,
            model_version=service.model_version or model.version or 'V1.0.0',
            model_format=service.format or _infer_model_format(model, model_path)
        )
        service.status = 'offline'  # 初始状态，等待心跳上报后变为running
        db.session.commit()
        
        logger.info(f'服务启动成功，服务ID: {service_id}, 端口: {service.port}')
        logger.info(f'========== 服务启动完成 ==========')
        
        return {
            'code': 0,
            'msg': '服务启动成功，正在启动中，请稍后查看服务状态',
            'data': service.to_dict()
        }
    except Exception as e:
        logger.error(f'启动服务失败: {str(e)}', exc_info=True)
        raise


def stop_service(service_id: int) -> dict:
    """停止服务"""
    service = _get_service(service_id)
    
    # 如果服务不在线，不需要停止
    if service.status not in ['running', 'offline']:
        return {
            'code': 0,
            'msg': '服务未在线，无需停止',
            'data': service.to_dict()
        }
    
    _stop_remote_service(service)

    # 停止本机守护进程
    if service_id in _deploy_daemons:
        _deploy_daemons[service_id].stop()
        del _deploy_daemons[service_id]
    elif not service.node_id:
        # 如果没有守护进程，尝试直接杀死进程
        if service.process_id:
            try:
                import psutil
                if psutil.pid_exists(service.process_id):
                    process = psutil.Process(service.process_id)
                    process.kill()
            except:
                pass
    
    # 更新状态为停止
    service.status = 'stopped'
    service.process_id = None
    db.session.commit()
    
    return {
        'code': 0,
        'msg': '服务停止成功',
        'data': service.to_dict()
    }


def restart_service(service_id: int) -> dict:
    """重启服务"""
    service = _get_service(service_id)
    
    if service_id in _deploy_daemons:
        _deploy_daemons[service_id].restart()
        service.status = 'offline'  # 等待心跳上报
        db.session.commit()
        return {
            'code': 0,
            'msg': '服务重启成功',
            'data': service.to_dict()
        }
    else:
        # 如果没有守护进程，先启动
        return start_service(service_id)


def delete_service(service_id: int) -> dict:
    """删除服务"""
    service = _get_service(service_id)
    service_name = service.service_name
    
    logger.info(f'========== 开始删除服务 ==========')
    logger.info(f'服务ID: {service_id}, 服务名称: {service_name}')
    
    _stop_remote_service(service)

    if service_id in _deploy_daemons:
        logger.info(f'停止守护进程: {service_id}')
        try:
            _deploy_daemons[service_id].stop()
        except Exception as e:
            logger.warning(f'停止守护进程失败: {str(e)}')
        finally:
            del _deploy_daemons[service_id]

    # 尝试杀掉本机 process_id
    if service.process_id:
        logger.info(f'尝试杀掉进程: PID={service.process_id}')
        try:
            import psutil
            
            if psutil.pid_exists(service.process_id):
                process = psutil.Process(service.process_id)
                
                # 先获取并处理子进程（在杀掉主进程之前）
                children = []
                try:
                    children = process.children(recursive=True)
                    if children:
                        logger.info(f'发现 {len(children)} 个子进程，先终止子进程')
                        for child in children:
                            try:
                                child.terminate()
                            except:
                                pass
                        # 等待子进程退出
                        psutil.wait_procs(children, timeout=3)
                        # 如果还有子进程未退出，强制杀死
                        for child in children:
                            try:
                                if child.is_running():
                                    child.kill()
                            except:
                                pass
                except Exception as e:
                    logger.warning(f'处理子进程时出错: {str(e)}')
                
                # 然后处理主进程：先尝试优雅终止（terminate）
                try:
                    logger.info(f'尝试优雅终止进程: PID={service.process_id}')
                    process.terminate()
                    # 等待进程退出，最多等待5秒
                    try:
                        process.wait(timeout=5)
                        logger.info(f'进程已优雅退出: PID={service.process_id}')
                    except psutil.TimeoutExpired:
                        logger.warning(f'进程未在5秒内退出，强制杀死: PID={service.process_id}')
                        process.kill()
                        process.wait(timeout=2)
                        logger.info(f'进程已强制退出: PID={service.process_id}')
                except psutil.NoSuchProcess:
                    logger.info(f'进程已不存在: PID={service.process_id}')
                except Exception as e:
                    logger.warning(f'优雅终止失败，尝试强制杀死: {str(e)}')
                    # 如果优雅终止失败，强制杀死
                    try:
                        process.kill()
                        process.wait(timeout=2)
                        logger.info(f'进程已强制退出: PID={service.process_id}')
                    except psutil.NoSuchProcess:
                        logger.info(f'进程已不存在: PID={service.process_id}')
                    except Exception as kill_error:
                        logger.error(f'强制杀死进程失败: {str(kill_error)}')
            else:
                logger.info(f'进程不存在: PID={service.process_id}')
        except ImportError:
            logger.warning('psutil 未安装，无法杀死进程')
        except Exception as e:
            logger.error(f'杀死进程时出错: {str(e)}')
    
    # 删除服务记录
    logger.info(f'删除服务记录: ID={service_id}')
    db.session.delete(service)
    db.session.commit()
    
    logger.info(f'========== 服务删除完成 ==========')
    
    return {
        'code': 0,
        'msg': '服务删除成功'
    }


def get_service_logs(service_id: int, lines: int = 100, date: str = None) -> dict:
    """获取服务日志"""
    service = _get_service(service_id)
    
    # 确定日志文件路径（按服务ID）
    ai_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    log_base_dir = os.path.join(ai_root, 'logs')
    
    if not service.log_path:
        service_log_dir = os.path.join(log_base_dir, str(service.id))
    else:
        service_log_dir = service.log_path
    
    # 根据参数选择日志文件（按日期）
    if date:
        log_filename = f"{date}.log"
    else:
        # 如果没有指定日期，返回今天的日志文件
        log_filename = datetime.now().strftime('%Y-%m-%d.log')
    
    log_file_path = os.path.join(service_log_dir, log_filename)
    
    # 检查日志文件是否存在
    if not os.path.exists(log_file_path):
        return {
            'code': 0,
            'msg': 'success',
            'data': {
                'logs': f'日志文件不存在: {log_filename}\n请等待服务运行后生成日志。',
                'total_lines': 0,
                'log_file': log_filename,
                'is_all_file': not bool(date)
            }
        }
    
    # 读取日志文件最后N行
    try:
        with open(log_file_path, 'r', encoding='utf-8') as f:
            all_lines = f.readlines()
            log_lines = all_lines[-lines:] if len(all_lines) > lines else all_lines
        
        return {
            'code': 0,
            'msg': 'success',
            'data': {
                'logs': ''.join(log_lines),
                'total_lines': len(all_lines),
                'log_file': log_filename,
                'is_all_file': not bool(date)
            }
        }
    except UnicodeDecodeError:
        # 如果UTF-8解码失败，尝试使用其他编码
        try:
            with open(log_file_path, 'r', encoding='gbk') as f:
                all_lines = f.readlines()
                log_lines = all_lines[-lines:] if len(all_lines) > lines else all_lines
            
            return {
                'code': 0,
                'msg': 'success',
                'data': {
                    'logs': ''.join(log_lines),
                    'total_lines': len(all_lines),
                    'log_file': log_filename,
                    'is_all_file': not bool(date)
                }
            }
        except Exception as e:
            return {
                'code': 0,
                'msg': 'success',
                'data': {
                    'logs': f'读取日志文件失败: {str(e)}\n文件路径: {log_file_path}',
                    'total_lines': 0,
                    'log_file': log_filename,
                    'is_all_file': not bool(date)
                }
            }
    except Exception as e:
        return {
            'code': 0,
            'msg': 'success',
            'data': {
                'logs': f'读取日志文件失败: {str(e)}\n文件路径: {log_file_path}',
                'total_lines': 0,
                'log_file': log_filename,
                'is_all_file': not bool(date)
            }
        }

