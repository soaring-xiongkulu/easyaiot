"""Model export jobs and their registered artifacts."""

import json
import logging
import shutil
import tempfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from threading import BoundedSemaphore
from urllib.parse import urlparse, parse_qs
from uuid import uuid4

from flask import Blueprint, current_app, jsonify, request, send_file, url_for
import pytz
from werkzeug.exceptions import HTTPException

from app.services import model_conversion_service as conversion
from app.services.minio_service import ModelService
from app.utils.model_class_utils import dump_class_names_json, parse_class_names_json
from db_models import ExportRecord, Model, TrainTask, db


export_bp = Blueprint("export", __name__)
logger = logging.getLogger(__name__)
executor = ThreadPoolExecutor(max_workers=4)
queue_slots = BoundedSemaphore(16)
EXPORT_BUCKET = "export-bucket"
BEIJING = pytz.timezone("Asia/Shanghai")
EXPORT_STATUS = {"PENDING": "等待中", "PROCESSING": "处理中", "COMPLETED": "已完成", "FAILED": "失败"}
GENERIC_FIELDS = {"onnx": "onnx_model_path", "openvino": "openvino_model_path"}


def failure(message, status):
    return jsonify({"code": status, "msg": message}), status


def parse_minio_url(url):
    # Also used by legacy callers handling full MinIO download URLs.
    parsed = urlparse(url)
    parts = parsed.path.split("/")
    if len(parts) >= 5 and parts[3] == "buckets":
        return parts[4], parse_qs(parsed.query).get("prefix", [None])[0]
    return None, None


def _source(model):
    def object_ref(path):
        if not path:
            return None
        bucket, key = parse_minio_url(path)
        if not bucket:
            bucket, key = EXPORT_BUCKET if path.startswith("exports/") else "models", path
            for prefix in ("models/", "plate-models/", "export-bucket/"):
                if path.startswith(prefix):
                    bucket, key = prefix[:-1], path[len(prefix):]
                    break
        suffix = Path(key or "").suffix.lower()
        if suffix in (".pt", ".onnx"):
            return bucket, key, suffix[1:]
        return None

    source = object_ref(model.model_path)
    if source:
        return source
    source = object_ref(model.onnx_model_path)
    if source:
        return source
    if not model.model_path:
        latest = TrainTask.query.filter(
            TrainTask.model_id == model.id, TrainTask.minio_model_path.isnot(None),
            TrainTask.minio_model_path != "",
        ).order_by(TrainTask.end_time.desc().nullslast(), TrainTask.start_time.desc()).first()
        if latest:
            return object_ref(latest.minio_model_path)
    return None


def _serialize(record):
    target = record.format
    created_at = record.created_at
    if created_at and not created_at.tzinfo:
        created_at = BEIJING.localize(created_at)
    return {
        "id": record.id, "export_id": record.id, "task_id": str(record.id),
        "model_id": record.model_id, "model_name": record.model_name, "format": target,
        "runtime_target": target if target in conversion.HARDWARE_TARGETS else None,
        "status": record.status, "status_text": EXPORT_STATUS.get(record.status, "未知状态"),
        "progress": {"PENDING": 0, "PROCESSING": 30, "COMPLETED": 100}.get(record.status, 0),
        "created_at": created_at.isoformat() if created_at else None,
        "minio_path": record.minio_path, "message": record.message, "error": record.message,
        "download_url": url_for("export.download_export", export_id=record.id)
        if record.status == "COMPLETED" else None,
    }


@export_bp.get("/targets")
def get_export_targets():
    target = request.args.get("target")
    if target:
        if target not in conversion.TARGETS:
            return failure("不支持的转换目标", 400)
        return jsonify({"code": 0, "data": conversion.target_capability(target, probe=True)})
    return jsonify({"code": 0, "data": [conversion.target_capability(key) for key in conversion.TARGETS]})


@export_bp.post("/<int:model_id>/export/<target>")
def api_export_model(model_id, target):
    if target not in conversion.TARGETS:
        return failure("不支持的导出目标", 400)
    model = db.session.get(Model, model_id)
    if not model:
        return failure("模型不存在", 404)
    source = _source(model)
    if not source:
        return failure("找不到可用于转换的 PT 或 ONNX 源模型", 400)
    if request.content_length and request.content_length > conversion.MAX_CALIBRATION_BYTES + 1024**2:
        return failure("校准图片总大小不得超过 64 MB", 413)
    if target != "onnx" and conversion.converter_address(target) is None:
        return failure(f"尚未安装 {conversion.TARGETS[target][0]} 转换模块", 503)
    if not queue_slots.acquire(blocking=False):
        return failure("导出队列已满，请稍后再试", 429)

    job = None
    queued = False
    record = None
    try:
        root = conversion.workspace()
        root.mkdir(parents=True, exist_ok=True)
        job = Path(tempfile.mkdtemp(prefix="job-", dir=root))
        if conversion.requires_calibration(target):
            conversion.save_calibration(request.files.getlist("calibration"), job)
        record = ExportRecord(
            model_id=model_id, model_name=model.name, format=target, status="PENDING",
            created_at=datetime.now(BEIJING).replace(tzinfo=None),
        )
        db.session.add(record)
        db.session.commit()
        data = _serialize(record)
        data["status_url"] = url_for("export.get_export_status", export_id=record.id)
        executor.submit(_process_export, current_app._get_current_object(), record.id, source, job)
        queued = True
        return jsonify({"code": 0, "msg": "导出任务已提交", "data": data}), 202
    except ValueError as error:
        return failure(str(error), 400)
    except Exception:
        logger.exception("Unable to submit model export")
        db.session.rollback()
        if record and record.id:
            db.session.delete(record)
            db.session.commit()
        return failure("无法提交模型导出任务", 500)
    finally:
        if not queued:
            if job:
                shutil.rmtree(job, ignore_errors=True)
            queue_slots.release()


def _export_onnx(path, destination, target):
    from ultralytics import YOLO

    model = YOLO(path)
    if target in conversion.HARDWARE_TARGETS and model.task != "detect":
        raise ValueError("芯片转换支持 YOLO 目标检测模型")
    exported = model.export(format="onnx", imgsz=640, batch=1,
                            opset=11 if target == "sunrise5" else 12, device="cpu",
                            dynamic=False, simplify=False, nms=False, end2end=False)
    Path(exported).replace(destination)
    return [model.names[index] for index in sorted(model.names)]


def _process_export(app, export_id, model_source, job):
    key = None
    try:
        with app.app_context():
            record = db.session.get(ExportRecord, export_id)
            if record is None:
                return
            try:
                target = record.format
                model = record.model
                record.status = "PROCESSING"
                db.session.commit()

                if target != "onnx":
                    conversion.call_converter(target)
                bucket, object_name, source_format = model_source
                source = job / f"source.{source_format}"
                ok, message = ModelService.download_from_minio(bucket, object_name, str(source))
                if not ok:
                    raise RuntimeError(message or "模型下载失败")

                classes = parse_class_names_json(model.class_names)
                if source_format == "pt" and target != "openvino":
                    source_classes = _export_onnx(source, job / "source.onnx", target)
                    classes = classes or source_classes
                    source_format = "onnx"
                    source = job / "source.onnx"
                graph = conversion.read_onnx(source) if source_format == "onnx" else None
                if graph is not None and not classes:
                    classes = conversion.onnx_classes(graph)
                if target != "onnx":
                    metadata = {"target": target, "source_format": source_format}
                    if target in conversion.HARDWARE_TARGETS:
                        metadata.update(conversion.hardware_contract(graph, target, classes))
                    (job / "job.json").write_text(json.dumps(metadata), encoding="utf-8")
                    conversion.call_converter(target, job)

                filename = "model_openvino_model" if target == "openvino" else f"model{conversion.TARGETS[target][1]}"
                artifact = job / filename
                candidate = f"exports/model_{model.id}/{target}/{export_id}-{uuid4().hex}/{filename}"
                if target == "openvino":
                    if not (artifact / "model.xml").is_file() or not (artifact / "model.bin").is_file():
                        raise RuntimeError("OpenVINO 转换产物缺少 XML 或 BIN 文件")
                    key = candidate + "/"
                    ok, message = ModelService.upload_directory_to_minio(EXPORT_BUCKET, key, str(artifact))
                else:
                    if artifact.is_symlink() or not artifact.is_file() or artifact.stat().st_size == 0:
                        raise RuntimeError("模型转换未生成有效产物")
                    key = candidate
                    ok, message = ModelService.upload_to_minio(EXPORT_BUCKET, key, str(artifact))
                if not ok:
                    raise RuntimeError(message or "模型上传失败")

                record.minio_path = key
                record.status = "COMPLETED"
                if target in GENERIC_FIELDS:
                    setattr(model, GENERIC_FIELDS[target], key)
                if classes and not parse_class_names_json(model.class_names):
                    model.class_names = dump_class_names_json(classes)
                db.session.commit()
            except Exception as error:
                logger.exception("Model export %s failed", export_id)
                db.session.rollback()
                record = db.session.get(ExportRecord, export_id)
                if record:
                    record.status = "FAILED"
                    record.message = str(error)[-3000:]
                    db.session.commit()
                if key:
                    ModelService.delete_from_minio(EXPORT_BUCKET, key)
    finally:
        shutil.rmtree(job, ignore_errors=True)
        queue_slots.release()


@export_bp.get("/status/<int:export_id>")
def get_export_status(export_id):
    record = db.session.get(ExportRecord, export_id)
    if not record:
        return failure("导出记录不存在", 404)
    return jsonify({"code": 0, "data": _serialize(record)})


@export_bp.get("/list")
def get_export_list():
    query = ExportRecord.query
    for field in ("model_id", "format", "status"):
        value = request.args.get(field, type=int if field == "model_id" else str)
        if value:
            query = query.filter_by(**{field: value})
    search = request.args.get("search")
    if search:
        query = query.filter(ExportRecord.model_name.contains(search, autoescape=True))
    page = query.order_by(ExportRecord.id.desc()).paginate(
        page=request.args.get("page", 1, type=int),
        per_page=request.args.get("per_page", 10, type=int), max_per_page=100, error_out=False,
    )
    return jsonify({"code": 0, "data": {
        "items": [_serialize(record) for record in page.items],
        "total": page.total, "page": page.page, "per_page": page.per_page, "pages": page.pages,
    }})


def _unregister_generic_artifact(record):
    field = GENERIC_FIELDS.get(record.format)
    key = record.minio_path
    if field and key and getattr(record.model, field) == key:
        replacement = ExportRecord.query.filter(
            ExportRecord.model_id == record.model_id, ExportRecord.format == record.format,
            ExportRecord.status == "COMPLETED", ExportRecord.id != record.id,
            ExportRecord.minio_path.isnot(None),
        ).order_by(ExportRecord.id.desc()).first()
        setattr(record.model, field, replacement.minio_path if replacement else None)


@export_bp.delete("/delete/<int:export_id>")
def delete_export_record(export_id):
    record = db.session.get(ExportRecord, export_id)
    if not record:
        return failure("导出记录不存在", 404)
    if record.status in ("PENDING", "PROCESSING"):
        return failure("任务正在执行，请等待结束后删除", 409)
    key = record.minio_path
    _unregister_generic_artifact(record)
    db.session.delete(record)
    db.session.commit()
    if key and not ExportRecord.query.filter_by(minio_path=key).first():
        ModelService.delete_from_minio(EXPORT_BUCKET, key)
    return jsonify({"code": 0, "msg": "导出记录已删除"})


@export_bp.get("/download/<int:export_id>")
def download_export(export_id):
    record = db.session.get(ExportRecord, export_id)
    if not record:
        return failure("导出文件不存在", 404)
    if record.status != "COMPLETED":
        return failure("导出未完成", 400)
    if not record.minio_path:
        return failure("导出文件不存在", 404)
    directory = tempfile.TemporaryDirectory()
    try:
        name = Path(record.minio_path).name
        if record.format == "openvino":
            if not name.endswith(".zip"):
                name += ".zip"
            local = Path(directory.name) / name
            ok, error = ModelService.download_directory_from_minio(EXPORT_BUCKET, record.minio_path, str(local))
        else:
            local = Path(directory.name) / name
            ok, error = ModelService.download_from_minio(EXPORT_BUCKET, record.minio_path, str(local))
        if not ok:
            directory.cleanup()
            if error and "不存在" in error:
                _unregister_generic_artifact(record)
                record.status = "FAILED"
                record.message = error
                db.session.commit()
                return failure(error, 404)
            return failure(error or "文件下载失败", 500)
        response = send_file(local, as_attachment=True, download_name=name)
        # Flask must close the file before removing the temporary directory.
        response.direct_passthrough = False
        response.call_on_close(directory.cleanup)
        return response
    except HTTPException:
        directory.cleanup()
        raise
    except Exception:
        directory.cleanup()
        logger.exception("Unable to download export %s", export_id)
        return failure("文件下载失败", 500)
