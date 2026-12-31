# RUNTIME-AMD-GPU：AMD GPU（MIGraphX）视频推理运行时

RUNTIME-AMD-GPU 是 EasyAIoT 面向 AMD iGPU / Radeon GPU 的独立硬件运行时。视频热路径固定为：

```text
RTSP → VAAPI 硬解 → HIP GPU 预处理 → ONNX Runtime MIGraphX GPU 推理 → VAAPI H.264 硬编 → RTMP 推流
```

硬件链路缺失时直接失败，不回退 CPU 推理、软件解码或软件编码；CPU 只负责 YOLO 后处理（NMS / 框解码）、告警和心跳。GPU 推理与 VAAPI 编码在进程内互斥串行，避免 MIGraphX 与 VAAPI 并发冲突。

## 单模块部署

只需复制 `RUNTIME-AMD-GPU/`，在目标机按下文准备系统开发包、驱动和推理 SDK。GPU 使用本模块的 ORT、MIGraphX、ROCm 和 MIOpen。hipBLASLt 可以来自系统 ROCm 或下方指定的外部库目录。

```bash
./install_linux.sh deps
./install_linux.sh preflight
./install_linux.sh build
```

单机服务使用 `./install_linux.sh install <任务.ini> [任务名]`。默认安装到 `/opt/easyaiot/RUNTIME-AMD-GPU`，同时复制模块自带的运行库、类别文件和 `models/*.onnx`。自定义的 `EASYAIOT_AMD_DEPS_DIR` 需在运行时保持可访问。请先准备实际模型并按部署路径修改示例 INI。

接入 VIDEO 时，将此模块放到 VIDEO 同级目录，或使用上述安装目录。在 VIDEO 目录执行 `EASYAIOT_RUNTIME_TARGET=amd bash scripts/ensure_runtime_cpp.sh wire` 后重建容器。内置 ONNX 权重可放在该模块的 `models/`；需要从 PT 导出时由 VIDEO 的 Python 环境提供 Ultralytics 和 ONNX。

## 适用硬件

- SoC：AMD Ryzen AI Max+ 395 / Max 395 / Max 385（Strix Halo）
- iGPU：Radeon 8060S / 8050S（`gfx1151`）
- NPU：XDNA2（`aie2p` 架构，50 TOPS，仅 NPU 运行时使用）

## 已验证环境

| 项目 | 实机值 |
| :-- | :-- |
| 参考实机 | 联想百应 AI Center（192.168.1.221） |
| 硬件 | AMD Ryzen AI Max+ 395（Strix Halo） |
| iGPU | Radeon 8060S（`gfx1151`），`/dev/kfd`、`/dev/dri/renderD128` |
| 系统 | Ubuntu 26.04.1 LTS，内核 `7.0.0-48-generic` |
| ROCm / MIGraphX | ROCm 7.2.4 最小 HIP 运行时 + MIGraphX，MIOpen 7.1 |
| ONNX Runtime | `onnxruntime-migraphx 1.27.1`（`libonnxruntime.so.1.27.1` + `libonnxruntime_providers_migraphx.so`） |
| 运行时链路 | `decode_ep=vaapi-vcn-surface`、`preprocess_ep=hip-nv12-letterbox`、`infer_ep=onnxruntime-migraphx-ep` |
| 实机依赖目录 | `/home/AI600/rtamd-deps`（复用 `/home/AI600/gufo/runtime` 的 hipBLASLt 10.1） |

## 依赖目录结构

```text
RUNTIME-AMD-GPU/
├── src/                           # 本模块独立维护的源码，包含 VAAPI 编解码、HIP 预处理、队列与事件总线
├── config/config.example.ini
├── deps/                          # 可通过 EASYAIOT_AMD_DEPS_DIR 指向已有目录（参考实机为 /home/AI600/rtamd-deps）
│   ├── env.sh                     # setup 脚本自动生成
│   ├── ort/lib/                   # libonnxruntime.so.1.27.1 + MIGraphX EP
│   ├── rocm/lib/                  # HIP 运行时 + MIGraphX（libmigraphx_c.so.3 等）
│   └── miopen/lib/                # libMIOpen.so.1
├── scripts/
│   ├── setup_ort_migraphx.sh      # 下载并抽取 ORT-MIGraphX / ROCm / MIGraphX / MIOpen 共享库
│   ├── amd_preflight.sh           # 环境与构建依赖检查
│   ├── build_linux.sh             # 编译与测试
│   └── run_amd.sh
├── systemd/easyaiot-runtime-amd@.service
└── install_linux.sh
```

## 1. 宿主机前置条件

### 1.1 内核驱动与 GPU 权限

- `amdgpu` / `amdkfd` 已加载：存在 `/dev/kfd` 与 `/dev/dri/renderD128`
- 当前用户需在 `render`、`video` 组（或使用 root 运行）：

```bash
sudo usermod -aG render,video $USER
```

### 1.2 ROCm 基础工具与 VAAPI

`preflight` 和 `build` 需要 `rocminfo`、`hipcc`、`vainfo`、`ffmpeg`：

```bash
sudo apt-get install -y rocminfo hipcc libamdhip64-dev vainfo ffmpeg
rocminfo | grep -E "Marketing Name:|Name:[[:space:]]+gfx"
vainfo --display drm --device /dev/dri/renderD128
ffmpeg -hide_banner -hwaccels | grep vaapi
ffmpeg -hide_banner -encoders | grep h264_vaapi
```

如果宿主机需要完整 ROCm 用户态，可执行（Ubuntu 26.04 内核自带 amdgpu，**不要编译 dkms**）：

```bash
amdgpu-install -y --usecase=rocm --no-dkms
```

也可以只依赖 `scripts/setup_ort_migraphx.sh` 抽取的 7.2.4 共享库（参考实机采用此方式，系统只需提供 `rocminfo` / `hipcc`）。

### 1.3 构建依赖

```bash
sudo apt-get install -y cmake g++ pkg-config \
  libavcodec-dev libavformat-dev libavutil-dev \
  libjsoncpp-dev libcurl4-openssl-dev libva-dev
```

ONNX Runtime C++ 头文件已内置在 `3rdparty/onnxruntime/include/`。

## 2. 准备 GPU 推理依赖

```bash
cd RUNTIME-AMD-GPU
./install_linux.sh deps       # 抽取 ORT-MIGraphX 1.27.1 / ROCm 7.2.4 / MIGraphX / MIOpen 7.1，并生成 deps/env.sh
./install_linux.sh preflight  # 检查设备、VAAPI、MIGraphX/hipBLASLt/MIOpen、构建依赖
./install_linux.sh build      # 编译 build/RUNTIME 并运行 ctest
```

`setup_ort_migraphx.sh` 会：

- 从 `repo.radeon.com/rocm/apt/7.2.4/pool/main` 下载并解包 `comgr`、`half`、`hip-runtime-amd`、`hsa-rocr`、`migraphx`、`rocm-core`、`rocminfo`、`rocm-smi-lib`、`rocprofiler-register`、`roctracer` 等 deb，抽取共享库到 `deps/rocm/lib/`
- 下载 `miopen-hip` 7.1 的 `libMIOpen.so.1`
- 从 pip wheel（`onnxruntime-migraphx==1.27.1`）抽取 `libonnxruntime.so.1.27.1`、`libonnxruntime_providers_migraphx.so`、`libonnxruntime_providers_shared.so` 到 `deps/ort/lib/`
- 生成 `deps/env.sh`，并把参考实机 `/home/AI600/gufo/runtime` 下的 hipBLASLt / yaml-cpp / fmt / gflags 等库路径加入 `LD_LIBRARY_PATH`

参考实机（联想百应 AI Center）实际使用的依赖目录是 `/home/AI600/rtamd-deps`，`deps/env.sh` 内容示例：

```bash
export EASYAIOT_AMD_DEPS_DIR="/home/AI600/rtamd-deps"
export LD_LIBRARY_PATH="/home/AI600/rtamd-deps/ort/lib:/home/AI600/rtamd-deps/rocm/lib:/home/AI600/rtamd-deps/miopen/lib:/home/AI600/rtamd-deps/rocm/lib/migraphx/lib:/home/AI600/gufo/runtime/hipblaslt-gfx1150-gfx1151-10.1/lib"
```

常用环境变量：

| 变量 | 说明 | 默认值 |
| :-- | :-- | :-- |
| `EASYAIOT_AMD_DEPS_DIR` | 依赖根目录 | `RUNTIME-AMD-GPU/deps` |
| `EASYAIOT_AMD_ORT_ROOT` | ORT-MIGraphX 根目录 | `deps/ort` |
| `EASYAIOT_AMD_GUFO_RUNTIME` | gufo 运行时根目录（提供 hipBLASLt 等） | `$HOME/gufo/runtime` |
| `EASYAIOT_AMD_GFX_ARCH` | 目标 GPU 架构 | 由 `rocminfo` 识别，回退 `gfx1151` |
| `EASYAIOT_AMD_VAAPI_DEVICE` | VAAPI 渲染节点 | `/dev/dri/renderD128` |
| `EASYAIOT_AMD_DEPS_CACHE` | 下载缓存目录 | `deps/cache` |

`preflight` 会硬性检查：`/dev/kfd`、`/dev/dri/renderD128`、`rocminfo`、`hipcc`、`ffmpeg`、VAAPI H.264 硬解/硬编、`libonnxruntime.so` + `libonnxruntime_providers_migraphx.so`、`libmigraphx_c.so.3`、`libhipblaslt.so.1`、`libMIOpen.so.1`，以及 `--build` 模式下的编译依赖。

构建脚本从 `rocminfo` 识别 GPU 架构并传给 CMake（`CMAKE_HIP_ARCHITECTURES`）；产物包括 `build/RUNTIME`、`build/VERSION`、`deploy.env`。

## 3. 任务配置

复制 [config/config.example.ini](config/config.example.ini)，至少修改 RTSP、模型、输出流地址和端口：

```ini
[ai]
enable = true
model_path = /opt/easyaiot/RUNTIME-AMD-GPU/models/yolov11n.onnx
classes_path = /opt/easyaiot/RUNTIME-AMD-GPU/models/coco.names
model_id = -2
frame_skip = 1

[amd]
hip_device = 0
vaapi_device = /dev/dri/renderD128
infer_streams = 2
decoder_surfaces = 16
decode_queue_depth = 8
infer_queue_depth = 4
result_queue_depth = 64
encode_queue_depth = 4
preallocate = true
require_vaapi = true
require_rocm = true
require_vaapi_encode = true
encoder = h264_vaapi
output_width = 1280
output_height = 720
bitrate_kbps = 3500
gop = 50
draw_overlay = true
```

要点：

- 模型为 `.onnx`（建议静态输入 `[1,3,H,W]`）；要求 `require_vaapi=true`、`require_rocm=true`、`require_vaapi_encode=true`、`encoder=h264_vaapi`，禁止软件编码回退。
- MIGraphX 首次加载模型会做 JIT 编译（CPU 高占用，约 1 分钟），**每个新进程都会重新执行**；当前没有跨进程编译缓存。编译完成后推理为毫秒级。
- 同一进程内 GPU 推理与 VAAPI 编码互斥串行；多进程共存时需设置 `GPU_MAX_HW_QUEUES=1`，否则可能出现 iGPU 持续 100% 占用。

## 4. 独立运行与部署

```bash
cd RUNTIME-AMD-GPU
./install_linux.sh preflight
./install_linux.sh build
cp config/config.example.ini ./amd-gpu-gate.ini
# 修改 rtsp_url / rtmp_url / model_path / classes_path / control_port / [amd]
sudo ./install_linux.sh install ./amd-gpu-gate.ini gate-a
./install_linux.sh status gate-a
```

手工运行：

```bash
source deps/env.sh
./build/RUNTIME ./amd-gpu-gate.ini
# 或使用 ./scripts/run_amd.sh ./amd-gpu-gate.ini
```

## 5. 容器运行与 VIDEO 集成现状

容器中运行 GPU 运行时需要：

- 设备：`/dev/kfd`、`/dev/dri`
- 挂载：`RUNTIME-AMD-GPU`（只读）、`/home/AI600/rtamd-deps`、`/home/AI600/gufo/runtime`
- 环境变量：
  - `EASYAIOT_RUNTIME_TARGET=amd`（默认目标；也可设为 `amd-npu` 把默认目标切到 NPU）
  - `RUNTIME_AMD_BIN=/opt/easyaiot/RUNTIME-AMD-GPU/build/RUNTIME`
  - `RUNTIME_AMD_CONFIG_DIR=/opt/easyaiot/RUNTIME-AMD-GPU/config`
  - `RUNTIME_AMD_CLASSES_PATH=/opt/easyaiot/RUNTIME-AMD-GPU/models/coco.names`
  - `RUNTIME_AMD_NPU_BIN=/opt/easyaiot/RUNTIME-AMD-NPU/build/RUNTIME`（NPU 已编译时由脚本同时注入）
  - `EASYAIOT_AMD_DEPS_DIR=/opt/easyaiot/rtamd-deps`
  - `EASYAIOT_AMD_GUFO_RUNTIME=/opt/easyaiot/gufo-runtime`
  - `LIBVA_DRIVER_NAME=radeonsi`、`AI_DECODE_HWACCEL=vaapi`、`GPU_MAX_HW_QUEUES=1`
- `security_opt: seccomp=unconfined`

VIDEO 的 `amd` 目标固定对应 `RUNTIME-AMD-GPU`；`RUNTIME-AMD-NPU` 使用独立的 `amd-npu` 目标（见 [RUNTIME-AMD-NPU/README.md](../RUNTIME-AMD-NPU/README.md)）。按安装命令写入挂载：

```bash
# GPU 作为默认目标（若 NPU 也已编译，会同时挂载两套运行时）
EASYAIOT_RUNTIME_TARGET=amd bash VIDEO/scripts/ensure_runtime_cpp.sh wire
# 使用预构建 AMD 镜像时：
EASYAIOT_RUNTIME_TARGET=amd EASYAIOT_RUNTIME_VIDEO_IMAGE=video-service:amd bash VIDEO/scripts/ensure_runtime_cpp.sh wire
```

WEB 新建算法任务时选择“AMD GPU · VAAPI + HIP + MIGraphX”使用本运行时；选择“AMD NPU · Ryzen AI + VAAPI + HIP + VitisAI”使用 NPU 运行时。

## 6. 验收

```bash
curl -s http://127.0.0.1:<control_port>/health
```

期望关键字段：

```json
{
  "status": "ok",
  "runtime": "RUNTIME-AMD",
  "decode_ep": "vaapi-vcn-surface",
  "preprocess_ep": "hip-nv12-letterbox",
  "infer_ep": "onnxruntime-migraphx-ep",
  "errors": 0
}
```

同时确认 `decoded`、`inferred`、`encoded` 持续增长且 `errors=0`。

## 7. 常见问题

| 症状 | 原因 / 处理 |
| :-- | :-- |
| `preflight` 报缺 `libmigraphx_c.so.3` | 执行 `./install_linux.sh deps`，并确认 `deps/rocm/lib` 或 `deps/rocm/lib/migraphx/lib` 下存在该库 |
| 报缺 `libhipblaslt.so.1` 或 `libMIOpen.so.1` | 确认 `EASYAIOT_AMD_GUFO_RUNTIME` 下有 hipBLASLt 10.1 库；`deps` 需安装 MIOpen 7.1 |
| 首次启动 CPU 占用高 / 等待约 1 分钟 | MIGraphX 首次 JIT 编译模型，属于正常现象；当前每个新进程都会重复编译 |
| GPU 持续 100% 占用 | 设置 `GPU_MAX_HW_QUEUES=1`；确认没有旧 RUNTIME 进程残留 |
| `rocminfo` 找不到 GPU 或 `gfx1151` 不识别 | 使用 ROCm 7.x；确认 amdgpu 驱动已加载，普通用户有 render/video 权限 |
| MIGraphX 与 VAAPI 并发报错 | 运行时已做进程内互斥；不要在同一配置中绕过该串行流程 |
| Ubuntu 26.04 `amdgpu-install` 卡在 dkms | 使用 `--usecase=rocm --no-dkms`，内核自带 amdgpu，不要编译 dkms |
| H.264 推流失败 | 检查 `vainfo` 是否支持 `VAProfileH264` 的 `VAEntrypointVLD` 与 `VAEntrypointEncSlice`，以及 `ffmpeg` 是否带 `h264_vaapi` |

## 8. 与 RUNTIME-AMD-NPU 的关系

- `RUNTIME-AMD-GPU` 与 `RUNTIME-AMD-NPU` 是独立目录、独立可执行文件，共用 AMD iGPU 的 VAAPI / HIP 基础能力；推理分别落在 iGPU（MIGraphX）和 XDNA NPU（VitisAI）。
- 两者依赖库互不覆盖，可同时安装；VIDEO 的 `amd` 目标对应 `RUNTIME-AMD-GPU`，`amd-npu` 目标对应 `RUNTIME-AMD-NPU`，WEB 新建任务可按任务选择。
- 同时运行两条链路时，注意共享 iGPU 的解码/预处理/编码资源，并始终保留 `GPU_MAX_HW_QUEUES=1`。
