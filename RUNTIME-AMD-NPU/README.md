# RUNTIME-AMD-NPU：AMD Ryzen AI NPU 视频推理运行时

RUNTIME-AMD-NPU 是 EasyAIoT 面向 AMD Ryzen AI（XDNA NPU）边缘设备的独立硬件运行时。视频热路径固定为：

```text
RTSP → VAAPI 硬解 → HIP GPU 预处理 → ONNX Runtime VitisAI NPU 推理 → VAAPI H.264 硬编 → RTMP 推流
```

硬件链路缺失时直接失败，不回退 CPU 推理、软件解码或软件编码；CPU 只负责 YOLO 后处理（NMS / 框解码）、告警和心跳。

## 单模块部署

只需复制 `RUNTIME-AMD-NPU/`，在目标机按下文准备系统开发包、驱动和推理 SDK。NPU 的 HIP 预处理仍需要 ROCm。使用系统 HIP 运行库或将兼容库放入本模块的 `deps/rocm/lib/`。Ryzen AI 和 XRT 安装包默认放在 `deps/packages/`。

```bash
./install_linux.sh deps
./install_linux.sh preflight
./install_linux.sh build
```

单机服务使用 `./install_linux.sh install <任务.ini> [任务名]`。默认安装到 `/opt/easyaiot/RUNTIME-AMD-NPU`，同时复制模块自带的运行库、类别文件和 `models/*.onnx`。自定义的 `EASYAIOT_AMD_NPU_DEPS_DIR` 需在运行时保持可访问。请先准备实际模型并按部署路径修改示例 INI。

接入 VIDEO 时，将此模块放到 VIDEO 同级目录，或使用上述安装目录。在 VIDEO 目录执行 `EASYAIOT_RUNTIME_TARGET=amd-npu bash scripts/ensure_runtime_cpp.sh wire` 后重建容器。内置 ONNX 权重可放在该模块的 `models/`；需要从 PT 导出时由 VIDEO 的 Python 环境提供 Ultralytics 和 ONNX。

## 适用硬件

- SoC：AMD Ryzen AI Max+ 395 / Max 395 / Max 385（Strix Halo）
- iGPU：Radeon 8060S / 8050S（`gfx1151`）
- NPU：XDNA2（`aie2p` 架构，50 TOPS，6x8）

## 已验证环境

| 项目 | 实机值 |
| :-- | :-- |
| 参考实机 | 联想百应 AI Center（192.168.1.221） |
| 硬件 | AMD Ryzen AI Max+ 395（Strix Halo） |
| iGPU | Radeon 8060S（`gfx1151`），`/dev/kfd`、`/dev/dri/renderD128` |
| NPU | XDNA2（`aie2p`，6x8，50 TOPS），BDF `0000:c6:00.1`，Firmware `1.1.2.65` |
| 系统 | Ubuntu 26.04.1 LTS，内核 `7.0.0-48-generic` |
| XRT | `2.26.89`（`/opt/xilinx/xrt`） |
| Ryzen AI C++ runtime | `ryzen-ai-runtime_1.9.0-1_amd64.deb`，ONNX Runtime `1.30.0` + VitisAI NPU EP |
| 运行时链路 | `decode_ep=vaapi-vcn-surface`、`preprocess_ep=hip-nv12-letterbox`、`infer_ep=onnxruntime-vitisai-npu-ep` |
| 实机推理 | YOLO11n 单路 25 fps 全帧推理约 `10.5 ms/次`，`errors=0` |

## 依赖目录结构

```text
RUNTIME-AMD-NPU/
├── src/                           # 本模块独立维护的源码，包含 VAAPI 编解码、HIP 预处理、队列与事件总线
├── config/
│   ├── config.example.ini
│   └── vaiml_config.json          # VAIML NPU 配置（optimize_level=2）
├── deps/
│   ├── env.sh                     # deps 脚本自动生成
│   └── ryzenai/
│       └── deployment/lib/        # ONNX Runtime + VitisAI EP + VOE/flexmlrt
├── scripts/
│   ├── setup_ryzenai_runtime.sh   # 安装 XRT、解包 Ryzen AI runtime、生成 env.sh
│   ├── amd_npu_preflight.sh       # 环境与构建依赖检查
│   ├── build_linux.sh             # 编译与测试
│   └── run_amd_npu.sh
├── systemd/easyaiot-runtime-amd-npu@.service
└── install_linux.sh
```

宿主机 XRT 默认安装在 `/opt/xilinx/xrt`；Ryzen AI 运行时解包到 `deps/ryzenai`，由 `deps/env.sh` 统一设置 `LD_LIBRARY_PATH` 与 `RYZEN_AI_INSTALLATION_PATH`。

## 1. 宿主机前置条件

### 1.1 内核驱动与 GPU 基础

- `amdgpu` / `amdkfd` 已加载：存在 `/dev/kfd` 与 `/dev/dri/renderD128`
- `amdxdna` 已加载：存在 `/dev/accel/accel0`（Ubuntu 24.04+/26.04 内核自带）
- 安装 ROCm 基础命令与 VAAPI 工具：

```bash
sudo apt-get install -y rocminfo hipcc libamdhip64-dev vainfo ffmpeg
# 确认能看到 iGPU 架构
rocminfo | grep -E "Marketing Name:|Name:[[:space:]]+gfx"
# 确认 VAAPI H.264 硬解 + 硬编码能力
vainfo --display drm --device /dev/dri/renderD128
ffmpeg -hide_banner -hwaccels | grep vaapi
ffmpeg -hide_banner -encoders | grep h264_vaapi
```

> Ubuntu 26.04 内核自带 amdgpu/amdxdna，不要额外编译 `amdgpu-dkms`（已知编译失败）；只装用户态组件即可。

### 1.2 构建依赖

```bash
sudo apt-get install -y cmake g++ pkg-config \
  libavcodec-dev libavformat-dev libavutil-dev \
  libjsoncpp-dev libcurl4-openssl-dev libva-dev
```

ONNX Runtime C++ 头文件已内置在 `3rdparty/onnxruntime/include/`，不需要系统另装。

### 1.3 NPU 用户态驱动：XRT 2.26

准备 `RAI_1.9_Linux_NPU_XRT.zip` 中的 deb 包：

```text
xrt_202620.2.26.89_24.04-amd64-base.deb
xrt_202620.2.26.89_24.04-amd64-base-dev.deb
xrt_202620.2.26.89_24.04-amd64-npu.deb
xrt_plugin.2.26.260102.59.release_24.04-amd64-amdxdna.deb
```

默认目录为 `deps/packages/RAI_1.9_Linux_NPU_XRT`，可通过 `EASYAIOT_AMD_NPU_XRT_DEBS` 指定。`./install_linux.sh deps` 会自动安装 XRT base / npu / amdxdna plugin；`base-dev` 仅做原生开发时需要。

验证：

```bash
sudo /opt/xilinx/xrt/bin/xrt-smi examine
# 期望包含：[0000:c6:00.1] | RyzenAI-npu5 | aie2p | 6x8
```

> 普通用户运行 `xrt-smi` 可能因 `MAP_LOCKED` 权限不足报 `mmap ... EAGAIN`，使用 `sudo` 或在容器中授予 `IPC_LOCK` + `memlock=unlimited` 即可。

### 1.4 Ryzen AI 1.9 C++ runtime（VitisAI EP）

准备 `ryzen-ai-runtime_1.9.0-1_amd64.deb`，默认放在 `deps/packages/`，也可用 `EASYAIOT_AMD_NPU_RUNTIME_DEB` 指定路径。该 deb 提供：

- `libonnxruntime.so.1.30.0`
- `libonnxruntime_providers_vitisai.so`
- `libonnxruntime_vitisai_ep.so`、`libonnxruntime_vitis_ai_custom_ops.so`
- `libflexmlrt.so`、`pyflexmlrt.cpython-312-x86_64-linux-gnu.so`
- VOE/VAIML 运行时配置

### 1.5 Ubuntu 26.04 兼容补齐

Ubuntu 26.04 默认没有 Python 3.12 运行库，而 `libflexmlrt.so` 依赖 `libpython3.12.so.1.0`：

```bash
# 从已安装 python3.12 的环境或 24.04 容器中获取后执行：
EASYAIOT_AMD_NPU_LIBPYTHON312=/path/to/libpython3.12.so.1.0 ./install_linux.sh deps
# 也可手工复制到 deps/ryzenai/deployment/lib/ 并建立 libpython3.12.so.1 -> libpython3.12.so.1.0 软链
```

`video-service` 容器为 Ubuntu 26.04 精简环境，若启动时缺 `libncurses.so.6`，把宿主机的 `libncurses.so.6` 复制到 `deps/ryzenai/deployment/lib/libncurses.so.6`（并保持软链）即可，容器以只读方式挂载该目录。

## 2. 一键准备、检查与编译

```bash
cd RUNTIME-AMD-NPU
./install_linux.sh deps       # 安装 XRT、解包 Ryzen AI runtime、生成 deps/env.sh
./install_linux.sh preflight  # 检查设备/驱动/VAAPI/XRT/VitisAI EP/构建依赖
./install_linux.sh build      # 编译 build/RUNTIME 并运行 ctest
```

构建脚本会从 `rocminfo` 自动识别 GPU 架构（默认回退 `gfx1151`），使用内置 ORT 头文件与 `deps/ryzenai` 的 VitisAI 库；产物包括 `build/RUNTIME`、`build/VERSION`、`deploy.env`。

常用环境变量：

| 变量 | 说明 | 默认值 |
| :-- | :-- | :-- |
| `EASYAIOT_AMD_NPU_DEPS_DIR` | 依赖根目录 | `RUNTIME-AMD-NPU/deps` |
| `EASYAIOT_AMD_NPU_RYZENAI_ROOT` | Ryzen AI runtime 根目录 | `deps/ryzenai` |
| `EASYAIOT_AMD_NPU_ORT_ROOT` | ONNX Runtime 根目录 | `deps/ryzenai/deployment` |
| `EASYAIOT_AMD_NPU_VAIP_CONFIG` | NPU 配置文件 | `config/vaiml_config.json` |
| `EASYAIOT_AMD_NPU_RUNTIME_DEB` | Ryzen AI runtime deb 路径 | `deps/packages/ryzen-ai-runtime_1.9.0-1_amd64.deb` |
| `EASYAIOT_AMD_NPU_XRT_DEBS` | XRT deb 目录 | `deps/packages/RAI_1.9_Linux_NPU_XRT` |
| `EASYAIOT_AMD_NPU_LIBPYTHON312` | 兼容用 libpython3.12 路径 | 空 |
| `EASYAIOT_AMD_NPU_DEVICE` | NPU 设备节点 | `/dev/accel/accel0` |
| `EASYAIOT_AMD_NPU_VAAPI_DEVICE` | VAAPI 渲染节点 | `/dev/dri/renderD128` |

`preflight` 会硬性检查：`/dev/kfd`、`/dev/dri/renderD128`、`/dev/accel/accel0`、`rocminfo`、`hipcc`、`ffmpeg`、VAAPI H.264 硬解/硬编、XRT 核心库、`libflexmlrt.so` 的 `libpython3.12` 依赖、VitisAI EP、`vaiml_config.json`，以及 `--build` 模式下的编译依赖。

## 3. 任务配置

复制 [config/config.example.ini](config/config.example.ini)，至少修改 RTSP、模型、输出流地址和端口，并保留 `[npu]` 段：

```ini
[ai]
enable = true
model_path = /opt/easyaiot/RUNTIME-AMD-NPU/models/yolov11n.onnx
classes_path = /opt/easyaiot/RUNTIME-AMD-NPU/models/coco.names
model_id = -2
frame_skip = 1

[npu]
config_file = /opt/easyaiot/RUNTIME-AMD-NPU/config/vaiml_config.json
cache_dir = /opt/easyaiot/RUNTIME-AMD-NPU/config/.vitisai-cache
device = /dev/accel/accel0
require_npu = true

[amd]
vaapi_device = /dev/dri/renderD128
require_vaapi = true
require_rocm = true
require_vaapi_encode = true
encoder = h264_vaapi
```

要点：

- 模型必须是静态输入 `[1,3,H,W]` 的 ONNX；`require_npu=true` 表示不允许回退 CPU。
- 输出算法流的分辨率、帧率、码率均跟随输入流，不再使用配置中的自定义值。
- 首次启动会用 VitisAI 对模型做离线编译（CPU 高占用约 5~10 分钟），结果缓存在 `[npu] cache_dir`（参考实机默认 `config/.vitisai-cache/<model_id>_<model_name>.rai`），之后启动直接复用。
- 当前 `vaiml_config.json` 使用 VAIML target（`optimize_level=2`）；在参考实机（联想百应 AI Center）的 YOLO11n 上验证通过，旧 VAIP 流程对该模型不适用。
- NPU 编译期间不要重启任务；进程存活即视为健康，等待编译完成即可。

## 4. 独立运行与部署

```bash
cd RUNTIME-AMD-NPU
./install_linux.sh preflight
./install_linux.sh build
cp config/config.example.ini ./amd-npu-gate.ini
# 修改 rtsp_url / rtmp_url / model_path / classes_path / control_port / [npu]
sudo ./install_linux.sh install ./amd-npu-gate.ini gate-a
./install_linux.sh status gate-a
```

`install` 会校验配置包含 `.onnx`、`require_vaapi=true`、`require_rocm=true`、`require_npu=true`、`encoder=h264_vaapi`，且 `[npu] config_file` 指向存在的 NPU 配置文件，然后执行 `preflight`、安装二进制并启动 systemd 实例。手工运行：

```bash
source deps/env.sh
./build/RUNTIME ./amd-npu-gate.ini
```

## 5. VIDEO 本机编排与容器部署

VIDEO 的 `amd-npu` 目标对接 `RUNTIME-AMD-NPU`；`amd` 目标保留给 `RUNTIME-AMD-GPU`。写入挂载与 `.env.docker`：

```bash
EASYAIOT_RUNTIME_TARGET=amd-npu bash VIDEO/scripts/ensure_runtime_cpp.sh wire
# 使用预构建 AMD 镜像时可加 EASYAIOT_RUNTIME_VIDEO_IMAGE=video-service:amd
# 若该环境已有其他 compose 组合，按现有方式重建 video-service 即可；只需重建 video-service
```

`ensure_runtime_cpp.sh` 会生成 `.docker-compose.runtime.override.yaml` 并写入以下关键项（同机 GPU 运行时已编译时也会同时挂载）：

- 挂载：NPU 模块、可写的 `config/`、Ryzen AI 和 XRT。HIP 使用系统运行库或本模块的 `deps/rocm/lib`。
- 设备：`/dev/kfd`、`/dev/dri`、`/dev/accel/accel0`
- 权限：`security_opt: seccomp:unconfined`、`cap_add: IPC_LOCK`、`ulimits.memlock: -1`
- 环境：`EASYAIOT_RUNTIME_TARGET=amd-npu`、`RUNTIME_AMD_NPU_BIN=/opt/easyaiot/RUNTIME-AMD-NPU/build/RUNTIME`、`RUNTIME_AMD_NPU_CONFIG_DIR`、`RUNTIME_AMD_NPU_CLASSES_PATH`、`RUNTIME_AMD_NPU_CONFIG_FILE`、`RUNTIME_AMD_NPU_CACHE_DIR`、`RUNTIME_AMD_NPU_DEVICE`、`EASYAIOT_AMD_NPU_DEPS_DIR`（依赖根）、`EASYAIOT_AMD_NPU_RYZENAI_ROOT` / `RYZEN_AI_INSTALLATION_PATH`（Ryzen AI 根）、`XILINX_XRT`、`GPU_MAX_HW_QUEUES=1`

> 多进程共存时必须保持 `GPU_MAX_HW_QUEUES=1`，避免之前 AMD iGPU 持续 100% 占用的问题。WEB 新建任务时选择“AMD NPU · Ryzen AI + VAAPI + HIP + VitisAI”即可使用 NPU 推理；选择“AMD GPU”则走 `RUNTIME-AMD-GPU`。

## 6. 验收

查询任务控制端口 `/health`（端口为 `[task] control_port`，默认 8000 或任务分配端口）：

```bash
curl -s http://127.0.0.1:<control_port>/health
```

期望关键字段：

```json
{
  "status": "ok",
  "runtime": "RUNTIME-AMD-NPU",
  "decode_ep": "vaapi-vcn-surface",
  "preprocess_ep": "hip-nv12-letterbox",
  "infer_ep": "onnxruntime-vitisai-npu-ep",
  "errors": 0
}
```

实机验证（联想百应 AI Center，YOLO11n，`frame_skip=1`）：

- 解码约 25 fps，NPU 推理约 25 次/秒，单次约 `10.5 ms`
- 以“推理次数 × 单次耗时”估算 NPU 占空比约 `26%`
- SRS 上 `t6_*` 画框流正常推送，`errors=0`

## 7. 常见问题

| 症状 | 原因 / 处理 |
| :-- | :-- |
| `xrt-smi` 报 `mmap ... EAGAIN` | 普通用户缺少 `MAP_LOCKED` 权限；用 `sudo`，或在容器中增加 `cap_add: IPC_LOCK` 与 `ulimits.memlock: -1` |
| 容器内缺 `libncurses.so.6` | 宿主机复制该库到 `deps/ryzenai/deployment/lib/` 并保留软链 |
| 缺 `libpython3.12.so.1.0` | Ubuntu 26.04 设置 `EASYAIOT_AMD_NPU_LIBPYTHON312` 后重跑 `./install_linux.sh deps`，或手工复制到 `deployment/lib/` |
| 容器内 `xrt-smi` 缺 `libboost_filesystem.so.1.83.0` | 仅 CLI 工具缺依赖，核心 XRT 库不受影响；需要容器内跑 `xrt-smi` 时再从宿主机复制 boost 1.83 库 |
| 首次推理等待很久 | VitisAI 正在离线编译模型（约 5~10 分钟），缓存在 `[npu] cache_dir`；等待完成，勿重启任务 |
| 切换模型后又要编译 | 缓存按模型/文件命名区分；新模型首次编译一次后即缓存 |
| 发生子图回退或 CPU 推理 | 检查 ONNX 是否为静态 `[1,3,H,W]`、是否含 NPU 不支持的算子；`require_npu=true` 会拒绝回退 |
| GPU 持续 100% 占用 | 确认进程环境含 `GPU_MAX_HW_QUEUES=1`，并检查是否多个 RUNTIME 进程共享 HIP |
| 任务启动但 H.264 流无画面 | 检查 `vainfo` 与 `h264_vaapi` 是否可用、`/dev/dri/renderD128` 是否挂载；运行时不会回退软件编码 |

## 8. 与 RUNTIME-AMD-GPU 的关系

- `RUNTIME-AMD-GPU`（MIGraphX）与 `RUNTIME-AMD-NPU`（VitisAI）是两条独立运行时，共用 AMD iGPU 的 VAAPI 解码/编码与 HIP 预处理，推理分别落在 iGPU 与 XDNA NPU。
- 两者驱动与用户态库依赖互不覆盖，可同时保留；VIDEO 的 `amd` 目标对应 `RUNTIME-AMD-GPU`，`amd-npu` 目标对应 `RUNTIME-AMD-NPU`，可在 WEB 新建任务时按任务选择。
- 多进程共存或叠加 GPU/NPU 任务时，仍需保留 `GPU_MAX_HW_QUEUES=1`，并按实测评估 iGPU 与 NPU 负载。
