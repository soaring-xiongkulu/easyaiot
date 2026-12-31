"""Discover and invoke an installed model converter without importing vendor SDKs."""

import http.client
import json
from ast import literal_eval
import os
from pathlib import Path
import socket
import stat
import subprocess
from urllib.parse import urlencode


# Keys are also the persistent export formats and VIDEO runtime targets.
TARGETS = {
    "onnx": ("通用 ONNX", ".onnx"),
    "openvino": ("Intel OpenVINO", ".zip"),
    "rk3568": ("瑞芯微 RK3568", ".rknn"),
    "rk3576": ("瑞芯微 RK3576", ".rknn"),
    "rk3588": ("瑞芯微 RK3588", ".rknn"),
    "bm1684": ("算能 BM1684", ".bmodel"),
    "bm1688": ("算能 BM1688", ".bmodel"),
    "ascend310b": ("昇腾 310B", ".om"),
    "ascend310p": ("昇腾 310P", ".om"),
    "ascend300v": ("昇腾 300V", ".om"),
    "ascend300iduo": ("昇腾 300I DUO", ".om"),
    "hi3519dv500": ("海思 Hi3519DV500", ".om"),
    "hi3516dv500": ("海思 Hi3516DV500", ".om"),
    "sunrise5": ("地瓜 RDK X5", ".bin"),
    "nvidia": ("NVIDIA TensorRT", ".engine"),
}
HARDWARE_TARGETS = tuple(target for target in TARGETS if target not in ("onnx", "openvino"))
CALIBRATED_TARGETS = ("rk3568", "rk3576", "rk3588", "hi3519dv500", "hi3516dv500", "sunrise5")
WORKSPACE_DEFAULT = Path(__file__).resolve().parents[2] / "data" / "model-conversion"
MODULE_DEFAULT = "/opt/easyaiot/model-converters"
LOCAL_BUILD = Path(__file__).resolve().parents[3] / "MODEL-CONVERTER" / "build"
MAX_CALIBRATION_BYTES = 64 * 1024**2


class ConverterError(RuntimeError):
    pass


def workspace():
    return Path(os.getenv("MODEL_CONVERTER_WORKSPACE", str(WORKSPACE_DEFAULT))).resolve()


def converter_address(target):
    root = workspace()
    socket_path = root / f"{target}.sock"
    if socket_path.exists() and stat.S_ISSOCK(socket_path.stat().st_mode):
        return socket_path
    configured = os.getenv("MODEL_CONVERTER_ROOT")
    roots = (Path(configured),) if configured else (Path(MODULE_DEFAULT), LOCAL_BUILD)
    for module_root in roots:
        module = module_root / target / "CONVERTER"
        if module.is_file() and os.access(module, os.X_OK):
            return module.resolve()
    return None


class UnixConnection(http.client.HTTPConnection):
    def __init__(self, path, timeout):
        super().__init__("localhost", timeout=timeout)
        self.path = path

    def connect(self):
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.settimeout(self.timeout)
        self.sock.connect(str(self.path))


def call_converter(target, job=None):
    address = converter_address(target)
    if address is None:
        raise ConverterError(f"尚未安装 {TARGETS[target][0]} 转换模块")
    timeout = 52 * 60 if job else 15
    try:
        if address.suffix == ".sock":
            connection = UnixConnection(address, timeout)
            try:
                route = "/convert?" + urlencode({"job": job.name}) if job else "/probe"
                connection.request("POST" if job else "GET", route)
                response = connection.getresponse()
                result = json.loads(response.read(32768))
                if response.status != 200:
                    raise ConverterError(result.get("error") or f"转换模块返回 {response.status}")
            finally:
                connection.close()
        else:
            env = {key: os.environ[key] for key in ("PATH", "HOME", "LANG", "LC_ALL", "TMPDIR")
                   if key in os.environ}
            args = [str(address), "convert", str(workspace()), job.name] if job else [str(address), "probe"]
            reply = subprocess.run(args, capture_output=True, text=True, timeout=timeout, env=env)
            if reply.returncode:
                raise ConverterError(reply.stderr.strip()[-3000:] or f"模块退出码 {reply.returncode}")
            result = json.loads(reply.stdout)
    except (OSError, subprocess.SubprocessError, ValueError, http.client.HTTPException) as error:
        raise ConverterError(f"{TARGETS[target][0]} 模块调用失败: {error}") from error
    if result.get("target") != target:
        raise ConverterError("转换模块与所选目标不匹配")
    return result.get("detail", "")


def requires_calibration(target):
    return target in CALIBRATED_TARGETS


def target_capability(target, *, probe=False):
    label, extension = TARGETS[target]
    installed = target == "onnx" or converter_address(target) is not None
    capability = {
        "target": target, "label": label, "extension": extension,
        "installed": installed, "requires_calibration": requires_calibration(target),
        "precision": {"rk3568": "INT8", "rk3576": "INT8", "rk3588": "INT8", "bm1684": "FP32", "bm1688": "FP32",
                      "ascend310b": "FP32 输出", "ascend310p": "FP32 输出", "ascend300v": "FP32 输出", "ascend300iduo": "FP32 输出",
                      "hi3519dv500": "INT8", "hi3516dv500": "INT8", "sunrise5": "INT8",
                      "nvidia": "FP16", "openvino": "FP32"}.get(target),
    }
    if target == "onnx":
        capability["ready"] = True
    elif probe:
        try:
            capability.update(ready=True, detail=call_converter(target))
        except ConverterError as error:
            capability.update(ready=False, message=str(error))
    return capability


def save_calibration(files, job):
    from PIL import Image, UnidentifiedImageError

    if not 1 <= len(files) <= 100:
        raise ValueError("INT8 量化需要上传 1 至 100 张 JPEG 或 PNG 校准图片")
    calibration = job / "calibration"
    calibration.mkdir()
    total = 0
    for index, image in enumerate(files):
        try:
            with Image.open(image.stream) as decoded:
                if decoded.format not in ("JPEG", "PNG") or decoded.width * decoded.height > 20_000_000:
                    raise ValueError("校准图片须为 JPEG 或 PNG，且不超过 2000 万像素")
                suffix = ".jpg" if decoded.format == "JPEG" else ".png"
                decoded.verify()
        except (OSError, UnidentifiedImageError, Image.DecompressionBombError) as error:
            raise ValueError("校准图片无效，请上传有效的 JPEG 或 PNG") from error
        image.stream.seek(0, os.SEEK_END)
        total += image.stream.tell()
        if total > MAX_CALIBRATION_BYTES:
            raise ValueError("校准图片总大小不得超过 64 MB")
        image.stream.seek(0)
        image.save(calibration / f"{index:03d}{suffix}")


def read_onnx(source):
    import onnx
    from google.protobuf.message import Message

    model = onnx.load(source, load_external_data=False)
    def check_embedded(message):
        if isinstance(message, onnx.TensorProto) and message.external_data:
            raise ValueError("请上传权重内嵌的单文件 ONNX")
        for field, child in message.ListFields():
            if field.message_type:
                if isinstance(child, Message):
                    check_embedded(child)
                else:
                    for entry in child:
                        check_embedded(entry)

    check_embedded(model)
    return model


def onnx_classes(model):
    for field in model.metadata_props:
        if field.key == "names":
            try:
                values = literal_eval(field.value)
                if isinstance(values, dict):
                    values = [values[key] for key in sorted(values, key=int)]
                if isinstance(values, (list, tuple)) and all(isinstance(value, str) for value in values):
                    return list(values)
            except (SyntaxError, ValueError):
                pass
    return []


def hardware_contract(model, target, classes):
    """Validate the static YOLO contract used by the chip-specific runtimes."""
    import onnx

    if len(model.graph.input) != 1 or len(model.graph.output) != 1:
        raise ValueError("硬件导出需要一个输入和一个输出的 YOLO 检测模型")
    tensor = model.graph.input[0]
    dims = [dim.dim_value for dim in tensor.type.tensor_type.shape.dim]
    if len(dims) != 4 or dims[:2] != [1, 3] or tensor.type.tensor_type.elem_type != onnx.TensorProto.FLOAT:
        raise ValueError("硬件导出需要静态 [1,3,H,W] FP32 图像输入")
    height, width = dims[2:]
    if any(dim < 32 or dim > 4096 or dim % 32 for dim in (height, width)):
        raise ValueError("输入宽高须为 32 的倍数，最大 4096")
    if target == "sunrise5" and height != width:
        raise ValueError("地瓜 RDK X5 需要静态方形输入（宽高相等）")
    if not classes:
        raise ValueError("硬件导出需要登记按训练索引排序的完整类别")
    if target == "sunrise5" and len(classes) > 4096:
        raise ValueError("地瓜 RDK X5 最多支持 4096 个类别")
    channels = len(classes) + 4
    output = model.graph.output[0].type.tensor_type
    shape = [dim.dim_value for dim in output.shape.dim]
    if output.elem_type != onnx.TensorProto.FLOAT or len(shape) != 3 or shape[0] != 1 or not (
        (shape[1] == channels and shape[2] > channels) or
        (shape[2] == channels and shape[1] > channels)
    ):
        raise ValueError(f"{target} 需要静态且未融合 NMS 的 YOLO 检测输出，通道数应为 {channels}")
    return {"input_name": tensor.name, "height": height, "width": width}


def registered_artifacts(model_ids):
    from sqlalchemy import func
    from db_models import ExportRecord, db

    if not model_ids:
        return {}
    latest = db.session.query(func.max(ExportRecord.id).label("id")).filter(
        ExportRecord.model_id.in_(model_ids), ExportRecord.format.in_(HARDWARE_TARGETS),
        ExportRecord.status == "COMPLETED", ExportRecord.minio_path.isnot(None),
    ).group_by(ExportRecord.model_id, ExportRecord.format).subquery()
    result = {}
    for record in ExportRecord.query.join(latest, ExportRecord.id == latest.c.id):
        result.setdefault(record.model_id, {})[record.format] = record.minio_path
    return result
