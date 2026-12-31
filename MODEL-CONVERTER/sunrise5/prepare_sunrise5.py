"""Prepare a standard YOLO ONNX graph, calibration data and config for RDK X5.

The X5 runtime expects six NHWC heads in the order
``cls_s8, box_s8, cls_s16, box_s16, cls_s32, box_s32``.  The class heads are
raw pre-sigmoid logits and the box heads are 64-channel DFL logits.  Calibration
files are raw RGB float32 NCHW tensors saved as ``*.rgbchw`` without a NumPy
header and without /255 normalization.
"""

import argparse
import ast
from pathlib import Path

import numpy as np
import onnx
from onnx import TensorProto, helper, numpy_helper


EXPECTED_STRIDES = (8, 16, 32)
DFL_CHANNELS = 64
CALIBRATION_PAD = 114


def _dims(value_info):
    tensor = value_info.type.tensor_type
    if not tensor.HasField("shape"):
        raise ValueError(f"张量 {value_info.name} 缺少静态形状")
    dims = []
    for dim in tensor.shape.dim:
        if not dim.HasField("dim_value") or dim.dim_value <= 0:
            raise ValueError(f"张量 {value_info.name} 需要静态输入输出维度")
        dims.append(dim.dim_value)
    return dims


def _set_shape(value_info, shape):
    tensor = value_info.type.tensor_type
    tensor.elem_type = TensorProto.FLOAT
    tensor.ClearField("shape")
    for value in shape:
        tensor.shape.dim.add().dim_value = int(value)


def _metadata_classes(model):
    for field in model.metadata_props:
        if field.key != "names":
            continue
        try:
            values = ast.literal_eval(field.value)
        except (SyntaxError, ValueError):
            continue
        if isinstance(values, dict):
            try:
                values = [values[key] for key in sorted(values, key=int)]
            except (KeyError, TypeError, ValueError):
                continue
        if isinstance(values, (list, tuple)) and values and all(isinstance(item, str) for item in values):
            return len(values)
    return None


def _head_match(node):
    """Return (kind, branch) for the final Conv of a YOLO Detect branch."""
    if node.op_type != "Conv" or len(node.input) < 2 or len(node.output) != 1:
        return None
    for value in (node.input[1], node.name, node.output[0]):
        if not value:
            continue
        tokens = value.replace("/", ".").split(".")
        for index, token in enumerate(tokens):
            if (token in ("cv2", "cv3") and index + 4 == len(tokens)
                    and tokens[index + 1].isdigit() and tokens[index + 2] == "2"
                    and tokens[index + 3] == "weight"):
                return ("box" if token == "cv2" else "cls"), int(tokens[index + 1])
            if (token in ("cv2", "cv3") and index + 4 < len(tokens)
                    and tokens[index + 1].isdigit()
                    and tokens[index + 2] == token and tokens[index + 3] == tokens[index + 1]
                    and tokens[index + 4] == "2"):
                return ("box" if token == "cv2" else "cls"), int(tokens[index + 1])
    return None


def _inspect_model(model):
    if len(model.graph.input) != 1 or len(model.graph.output) != 1:
        raise ValueError("Sunrise 5 转换需要单输入、单输出的标准 YOLO 检测 ONNX")
    if any(node.domain for node in model.graph.node):
        raise ValueError("Sunrise 5 转换仅支持标准 ONNX 算子，不支持自定义算子域")
    if model.functions or model.training_info:
        raise ValueError("Sunrise 5 转换需要静态推理图，不支持函数或训练信息")

    tensor = model.graph.input[0]
    if tensor.type.tensor_type.elem_type != TensorProto.FLOAT:
        raise ValueError("Sunrise 5 需要 FP32 输入")
    dims = _dims(tensor)
    if len(dims) != 4 or dims[:2] != [1, 3] or dims[2] != dims[3]:
        raise ValueError("Sunrise 5 需要静态 [1,3,side,side] 方形图像输入")
    side = dims[2]
    if side < 32 or side > 4096 or side % 32:
        raise ValueError("Sunrise 5 输入边长须为 32 的倍数，范围 32 至 4096")

    output = model.graph.output[0]
    if output.type.tensor_type.elem_type != TensorProto.FLOAT:
        raise ValueError("Sunrise 5 需要 FP32 YOLO 检测输出")
    shape = _dims(output)
    if len(shape) != 3 or shape[0] != 1:
        raise ValueError("Sunrise 5 需要静态 [1,4+C,N] 或 [1,N,4+C] 的 YOLO 检测输出")
    first, second = shape[1], shape[2]
    if first == second:
        raise ValueError("无法识别 YOLO 检测输出通道布局")
    metadata_classes = _metadata_classes(model)
    if metadata_classes is not None:
        expected = metadata_classes + 4
        if first == expected and second != expected:
            classes = metadata_classes
        elif second == expected and first != expected:
            classes = metadata_classes
        else:
            raise ValueError(
                f"ONNX 输出形状 {shape} 与元数据登记的 {metadata_classes} 个类别不一致")
    else:
        channels = min(first, second)
        classes = channels - 4
    if classes < 1:
        raise ValueError("YOLO 检测输出通道数不足以包含类别")
    return tensor.name, side, classes


def _find_heads(model, side, classes):
    inferred = onnx.shape_inference.infer_shapes(model)
    shapes = {}
    for value in [*inferred.graph.input, *inferred.graph.value_info, *inferred.graph.output]:
        try:
            shapes[value.name] = _dims(value)
        except ValueError:
            pass
    found = {}
    for index, node in enumerate(model.graph.node):
        match = _head_match(node)
        if match is None:
            continue
        shape = shapes.get(node.output[0])
        if shape is None or len(shape) != 4 or shape[0] != 1:
            continue
        found[match] = (index, node.output[0], shape)
    missing = [(kind, branch) for branch in range(3) for kind in ("box", "cls")
               if (kind, branch) not in found]
    if missing:
        raise ValueError(
            "未找到完整的 YOLOv8/YOLO11 三尺度检测头（需要 3 个 cv2 DFL 分支和 3 个 cv3 分类分支）")
    heads = {}
    for branch in range(3):
        _, box_output, box_shape = found[("box", branch)]
        _, cls_output, cls_shape = found[("cls", branch)]
        if box_shape[1] != DFL_CHANNELS:
            raise ValueError(
                f"Sunrise 5 运行时仅支持 64 通道 DFL 回归头，检测到 {box_shape[1]} 通道")
        if cls_shape[1] != classes:
            raise ValueError(
                f"分类头通道数 {cls_shape[1]} 与模型类别数 {classes} 不一致")
        if box_shape[2:] != cls_shape[2:]:
            raise ValueError("同一尺度的回归头与分类头空间尺寸不一致")
        height, width = cls_shape[2], cls_shape[3]
        if height != width or side % height:
            raise ValueError("YOLO 检测头空间尺寸无法整除输入边长")
        stride = side // height
        if stride not in EXPECTED_STRIDES or stride in heads:
            raise ValueError(f"不支持的 YOLO 检测头步长 {stride}（需要 8/16/32）")
        if side // stride != height:
            raise ValueError("YOLO 检测头网格尺寸与步长不一致")
        heads[stride] = {"box": box_output, "cls": cls_output}
    if sorted(heads) != list(EXPECTED_STRIDES):
        raise ValueError("YOLO 检测头需要 8/16/32 三个步长")
    return heads


def lower_to_opset11(model):
    """Lower audited opset 17-20 standard graphs to opset 11.

    Adapted from D-Robotics rdk_model_zoo's Apache-2.0 licensed
    ``prepare_x5_onnx.py`` lowering rules.
    """
    domains = list(model.opset_import)
    if len(domains) != 1:
        raise ValueError("需要单一标准 ONNX 算子域")
    domain = domains[0]
    if domain.domain or domain.version not in (17, 18, 19, 20) or model.functions or model.training_info:
        raise ValueError("只能降级静态标准构图 opset 17/18/19/20")
    graph = model.graph
    inferred = onnx.shape_inference.infer_shapes(model).graph
    ranks = {value.name: len(value.type.tensor_type.shape.dim)
             for value in [*inferred.input, *inferred.value_info, *inferred.output]}
    tensors = {tensor.name: tensor for tensor in graph.initializer}
    for node in graph.node:
        attributes = {attribute.name: attribute for attribute in node.attribute}
        if node.op_type == "Constant" and "value" in attributes:
            tensors[node.output[0]] = attributes["value"].t

    def vector(name):
        if name not in tensors or name in {value.name for value in graph.input}:
            raise ValueError(f"需要常量参数: {name}")
        array = numpy_helper.to_array(tensors[name])
        if array.ndim != 1 or array.dtype != np.int64:
            raise ValueError("需要 int64 向量常量")
        return array.tolist()

    nodes = []
    for index, node in enumerate(graph.node):
        op = node.op_type
        if node.domain:
            raise ValueError(f"不支持自定义算子 {op}")
        attrs = {attribute.name: attribute for attribute in node.attribute}
        if op in ("Reshape", "BatchNormalization"):
            key = "allowzero" if op == "Reshape" else "training_mode"
            if key in attrs:
                if attrs[key].i:
                    raise ValueError(f"不支持 {key}")
                node.attribute.remove(attrs[key])
        elif op == "LayerNormalization":
            if (len(node.input) != 3 or len(node.output) != 1 or not all(node.input)
                    or ("stash_type" in attrs and attrs["stash_type"].i != TensorProto.FLOAT)):
                raise ValueError("LayerNormalization 需要带偏置的单输出 float 形式")
            x, scale, bias = node.input
            rank = ranks[x]
            axis = attrs["axis"].i if "axis" in attrs else -1
            if not -rank <= axis < rank:
                raise ValueError("LayerNormalization axis 无效")
            axes = list(range(axis % rank, rank))
            epsilon = attrs["epsilon"].f if "epsilon" in attrs else 1e-5
            prefix = f"oe11_ln_{index}_"
            graph.initializer.append(
                numpy_helper.from_array(np.array(epsilon, np.float32), prefix + "eps"))
            for operation, inputs, result in (
                ("ReduceMean", [x], "mean"),
                ("Sub", [x, prefix + "mean"], "center"),
                ("Mul", [prefix + "center"] * 2, "square"),
                ("ReduceMean", [prefix + "square"], "variance"),
                ("Add", [prefix + "variance", prefix + "eps"], "stabilized"),
                ("Sqrt", [prefix + "stabilized"], "std"),
                ("Div", [prefix + "center", prefix + "std"], "normalized"),
                ("Mul", [prefix + "normalized", scale], "scaled"),
                ("Add", [prefix + "scaled", bias], None),
            ):
                kwargs = dict(axes=axes, keepdims=1) if operation == "ReduceMean" else {}
                target = prefix + result if result else node.output[0]
                nodes.append(helper.make_node(operation, inputs, [target], **kwargs))
            continue
        elif op == "ReduceSum" or (domain.version == 20 and op in ("ReduceMean", "ReduceL2")):
            axes = vector(node.input[1]) if len(node.input) > 1 and node.input[1] else []
            del node.input[1:]
            noop = attrs.get("noop_with_empty_axes")
            if noop is not None:
                node.attribute.remove(noop)
            if axes:
                node.attribute.append(helper.make_attribute("axes", axes))
            elif noop is not None and noop.i:
                if op == "ReduceL2":
                    raise ValueError("无法降级空轴 ReduceL2")
                node.op_type = "Identity"
                del node.attribute[:]
        elif op == "Pad":
            if attrs.get("mode") and attrs["mode"].s == b"wrap":
                raise ValueError("Pad wrap 需要更高 opset")
            if len(node.input) == 4 and node.input[3]:
                rank = ranks[node.input[0]]
                axes, pads = vector(node.input[3]), vector(node.input[1])
                if len(pads) != 2 * len(axes) or any(not -rank <= axis < rank for axis in axes):
                    raise ValueError("Pad 参数无效")
                axes = [axis % rank for axis in axes]
                if len(set(axes)) != len(axes):
                    raise ValueError("Pad 轴重复")
                full = np.zeros(rank * 2, np.int64)
                for axis_index, axis in enumerate(axes):
                    full[axis] = pads[axis_index]
                    full[axis + rank] = pads[axis_index + len(axes)]
                node.input[1] = f"oe11_pads_{index}"
                graph.initializer.append(numpy_helper.from_array(full, node.input[1]))
            del node.input[3:]
        elif op in ("Split", "Squeeze", "Unsqueeze"):
            if len(node.input) != 2 or node.input[1] not in tensors:
                raise ValueError(f"{op} 需要常量参数")
            values = numpy_helper.to_array(tensors[node.input[1]]).tolist()
            if not values:
                raise ValueError(f"{op} 参数为空")
            del node.input[1]
            node.attribute.append(
                helper.make_attribute("split" if op == "Split" else "axes", values))
        elif op == "Resize":
            for key, default in (("antialias", 0), ("keep_aspect_ratio_policy", b"stretch")):
                if key in attrs:
                    if helper.get_attribute_value(attrs[key]) != default:
                        raise ValueError(f"无法降级 Resize {key}")
                    node.attribute.remove(attrs[key])
            if "axes" in attrs or (
                "coordinate_transformation_mode" in attrs
                and attrs["coordinate_transformation_mode"].s == b"half_pixel_symmetric"
            ):
                raise ValueError("不支持 Resize axes 或 coordinate mode")
            if len(node.input) < 3 or not any(node.input[2:]):
                raise ValueError("Resize 需要 scales 或 sizes")
            for slot in (1, 2):
                if not node.input[slot]:
                    name = f"oe11_resize_{index}_{slot}"
                    graph.initializer.append(
                        numpy_helper.from_array(np.empty(0, np.float32), name))
                    node.input[slot] = name
        elif op == "Softmax":
            rank = ranks[node.input[0]]
            axis = attrs["axis"].i if "axis" in attrs else -1
            if not -rank <= axis < rank:
                raise ValueError("Softmax axis 无效")
            axis %= rank
            del node.attribute[:]
            node.attribute.append(helper.make_attribute("axis", rank - 1))
            if axis != rank - 1:
                perm = list(range(rank))
                perm[axis], perm[-1] = perm[-1], perm[axis]
                temp = f"oe11_softmax_{index}"
                nodes.append(helper.make_node("Transpose", [node.input[0]], [temp], perm=perm))
                node.input[0] = temp
                final = node.output[0]
                node.output[0] = temp + "_out"
                nodes.append(node)
                nodes.append(helper.make_node("Transpose", [node.output[0]], [final], perm=perm))
                continue
        elif op not in {
            "Add", "AveragePool", "Clip", "Concat", "Constant", "Conv", "ConvTranspose",
            "Div", "Expand", "Erf", "HardSigmoid", "Relu", "Flatten", "Gather", "Gemm",
            "GlobalAveragePool", "GlobalMaxPool", "Identity", "MatMul", "MaxPool", "Mul",
            "Pad", "ReduceL2", "ReduceMean", "Shape", "Sigmoid", "Slice", "Sub", "Transpose",
        }:
            raise ValueError(f"不支持降级的算子 {op}")
        nodes.append(node)
    used = {name for node in nodes for name in node.input} | {value.name for value in graph.output}
    del graph.node[:]
    graph.node.extend(node for node in nodes if node.op_type != "Constant" or node.output[0] in used)
    keep = [tensor for tensor in graph.initializer if tensor.name in used]
    del graph.initializer[:]
    graph.initializer.extend(keep)
    del graph.value_info[:]
    domain.version = 11
    model.ir_version = 7
    onnx.checker.check_model(model, full_check=True)
    return model


def rewrite_model(source, prepared):
    """Prune the Detect decode and expose the six NHWC heads required by X5."""
    model = onnx.load(str(source), load_external_data=False)
    if any(tensor.external_data for tensor in model.graph.initializer):
        raise ValueError("请上传权重内嵌的单文件 ONNX")
    input_name, side, classes = _inspect_model(model)
    heads = _find_heads(model, side, classes)

    nodes = []
    outputs = []
    expected_shapes = {}
    expected_order = []
    for stride in EXPECTED_STRIDES:
        cells = side // stride
        for kind, label in (("cls", "cls"), ("box", "box")):
            source_name = heads[stride][kind]
            output_name = f"sunrise5_{label}_s{stride}"
            nodes.append(helper.make_node(
                "Transpose", [source_name], [output_name],
                name=f"sunrise5_transpose_{label}_s{stride}", perm=[0, 2, 3, 1]))
            shape = [1, cells, cells, classes if kind == "cls" else DFL_CHANNELS]
            expected_shapes[output_name] = shape
            expected_order.append(output_name)
            outputs.append(helper.make_tensor_value_info(
                output_name, TensorProto.FLOAT, shape))

    model.graph.node.extend(nodes)
    del model.graph.output[:]
    model.graph.output.extend(outputs)

    metadata = list(model.metadata_props)
    import tempfile
    with tempfile.TemporaryDirectory(dir=str(prepared.parent)) as temporary:
        full = Path(temporary) / "full.onnx"
        extracted_path = Path(temporary) / "extracted.onnx"
        onnx.save(model, str(full))
        onnx.utils.extract_model(
            str(full), str(extracted_path), [input_name], expected_order)
        prepared_model = onnx.load(str(extracted_path))
    del prepared_model.metadata_props[:]
    for field in metadata:
        target = prepared_model.metadata_props.add()
        target.CopyFrom(field)

    version = prepared_model.opset_import[0].version if len(prepared_model.opset_import) == 1 else None
    if version is None or prepared_model.opset_import[0].domain:
        raise ValueError("需要单一标准 ONNX 算子域")
    if version != 11:
        try:
            if version in (17, 18, 19, 20):
                prepared_model = lower_to_opset11(prepared_model)
            else:
                prepared_model = onnx.version_converter.convert_version(prepared_model, 11)
        except Exception as error:
            raise ValueError(
                f"Sunrise 5 需要 opset 11（当前 opset {version}），自动降级失败: {error}") from error

    output_names = [value.name for value in prepared_model.graph.output]
    if output_names != expected_order:
        raise ValueError("改写后的输出顺序与 X5 运行时契约不一致")
    for value in prepared_model.graph.output:
        _set_shape(value, expected_shapes[value.name])
    prepared_model.ir_version = min(prepared_model.ir_version, 7)
    onnx.checker.check_model(prepared_model)
    inferred = onnx.shape_inference.infer_shapes(prepared_model)
    inferred_shapes = {value.name: _dims(value) for value in inferred.graph.output}
    if inferred_shapes != expected_shapes:
        raise ValueError("改写后的输出形状与 X5 运行时契约不一致")
    onnx.save(prepared_model, str(prepared))
    return {
        "input_name": input_name,
        "side": side,
        "classes": classes,
        "outputs": expected_order,
    }


def _load_rgb(path, cv2_module):
    if cv2_module is not None:
        image = cv2_module.imread(str(path))
        if image is None:
            raise ValueError(f"无法读取校准图片: {path.name}")
        return cv2_module.cvtColor(image, cv2_module.COLOR_BGR2RGB)
    from PIL import Image
    try:
        with Image.open(path) as image:
            return np.asarray(image.convert("RGB"))
    except Exception as error:
        raise ValueError(f"无法读取校准图片: {path.name}") from error


def _resize_rgb(image, width, height, cv2_module):
    if cv2_module is not None:
        return cv2_module.resize(image, (width, height), interpolation=cv2_module.INTER_LINEAR)
    from PIL import Image
    return np.asarray(
        Image.fromarray(image).resize((width, height), Image.Resampling.BILINEAR))


def write_calibration(input_dir, output_dir, side):
    try:
        import cv2 as cv2_module
    except ImportError:
        cv2_module = None
    input_dir = Path(input_dir)
    if not input_dir.is_dir():
        raise ValueError("缺少 INT8 校准图片目录")
    images = sorted(
        path for path in input_dir.iterdir()
        if path.is_file() and path.suffix.lower() in (".jpg", ".jpeg", ".png"))
    if not 1 <= len(images) <= 100:
        raise ValueError("INT8 量化需要 1 至 100 张 JPEG 或 PNG 校准图片")
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    for old in output_dir.iterdir():
        if old.is_file() and old.suffix == ".rgbchw":
            old.unlink()
    for index, path in enumerate(images):
        image = _load_rgb(path, cv2_module)
        height, width = image.shape[:2]
        if height <= 0 or width <= 0:
            raise ValueError(f"校准图片尺寸无效: {path.name}")
        scale = side / max(width, height)
        new_width = max(1, int(round(width * scale)))
        new_height = max(1, int(round(height * scale)))
        resized = _resize_rgb(image, new_width, new_height, cv2_module)
        canvas = np.full((side, side, 3), CALIBRATION_PAD, dtype=np.uint8)
        left = (side - new_width) // 2
        top = (side - new_height) // 2
        canvas[top:top + new_height, left:left + new_width] = resized
        tensor = np.transpose(canvas, (2, 0, 1))[None, ...].astype("<f4", copy=False)
        destination = output_dir / f"{index:03d}.rgbchw"
        destination.write_bytes(tensor.tobytes(order="C"))
        expected = 1 * 3 * side * side * 4
        if destination.stat().st_size != expected:
            raise ValueError("生成的 .rgbchw 校准文件大小不正确")
    return len(images)


def _yaml_path(path):
    return str(path).replace("\\", "/").replace("'", "''")


def write_config(config_path, onnx_model, calibration_dir, working_dir, prefix):
    working_dir = Path(working_dir)
    working_dir.mkdir(parents=True, exist_ok=True)
    lines = [
        "model_parameters:",
        f"  onnx_model: '{_yaml_path(onnx_model)}'",
        '  march: "bayes-e"',
        "  layer_out_dump: False",
        f"  working_dir: '{_yaml_path(working_dir)}'",
        f"  output_model_file_prefix: '{prefix}'",
        "input_parameters:",
        '  input_name: ""',
        "  input_type_rt: 'nv12'",
        "  input_type_train: 'rgb'",
        "  input_layout_train: 'NCHW'",
        "  norm_type: 'data_scale'",
        "  scale_value: 0.003921568627451",
        "calibration_parameters:",
        f"  cal_data_dir: '{_yaml_path(calibration_dir)}'",
        "  cal_data_type: 'float32'",
        "  calibration_type: 'default'",
        "  optimization: set_Softmax_input_int8,set_Softmax_output_int8",
        "compiler_parameters:",
        "  jobs: 2",
        "  compile_mode: 'latency'",
        "  debug: true",
        "  optimize_level: 'O3'",
        "",
    ]
    Path(config_path).write_text("\n".join(lines), encoding="utf-8")


def prepare(source, prepared, calibration, calibration_output, config_path,
            working_dir, prefix="model", input_name=None, width=None, height=None):
    source = Path(source)
    prepared = Path(prepared)
    prepared.parent.mkdir(parents=True, exist_ok=True)
    info = rewrite_model(source, prepared)
    if input_name and input_name != info["input_name"]:
        raise ValueError(
            f"ONNX 输入名 {info['input_name']} 与任务登记 {input_name} 不一致")
    for label, value in (("width", width), ("height", height)):
        if value is not None and int(value) != info["side"]:
            raise ValueError(f"任务登记的 {label}={value} 与 ONNX 输入边长 {info['side']} 不一致")
    count = write_calibration(calibration, calibration_output, info["side"])
    write_config(config_path, prepared, calibration_output, working_dir, prefix)
    return {**info, "calibration_images": count}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--prepared", type=Path, required=True)
    parser.add_argument("--calibration", type=Path, required=True)
    parser.add_argument("--calibration-output", type=Path, required=True)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--working-dir", type=Path, required=True)
    parser.add_argument("--prefix", default="model")
    parser.add_argument("--input-name")
    parser.add_argument("--width", type=int)
    parser.add_argument("--height", type=int)
    args = parser.parse_args()
    info = prepare(
        args.source, args.prepared, args.calibration, args.calibration_output,
        args.config, args.working_dir, args.prefix, args.input_name,
        args.width, args.height)
    print(
        f"SUNRISE5_PREPARED input={info['input_name']} side={info['side']} "
        f"classes={info['classes']} outputs={','.join(info['outputs'])} "
        f"calibration={info['calibration_images']}")


if __name__ == "__main__":
    main()
