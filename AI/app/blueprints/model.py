"""
@author 翱翔的雄库鲁
@email andywebjava@163.com
@wechat EasyAIoT2025
"""
import logging
import os
import re
import shutil
import uuid
import tempfile
import json
from datetime import datetime
from urllib.parse import urlparse, parse_qs, unquote
import requests
from flask import Blueprint, request, jsonify, send_file
from flask import redirect, url_for, flash, render_template
from sqlalchemy import or_
from app.services import artifact_store
from app.services.minio_service import ModelService
from app.services.model_conversion_service import registered_artifacts
from app.utils.yolo_validator import validate_yolo_model
from app.utils.image_utils import download_default_model_image
from app.utils.model_class_utils import (
    dump_class_names_json,
    extract_class_names_from_model,
    parse_class_names_json,
)
from db_models import db, Model, InferenceTask, AutoLabelModelHistory
from db_models import ENGINE_METADATA_FIELDS, ModelEngineArtifact, EngineBuildTask
from sqlalchemy.exc import IntegrityError

model_bp = Blueprint('model', __name__)
logger = logging.getLogger(__name__)

_DEFAULT_MODEL_VERSION = '1.0.0'
_TENSORRT_EXTENSIONS = ('.engine', '.plan')
_UPLOAD_MODEL_EXTENSIONS = ('.pt', '.onnx', '.rknn', '.bmodel', '.om', '.bin', *_TENSORRT_EXTENSIONS)


def _normalize_model_version(version) -> str:
    """去掉版本号前导 v/V，统一存储为纯语义版本（如 1.0.0）。"""
    text = str(version or '').strip()
    if text.lower().startswith('v'):
        text = text[1:].lstrip()
    return text or _DEFAULT_MODEL_VERSION


def _model_file_suffix(value) -> str:
    """从本地路径、对象键或下载 URL 中提取小写扩展名。

    MinIO 下载 URL 的文件名在 prefix 查询参数里
    （如 /api/v1/buckets/models/objects/download?prefix=rknn/x.rknn），
    不能直接对 URL path 做 splitext。
    """
    raw = str(value or '').strip()
    if not raw:
        return ''
    parsed = urlparse(raw)
    prefix = (parse_qs(parsed.query).get('prefix') or [''])[0]
    candidate = unquote(prefix or parsed.path or raw)
    return os.path.splitext(candidate)[1].lower()


def _apply_model_file_path(model: Model, file_path: str) -> str:
    """按权重格式写入对应字段：RKNN / TensorRT / 编译后制品（bmodel、om）登记到专用字段。"""
    normalized = _normalize_model_storage_path(file_path)
    suffix = _model_file_suffix(normalized)
    if suffix == '.rknn':
        model.rknn_model_path = normalized
    elif suffix in _TENSORRT_EXTENSIONS:
        model.tensorrt_model_path = normalized
    elif suffix == '.bmodel':
        model.bmodel_path = normalized
    elif suffix == '.om':
        model.om_model_path = normalized
    else:
        model.model_path = normalized
    return normalized


def _primary_model_file_path(model: Model) -> str:
    """模型编辑/下载回显的当前权重路径。"""
    return (model.model_path or model.rknn_model_path or model.tensorrt_model_path
            or model.bmodel_path or model.om_model_path or '')


def _serialize_model_class_fields(model: Model) -> dict:
    class_names = parse_class_names_json(model.class_names)
    selected_class_names = parse_class_names_json(model.selected_class_names)
    if not selected_class_names and class_names:
        selected_class_names = list(class_names)
    return {
        'class_names': class_names,
        'classNames': class_names,
        'selected_class_names': selected_class_names,
        'selectedClassNames': selected_class_names,
    }


def _serialize_model_provenance(model: Model) -> dict:
    return {
        'model_origin': getattr(model, 'model_origin', None) or 'upload',
        'origin_ref': getattr(model, 'origin_ref', None),
    }


def _version_sort_key(version_str) -> tuple:
    """语义版本排序键（'1.2.10' -> (1, 2, 10)），非法段按 0 处理。"""
    try:
        parts = str(version_str or '').strip().lstrip('vV').split('.')
        return tuple(int(p) for p in parts[:3])
    except (TypeError, ValueError):
        return (0, 0, 0)


def _model_family_key(model: Model) -> str:
    key = (getattr(model, 'family_key', None) or '').strip().lower()
    return key or (model.name or '').strip().lower()


def _resolve_family_effective(members: list) -> Model:
    """家族对外生效版本：优先 is_family_active，否则取最高版本号。"""
    if not members:
        raise ValueError('模型家族为空')
    active = [m for m in members if getattr(m, 'is_family_active', None)]
    pool = active or members
    return max(pool, key=lambda m: (_version_sort_key(m.version), m.id))


def _family_members_map(models: list) -> dict:
    """一次查询把给定模型所属家族的全部成员按 family_key 分组。"""
    keys = {_model_family_key(m) for m in models}
    if not keys:
        return {}
    members = Model.query.filter(Model.family_key.in_(keys)).all()
    grouped: dict = {}
    for m in members:
        grouped.setdefault(_model_family_key(m), []).append(m)
    return grouped


def _attach_family_fields(item: dict, model: Model, families: dict) -> dict:
    members = families.get(_model_family_key(model)) or [model]
    effective = _resolve_family_effective(members)
    item['family_key'] = _model_family_key(model)
    item['is_family_active'] = bool(getattr(model, 'is_family_active', None))
    item['is_family_effective'] = model.id == effective.id
    item['family_size'] = len(members)
    item['family_effective_id'] = effective.id
    item['family_effective_version'] = effective.version
    return item


def _serialize_model_item(model: Model) -> dict:
    return {
        'id': model.id,
        'name': model.name,
        'version': model.version,
        'description': model.description,
        'status': model.status if model.status is not None else 0,
        'created_at': model.created_at.isoformat() if model.created_at else None,
        'updated_at': model.updated_at.isoformat() if model.updated_at else None,
        'imageUrl': model.image_url,
        'model_path': model.model_path,
        'onnx_model_path': model.onnx_model_path,
        'torchscript_model_path': model.torchscript_model_path,
        'tensorrt_model_path': model.tensorrt_model_path,
        'openvino_model_path': model.openvino_model_path,
        'rknn_model_path': model.rknn_model_path,
        **_serialize_model_class_fields(model),
        **_serialize_model_provenance(model),
    }


def _apply_model_provenance(model: Model, origin: str | None, origin_ref: str | None = None):
    if origin:
        model.model_origin = origin
    if origin_ref:
        model.origin_ref = origin_ref


def _apply_model_class_fields(model: Model, data: dict):
    class_names = data.get('classNames')
    if class_names is None:
        class_names = data.get('class_names')
    selected_class_names = data.get('selectedClassNames')
    if selected_class_names is None:
        selected_class_names = data.get('selected_class_names')

    if class_names is not None:
        parsed = parse_class_names_json(class_names)
        model.class_names = dump_class_names_json(parsed)
    if selected_class_names is not None:
        parsed_selected = parse_class_names_json(selected_class_names)
        model.selected_class_names = dump_class_names_json(parsed_selected)


def _parse_uploaded_class_file() -> list:
    """读取上传请求中的类别文件（txt/names，每行一个类别名）。"""
    for field in ('classesFile', 'classes_file', 'labelsFile', 'labels_file'):
        upload = request.files.get(field)
        if upload is None or not getattr(upload, 'filename', ''):
            continue
        raw = upload.read(512 * 1024)
        names = [
            line.strip()
            for line in raw.decode('utf-8', errors='replace').splitlines()
            if line.strip()
        ]
        if names:
            return names
    return []


def _upload_class_names() -> list:
    raw = request.form.get('classNames') or request.form.get('class_names')
    names = parse_class_names_json(raw)
    if names:
        return names
    if raw:
        return [line.strip() for line in str(raw).splitlines() if line.strip()]
    return _parse_uploaded_class_file()


def _validate_sunrise5_labels(model: Model) -> None:
    if _model_file_suffix(_primary_model_file_path(model)) != '.bin':
        return
    if not parse_class_names_json(model.class_names):
        raise ValueError('Sunrise 5 .bin 模型必须同时提供类别文件（classNames 或 classesFile）')

@model_bp.route('/list', methods=['GET'])
def models():
    try:
        page_no = int(request.args.get('pageNo', 1))
        page_size = int(request.args.get('pageSize', 10))
        search = request.args.get('search', '').strip()
        name = request.args.get('name', '').strip()
        version = request.args.get('version', '').strip()
        if version.lower().startswith('v'):
            version = version[1:].lstrip()

        if page_no < 1 or page_size < 1:
            return jsonify({'code': 400, 'msg': '参数错误：pageNo和pageSize必须为正整数'}), 400

        query = Model.query
        if name:
            query = query.filter(Model.name.ilike(f'%{name}%'))
        if version:
            query = query.filter(Model.version.ilike(f'%{version}%'))
        if search:
            query = query.filter(
                or_(
                    Model.name.ilike(f'%{search}%'),
                    Model.description.ilike(f'%{search}%')
                )
            )
        status_q = request.args.get('status', '').strip()
        if status_q != '':
            try:
                query = query.filter(Model.status == int(status_q))
            except ValueError:
                pass

        has_weights = request.args.get('has_weights', '').strip().lower()
        if has_weights in ('true', '1', 'yes', 'on'):
            query = query.filter(
                or_(
                    Model.model_path.isnot(None),
                    Model.onnx_model_path.isnot(None),
                    Model.torchscript_model_path.isnot(None),
                    Model.tensorrt_model_path.isnot(None),
                    Model.openvino_model_path.isnot(None),
                    Model.rknn_model_path.isnot(None),
                )
            )

        family_grouped = request.args.get('family_grouped', '').strip().lower() in ('1', 'true', 'yes', 'on')

        if family_grouped:
            # 家族归并模式：同族多版本只对外展示生效版本（默认最高版本），分页在 Python 侧完成
            matched = query.order_by(Model.created_at.desc()).all()
            families: dict = {}
            for m in matched:
                families.setdefault(_model_family_key(m), []).append(m)
            representatives = [_resolve_family_effective(members) for members in families.values()]
            representatives.sort(
                key=lambda m: (m.created_at or datetime.min, m.id), reverse=True
            )
            total = len(representatives)
            start = (page_no - 1) * page_size
            page_items = representatives[start:start + page_size]
            families_full = _family_members_map(page_items)
            model_list = [
                _attach_family_fields(_serialize_model_item(m), m, families_full)
                for m in page_items
            ]
        else:
            pagination = query.order_by(Model.created_at.desc()).paginate(
                page=page_no,
                per_page=page_size,
                error_out=False
            )

            model_list = [_serialize_model_item(p) for p in pagination.items]
            families_full = _family_members_map(list(pagination.items))
            model_list = [
                _attach_family_fields(item, m, families_full)
                for item, m in zip(model_list, pagination.items)
            ]
            total = pagination.total

        artifacts = registered_artifacts([item['id'] for item in model_list])
        for item in model_list:
            item['runtime_artifacts'] = artifacts.get(item['id'], {})
        return jsonify({
            'code': 0,
            'msg': 'success',
            'data': model_list,
            'total': total
        })

    except ValueError:
        return jsonify({'code': 400, 'msg': '参数类型错误：pageNo和pageSize需为整数'}), 400
    except Exception as e:
        logger.error(f'分页查询失败: {str(e)}')
        return jsonify({'code': 500, 'msg': '服务器内部错误'}), 500


@model_bp.route('/<int:model_id>/family', methods=['GET'])
def model_family(model_id):
    """模型家族版本列表：同族全部版本 + 训练指标，供版本管理抽屉使用。"""
    try:
        model = Model.query.get(model_id)
        if not model:
            return jsonify({'code': 404, 'msg': f'模型ID {model_id} 不存在'}), 404

        family_key = _model_family_key(model)
        members = Model.query.filter(Model.family_key == family_key).all()
        effective = _resolve_family_effective(members)
        latest_key = max(_version_sort_key(m.version) for m in members)
        members.sort(
            key=lambda m: (_version_sort_key(m.version), m.created_at or datetime.min, m.id),
            reverse=True,
        )

        history_map = {}
        try:
            histories = AutoLabelModelHistory.query.filter(
                AutoLabelModelHistory.model_id.in_([m.id for m in members])
            ).all()
            history_map = {h.model_id: h for h in histories}
        except Exception as e:
            logger.warning(f'查询模型训练历史失败: {e}')

        versions = []
        for m in members:
            history = history_map.get(m.id)
            versions.append({
                **_serialize_model_item(m),
                'is_family_active': bool(getattr(m, 'is_family_active', None)),
                'is_effective': m.id == effective.id,
                'is_latest': _version_sort_key(m.version) == latest_key,
                'map50': getattr(history, 'map50', None) if history else None,
                'annotated_count': getattr(history, 'annotated_count', None) if history else None,
                'history_version_no': getattr(history, 'version_no', None) if history else None,
                'train_task_id': getattr(history, 'train_task_id', None) if history else None,
            })

        return jsonify({
            'code': 0,
            'msg': 'success',
            'data': {
                'family_key': family_key,
                'family_name': model.name,
                'effective_id': effective.id,
                'total': len(members),
                'versions': versions,
            }
        })

    except Exception as e:
        logger.error(f'查询模型家族失败: {str(e)}')
        return jsonify({'code': 500, 'msg': '服务器内部错误'}), 500


@model_bp.route('/<int:model_id>/family/activate', methods=['POST'])
def activate_model_family_version(model_id):
    """激活家族内指定版本：对外（推理/算法任务/接力标注）默认使用该版本。"""
    try:
        model = Model.query.get(model_id)
        if not model:
            return jsonify({'code': 404, 'msg': f'模型ID {model_id} 不存在'}), 404

        family_key = _model_family_key(model)
        Model.query.filter(Model.family_key == family_key).update({'is_family_active': False})
        model.is_family_active = True
        db.session.commit()

        return jsonify({
            'code': 0,
            'msg': f'已激活 {model.name} v{model.version or "1.0.0"}',
            'data': {'id': model.id, 'family_key': family_key}
        })

    except Exception as e:
        db.session.rollback()
        logger.error(f'激活模型版本失败: {str(e)}')
        return jsonify({'code': 500, 'msg': '服务器内部错误'}), 500


@model_bp.route('/image_upload', methods=['POST'])
def upload_model_file():
    if 'file' not in request.files:
        return jsonify({'code': 400, 'msg': '未找到文件'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'code': 400, 'msg': '未选择文件'}), 400

    # 初始化变量
    temp_path = None
    try:
        ext = os.path.splitext(file.filename)[1]
        unique_filename = f"{uuid.uuid4().hex}{ext}"

        # 创建临时目录和文件
        temp_dir = 'temp_uploads'
        os.makedirs(temp_dir, exist_ok=True)
        temp_path = os.path.join(temp_dir, unique_filename)
        file.save(temp_path)

        bucket_name = 'models'
        object_key = f"images/{unique_filename}"

        # 上传到MinIO
        upload_success, upload_error = ModelService.upload_to_minio(bucket_name, object_key, temp_path)
        if upload_success:
            # 生成URL（直接拼接字符串）
            download_url = f"/api/v1/buckets/{bucket_name}/objects/download?prefix={object_key}"

            return jsonify({
                'code': 0,
                'msg': '文件上传成功',
                'data': {
                    'url': download_url,
                    'fileName': file.filename
                }
            })
        else:
            return jsonify({'code': 500, 'msg': '文件上传到MinIO失败'}), 500

    except Exception as e:
        logger.error(f"图片上传失败: {str(e)}")
        return jsonify({'code': 500, 'msg': f'服务器内部错误: {str(e)}'}), 500

    finally:
        # 确保删除临时文件（无论上传成功与否）
        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
                logger.info(f"临时文件已删除: {temp_path}")
            except OSError as e:
                logger.error(f"删除临时文件失败: {temp_path}, 错误: {str(e)}")


@model_bp.route('/upload', methods=['POST'])
def upload_custom_model():
    """
    上传用户自定义YOLO/RKNN模型（支持 yolov8、yolov11、yolov26 与 RK3568/RK3576/RK3588 RKNN）
    
    请求参数:
    - file: 模型文件（.pt、.onnx、.rknn、.bmodel、.om 或 .bin，multipart/form-data）
    - name: 模型名称（可选，如果提供则保存到数据库）
    - description: 模型描述（可选）
    - version: 模型版本（可选，默认1.0.0）
    - save_to_db: 是否保存到数据库（可选，默认false）
    - classNames: RKNN/BModel/OM/Sunrise 5 .bin 类别名称（编译模型可选，.bin 保存模型时必填，JSON 数组字符串）
    - classesFile: Sunrise 5 .bin 类别文件（每行一个类别名，与 classNames 二选一）
    """
    if 'file' not in request.files:
        return jsonify({'code': 400, 'msg': '未找到文件'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'code': 400, 'msg': '未选择文件'}), 400

    # 检查文件扩展名
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in _UPLOAD_MODEL_EXTENSIONS:
        return jsonify({'code': 400, 'msg': '只支持 .pt、.onnx、.rknn、.bmodel、.om、.bin、.engine 和 .plan 格式的模型文件'}), 400

    # 获取可选参数
    name = request.form.get('name', '').strip()
    description = request.form.get('description', '').strip()
    version = _normalize_model_version(request.form.get('version', _DEFAULT_MODEL_VERSION))
    save_to_db = request.form.get('save_to_db', 'false').lower() == 'true'

    temp_path = None
    try:
        # 生成唯一文件名
        unique_filename = f"{uuid.uuid4().hex}{ext}"

        # 创建临时目录和文件
        temp_dir = 'temp_uploads'
        os.makedirs(temp_dir, exist_ok=True)
        temp_path = os.path.join(temp_dir, unique_filename)
        file.save(temp_path)

        # 验证模型文件
        yolo_version = None
        detection_method = None
        
        if ext == '.onnx':
            # 验证ONNX模型
            try:
                from app.utils.onnx_validator import validate_onnx_model
                yolo_version, detection_method = validate_onnx_model(temp_path)
                if yolo_version is None:
                    return jsonify({
                        'code': 400,
                        'msg': '无法确定ONNX模型版本，请确保上传的是有效的YOLO ONNX模型文件'
                    }), 400
                
                if yolo_version not in ['yolov8', 'yolov11', 'yolov26']:
                    return jsonify({
                        'code': 400,
                        'msg': f'不支持的YOLO版本: {yolo_version}，仅支持 yolov8、yolov11 和 yolov26'
                    }), 400
                
                logger.info(f"ONNX模型版本验证成功: {yolo_version} (检测方法: {detection_method})")
            except ImportError as e:
                return jsonify({
                    'code': 500,
                    'msg': f'ONNX模型验证失败: {str(e)}'
                }), 500
            except Exception as e:
                error_msg = str(e)
                logger.error(f"ONNX模型验证失败: {error_msg}")
                return jsonify({
                    'code': 400,
                    'msg': f'ONNX模型验证失败: {error_msg}'
                }), 400
        elif ext == '.rknn':
            # RKNN 文件无法在通用 AI 容器内做张量契约校验，只检查文件头；
            # 1 输入/9 输出 INT8 契约由 Rockchip 运行时加载时强制校验。
            try:
                from app.utils.rknn_validator import validate_rknn_model
                rknn_info = validate_rknn_model(temp_path)
                detection_method = f"rknn_{rknn_info['magic']}_header"
                logger.info(
                    "RKNN模型文件头验证成功: magic=%s size=%s",
                    rknn_info['magic'],
                    rknn_info['size'],
                )
            except Exception as e:
                error_msg = str(e)
                logger.error(f"RKNN模型验证失败: {error_msg}")
                return jsonify({
                    'code': 400,
                    'msg': f'RKNN模型验证失败: {error_msg}'
                }), 400
        elif ext in _TENSORRT_EXTENSIONS:
            if not os.path.getsize(temp_path):
                return jsonify({'code': 400, 'msg': 'TensorRT 权重文件为空'}), 400
            detection_method = 'deserialize_cuda_engine_on_target'
        elif ext == '.om':
            # OM 的芯片和张量契约由目标设备上的 AscendCL 校验。
            if not os.path.getsize(temp_path):
                return jsonify({'code': 400, 'msg': 'OM 文件为空'}), 400
            detection_method = 'aclmdl_load_from_file_on_ascend'
        elif ext == '.bmodel':
            size = os.path.getsize(temp_path)
            if size < 64:
                return jsonify({'code': 400, 'msg': 'BModel 文件过小或为空'}), 400
            detection_method = 'bmrt_load_bmodel_on_target'
            logger.info('BModel 已接收，等待目标芯片的 BMRuntime 加载校验: size=%s', size)
        elif ext == '.bin':
            # RDK X5 BPU 模型：校验前 64 字节是否包含 X5 编译产物标识，
            # 张量与类别数契约由 RUNTIME-SUNRISE5 在目标板端加载时校验。
            try:
                from app.utils.sunrise5_validator import validate_sunrise5_model
                sunrise5_info = validate_sunrise5_model(temp_path)
                detection_method = 'sunrise5_bpu_header'
                logger.info(
                    'Sunrise 5 模型文件头验证成功: magic=%s size=%s',
                    sunrise5_info['magic'],
                    sunrise5_info['size'],
                )
            except Exception as e:
                error_msg = str(e)
                logger.error(f"Sunrise 5 模型验证失败: {error_msg}")
                return jsonify({
                    'code': 400,
                    'msg': f'Sunrise 5 模型验证失败: {error_msg}'
                }), 400
        else:
            # 验证YOLO模型版本（必须是 yolov8、yolov11 或 yolov26）
            try:
                yolo_version, detection_method = validate_yolo_model(
                    temp_path,
                    original_filename=file.filename,
                )
                if yolo_version is None:
                    return jsonify({
                        'code': 400,
                        'msg': '无法确定模型版本，请确保上传的是有效的YOLO模型文件'
                    }), 400
                
                if yolo_version not in ['yolov8', 'yolov11', 'yolov26']:
                    return jsonify({
                        'code': 400,
                        'msg': f'不支持的YOLO版本: {yolo_version}，仅支持 yolov8、yolov11 和 yolov26'
                    }), 400
                
                logger.info(f"模型版本验证成功: {yolo_version} (检测方法: {detection_method})")
            except ImportError as e:
                return jsonify({
                    'code': 500,
                    'msg': f'模型验证失败: {str(e)}'
                }), 500
            except Exception as e:
                error_msg = str(e)
                logger.error(f"模型验证失败: {error_msg}")
                
                # 检查是否是YOLOv5或其他不兼容模型的明确错误
                if (
                    '检测到YOLOv5' in error_msg
                    or 'models.yolo' in error_msg
                    or '检测到YOLOv' in error_msg
                ):
                    # 直接返回明确的错误信息（已经包含了详细的说明）
                    return jsonify({
                        'code': 400,
                        'msg': error_msg
                    }), 400
                else:
                    # 其他错误，返回通用错误信息
                    return jsonify({
                        'code': 400,
                        'msg': f'模型验证失败: {error_msg}'
                    }), 400

        # 提取模型类别标签；编译产物无法从文件中反解类别，改由调用方传入
        if ext in ('.rknn', '.bmodel', '.om', '.bin', *_TENSORRT_EXTENSIONS):
            class_names = _upload_class_names()
        else:
            class_names = extract_class_names_from_model(temp_path)
        if save_to_db and ext == '.bin' and not class_names:
            return jsonify({
                'code': 400,
                'msg': 'Sunrise 5 .bin 模型必须同时提供类别文件（classNames 或 classesFile）'
            }), 400

        # 上传到MinIO
        bucket_name = 'models'
        # 根据文件类型选择不同的存储路径
        if ext == '.onnx':
            object_key = f"yolo/{yolo_version}/onnx/{unique_filename}"
        elif ext == '.rknn':
            object_key = f"rknn/{unique_filename}"
        elif ext in ('.bmodel', '.om', '.bin', *_TENSORRT_EXTENSIONS):
            object_key = f"{ext.lstrip('.')}/{unique_filename}"
        else:
            object_key = f"yolo/{yolo_version}/{unique_filename}"

        upload_success, upload_error = ModelService.upload_to_minio(bucket_name, object_key, temp_path)
        if not upload_success:
            error_msg = upload_error or '文件上传到MinIO失败'
            return jsonify({'code': 500, 'msg': error_msg}), 500

        # 生成下载URL
        download_url = f"/api/v1/buckets/{bucket_name}/objects/download?prefix={object_key}"
        minio_path = f"{bucket_name}/{object_key}"

        selected_class_names = request.form.get('selectedClassNames') or request.form.get('selected_class_names')
        if selected_class_names:
            parsed_selected = parse_class_names_json(selected_class_names)
            if parsed_selected:
                selected_class_names_list = parsed_selected
            else:
                selected_class_names_list = class_names
        else:
            selected_class_names_list = class_names

        response_data = {
            'code': 0,
            'msg': '模型上传成功',
            'data': {
                'url': download_url,
                'minio_path': minio_path,
                'fileName': file.filename,
                'yolo_version': yolo_version,
                'detection_method': detection_method,
                'model_format': ext.lstrip('.'),
                'class_names': class_names,
                'classNames': class_names,
                'selected_class_names': selected_class_names_list,
                'selectedClassNames': selected_class_names_list,
            }
        }

        # 如果指定保存到数据库，则创建模型记录
        if save_to_db:
            # 设置默认名称（如果未提供）
            if not name:
                # 基于文件名生成默认名称，去除扩展名
                base_name = os.path.splitext(file.filename)[0]
                if not base_name:
                    base_name = "custom_model"
                # 添加时间戳确保唯一性
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                name = f"{base_name}_{timestamp}"
                logger.info(f"使用默认模型名称: {name}")

            # 设置默认描述（如果未提供）
            if not description:
                format_label = (
                    'RKNN' if ext == '.rknn'
                    else 'BMODEL' if ext == '.bmodel'
                    else 'OM' if ext == '.om'
                    else 'RDK X5' if ext == '.bin'
                    else 'TensorRT' if ext in _TENSORRT_EXTENSIONS
                    else (yolo_version or 'YOLO').upper()
                )
                description = f"用户上传的{format_label}自定义模型"
                logger.info(f"使用默认模型描述: {description}")

            # 处理默认图片（如果未提供imageUrl）
            image_url = request.form.get('imageUrl', '').strip()
            default_image_path = None
            
            if not image_url:
                try:
                    # 下载默认图片到临时目录
                    temp_dir = 'temp_uploads'
                    os.makedirs(temp_dir, exist_ok=True)
                    default_image_filename = f"default_model_{uuid.uuid4().hex}.png"
                    default_image_path = os.path.join(temp_dir, default_image_filename)
                    
                    if download_default_model_image(default_image_path):
                        # 上传默认图片到MinIO
                        bucket_name = 'models'
                        image_object_key = f"images/{default_image_filename}"
                        
                        upload_success, upload_error = ModelService.upload_to_minio(bucket_name, image_object_key, default_image_path)
                        if upload_success:
                            image_url = f"/api/v1/buckets/{bucket_name}/objects/download?prefix={image_object_key}"
                            logger.info(f"默认图片已上传: {image_url}")
                        else:
                            logger.warning("默认图片上传到MinIO失败，继续使用空图片URL")
                            image_url = None
                    else:
                        logger.warning("默认图片下载失败，继续使用空图片URL")
                        image_url = None
                except Exception as e:
                    logger.error(f"处理默认图片失败: {str(e)}")
                    image_url = None
                finally:
                    # 清理临时图片文件
                    if default_image_path and os.path.exists(default_image_path):
                        try:
                            os.remove(default_image_path)
                        except OSError as e:
                            logger.warning(f"删除临时图片文件失败: {str(e)}")

            # 检查模型名称+版本是否已存在
            existing_model = Model.query.filter(
                db.func.lower(Model.name) == db.func.lower(name),
                Model.version == version
            ).first()

            if existing_model:
                return jsonify({
                    'code': 400,
                    'msg': f'模型"{name}"版本"{version}"已存在，请使用其他名称或版本号'
                }), 400

            try:
                # 创建模型记录，权重 URL 按格式落到对应字段
                model = Model(
                    name=name,
                    description=description,
                    model_path=download_url if ext in ('.pt', '.bin') else None,
                    onnx_model_path=download_url if ext == '.onnx' else None,
                    rknn_model_path=download_url if ext == '.rknn' else None,
                    bmodel_path=download_url if ext == '.bmodel' else None,
                    om_model_path=download_url if ext == '.om' else None,
                    tensorrt_model_path=download_url if ext in _TENSORRT_EXTENSIONS else None,
                    version=version,
                    image_url=image_url if image_url else None,
                    class_names=dump_class_names_json(class_names),
                    selected_class_names=dump_class_names_json(selected_class_names_list),
                )
                _apply_model_provenance(model, 'upload')
                model.family_key = (name or '').strip().lower()
                db.session.add(model)
                db.session.commit()

                response_data['data']['model_id'] = model.id
                response_data['data']['model_name'] = model.name
                response_data['data']['model_version'] = model.version
                response_data['data']['model_description'] = model.description
                response_data['data']['image_url'] = model.image_url
                response_data['data']['rknn_model_path'] = model.rknn_model_path
                logger.info(f"模型已保存到数据库: {model.id} - {model.name}")
            except IntegrityError as e:
                db.session.rollback()
                logger.error(f"模型名称冲突: {str(e)}")
                return jsonify({
                    'code': 400,
                    'msg': f'模型名称"{name}"版本"{version}"已存在，请使用其他名称或版本号'
                }), 400
            except Exception as e:
                db.session.rollback()
                logger.error(f"保存模型到数据库失败: {str(e)}")
                # 即使数据库保存失败，文件已上传成功，返回警告信息
                response_data['msg'] = f'模型上传成功，但保存到数据库失败: {str(e)}'
                response_data['code'] = 201  # 部分成功

        return jsonify(response_data)

    except Exception as e:
        logger.error(f"模型上传失败: {str(e)}")
        return jsonify({'code': 500, 'msg': f'服务器内部错误: {str(e)}'}), 500

    finally:
        # 确保删除临时文件（无论上传成功与否）
        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
                logger.info(f"临时文件已删除: {temp_path}")
            except OSError as e:
                logger.error(f"删除临时文件失败: {temp_path}, 错误: {str(e)}")


@model_bp.route('/create', methods=['POST'])
def create_model():
    try:
        data = request.get_json()
        name = data.get('name')
        description = data.get('description', '')
        file_path = data.get('filePath', '')
        image_url = data.get('imageUrl', '')
        version = _normalize_model_version(data.get('version', _DEFAULT_MODEL_VERSION))
        status = 0
        if data.get('status') is not None:
            try:
                st = int(data['status'])
                if st in (0, 1, 2, 3):
                    status = st
            except (TypeError, ValueError):
                pass

        if not name:
            return jsonify({'code': 400, 'msg': '模型名称不能为空'}), 400

        # 检查模型名称+版本是否已存在
        existing_model = Model.query.filter(
            db.func.lower(Model.name) == db.func.lower(name),
            Model.version == version
        ).first()

        if existing_model:
            return jsonify({
                'code': 400,
                'msg': f'模型"{name}"版本"{version}"已存在，请使用其他名称或版本号'
            }), 400

        # 创建模型记录
        model = Model(
            name=name,
            description=description,
            image_url=image_url,
            version=version,
            status=status
        )
        file_path = _apply_model_file_path(model, file_path)
        model.family_key = (name or '').strip().lower()
        _apply_model_class_fields(model, data)
        try:
            _validate_sunrise5_labels(model)
        except ValueError as error:
            return jsonify({'code': 400, 'msg': str(error)}), 400
        origin = (data.get('model_origin') or data.get('modelOrigin') or 'upload').strip() or 'upload'
        origin_ref = data.get('origin_ref') or data.get('originRef')
        _apply_model_provenance(model, origin, origin_ref)
        db.session.add(model)
        db.session.commit()

        return jsonify({
            'code': 0,
            'msg': '模型创建成功',
            'data': {
                'id': model.id,
                'name': model.name,
                'version': model.version,
                'status': getattr(model, 'status', 0) or 0,
                'filePath': file_path,
                'rknn_model_path': model.rknn_model_path,
                'imageUrl': model.image_url,
                **_serialize_model_class_fields(model),
            }
        })

    except IntegrityError as e:
        db.session.rollback()
        logger.error(f"模型名称冲突: {str(e)}")
        return jsonify({
            'code': 400,
            'msg': f'模型名称"{name}"版本"{version}"已存在，请使用其他名称或版本号'
        }), 400

    except Exception as e:
        db.session.rollback()
        logger.error(f"创建模型失败: {str(e)}")
        return jsonify({
            'code': 500,
            'msg': f'服务器内部错误: {str(e)}'
        }), 500


@model_bp.route('/<int:model_id>/update', methods=['PUT'])
def update_model(model_id):
    try:
        data = request.get_json()
        if not data:
            return jsonify({'code': 400, 'msg': '请求数据不能为空'}), 400

        model = Model.query.get_or_404(model_id)
        new_name = data.get('name', model.name)
        new_version = _normalize_model_version(data.get('version', model.version))

        # 检查模型名称+版本是否已存在（排除自身）
        if new_name != model.name or new_version != model.version:
            existing_model = Model.query.filter(
                db.func.lower(Model.name) == db.func.lower(new_name),
                Model.version == new_version,
                Model.id != model_id
            ).first()

            if existing_model:
                return jsonify({
                    'code': 400,
                    'msg': f'模型"{new_name}"版本"{new_version}"已存在，请使用其他名称或版本号'
                }), 400

        # 更新允许的字段
        updated_file_path = None
        if 'name' in data:
            model.name = data['name']
        if 'version' in data:
            model.version = _normalize_model_version(data['version'])
        if 'description' in data:
            model.description = data['description']
        if 'filePath' in data:
            updated_file_path = _apply_model_file_path(model, data['filePath'])
        if 'imageUrl' in data:
            model.image_url = data['imageUrl']
        if 'status' in data and data['status'] is not None:
            try:
                st = int(data['status'])
                if st in (0, 1, 2, 3):
                    model.status = st
            except (TypeError, ValueError):
                pass

        _apply_model_class_fields(model, data)
        try:
            _validate_sunrise5_labels(model)
        except ValueError as error:
            db.session.rollback()
            return jsonify({'code': 400, 'msg': str(error)}), 400

        db.session.commit()

        return jsonify({
            'code': 0,
            'msg': '模型更新成功',
            'data': {
                'id': model.id,
                'name': model.name,
                'version': model.version,
                'status': getattr(model, 'status', 0) or 0,
                'filePath': (
                    updated_file_path
                    if updated_file_path is not None
                    else _primary_model_file_path(model)
                ),
                'rknn_model_path': model.rknn_model_path,
                'imageUrl': model.image_url,
                **_serialize_model_class_fields(model),
            }
        })

    except IntegrityError as e:
        db.session.rollback()
        logger.error(f"模型名称冲突: {str(e)}")
        return jsonify({
            'code': 400,
            'msg': f'模型名称"{new_name}"版本"{new_version}"已存在，请使用其他名称或版本号'
        }), 400

    except Exception as e:
        db.session.rollback()
        logger.error(f"更新模型失败: {str(e)}")
        return jsonify({
            'code': 500,
            'msg': f'服务器内部错误: {str(e)}'
        }), 500


@model_bp.route('/<int:model_id>/delete', methods=['POST'])
def delete_model(model_id):
    try:
        model = Model.query.get_or_404(model_id)
        model_name = model.name

        # 自动删除相关的推理任务记录，并清理其上传文件和推理结果
        inference_tasks = InferenceTask.query.filter_by(model_id=model_id).all()
        inference_tasks_count = len(inference_tasks)
        if inference_tasks_count > 0:
            from app.blueprints.inference import delete_inference_tasks
            delete_inference_tasks(inference_tasks)
            logger.info(f"已自动删除 {inference_tasks_count} 个关联的推理任务")

        # 删除本地数据集目录（如果存在）
        model_path = os.path.join('data/datasets', str(model_id))
        if os.path.exists(model_path):
            try:
                shutil.rmtree(model_path)
                logger.info(f"已删除模型数据集目录: {model_path}")
            except Exception as e:
                logger.warning(f"删除模型数据集目录失败: {model_path}, 错误: {str(e)}")

        # 删除数据库记录
        db.session.delete(model)
        db.session.commit()

        # 构建成功消息
        success_msg = f'模型"{model_name}"已成功删除'
        if inference_tasks_count > 0:
            success_msg += f'，并已自动删除 {inference_tasks_count} 个关联的推理任务'

        logger.info(f"模型已删除: {model_id} - {model_name}，关联推理任务数: {inference_tasks_count}")
        return jsonify({
            'code': 0,
            'msg': success_msg
        })

    except IntegrityError as e:
        db.session.rollback()
        logger.error(f"删除模型失败（外键约束）: {str(e)}")
        return jsonify({
            'code': 400,
            'msg': f'无法删除模型，该模型正在被其他记录使用。请先删除相关的关联记录后再试。'
        }), 400

    except Exception as e:
        db.session.rollback()
        logger.error(f"删除模型失败: {str(e)}", exc_info=True)
        return jsonify({
            'code': 500,
            'msg': f'服务器内部错误: {str(e)}'
        }), 500


@model_bp.route('/ota_check', methods=['GET'])
def ota_check():
    try:
        model_name = request.args.get('model_name', '')
        current_version = request.args.get('version', '1.0.0')
        device_type = request.args.get('device_type', 'cpu')

        if not model_name:
            return jsonify({'code': 400, 'msg': '缺少必要参数：model_name'}), 400

        latest_model = Model.query.filter(
            Model.name == model_name,
            Model.version > current_version
        ).order_by(Model.created_at.desc()).first()

        if not latest_model:
            return jsonify({
                'code': 0,
                'msg': '当前已是最新版本',
                'has_update': False
            })

        model_path = select_model_format(latest_model, device_type)
        if not model_path:
            return jsonify({'code': 404, 'msg': '未找到适合该设备的模型格式'}), 404

        return jsonify({
            'code': 0,
            'msg': '发现新版本',
            'has_update': True,
            'update_info': {
                'model_id': latest_model.id,
                'model_name': latest_model.name,
                'new_version': latest_model.version,
                'release_date': latest_model.created_at.isoformat(),
                'model_path': model_path,
                'change_log': f"模型升级到版本 {latest_model.version}",
                'file_size': get_model_size(model_path)
            }
        })

    except Exception as e:
        logger.error(f"OTA检查失败: {str(e)}")
        return jsonify({'code': 500, 'msg': f'服务器内部错误: {str(e)}'}), 500


def select_model_format(model, device_type):
    if device_type == 'gpu' and model.tensorrt_model_path:
        return model.tensorrt_model_path
    if model.onnx_model_path:
        return model.onnx_model_path
    return model.model_path


def get_model_size(model_path):
    return {
        'bytes': 1024000,
        'human_readable': '1.02 MB'
    }


def parse_minio_url(url: str):
    """
    解析MinIO下载URL，提取bucket和object_key
    格式: /api/v1/buckets/{bucket_name}/objects/download?prefix={object_key}
    """
    try:
        parsed = urlparse(url)
        path_parts = parsed.path.split('/')
        
        # 提取bucket名称
        if len(path_parts) >= 5 and path_parts[3] == 'buckets':
            bucket_name = path_parts[4]
        else:
            return None, None
        
        # 提取object_key
        query_params = parse_qs(parsed.query)
        object_key = query_params.get('prefix', [None])[0]
        
        return bucket_name, object_key
    except Exception as e:
        logger.error(f"解析MinIO URL失败: {url}, 错误: {str(e)}")
        return None, None


# 模型权重允许存放的桶：上传入口固定 models，导出入口固定 export-bucket/exports，
# 车牌训练入口固定 plate-models
_KNOWN_MODEL_BUCKETS = {'models', 'export-bucket', 'exports', 'plate-models'}


def resolve_minio_bucket_key(path: str):
    """
    将模型存储路径解析为 MinIO bucket 与 object_key。
    支持 API 下载 URL 与 bucket/object 相对路径（如 exports/model_3/onnx/model.onnx）。
    首段不是已知模型桶名的相对路径（如手工登记的 yolo/yolov8/onnx/x.onnx
    纯对象键）默认归 models 桶。
    """
    if not path or not str(path).strip():
        return None, None
    path = str(path).strip()
    bucket_name, object_key = parse_minio_url(path)
    if bucket_name and object_key:
        return bucket_name, object_key
    if '/' in path:
        parts = path.split('/', 1)
        if parts[0] in _KNOWN_MODEL_BUCKETS:
            return parts[0], parts[1]
        return 'models', path
    return None, None


def _normalize_model_storage_path(path) -> str:
    """规范化手工登记的模型存储路径（/model/create 与 /model/<id>/update）。

    上传接口的对象键固定落在 models 桶的 yolo/ 命名空间；filePath 若登记成该
    命名空间的纯对象键（如 yolo/yolov8/onnx/x.onnx），自动补 models/ 桶前缀，
    与解析端兜底（resolve_minio_bucket_key）口径一致。其余格式——完整下载
    URL、带桶前缀相对路径、本地路径（如 data/datasets/3/best.pt，推理侧直接
    os.path.join 使用）——一律原样保留，避免破坏本地路径语义。
    """
    text = str(path or '').strip()
    if not text:
        return text
    if '/buckets/' in text or '://' in text or text.startswith('/'):
        return text
    first, sep, rest = text.partition('/')
    if first in ('yolo', 'rknn', 'bmodel', 'om', 'bin', 'engine', 'plan') and sep and rest:
        return f'models/{text}'
    return text


def _iter_model_storage_paths(model: Model):
    """按优先级返回可用于解析类别的模型文件路径（优先 .pt 权重）。"""
    seen = set()
    for path in (model.model_path, model.onnx_model_path):
        if path and path not in seen:
            seen.add(path)
            yield path


MODEL_DOWNLOAD_FORMATS = {
    'pt': ('model_path', ('.pt', '.pth')),
    'onnx': ('onnx_model_path', ('.onnx',)),
    'engine': ('tensorrt_model_path', ('.engine', '.plan', '.trt')),
    'rknn': ('rknn_model_path', ('.rknn',)),
    'bmodel': ('bmodel_path', ('.bmodel',)),
    'om': ('om_model_path', ('.om',)),
    'torchscript': ('torchscript_model_path', ('.torchscript',)),
    'openvino': ('openvino_model_path', ('.zip',)),
}


def _resolve_model_download_path(model: Model, fmt: str) -> str:
    """按下载格式解析权重路径；不传 format 时保持「主权重优先」的原有口径。"""
    fmt = (fmt or '').strip().lower()
    if not fmt:
        return (
            model.model_path
            or model.onnx_model_path
            or model.tensorrt_model_path
            or model.rknn_model_path
        )
    spec = MODEL_DOWNLOAD_FORMATS.get(fmt)
    if not spec:
        return ''
    field, suffixes = spec
    path = getattr(model, field, None)
    # 字段值可能与该格式不符（例如 model_path 里存的是 .onnx），需按后缀校验
    if path and (not suffixes or _model_file_suffix(path) in suffixes):
        return path
    # 兼容：主权重字段里直接存的就是该格式（例如 model_path 存了 .onnx）
    primary = model.model_path
    if primary and suffixes and _model_file_suffix(primary) in suffixes:
        return primary
    return ''


@model_bp.route('/<int:model_id>/engine_artifacts', methods=['GET'])
def list_engine_artifacts(model_id):
    """列出模型登记的 TensorRT engine 制品（含六项元数据）。"""
    try:
        model = Model.query.get_or_404(model_id)
        artifacts = (
            ModelEngineArtifact.query
            .filter(
                ModelEngineArtifact.model_id == model_id,
                or_(ModelEngineArtifact.target == 'nvidia', ModelEngineArtifact.target.is_(None)),
            )
            .order_by(ModelEngineArtifact.id.desc())
            .all()
        )
        from app.services.engine_artifact_service import metadata_field_labels
        return jsonify({
            'code': 0,
            'msg': 'success',
            'data': {
                'model_id': model.id,
                'model_name': model.name,
                'fields': list(ENGINE_METADATA_FIELDS),
                'labels': metadata_field_labels(),
                'items': [artifact.to_dict() for artifact in artifacts],
            }
        })
    except Exception as e:
        logger.error(f'查询 engine 制品失败: {str(e)}', exc_info=True)
        return jsonify({'code': 500, 'msg': f'服务器内部错误: {str(e)}'}), 500


@model_bp.route('/<int:model_id>/engine_artifacts', methods=['POST'])
def upsert_engine_artifact(model_id):
    """登记/更新一份 TensorRT engine 制品（盒子构建完成后上报）。"""
    try:
        Model.query.get_or_404(model_id)
        data = request.get_json(silent=True) or {}
        object_key = str(data.get('object_key') or '').strip()
        if not object_key:
            return jsonify({'code': 400, 'msg': '缺少必要参数：object_key'}), 400

        artifact = ModelEngineArtifact.query.filter_by(
            model_id=model_id, object_key=object_key
        ).first()
        if artifact is None:
            artifact = ModelEngineArtifact(model_id=model_id, object_key=object_key)
            db.session.add(artifact)

        for field in ENGINE_METADATA_FIELDS:
            if field in data:
                setattr(artifact, field, (str(data.get(field) or '').strip() or None))
        for field in ('soc', 'jetpack', 'source', 'notes', 'target', 'env_fingerprint'):
            if field in data:
                setattr(artifact, field, (str(data.get(field) or '').strip() or None))
        if data.get('file_size') is not None:
            try:
                artifact.file_size = int(data['file_size'])
            except (TypeError, ValueError):
                pass
        if data.get('build_duration_ms') is not None:
            try:
                artifact.build_duration_ms = int(data['build_duration_ms'])
            except (TypeError, ValueError):
                pass
        if data.get('built_at'):
            try:
                artifact.built_at = datetime.fromisoformat(str(data['built_at']).replace('Z', '+00:00'))
            except ValueError:
                logger.warning('忽略无法解析的 built_at: %s', data.get('built_at'))
        if not artifact.source:
            artifact.source = 'box-build'
        db.session.commit()

        missing = [field for field in ENGINE_METADATA_FIELDS if not getattr(artifact, field, None)]
        return jsonify({
            'code': 0,
            'msg': 'success',
            'data': {
                'artifact': artifact.to_dict(),
                'missing_fields': missing,
            }
        })
    except Exception as e:
        db.session.rollback()
        logger.error(f'登记 engine 制品失败: {str(e)}', exc_info=True)
        return jsonify({'code': 500, 'msg': f'服务器内部错误: {str(e)}'}), 500


@model_bp.route('/<int:model_id>/engine_artifacts/upload', methods=['POST'])
def upload_engine_artifact(model_id):
    """盒子构建完成后直接上传 .engine/.plan 并自动登记六项元数据。

    盒子侧只需 curl -F 上传，MinIO 凭证与对象键规范全部由平台兜底，
    避免在每个盒子上配置对象存储账号。
    """
    temp_path = None
    try:
        model = Model.query.get_or_404(model_id)
        file = request.files.get('file') or request.files.get('engine')
        if not file or not file.filename:
            return jsonify({'code': 400, 'msg': '缺少必要参数：file（.engine / .plan 文件）'}), 400
        ext = os.path.splitext(file.filename)[1].lower()
        if ext not in ('.engine', '.plan'):
            return jsonify({'code': 400, 'msg': '只接受 .engine / .plan 文件'}), 400

        form = request.form
        precision = (form.get('precision') or 'fp16').strip().lower()
        jetpack = (form.get('jetpack') or '').strip()
        soc = (form.get('soc') or '').strip()

        def _segment(value: str) -> str:
            return re.sub(r'[^0-9A-Za-z._-]+', '_', value).strip('_') or 'unknown'

        def _build_object_key() -> str:
            return (
                f"tensorrt/{_segment(jetpack)}/{_segment(precision)}/"
                f"{_segment(soc)}/{model.id}-{uuid.uuid4().hex[:8]}{ext}"
            )

        temp_dir = 'temp_uploads'
        os.makedirs(temp_dir, exist_ok=True)
        temp_path = os.path.join(temp_dir, f"{uuid.uuid4().hex}{ext}")
        file.save(temp_path)
        file_size = os.path.getsize(temp_path)

        # 统一制品入口：先算 md5，命中则秒传复用已存对象
        stored, instant = artifact_store.store_file(
            temp_path, file.filename, ext, _build_object_key, ModelService.upload_to_minio
        )
        object_key = stored.object_key

        # 同一模型同一份文件（同 md5）重复上报时更新原制品，不再插重复行
        artifact = ModelEngineArtifact.query.filter_by(
            model_id=model_id, md5=stored.md5
        ).first()
        if artifact is None:
            artifact = ModelEngineArtifact(model_id=model_id, object_key=object_key)
            db.session.add(artifact)
        else:
            instant = True
            artifact.object_key = object_key
        for field in ENGINE_METADATA_FIELDS:
            if field in form:
                setattr(artifact, field, (str(form.get(field) or '').strip() or None))
        artifact.md5 = stored.md5
        artifact.precision = artifact.precision or precision
        artifact.soc = soc or None
        artifact.jetpack = jetpack or None
        artifact.target = (form.get('target') or 'nvidia').strip() or 'nvidia'
        artifact.env_fingerprint = (form.get('env_fingerprint') or '').strip() or None
        artifact.source = (form.get('source') or 'box-build').strip() or 'box-build'
        artifact.notes = (form.get('notes') or '').strip() or None
        artifact.file_size = file_size
        if form.get('build_duration_ms'):
            try:
                artifact.build_duration_ms = int(form['build_duration_ms'])
            except (TypeError, ValueError):
                pass
        artifact.built_at = datetime.utcnow()
        db.session.commit()

        missing = [field for field in ENGINE_METADATA_FIELDS if not getattr(artifact, field, None)]
        logger.info('engine 制品已登记: model=%s key=%s instant=%s missing=%s',
                    model_id, object_key, instant, missing)
        return jsonify({
            'code': 0,
            'msg': '上传成功（秒传）' if instant else '上传成功',
            'data': {
                'artifact': artifact.to_dict(),
                'missing_fields': missing,
                'instant': instant,
                'md5': stored.md5,
            }
        })
    except Exception as e:
        db.session.rollback()
        logger.error(f'上传 engine 制品失败: {str(e)}', exc_info=True)
        return jsonify({'code': 500, 'msg': f'服务器内部错误: {str(e)}'}), 500
    finally:
        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                pass


# ---------- 节点构建 engine：平台下发 → 盒子 build_engine.sh → 自动登记制品 ----------

def _node_assets_port() -> int:
    try:
        return int(os.getenv('NODE_ASSETS_PORT', '9170'))
    except (TypeError, ValueError):
        return 9170


def _node_base_url(host: str) -> str:
    return f'http://{host}:{_node_assets_port()}'


def _platform_ai_base_url() -> str:
    """盒子下载 onnx 用的平台地址：盒子直连 AI 服务的 5000 端口。"""
    explicit = (os.getenv('ENGINE_BUILD_PLATFORM_URL') or '').strip()
    if explicit:
        return explicit.rstrip('/')
    host = (request.host or '').split(':')[0].strip()
    port = (os.getenv('ENGINE_BUILD_PLATFORM_PORT') or '5000').strip()
    if not host or host in ('localhost', '127.0.0.1'):
        host = '192.168.0.240'
    return f'http://{host}:{port}'


def _safe_alias(value, fallback) -> str:
    text = re.sub(r'[^0-9A-Za-z._-]+', '-', str(value or '')).strip('-_.')
    return text or fallback


def _node_script_info(host: str) -> dict:
    """读取节点构建脚本指纹（用于脚本版本巡检）；节点未装资产服务时返回空，不阻断构建。"""
    try:
        resp = requests.get(f'{_node_base_url(host)}/assets', timeout=8)
        resp.raise_for_status()
        data = (resp.json() or {}).get('data') or {}
        return {
            'scripts_version': data.get('scripts_version') or '',
            'script_path': data.get('script_path') or '',
            'script_exists': bool(data.get('script_exists')),
        }
    except Exception as e:
        logger.warning(f'读取节点构建脚本指纹失败 {host}: {str(e)}')
        return {'scripts_version': '', 'script_path': '', 'script_exists': False}


@model_bp.route('/<int:model_id>/engine_artifacts/build', methods=['POST'])
def build_engine_artifact(model_id):
    """在目标节点上用 build_engine.sh 从该模型的 onnx 构建 engine（异步任务）。

    平台只负责：下发 onnx 的下载地址、把节点任务落库、轮询进度并把日志回显给前端；
    构建完成后节点脚本按统一入口自动登记六项元数据（相同文件按 md5 秒传）。
    """
    try:
        model = Model.query.get_or_404(model_id)
        data = request.get_json(silent=True) or {}

        node_id = data.get('node_id')
        try:
            node_id = int(node_id)
        except (TypeError, ValueError):
            return jsonify({'code': 400, 'msg': '缺少必要参数：node_id'}), 400

        onnx_path = _resolve_model_download_path(model, 'onnx')
        if not onnx_path:
            return jsonify({
                'code': 400,
                'msg': f'模型「{model.name}」没有 ONNX 权重，无法在节点上构建 engine'
            }), 400

        from app.utils import node_client
        node = node_client.get_node(node_id)
        host = (node.get('host') or '').strip()
        if not host:
            return jsonify({'code': 404, 'msg': f'节点 #{node_id} 未返回主机地址'}), 404

        precision = (data.get('precision') or 'fp16').strip().lower()
        if precision not in ('fp16', 'int8', 'fp32'):
            return jsonify({'code': 400, 'msg': '精度仅支持 fp16|int8|fp32'}), 400

        publish = data.get('publish')
        publish = True if publish is None else str(publish).strip().lower() in ('1', 'true', 'yes', 'on')
        alias = _safe_alias(
            data.get('alias') or model.name or f'model-{model.id}', f'model-{model.id}'
        )
        output_dir = (data.get('output_dir') or '').strip()
        if not output_dir:
            output_dir = os.getenv('ENGINE_BUILD_PUBLISHED_DIR', '/opt/easyaiot/GPU-PIPELINE/models') \
                if publish else os.getenv('ENGINE_BUILD_UNPUBLISHED_DIR', '/opt/easyaiot/model-cache/build/engines')

        names_text = ''
        if publish and str(data.get('publish_names')).strip().lower() not in ('0', 'false', 'no', 'off'):
            class_names = parse_class_names_json(model.selected_class_names) \
                or parse_class_names_json(model.class_names)
            names_text = '\n'.join(class_names) if class_names else ''

        script = _node_script_info(host)
        expected_version = (os.getenv('ENGINE_BUILD_SCRIPT_VERSION') or '').strip()
        script_warning = ''
        if expected_version and script['scripts_version'] and script['scripts_version'] != expected_version:
            script_warning = (
                f"节点 #{node_id} 的 build_engine.sh 版本 {script['scripts_version']} "
                f"与平台期望 {expected_version} 不一致，构建行为可能与文档不符"
            )
            logger.warning(script_warning)
        if not script['script_exists']:
            script_warning = (
                script_warning or f'节点 #{node_id} 未探测到 build_engine.sh，构建可能失败'
            )

        platform_base = (data.get('easyaiot_api') or os.getenv('ENGINE_BUILD_PLATFORM_URL') or '').strip() \
            or _platform_ai_base_url()
        onnx_url = f'{platform_base.rstrip("/")}/model/{model.id}/download?format=onnx'

        payload = {
            'onnx_url': onnx_url,
            'onnx_name': f'{alias}.onnx',
            'model_id': model.id,
            'precision': precision,
            'alias': alias,
            'output_dir': output_dir,
            'easyaiot_api': platform_base.rstrip('/'),
            'register_model_id': model.id,
            'force_rebuild': str(data.get('force_rebuild')).strip().lower() in ('1', 'true', 'yes', 'on'),
            'calibration_cache': (data.get('calibration_cache') or '').strip(),
            'names': names_text,
        }
        resp = requests.post(
            f'{_node_base_url(host)}/build_engine', json=payload, timeout=60
        )
        if resp.status_code >= 400:
            try:
                node_msg = (resp.json() or {}).get('msg') or resp.text
            except ValueError:
                node_msg = resp.text
            return jsonify({
                'code': 502,
                'msg': f'节点构建接口返回失败（{resp.status_code}）：{node_msg}'
            }), 502
        node_task = (resp.json() or {}).get('data') or {}
        node_task_id = str(node_task.get('task_id') or '').strip()
        if not node_task_id:
            return jsonify({'code': 502, 'msg': '节点未返回 task_id，构建未启动'}), 502

        task = EngineBuildTask(
            model_id=model.id,
            node_id=node_id,
            node_host=host,
            node_task_id=node_task_id,
            status=str(node_task.get('status') or 'queued'),
            precision=precision,
            alias=alias,
            engine_path=node_task.get('engine_path'),
            scripts_version=script['scripts_version'] or node_task.get('scripts_version'),
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        db.session.add(task)
        db.session.commit()

        return jsonify({
            'code': 0,
            'msg': '已提交构建任务',
            'data': {
                'task': task.to_dict(),
                'node_task': node_task,
                'script_warning': script_warning,
                'scripts_version_expected': expected_version,
                'onnx_url': onnx_url,
                'engine_path': node_task.get('engine_path'),
            }
        })
    except Exception as e:
        db.session.rollback()
        logger.error(f'节点构建 engine 失败: {str(e)}', exc_info=True)
        return jsonify({'code': 500, 'msg': f'服务器内部错误: {str(e)}'}), 500


@model_bp.route('/<int:model_id>/engine_artifacts/build_tasks', methods=['GET'])
def list_engine_build_tasks(model_id):
    """列出该模型的节点构建任务（用于刷新后找回进度与脚本版本巡检）。"""
    try:
        Model.query.get_or_404(model_id)
        tasks = (
            EngineBuildTask.query
            .filter(EngineBuildTask.model_id == model_id)
            .order_by(EngineBuildTask.id.desc())
            .limit(20)
            .all()
        )
        return jsonify({
            'code': 0,
            'msg': 'success',
            'data': {
                'items': [task.to_dict() for task in tasks],
                'scripts_version_expected': (os.getenv('ENGINE_BUILD_SCRIPT_VERSION') or '').strip(),
            }
        })
    except Exception as e:
        logger.error(f'查询节点构建任务失败: {str(e)}', exc_info=True)
        return jsonify({'code': 500, 'msg': f'服务器内部错误: {str(e)}'}), 500


@model_bp.route('/<int:model_id>/engine_artifacts/build_tasks/<int:task_id>', methods=['GET'])
def get_engine_build_task(model_id, task_id):
    """轮询节点构建进度：回传增量日志，成功后按 engine md5 回填制品 ID。"""
    try:
        Model.query.get_or_404(model_id)
        task = EngineBuildTask.query.filter_by(id=task_id, model_id=model_id).first()
        if task is None:
            return jsonify({'code': 404, 'msg': '构建任务不存在'}), 404

        cursor = request.args.get('cursor', type=int)
        if cursor is None:
            cursor = task.log_cursor or 0

        log_chunk = ''
        artifact = None
        node_error = ''
        if task.status in ('queued', 'downloading', 'building') and task.node_task_id and task.node_host:
            try:
                status_resp = requests.get(
                    f'{_node_base_url(task.node_host)}/build_engine/status',
                    params={'task_id': task.node_task_id}, timeout=10,
                )
                if status_resp.status_code == 200:
                    snapshot = (status_resp.json() or {}).get('data') or {}
                    task.status = str(snapshot.get('status') or task.status)
                    task.engine_path = snapshot.get('engine_path') or task.engine_path
                    task.engine_md5 = snapshot.get('engine_md5') or task.engine_md5
                    task.engine_size = snapshot.get('engine_size') or task.engine_size
                    task.duration_ms = snapshot.get('duration_ms') or task.duration_ms
                    task.register = snapshot.get('register') or task.register
                    if snapshot.get('scripts_version'):
                        task.scripts_version = snapshot.get('scripts_version')
                    if snapshot.get('error'):
                        task.error = snapshot.get('error')
                    if snapshot.get('started_at'):
                        task.started_at = datetime.utcfromtimestamp(int(snapshot['started_at']))
                    if snapshot.get('finished_at'):
                        task.finished_at = datetime.utcfromtimestamp(int(snapshot['finished_at']))

                log_resp = requests.get(
                    f'{_node_base_url(task.node_host)}/build_engine/log',
                    params={'task_id': task.node_task_id, 'cursor': cursor}, timeout=10,
                )
                if log_resp.status_code == 200:
                    log_data = (log_resp.json() or {}).get('data') or {}
                    log_chunk = log_data.get('chunk') or ''
                    cursor = log_data.get('cursor') or cursor
                    task.log_cursor = cursor
            except Exception as e:
                node_error = str(e)
                logger.warning(f'轮询节点构建任务失败 task={task.id}: {node_error}')

        if log_chunk:
            merged = (task.log_tail or '') + log_chunk
            task.log_tail = merged[-20000:]

        if task.status == 'success' and not task.artifact_id and task.engine_md5:
            artifact = ModelEngineArtifact.query.filter_by(
                model_id=model_id, md5=task.engine_md5
            ).first()
            if artifact is not None:
                task.artifact_id = artifact.id

        task.updated_at = datetime.utcnow()
        db.session.commit()

        if task.artifact_id and artifact is None:
            artifact = ModelEngineArtifact.query.get(task.artifact_id)

        missing = []
        if artifact is not None:
            missing = [f for f in ENGINE_METADATA_FIELDS if not getattr(artifact, f, None)]

        return jsonify({
            'code': 0,
            'msg': 'success',
            'data': {
                'task': task.to_dict(),
                'log': log_chunk,
                'cursor': cursor,
                'node_error': node_error,
                'artifact': artifact.to_dict() if artifact is not None else None,
                'artifact_missing_fields': missing,
            }
        })
    except Exception as e:
        db.session.rollback()
        logger.error(f'查询节点构建任务失败: {str(e)}', exc_info=True)
        return jsonify({'code': 500, 'msg': f'服务器内部错误: {str(e)}'}), 500


@model_bp.route('/<int:model_id>/engine_artifacts/<int:artifact_id>', methods=['DELETE'])
def delete_engine_artifact(model_id, artifact_id):
    try:
        artifact = ModelEngineArtifact.query.filter_by(
            id=artifact_id, model_id=model_id
        ).first()
        if artifact is None:
            return jsonify({'code': 404, 'msg': 'engine 制品不存在'}), 404
        db.session.delete(artifact)
        db.session.commit()
        return jsonify({'code': 0, 'msg': 'success'})
    except Exception as e:
        db.session.rollback()
        logger.error(f'删除 engine 制品失败: {str(e)}', exc_info=True)
        return jsonify({'code': 500, 'msg': f'服务器内部错误: {str(e)}'}), 500


@model_bp.route('/<int:model_id>/engine_artifacts/match', methods=['POST'])
def match_engine_artifact(model_id):
    """用设备侧元数据匹配制品：命中返回制品，未命中返回字段级原因。"""
    try:
        Model.query.get_or_404(model_id)
        requirement = request.get_json(silent=True) or {}
        from app.services.engine_artifact_service import find_best_match
        result = find_best_match(model_id, requirement)
        return jsonify({'code': 0, 'msg': 'success', 'data': result})
    except Exception as e:
        logger.error(f'engine 制品匹配失败: {str(e)}', exc_info=True)
        return jsonify({'code': 500, 'msg': f'服务器内部错误: {str(e)}'}), 500


@model_bp.route('/file_artifacts', methods=['GET'])
def list_file_artifacts():
    """统一制品库查询入口：按 md5 精确查，或按文件名/格式分页查。"""
    try:
        from db_models import ModelFileArtifact

        md5 = (request.args.get('md5') or '').strip().lower()
        if md5:
            record = artifact_store.find_by_md5(md5)
            return jsonify({
                'code': 0,
                'msg': 'success',
                'data': {'found': record is not None, 'artifact': record.to_dict() if record else None},
            })

        page_no = max(int(request.args.get('pageNo', 1) or 1), 1)
        page_size = min(max(int(request.args.get('pageSize', 20) or 20), 1), 200)
        query = ModelFileArtifact.query
        keyword = (request.args.get('keyword') or '').strip()
        if keyword:
            query = query.filter(ModelFileArtifact.file_name.ilike(f'%{keyword}%'))
        file_format = (request.args.get('format') or '').strip().lower().lstrip('.')
        if file_format:
            query = query.filter(ModelFileArtifact.format == file_format)

        pagination = query.order_by(ModelFileArtifact.id.desc()).paginate(
            page=page_no, per_page=page_size, error_out=False
        )
        return jsonify({
            'code': 0,
            'msg': 'success',
            'data': {
                'total': pagination.total,
                'items': [item.to_dict() for item in pagination.items],
            },
        })
    except Exception as e:
        logger.error(f'查询制品库失败: {str(e)}', exc_info=True)
        return jsonify({'code': 500, 'msg': f'服务器内部错误: {str(e)}'}), 500


# 存量回填覆盖的权重字段：字段名 -> 缺省格式（按文件后缀兜底）
_BACKFILL_WEIGHT_FIELDS = (
    ('model_path', None),
    ('onnx_model_path', 'onnx'),
    ('torchscript_model_path', 'torchscript'),
    ('tensorrt_model_path', 'engine'),
    ('openvino_model_path', 'zip'),
    ('rknn_model_path', 'rknn'),
    ('bmodel_path', 'bmodel'),
    ('om_model_path', 'om'),
)

_EXPORT_BUCKET = 'export-bucket'


def _resolve_minio_ref(path: str) -> tuple:
    """把模型权重路径解析成 (bucket, object_key)。

    兼容两种历史写法：MinIO 下载 URL（/api/v1/buckets/<b>/objects/download?prefix=...）
    与「桶前缀/对象键」（如 models/tensorrt/x.engine、export-bucket/exports/x.engine）。
    """
    from app.services.minio_service import parse_minio_download_url

    raw = str(path or '').strip()
    if not raw:
        return None, None
    if raw.startswith('/api/') or '/api/v1/buckets/' in raw:
        return parse_minio_download_url(raw)
    return artifact_store.split_bucket_key(raw)


@model_bp.route('/engine_artifacts/backfill', methods=['POST'])
def backfill_artifacts():
    """存量模型回填进统一制品库（按 md5 去重）。

    - 所有已有权重的模型都登记 md5（model_file_artifact），保证后续秒传与查询走同一入口；
    - TensorRT engine 额外登记进 model_engine_artifact（source=export/manual），
      六项元数据留空，表示「制品存在但未登记构建环境」，部署命中校验会因此拒绝，需在盒子上重建。
    - scope=engine 只回填 engine；scope=all（默认）回填全部权重字段。
    - dry_run=true 只列出待处理项，不下载、不写库。
    """
    data = request.get_json(silent=True) or {}
    scope = (str(data.get('scope') or 'all')).strip().lower()
    dry_run = bool(data.get('dry_run'))
    model_ids = data.get('model_ids')
    fields = [f for f in _BACKFILL_WEIGHT_FIELDS if scope != 'engine' or f[0] == 'tensorrt_model_path']

    query = Model.query
    if isinstance(model_ids, list) and model_ids:
        parsed_ids = [int(i) for i in model_ids if str(i).isdigit()]
        if parsed_ids:
            query = query.filter(Model.id.in_(parsed_ids))

    results = []
    temp_dir = 'temp_uploads'
    if not dry_run:
        os.makedirs(temp_dir, exist_ok=True)

    for model in query.order_by(Model.id.asc()).all():
        for field_name, default_format in fields:
            path = (getattr(model, field_name, None) or '').strip()
            if not path:
                continue
            item = {
                'model_id': model.id,
                'model_name': model.name,
                'field': field_name,
                'path': path,
            }
            temp_path = None
            try:
                bucket, object_key = _resolve_minio_ref(path)
                if not bucket or not object_key:
                    item.update(status='skipped', reason='不是 MinIO 对象（可能是节点本地路径）')
                    results.append(item)
                    continue
                object_ref = f'{bucket}/{object_key}'
                suffix = os.path.splitext(object_key)[1].lower()
                file_format = default_format or (suffix.lstrip('.') or None)
                is_engine = suffix in ('.engine', '.plan') or default_format == 'engine'

                if is_engine:
                    existing_artifact = ModelEngineArtifact.query.filter_by(
                        model_id=model.id, object_key=object_ref
                    ).first()
                    if existing_artifact is not None:
                        item.update(status='exists', artifact_id=existing_artifact.id,
                                    md5=existing_artifact.md5)
                        results.append(item)
                        continue

                if dry_run:
                    item.update(status='dry_run', bucket=bucket, object_key=object_key,
                                format=file_format)
                    results.append(item)
                    continue

                temp_path = os.path.join(temp_dir, f"{uuid.uuid4().hex}{suffix or '.bin'}")
                downloaded, download_error = ModelService.download_from_minio(
                    bucket, object_key, temp_path
                )
                if not downloaded:
                    raise RuntimeError(download_error or '从 MinIO 下载失败')

                record, instant = artifact_store.store_existing_object(
                    temp_path, os.path.basename(object_key), file_format, object_ref
                )
                item.update(md5=record.md5, instant=instant)

                if is_engine:
                    artifact = ModelEngineArtifact(
                        model_id=model.id,
                        object_key=object_ref,
                        target='nvidia',
                        md5=record.md5,
                        source='export' if bucket == _EXPORT_BUCKET else 'manual',
                        file_size=record.file_size,
                        notes='存量回填：历史 engine 权重，六项元数据未登记，需在目标盒子上重建后才能通过部署命中校验',
                    )
                    db.session.add(artifact)
                    db.session.commit()
                    item.update(status='created', artifact_id=artifact.id)
                else:
                    item.update(status='registered')
                results.append(item)
            except Exception as e:
                db.session.rollback()
                logger.error('存量制品回填失败 model=%s field=%s: %s',
                             model.id, field_name, e, exc_info=True)
                item.update(status='failed', reason=str(e))
                results.append(item)
            finally:
                if temp_path and os.path.exists(temp_path):
                    try:
                        os.remove(temp_path)
                    except OSError:
                        pass

    summary = {
        'total': len(results),
        'created': len([r for r in results if r.get('status') == 'created']),
        'registered': len([r for r in results if r.get('status') == 'registered']),
        'exists': len([r for r in results if r.get('status') == 'exists']),
        'skipped': len([r for r in results if r.get('status') == 'skipped']),
        'failed': len([r for r in results if r.get('status') == 'failed']),
        'dry_run': dry_run,
    }
    return jsonify({'code': 0, 'msg': 'success', 'data': {'summary': summary, 'results': results}})

@model_bp.route('/<int:model_id>/download', methods=['GET'])
def download_model(model_id):
    """下载模型文件；支持 ?format=pt|onnx|engine|rknn|bmodel|om|torchscript 指定权重格式"""
    try:
        model = Model.query.get_or_404(model_id)

        fmt = (request.args.get('format') or '').strip().lower()
        if fmt and fmt not in MODEL_DOWNLOAD_FORMATS:
            return jsonify({
                'code': 400,
                'msg': f'不支持的下载格式: {fmt}'
            }), 400

        model_path = _resolve_model_download_path(model, fmt)

        if not model_path:
            if fmt:
                msg = f'该模型没有 {fmt.upper()} 格式的权重文件'
            else:
                msg = '该模型没有可下载的文件'
            return jsonify({
                'code': 404,
                'msg': msg
            }), 404

        bucket_name, object_key = resolve_minio_bucket_key(model_path)
        if not bucket_name or not object_key:
            return jsonify({
                'code': 400,
                'msg': '无法解析模型文件路径'
            }), 400

        # 创建临时文件；后缀与真实权重格式保持一致
        file_ext = _model_file_suffix(model_path) or '.bin'
        tmp_file = tempfile.NamedTemporaryFile(delete=False, suffix=file_ext)
        tmp_file.close()

        # 从MinIO下载
        success, error_msg = ModelService.download_from_minio(bucket_name, object_key, tmp_file.name)
        if not success:
            return jsonify({
                'code': 404 if error_msg and '不存在' in error_msg else 500,
                'msg': error_msg or '从MinIO下载文件失败'
            }), 404 if error_msg and '不存在' in error_msg else 500

        # 确定文件扩展名
        download_name = f"{model.name}_{model.version or _DEFAULT_MODEL_VERSION}{file_ext}"

        # 发送文件
        return send_file(
            tmp_file.name,
            as_attachment=True,
            download_name=download_name,
            mimetype='application/octet-stream'
        )

    except Exception as e:
        logger.error(f"下载模型失败: {str(e)}", exc_info=True)
        return jsonify({
            'code': 500,
            'msg': f'服务器内部错误: {str(e)}'
        }), 500

# 解析并返回模型识别标签（已有模型可补全 class_names）
@model_bp.route('/<int:model_id>/classes', methods=['GET'])
def get_model_classes(model_id):
    temp_path = None
    try:
        model = Model.query.get_or_404(model_id)
        stored_names = parse_class_names_json(model.class_names)
        if stored_names:
            selected = parse_class_names_json(model.selected_class_names) or stored_names
            return jsonify({
                'code': 0,
                'msg': 'success',
                'data': {
                    'class_names': stored_names,
                    'classNames': stored_names,
                    'selected_class_names': selected,
                    'selectedClassNames': selected,
                }
            })

        if _model_file_suffix(model.model_path) == '.om':
            return jsonify({'code': 404, 'msg': 'OM 无法自动提取类别，请按训练索引顺序登记标签'}), 404
        if _model_file_suffix(model.model_path) == '.bin':
            return jsonify({'code': 404, 'msg': 'Sunrise 5 .bin 为编译后模型，无法自动提取类别，请提供类别文件'}), 404

        candidate_paths = list(_iter_model_storage_paths(model))
        if not candidate_paths:
            return jsonify({'code': 404, 'msg': '该模型没有可解析的模型文件'}), 404

        class_names = []
        last_error = '无法解析模型文件路径'
        for model_path in candidate_paths:
            bucket_name, object_key = resolve_minio_bucket_key(model_path)
            if not bucket_name or not object_key:
                last_error = f'无法解析模型文件路径: {model_path}'
                continue

            ext = os.path.splitext(object_key)[1] or '.pt'
            temp_fd, temp_path = tempfile.mkstemp(suffix=ext)
            os.close(temp_fd)
            try:
                success, error_msg = ModelService.download_from_minio(bucket_name, object_key, temp_path)
                if not success:
                    last_error = error_msg or '下载模型文件失败'
                    continue
                class_names = extract_class_names_from_model(temp_path)
                if class_names:
                    break
            finally:
                if temp_path and os.path.exists(temp_path):
                    try:
                        os.remove(temp_path)
                    except OSError:
                        pass
                temp_path = None

        if not class_names:
            return jsonify({'code': 404, 'msg': last_error or '未能从模型文件中提取检测类别'}), 404

        selected = parse_class_names_json(model.selected_class_names) or class_names
        model.class_names = dump_class_names_json(class_names)
        if not model.selected_class_names:
            model.selected_class_names = dump_class_names_json(class_names)
        db.session.commit()

        return jsonify({
            'code': 0,
            'msg': 'success',
            'data': {
                'class_names': class_names,
                'classNames': class_names,
                'selected_class_names': selected if selected else class_names,
                'selectedClassNames': selected if selected else class_names,
            }
        })
    except Exception as e:
        logger.error(f"获取模型标签失败: {str(e)}", exc_info=True)
        return jsonify({'code': 500, 'msg': f'服务器内部错误: {str(e)}'}), 500
    finally:
        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                pass


# 根据模型id 获取模型信息
@model_bp.route('/<int:model_id>', methods=['GET'])
def get_model(model_id):
    try:
        model = Model.query.get_or_404(model_id)
        model_name = model.name
        return jsonify({
            'code': 0,
            'msg': '获取模型成功:'+model_name,
            'data': {
                'id': model.id,
                'name': model_name,
                'version': model.version,
                'status': getattr(model, 'status', 0) or 0,
                'model_path': model.model_path,
                'onnx_model_path': model.onnx_model_path,
                'torchscript_model_path': model.torchscript_model_path,
                'tensorrt_model_path': model.tensorrt_model_path,
                'openvino_model_path': model.openvino_model_path,
                'rknn_model_path': model.rknn_model_path,
                'runtime_artifacts': registered_artifacts([model.id]).get(model.id, {}),
                **_serialize_model_class_fields(model),
                **_serialize_model_provenance(model),
            },
            'has_update': False
        })
    except Exception as e:
        logger.error(f"获取模型失败: {str(e)}", exc_info=True)
        return jsonify({
            'code': 500,
            'msg': f'服务器内部错误: {str(e)}'
        }), 500


@model_bp.route('/<int:model_id>/sync-to-cluster', methods=['POST'])
def sync_model_to_cluster(model_id):
    """将模型权重预同步至集群 CephFS（AI_MODELS_DIR/{model_id}/）。"""
    try:
        model = Model.query.get(model_id)
        if not model:
            return jsonify({'code': 404, 'msg': f'模型 {model_id} 不存在'}), 404

        from model_resolver import (
            is_cluster_synced,
            model_record_from_orm,
            resolve_cluster_model_path,
            sync_model_weights_to_cluster,
        )

        def _minio_download(bucket: str, key: str, dest: str):
            return ModelService.download_from_minio(bucket, key, dest)

        record = model_record_from_orm(model)
        if is_cluster_synced(model_id):
            path = resolve_cluster_model_path(model_id)
            return jsonify({
                'code': 0,
                'msg': '模型已在集群缓存',
                'data': {'model_id': model_id, 'cluster_path': path, 'synced': True},
            })

        ok, msg, path = sync_model_weights_to_cluster(
            model_id, record, download_fn=_minio_download,
        )
        if not ok:
            return jsonify({'code': 500, 'msg': msg}), 500
        return jsonify({
            'code': 0,
            'msg': msg,
            'data': {'model_id': model_id, 'cluster_path': path, 'synced': True},
        })
    except Exception as e:
        logger.error('集群模型同步失败 model_id=%s: %s', model_id, e, exc_info=True)
        return jsonify({'code': 500, 'msg': f'同步失败: {e}'}), 500


@model_bp.route('/sync-to-cluster/batch', methods=['POST'])
def sync_models_to_cluster_batch():
    """批量预同步模型至集群共享存储。"""
    try:
        data = request.get_json(silent=True) or {}
        raw_ids = data.get('model_ids') or data.get('modelIds') or []
        if not raw_ids:
            return jsonify({'code': 400, 'msg': '请提供 model_ids'}), 400

        from model_resolver import ensure_models_on_cluster, model_record_from_orm

        def _fetch(mid: int):
            m = Model.query.get(mid)
            return model_record_from_orm(m) if m else None

        def _minio_download(bucket: str, key: str, dest: str):
            return ModelService.download_from_minio(bucket, key, dest)

        ok, errors = ensure_models_on_cluster(raw_ids, _fetch, download_fn=_minio_download)
        if not ok:
            return jsonify({'code': 500, 'msg': '; '.join(errors), 'data': {'errors': errors}}), 500
        return jsonify({'code': 0, 'msg': '全部模型已同步', 'data': {'model_ids': raw_ids}})
    except Exception as e:
        logger.error('批量集群模型同步失败: %s', e, exc_info=True)
        return jsonify({'code': 500, 'msg': f'同步失败: {e}'}), 500


# 在模型推理时进行模型下载
@model_bp.route('/download_model_forVideo', methods=['POST'])
def download_model_forVideo():
    try:
        data = request.get_json()
        bucket_name = data.get('bucket_name')
        object_key = data.get('object_key')
        destination_path = data.get('destination_path')
        # ① 参数校验（逻辑修正）
        if not bucket_name or not object_key or not destination_path:
            logger.warning("缺少必要参数")
            return jsonify({
                'code': 400,
                'msg': '请传递必要的参数'
            }), 400
        # ② 执行下载
        success, error_msg = ModelService.download_from_minio(
            bucket_name, object_key, destination_path
        )
        if not success:
            raise Exception(f"从MinIO下载文件失败: {bucket_name}/{object_key}. {error_msg or ''}")
        # ③ 正确返回成功状态
        return jsonify({
            'code': 0,
            'msg': f'模型下载成功，请在 {destination_path} 查看'
        }), 200
    except Exception as e:
        logger.error(f"在模型推理时进行模型下载失败: {str(e)}", exc_info=True)
        return jsonify({
            'code': 500,
            'msg': f'服务器内部错误: {str(e)}'
        }), 500
