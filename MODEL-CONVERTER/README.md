# 模型转换模块

模型导出支持通用 ONNX、OpenVINO 和多种芯片运行时。每个转换模块有自己的源码、可执行 Python zipapp 和厂商环境。AI 服务按目标探测并调用模块。硬件产物登记在原模型下的对应芯片条目，VIDEO 创建算法任务时按运行时目标取用。

| 模块 | 工具链 | 默认产物 |
| --- | --- | --- |
| `rk3568` | Rockchip RKNN Toolkit2 | 单核 NPU，INT8 `.rknn`，任务需提供 JPEG/PNG 校准样本 |
| `rk3576` | Rockchip RKNN Toolkit2 | 双核 NPU，INT8 `.rknn`，任务需提供 JPEG/PNG 校准样本 |
| `rk3588` | Rockchip RKNN Toolkit2 | INT8 `.rknn`，任务需提供 JPEG/PNG 校准样本 |
| `bm1684` | 支持 BM1684 的 TPU-MLIR | FP32 `.bmodel` |
| `bm1688` | 支持 BM1688 的 TPU-MLIR | FP32 单核编译 `.bmodel`，供运行时在两个 TPU 核上分别加载 |
| `ascend310b` | 支持目标 310B SoC 的 CANN Toolkit / ATC | 含 NV12 AIPP、FP32 输出的 `.om` |
| `ascend310p` | 支持昇腾 310P1（SoC `Ascend310P1`）的 CANN Toolkit / ATC | 含 NV12 AIPP、FP32 输出的 `.om` |
| `ascend300v` | 支持目标 Atlas 300V（SoC `Ascend310P4`）的 CANN Toolkit / ATC | 含 NV12 AIPP、FP32 输出的 `.om` |
| `ascend300iduo` | 支持目标 Atlas 300I Duo（SoC `Ascend310P3`）的 CANN Toolkit / ATC | 含 NV12 AIPP、FP32 输出的 `.om` |
| `hi3519dv500` | 海思 SVP ATC（SoC `Hi3519DV500`） | 含 YUV420SP AIPP、SVP RPN 后处理的 INT8 `.om`，任务需提供 JPEG/PNG 校准样本 |
| `hi3516dv500` | 海思 SVP ATC（SoC `Hi3516DV500`） | 含 YUV420SP AIPP、SVP RPN 后处理的 INT8 `.om`，任务需提供 JPEG/PNG 校准样本 |
| `sunrise5` | 地瓜 RDK X5 OpenExplorer `hb_mapper`（`bayes-e`） | NV12 输入、6 个 NHWC 检测头的 INT8 `.bin`，任务需提供 JPEG/PNG 校准样本 |
| `nvidia` | 对应部署 GPU 和版本的 TensorRT / CUDA | 静态 FP16 `.engine` |
| `openvino` | Intel OpenVINO，PT 导出环境同时需 Ultralytics 与 PyTorch | FP32 IR 目录，下载为 ZIP |

硬件转换支持静态 YOLO 检测模型。PT 权重先导出为 batch 1、640 像素、未融合 NMS 的 ONNX。直接上传 ONNX 时需登记完整类别，并使用静态 RGB FP32 NCHW 输入。选择 RK3568、RK3576 或 RK3588 时，模块会改写 YOLO 检测头，再按指定芯片编译独立的 RKNN 文件。

选择地瓜 RDK X5（`sunrise5`）时，PT 先以 opset 11 导出 ONNX；模块会校验方形静态输入和 YOLOv8/YOLO11 三尺度检测头，剪掉后处理并改写为运行时约定的 6 个 NHWC 输出：`cls_s8, box_s8, cls_s16, box_s16, cls_s32, box_s32`（分类为 sigmoid 前 logits，回归为 64 通道 DFL）。校准图片按运行时相同的 letterbox（灰色填充 114）转成 RGB float32 NCHW，写成无文件头、未除以 255 的 `*.rgbchw`，再调用 `hb_mapper makertbin` 按 NV12 输入编译 X5 `.bin`；编译后用 `hb_model_modifier` 去掉 3 个 DFL 框回归输出上的反量化节点，使其以 INT32 + 每通道 SCALE 进入运行时。高于 opset 11 的标准 ONNX 会尝试自动降级（12 用版本转换，17–20 用审计过的算子降级规则）。

## 构建和探测

在 Linux 上用 Python 3.10 或更新版本打包需要的模块。构建命令只生成模块程序和转换脚本。每个 SDK 由对应编译机或容器安装。

```bash
bash MODEL-CONVERTER/build_linux.sh bm1688 /opt/easyaiot/model-converters
/opt/easyaiot/model-converters/bm1688/CONVERTER probe
```

在对应模块旁放置 `env.sh`，设置该模块的虚拟环境或 SDK 路径。转换程序启动厂商工具时加载这份文件。例如昇腾 310B 可以使用以下配置，SoC 值以实际部署型号为准。

```bash
export ASCEND_CANN_ENV=/usr/local/Ascend/ascend-toolkit/set_env.sh
export MODEL_CONVERTER_SOC=Ascend310B4
```

Atlas 300V 的 SoC 为 `Ascend310P4`，构建 `ascend300v` 时设置 `export MODEL_CONVERTER_SOC=Ascend310P4`，转换脚本复用 `RUNTIME-ASCEND-310P` 的 ATC 配置。

海思 Hi3519DV500 和 Hi3516DV500 共用一套 ATC 工具链，`env.sh` 可通过 `SVP_ATC_ROOT` 指向 CANN/SVP ATC 目录（默认依次查找 `/opt/easyaiot/svp-atc/x86_64-linux`、`~/edusight/canntoolkit/x86_64-linux`）。转换时模块会把通用 YOLO ONNX 改写为 SVP RPN 图，再按目标 SoC 编译 INT8 `.om`。

BM1684 和 BM1688 可以分别在各自的 `env.sh` 中激活匹配的 TPU-MLIR 环境。NVIDIA 的 `env.sh` 应提供与部署节点匹配的 `trtexec` 和 GPU，使用 `CUDA_VISIBLE_DEVICES` 选择构建卡。RK3568、RK3576、RK3588 和 OpenVINO 可通过 `PATH` 指向各自的 Python 虚拟环境。OpenVINO 从 ONNX 转换时还需要 `onnx` 和 `PyYAML`。

Sunrise 5 的 `env.sh` 需要进入 RDK X5 OpenExplorer（OE v1.2.8 或兼容版本）环境，使 `hb_mapper`、`hb_model_modifier` 和自带 `python3` 可用；`python3` 需能导入 `onnx`、`numpy`，图像解码使用 `opencv-python`（`cv2`）或 `Pillow`。可以用 `hb_mapper --version` 验证环境是否生效。

## 接入 AI

AI 原生部署会从 `MODEL_CONVERTER_ROOT` 查找可执行文件。未配置时，会查找 `/opt/easyaiot/model-converters/<目标>/CONVERTER` 和仓库内的 `MODEL-CONVERTER/build/<目标>/CONVERTER`。工作区由 `MODEL_CONVERTER_WORKSPACE` 指定，默认在 AI 的 `data/model-conversion` 下。

AI 容器部署时，可以在具备 SDK 的宿主机或独立编译容器中运行模块。通过 AI 的 `data` 卷共享工作目录和 Unix socket。模块进程和 AI 需拥有读写该目录和任务文件的权限。以下示例使用宿主机上的 AI 数据目录。

```bash
workspace=/opt/easyaiot/AI/data/model-conversion
mkdir -p "$workspace"
/opt/easyaiot/model-converters/bm1688/CONVERTER serve "$workspace" "$workspace/bm1688.sock"
```

`serve` 仅监听 Unix socket，收到探测或转换请求时才启动厂商工具。独立部署多个模块时，每个模块使用自己的 socket 和工具链环境。

打开「模型训练 → 模型导出」，选择源模型和目标。页面会显示所选转换环境的探测结果，提交后可在导出记录中查看状态、失败原因和下载产物。选择算法任务时，VIDEO 使用该芯片对应的已登记产物。TensorRT 引擎和昇腾 OM 应在与其构建环境相匹配的节点使用。

厂商参考：[RKNN Toolkit2](https://github.com/airockchip/rknn-toolkit2) · [算能 TPU-MLIR 编译 ONNX](https://doc.sophgo.com/bm1688_sdk-docs/v2.1/docs_latest_release/docs/tpu-mlir/quick_start_en/03_onnx.html) · [RDK X5 OpenExplorer 工具链](https://developer.d-robotics.cc/rdk_x_doc/Advanced_development/toolchain_development/rdk_x5/oe_toolchain_v1_2_8?v=3.5.0&p=RDK+X5+Module) · [TensorRT trtexec](https://docs.nvidia.com/deeplearning/tensorrt/latest/reference/command-line-programs.html) · [OpenVINO 模型转换](https://docs.openvino.ai/2025/openvino-workflow/model-preparation/convert-model-to-ir.html)
