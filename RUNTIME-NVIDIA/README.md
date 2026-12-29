# RUNTIME-NVIDIA：把视频 AI 热路径留在 NVIDIA GPU

RUNTIME-NVIDIA 是 EasyAIoT 面向 NVIDIA 边缘盒子的独立硬件运行时。它不是通用 RUNTIME 打开一个 CUDA 开关，也不把解码后的图像下载到 CPU 再上传。VIDEO 负责统一管理摄像头、模型、任务和告警，本模块把每一帧沿着 **NVDEC → CUDA → TensorRT** 的设备内存路径执行；硬件链路缺一项即退出，不启用 ONNX Runtime、CPU 推理或软件解码。

“零内存”在这里有明确工程含义：热路径零主机帧拷贝、启动期预分配、固定容量环形队列、无逐帧设备内存申请和无无界缓存；它不代表程序不占 RAM 或显存。

## 接入 WEB「边缘计算」（可选）

本机推理任务可独立运行。需要在中心查看盒子状态时，按[边缘纳管说明](../RUNTIME/edge-management.md)准备 `edge.json`，在仓库根目录执行以下命令。

```bash
sudo bash RUNTIME-NVIDIA/install_linux.sh edge-check ./edge.json
sudo bash RUNTIME-NVIDIA/install_linux.sh edge-enable ./edge.json
```

## 硬件价值如何真正变成吞吐

```text
RTSP H.264/H.265/AV1
          │
          ▼
NVDEC 硬解 ── CUDA/NV12 surface（不下载主存）
          │
          ▼
固定 Decode Ring ──► 轮询分发 ─┬─ CUDA Stream 0 / TensorRT Context 0
                               ├─ CUDA Stream 1 / TensorRT Context 1
                               └─ 可按实测扩展更多流
                                         │
CUDA NV12→RGB + Letterbox + Normalize ──┘
                                         │
                         enqueueV3 + CUDA Graph
                                         ▼
固定 Result Ring ──► MQTT → iot-sink / edge HTTP hook
```

- **NVDEC 与 CUDA 解耦**：视频解码使用独立硬件引擎，NV12 surface 以引用穿过解码环形队列；推理完成后立即释放 surface，不让告警网络请求占住解码池。
- **融合预处理**：一个 CUDA kernel 完成 NV12→RGB、等比例缩放、填充、归一化和 NCHW 写入，输出直接是 TensorRT 输入地址。
- **权重只加载一次**：每个模型只有一个 `ICudaEngine`；并发通道各自拥有 `IExecutionContext`、非默认 CUDA stream 和预分配 I/O，避免用多线程重复加载整份权重。
- **CUDA Graph**：静态 engine 在启动时预热并捕获 `enqueueV3` 与输出拷贝，减少小模型多 kernel 的 CPU 发射开销。模型包含数据依赖控制流、无法捕获时会明确失败，用户可显式设置 `cuda_graph=false`，但不会切到 CPU。
- **锁住内存上限**：Decode、每条 Infer lane、Result 都是固定容量 ring；慢消费者只淘汰最旧帧，实时任务不会因为积压不断增大内存。
- **多路与多模型**：多路 RTSP 使用多份配置/多 systemd 实例；每份配置可通过 `model_path_1`、`model_path_2` 继续挂载多个 TensorRT engine。GPU 选择、推理流数和队列深度均按盒子调优。

实际帧率取决于 GPU 型号、功耗模式、engine 精度与 shape、码流分辨率、并发路数和温度。项目不写脱离硬件实测的固定 FPS；`/metrics` 返回真实推理耗时、帧数、丢帧与预分配字节数。

## 严格契约

1. Linux 主机必须提供可用 NVIDIA Driver、CUDA Runtime、TensorRT 10+ 和对应平台的硬解组件。
2. 只接受在目标盒子上构建并验收的静态 `.engine` / `.plan`；输入必须为 `[1,3,H,W]` FP16/FP32，输出支持 `[1,84,N]`、`[1,N,84]` 或融合后 `[1,N,6]`。
3. 运行时不读取 `.onnx`、`.pt`、`.rknn` 或 `.bmodel`。ONNX 只允许作为离线构建 engine 的输入。
4. 当前版本只开放 realtime 任务；当前热路径不生成叠框视频和证据图。`enable_rtmp=true` 会失败，不会偷偷调用软件编码。
5. 独显使用 FFmpeg CUDA/NVDEC。Jetson Orin 使用 JetPack 的 GStreamer、NvBufSurface 和 CUDA EGL 互操作。

## Jetson AGX Orin 实机部署

实测环境为 L4T R36.4.3、CUDA 12.6、TensorRT 10.3、SM 8.7。在盒子上用 YOLOv8n FP16、CUDA Graph 和两个进程并发验证了两路 1080p 30 FPS 的本地 RTSP 样例（H.264、H.265 各一路）。30 秒采样结束时，每路解码和推理均为 907 帧，队列丢帧和错误计数均为 0。

构建脚本识别 Tegra 设备树，选择 Jetson 后端。盒子需装有 JetPack 的 CUDA、TensorRT、Multimedia API 和 NVIDIA GStreamer 插件，以及以下编译依赖。

```bash
sudo apt-get install cmake g++ pkg-config libcurl4-openssl-dev libjsoncpp-dev \
  libgstreamer1.0-dev libgstreamer-plugins-base1.0-dev gstreamer1.0-tools \
  gstreamer1.0-plugins-good gstreamer1.0-plugins-bad
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./install_linux.sh build
./scripts/build_engine.sh ../RUNTIME/models/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
```

Jetson 接受 H.264/H.265 RTSP（TCP）和本地 MP4 路径。运行 `cp config/config.example.ini gate-a.ini`，将副本中的 `rtsp_url`、`model_path` 和 `classes_path` 改为实机地址和绝对路径，执行 `./build/RUNTIME ./gate-a.ini`。本机验证可用 Jetson 上的 MP4 作为输入，关闭告警并留空心跳地址。文件播完会按实时流结束处理。

`nvv4l2decoder` 硬解后，`nvvidconv` 使用 VIC 将块线性图像转为 pitch-linear NV12。帧仍在 NVMM 内，EGL 将 Y、UV 平面映射给 CUDA。每帧持有对应的 GStreamer 样本，推理同步或队列淘汰后释放。配置中的 `decoder_surfaces` 控制转换池大小，`decoder` 中的 CUVID 名称仅适用于独显。

检查 `curl -fsS http://127.0.0.1:8001/metrics`，确认 `decode_ep=jetson-nvv4l2decoder-nvmm-egl`、`compute_capability=8.7`，且 `decoded` 和 `inferred` 持续增长、`errors=0`。验收后可用 `curl -X POST http://127.0.0.1:8001/stop` 停止前台进程。

可在另一终端运行 `tegrastats --interval 1000`，对比拉流前和推理时的读数。NVDEC 对应硬件解码，VIC 对应 NV12 布局转换，GR3D_FREQ 反映 GPU 活动。结合本进程的 `/metrics` 判断推理是否持续运行。CPU 仍负责 RTSP 收包、任务调度和检测框后处理。当前推理使用 GPU 上的 TensorRT FP16 和 CUDA Graph，未启用 DLA。

运行硬件冒烟测试时，提供至少 10 秒的视频或持续可用的 RTSP 流。脚本会关闭告警、启动临时任务、验证解码与推理计数并停止进程。

```bash
python3 tests/jetson_smoke.py ./models/yolov8n-nvidia-fp16.engine /path/to/sample.mp4
```

## 单体与集群部署

### 单体模式：只装运行时

Jetson 为 ARM64 + JetPack，先按上文安装编译依赖；`install_linux_arm.sh` 没有 `nvidia` 子命令，因此单机纯运行时直接在本目录执行：

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./install_linux.sh build
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
cp config/config.example.ini ./jetson-gate-a.ini
# 填写 rtsp_url；model_path 指向上面 .engine 的绝对路径，classes_path 使用绝对路径；保持 enable_rtmp=false
sudo ./install_linux.sh install ./jetson-gate-a.ini gate-a
./install_linux.sh status gate-a
curl -fsS http://127.0.0.1:8001/metrics   # decode_ep=jetson-nvv4l2decoder-nvmm-egl、compute_capability=8.7、errors=0
```

### 单体模式：一台盒子跑 WEB + VIDEO + RUNTIME-NVIDIA

先按上面命令在盒子上构建 TensorRT engine，再执行：

```bash
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=nvidia \
  bash .scripts/docker/install_linux_arm.sh install
bash .scripts/docker/install_linux_arm.sh status
```

### 集群模式：中心平台 + 盒子本机 VIDEO 编排

先在每台 Jetson 上完成上面的运行时编译与 TensorRT engine 构建，再执行：

```bash
# 中心平台：standard / full 均可（ARM 中心把脚本换成 install_linux_arm.sh）
sudo EASYAIOT_DEPLOY_PROFILE=standard bash .scripts/docker/install_linux.sh install

# Jetson 盒子：本机轻量管控面 + VIDEO 编排，固定 NVIDIA 运行时
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=nvidia \
  bash .scripts/docker/install_linux_arm.sh install
bash .scripts/docker/install_linux_arm.sh status
```

TensorRT engine 与目标盒子 GPU 架构、TensorRT 版本强绑定，当前不通过通用 iot-node 远程分发；任务在盒子本机 WEB 创建，由本机 VIDEO 选择 **NVIDIA · NVDEC + CUDA Graph + TensorRT**。中心平台承载共享业务服务，盒子保留本机 VIDEO 编排与 NVDEC → CUDA → TensorRT 推理。

### 业务价值

- **数据留在现场、时延更低**：NVDEC 硬解、CUDA 预处理与 TensorRT 推理全部在 Jetson 本机 GPU 完成，原始视频不回传，只上报告警、心跳与状态；降低上行带宽与告警时延，满足隐私合规要求，上行中断时仍可继续本地检测。
- **单体交付最轻**：只装运行时适合无人值守点位；WEB + VIDEO + RUNTIME-NVIDIA 一体机适合需要本地界面和任务编排的单个门店、工地或产线，不依赖中心平台，部署与复制成本最低。
- **集群横向扩展**：中心平台提供共享业务服务，每台 Jetson 盒子保留本机 VIDEO 编排和就近推理；按点位增加盒子即可扩容，不放大中心 GPU 负载，单台盒子或单路故障不影响其他站点。
- **实测有据**：已实机验证的 AGX Orin（L4T R36.4.3 / CUDA 12.6 / TensorRT 10.3 / SM 8.7）并发两路 1080p 30 FPS RTSP（H.264 + H.265），30 秒各解码并推理 907 帧，队列丢帧与错误均为 0；实际容量以目标盒子的 `/metrics` 为准。缺少 NVDEC、CUDA、TensorRT 或 GStreamer 插件时启动直接失败，不回退 CPU 或软件解码。

## 通用部署流程

独显主机需要 NVIDIA 驱动、CUDA Toolkit（含 `nvcc`）、TensorRT 10+（头文件、动态库与 `trtexec`）、CMake、C++17 编译器、`pkg-config`、libcurl、JsonCpp 开发包，以及暴露 `cuda` 硬件加速和 `*_cuvid` 解码器的 FFmpeg（编译依赖 `libavformat-dev`、`libavcodec-dev`、`libavutil-dev`）。RTX 3090 实机验证组合为 Ubuntu 22.04、Driver 580.196.07、CUDA 12.9、TensorRT 10.16.1.11、FFmpeg 4.4.2。`preflight` 会检查上述动态库、FFmpeg NVDEC/CUDA 能力和编译工具。

先把 ONNX 在实际盒子上固化成 TensorRT engine。engine 与 GPU 架构和 TensorRT 版本相关，不应从另一台机器盲目复制：

```bash
cd RUNTIME-NVIDIA
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh preflight
./install_linux.sh build
```

目标 GPU 对 INT8 友好时，可使用带显式 Q/DQ 节点的量化 ONNX，或额外传入离线生成的校准缓存：

```bash
./scripts/build_engine.sh /path/to/yolov8n-qdq.onnx ./models/yolov8n-nvidia-int8.engine int8
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-int8.engine int8 /path/to/calibration.cache
```

量化和校准仍在部署阶段完成；在线任务只反序列化静态 engine，不现场转换模型。

复制配置，只需填写摄像头和 engine：

```bash
cp config/config.example.ini ./gate-a.ini
./install_linux.sh install ./gate-a.ini gate-a
```

再加摄像头无需改脚本：

```bash
./install_linux.sh add gate-b ./gate-b.ini
./install_linux.sh status gate-a
./install_linux.sh status gate-b
```

每个任务使用自己的 `control_port`：

```bash
curl http://127.0.0.1:8001/health
curl http://127.0.0.1:8001/metrics
curl -X POST http://127.0.0.1:8001/stop
```

健康数据会明确给出 GPU 名称、Compute Capability、NVDEC/CUDA/TensorRT 端点、CUDA Graph 状态、推理通道数和各环形队列丢帧数。

独显主机可用冒烟脚本验证硬件链路。脚本会关闭告警、启动临时任务，检查 `decode_ep=nvdec-cuda-surface`、解码与推理计数持续增长和 `errors=0`；加 `--require-no-drops` 还会要求全部环形队列零丢帧。实时 RTSP 流建议至少持续 10 秒：

```bash
python3 tests/nvidia_smoke.py ./models/yolov8n-nvidia-fp16.engine rtsp://user:password@camera/stream --seconds 10 --require-no-drops
```

## RTX 2080 Ti / 3090 / 4090 D / 5060 Ti 单机与集群部署

四档已实机验证的独显覆盖不同预算和算力需求。TensorRT engine 与 GPU 架构和 TensorRT 版本严格绑定，必须在实际卡上构建：

```bash
nvidia-smi --query-gpu=name,compute_cap --format=csv,noheader
# RTX 2080 Ti -> 7.5; RTX 3090 -> 8.6; RTX 4090 D -> 8.9; RTX 5060 Ti -> 12.0
```

### 单机部署（只安装 RUNTIME-NVIDIA）

**RTX 2080 Ti（Turing · SM 7.5）**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cp config/config.example.ini ./nvidia-2080ti-gate-a.ini
# 将 rtsp_url、model_path（/绝对路径/RUNTIME-NVIDIA/models/yolov8n-nvidia-fp16.engine）和 classes_path 改为绝对路径
./install_linux.sh install ./nvidia-2080ti-gate-a.ini gate-a
./install_linux.sh status gate-a
```

**RTX 3090（Ampere · SM 8.6）**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cp config/config.example.ini ./nvidia-3090-gate-a.ini
# 将 rtsp_url、model_path（/绝对路径/RUNTIME-NVIDIA/models/yolov8n-nvidia-fp16.engine）和 classes_path 改为绝对路径
./install_linux.sh install ./nvidia-3090-gate-a.ini gate-a
./install_linux.sh status gate-a
curl -fsS http://127.0.0.1:8001/metrics   # decode_ep=nvdec-cuda-surface、compute_capability=8.6、errors=0
```

**RTX 4090 D（Ada Lovelace · SM 8.9）**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cp config/config.example.ini ./nvidia-4090d-gate-a.ini
# 将 rtsp_url、model_path（/绝对路径/RUNTIME-NVIDIA/models/yolov8n-nvidia-fp16.engine）和 classes_path 改为绝对路径
./install_linux.sh install ./nvidia-4090d-gate-a.ini gate-a
./install_linux.sh status gate-a
```

**RTX 5060 Ti（Blackwell · SM 12.0）**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cp config/config.example.ini ./nvidia-5060ti-gate-a.ini
# 将 rtsp_url、model_path（/绝对路径/RUNTIME-NVIDIA/models/yolov8n-nvidia-fp16.engine）和 classes_path 改为绝对路径
./install_linux.sh install ./nvidia-5060ti-gate-a.ini gate-a
./install_linux.sh status gate-a
```

RTX 5060 Ti 属于 Blackwell（SM 12.0），需要支持该架构的驱动、CUDA 和 TensorRT 10+；不支持时 preflight 或 engine 构建会明确失败，不会回退到 CPU 或软件解码。多卡主机用 `CUDA_VISIBLE_DEVICES` 选择构建卡，用配置 `[nvidia]` 的 `cuda_device` 选择运行卡。

RTX 3090 实机基线（Ubuntu 22.04 / Driver 580.196.07 / CUDA 12.9 / TensorRT 10.16.1.11 / FFmpeg 4.4.2 / SM 8.6）：YOLOv8n FP16 engine 在 3090 上构建（trtexec 实测 GPU 延迟约 0.50 ms/帧）；双进程并发两路 1080p 30 FPS RTSP（H.264 + H.265）30 秒，分别解码 910 / 推理 909 帧（停止瞬间 1 帧在途）与解码/推理 925 帧，所有环形队列丢帧与错误计数均为 0，`nvidia-smi` 显示 GPU 利用率约 6%、显存约 1.5GB；单路 720p 30 FPS 15 秒解码与推理均为 453 帧、零丢帧零错误。

**业务价值**

- **RTX 2080 Ti**：盘活存量或库存显卡（11GB 显存），在 720p H.264 + 480p H.265 双路实测中队列零丢帧、运行零错误，适合不采购新卡、预算敏感的存量点位改造。
- **RTX 3090**：24GB 显存与 Ampere 算力适合高分辨率、多路、多模型并行；实测两路 1080p 30 FPS（H.264 + H.265）并发零丢帧零错误且单卡负载仅约 6%，可作为园区、产线、加油站等现成 GPU 服务器的低成本落地方案。
- **RTX 4090 D**：Ada 高算力密度，10 FPS RTSP 单路 60 秒实测 YOLOv8n 推理 600 帧、零丢帧零错误，适合高分辨率、多路、低时延的园区和产线视频分析，一台可替代多台低端设备。
- **RTX 5060 Ti**：新一代主流卡，功耗与采购成本平衡，640×480 10 FPS 单路 65 秒实测解码/推理 624 帧、零丢帧零错误，适合新项目批量复制和多点位扩张。
- **单机部署**：RTSP 接入、NVDEC 解码、CUDA 预处理、TensorRT 推理和告警回调在同一台设备闭环，原始视频留在现场，不依赖中心平台即可运行，适合单店、单现场、单产线快速交付。

### 集群部署（中心平台 + GPU 节点本地 VIDEO 编排）

```bash
# 中心平台：standard 或 full，统一管理摄像头、任务、模型和告警
sudo EASYAIOT_DEPLOY_PROFILE=standard bash .scripts/docker/install_linux.sh install
```

各 GPU 节点只安装轻量本地控制面，由本地 VIDEO 执行 NVDEC + CUDA + TensorRT 任务。engine 需在各节点按实际 GPU 构建：

**RTX 2080 Ti 节点**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cd ..
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=nvidia bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh status
```

**RTX 3090 节点**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cd ..
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=nvidia bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh status
```

**RTX 4090 D 节点**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cd ..
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=nvidia bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh status
```

**RTX 5060 Ti 节点**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cd ..
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=nvidia bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh status
```

**业务价值**

- **异构显卡统一管理**：一个中心把 2080 Ti、3090、4090 D、5060 Ti 节点纳入同一套视频与算法任务体系；2080 Ti 承接存量或低码流摄像头，3090 承接现成高显存 GPU 服务器，4090 D 承担高价值高密度视频，5060 Ti 负责新增扩容，按负载排布并保护既有投资。
- **带宽与算力下沉**：解码、预处理和推理在 GPU 节点完成，中心只聚合告警、心跳和状态，减少原始视频上行流量及中心的转码与推理负担。
- **水平扩展与统一运维**：节点用同一命令扩容，各节点按自身 GPU 构建 engine，避免跨卡复制 engine 导致启动失败；摄像头、模型、任务和告警策略在中心统一配置。
