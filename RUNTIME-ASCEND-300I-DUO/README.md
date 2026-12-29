# RUNTIME-ASCEND-300I-DUO

面向 Atlas 300I Duo 推理卡（内部 SoC 为 `Ascend310P3`，芯片组 `Ascend310P`，单卡双芯片）的本机实时视频运行时。使用对应的 CANN Toolkit、驱动与算子包。VDEC 通道编号为 0 到 255，`vdec_channel=auto` 时自动选取空闲通道；VPC 输出与静态 AIPP 输入宽度须为 16 的倍数，VDEC 使用线性 NV12 帧（`HI_COMPRESS_MODE_NONE` / `HI_VIDEO_FORMAT_LINEAR`）。

## 接入 WEB「边缘计算」（可选）

本机推理任务可独立运行。需要在中心查看盒子状态时，按[边缘纳管说明](../RUNTIME/edge-management.md)准备 `edge.json`，在仓库根目录执行以下命令。

```bash
sudo bash RUNTIME-ASCEND-300I-DUO/install_linux.sh edge-check ./edge.json
sudo bash RUNTIME-ASCEND-300I-DUO/install_linux.sh edge-enable ./edge.json
```

## 业务价值

Atlas 300I Duo 单卡集成两颗 `Ascend310P3` 芯片。本运行时把解复用、DVPP 硬解、VPC 预处理和 AscendCL 推理留在卡上，原始视频无需上传中心，适合园区、工厂、门店、加油站等需要本地实时告警的场景。

- **双芯片不浪费**：一个进程绑定一颗芯片，VIDEO 对多路视频默认按 `device_id=0/1` 轮询分配，两颗芯片并行分析，避免单卡只用到一半算力。
- **更低带宽与响应时延**：DVPP VDEC 直接解 H.264/H.265，推理在本机完成，仅回传检测结果、告警和心跳，降低上行带宽、CPU 负载和告警时延。
- **模型与任务复用**：每路独立进程最多挂载 16 个 `.om`，`vdec_channel=auto` 自动选空闲通道，`decoder=auto` 在 VDEC 不可用时回退 FFmpeg 软解；既有 `Ascend310P3` OM 资产可直接复用。
- **可观测、可验收**：`/health` 返回 `device_id`、`device_count`、`decode_ep` 和帧计数，`/metrics` 暴露吞吐与错误，`/stop` 支持优雅停止。`core` 提供的实机上双芯片各完成 984 帧解码与推理且零错误，preflight 均输出 `VDEC_OK`。

本模块已随仓库附带 `3rdparty/cpp-httplib/httplib.h`，可单独拷贝本目录到目标机构建；也可以安装提供 `cpp-httplib` pkg-config 配置的开发包，或构建时传入 `-DEASYAIOT_HTTPLIB_DIR=/包含httplib.h的目录`。

## 单机部署

### 仅运行时（systemd）

在目标机准备对应芯片的 CANN Toolkit、驱动和算子包。构建需要 C++17、CMake（3.16 及以上即可）、pkg-config、FFmpeg、libcurl 和 JsonCpp 开发包。非默认 CANN 安装可用 `ASCEND_CANN_ENV` 指定 `set_env.sh`。

通过 `npu-smi info -m` 确认 SoC 为 `Ascend310P3`，`npu-smi info -t product -i <NPU ID>` 确认产品类型为 `Atlas 300I Duo`（部分机器 NPU ID 不是 0，可用 `npu-smi info -l` 查询），并用 `Ascend310P3` 编译 OM。`atc` 依赖带 numpy 的 Python。若缺少 `RUNTIME/models/yolov8n.onnx`，可按 [RUNTIME 的模型导出说明](../RUNTIME/README.md) 生成。

```bash
bash RUNTIME-ASCEND-300I-DUO/install_linux.sh build
bash RUNTIME-ASCEND-300I-DUO/install_linux.sh preflight
bash RUNTIME-ASCEND-300I-DUO/scripts/convert_om.sh RUNTIME/models/yolov8n.onnx RUNTIME-ASCEND-300I-DUO/models/yolov8n.om Ascend310P3 images 640 640
cp RUNTIME-ASCEND-300I-DUO/config/config.example.ini RUNTIME-ASCEND-300I-DUO/config/gate-a.ini
```

在完整仓库根目录可先用内置视频验证硬解和推理。默认逐帧推理，运行至文件结束后检查输出中的 `decoded_frames` 和 `inferred_frames` 均为 984，`decode_errors` 为 0。

```bash
cd RUNTIME-ASCEND-300I-DUO
sed 's|^rtsp_url=.*|rtsp_url=../../VIDEO/video/video2.mp4|' config/config.example.ini > config/smoke.ini
bash install_linux.sh run config/smoke.ini
cd ..
```

编辑 `gate-a.ini` 中的 RTSP、模型和告警地址后安装任务。

```bash
sudo bash RUNTIME-ASCEND-300I-DUO/install_linux.sh install RUNTIME-ASCEND-300I-DUO/config/gate-a.ini gate-a
bash RUNTIME-ASCEND-300I-DUO/install_linux.sh verify gate-a 8200
```

systemd 实例为 `easyaiot-runtime-ascend-300i-duo@gate-a.service`，配置目录为 `/etc/easyaiot/runtime-ascend-300i-duo/`。安装器链接源 INI，模型相对路径以源 INI 所在目录为准。可在该目录下的 `cann.env` 为服务设置 `ASCEND_CANN_ENV`。

用 `config-check <任务.ini>` 检查配置文件，或用 `run <任务.ini>` 在前台启动。每路视频对应一个实例和独立的控制端口。升级旧版 systemd 服务时，先停止原来的 `easyaiot-runtime-ascend@任务名.service`，再用本模块注册匹配芯片的任务 INI。

### 本机 WEB + VIDEO 一体机

在 300I DUO 主机安装 CANN、华为 Ascend Docker Runtime 和 Docker 后，可用 edge 形态在同一台主机完成摄像头接入、实时分析、告警闭环：

```bash
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=ascend300iduo \
  bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh status
```

在 WEB 新建「实时视频分析（低时延）」任务，运行时选择 **昇腾 300I DUO · DVPP + AscendCL**。

### 仅接入本机 VIDEO

已有平台或仅需 VIDEO 编排时：

```bash
sudo EASYAIOT_RUNTIME_TARGET=ascend300iduo bash VIDEO/install_linux.sh install
```

## 集群部署

中心平台负责业务、算法任务和告警汇聚，多台 300I DUO 作为算力节点横向扩容。节点安装 CANN/驱动并部署运行时，不重复部署中心平台：

```bash
# 中心平台
sudo EASYAIOT_DEPLOY_PROFILE=standard bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh start

# 每台 300I DUO 算力节点：安装 CANN/驱动，编译并检查算力卡（不重复部署整套中心平台）
bash RUNTIME-ASCEND-300I-DUO/install_linux.sh build
bash RUNTIME-ASCEND-300I-DUO/install_linux.sh preflight

# 安装运行时到 /opt/easyaiot/RUNTIME-ASCEND-300I-DUO；可选先转换内置 YOLOv8n OM，install-runtime 会一并复制已有 models/*.om 和 *.names
bash RUNTIME-ASCEND-300I-DUO/scripts/convert_om.sh RUNTIME/models/yolov8n.onnx RUNTIME-ASCEND-300I-DUO/models/yolov8n.om Ascend310P3 images 640 640
sudo bash RUNTIME-ASCEND-300I-DUO/install_linux.sh install-runtime
```

在中心 WEB「集群管理 → 服务器节点」通过 SSH 纳管节点，平台自动安装 Agent；在「算法任务」新建「实时视频分析（低时延）」，运行时选择 **昇腾 300I DUO · DVPP + AscendCL**，调度策略选择「指定节点」并选中该 300I DUO 节点。节点上多路视频默认按 `device_id=0/1` 轮询分配双芯片，告警和任务心跳通过 HTTP 回传中心 VIDEO。

## 双芯片调度

Atlas 300I Duo 的 CANN 设备号为 `0` 和 `1`，分别对应两颗 `Ascend310P3`。一个 RUNTIME 进程通过 `[ascend] device_id` 绑定一颗芯片，因此单进程只使用其中一颗；多路视频由多个进程并行即可同时使用两颗芯片。

VIDEO 为 `ascend300iduo` 生成任务 INI 时默认按 `0`、`1` 轮询分配 `device_id`，同一任务下多路摄像头会自动分散到两颗芯片；`vdec_channel=auto` 在每个进程内自动选取空闲 VDEC 通道。需要将全部任务固定在某一颗芯片时，设置 `RUNTIME_ASCEND_300I_DUO_DEVICE_ID=0` 或 `1`；需要调整轮询芯片数时设置 `RUNTIME_ASCEND_300I_DUO_DEVICE_COUNT`（1–16，默认 2）。Docker 部署的 `ASCEND_VISIBLE_DEVICES` 默认放通 `0,1` 两颗芯片。

`/health` 返回 `device_id` 和 `device_count`，可直接确认每个实例实际绑定的芯片。验证双芯片并行时，可复制两份配置分别使用 `device_id=0`、`device_id=1` 和不同 `control_port` 同时启动：

```bash
cd RUNTIME-ASCEND-300I-DUO
sed -e 's|^rtsp_url=.*|rtsp_url=../../VIDEO/video/video2.mp4|' -e '/^\[ascend\]/,/^\[task\]/ s|^device_id=.*|device_id=0|' -e 's|^control_port=.*|control_port=8200|' config/config.example.ini > config/smoke0.ini
sed -e 's|^rtsp_url=.*|rtsp_url=../../VIDEO/video/video2.mp4|' -e '/^\[ascend\]/,/^\[task\]/ s|^device_id=.*|device_id=1|' -e 's|^control_port=.*|control_port=8201|' config/config.example.ini > config/smoke1.ini
bash install_linux.sh run config/smoke0.ini & bash install_linux.sh run config/smoke1.ini & wait
```

两个进程都应完成全部 984 帧推理且 `decode_errors` 为 0；运行期间 `curl http://127.0.0.1:8200/health` 与 `curl http://127.0.0.1:8201/health` 分别返回 `device_id` 为 0 和 1、`device_count` 为 2。

## 算法任务

在安装 VIDEO 时设置 `EASYAIOT_RUNTIME_TARGET=ascend300iduo`。在 WEB 摄像头的算法任务中选择 **昇腾 300I DUO · DVPP + AscendCL**，创建本机实时低时延任务，选择为目标 SoC 编译的 OM。内置 YOLOv8n 默认读取本模块的 `models/yolov8n.om`，也可通过 `RUNTIME_ASCEND_300I_DUO_MODEL_PATH` 指定。

旧任务值 `ascend` 会根据 VIDEO 配置或本机芯片自动识别；Atlas 300I Duo 机器会识别为 `ascend300iduo`。升级时把自定义二进制、模型和配置路径改为 `RUNTIME_ASCEND_300I_DUO_BIN`、`RUNTIME_ASCEND_300I_DUO_MODEL_PATH` 和 `RUNTIME_ASCEND_300I_DUO_CONFIG_DIR`。

## 视频和模型约束

- 输入支持 H.264/H.265 的 RTSP 或本地视频，要求 8 位 4:2:0、偶数宽高，范围为 128×128 到 4096×4096。RTSP 使用 TCP；RTSP live 流直接使用 SDP 轨道信息，跳过耗时的 `avformat_find_stream_info` 探测。
- 使用未融合 NMS 的静态 YOLOv8/YOLO11 检测模型。导出 ONNX 时使用 RGB FP32 的 NCHW 输入和 batch 1，输出为 `[1,4+C,N]` 或 `[1,N,4+C]`。转换脚本插入 NV12 AIPP，并输出 FP32。类别文件顺序应与训练标签一致。
- 可向转换脚本追加 `bt709-limited`（默认）、`bt601-limited`、`bt709-full` 或 `bt601-full`，使 AIPP 匹配视频色域。
- 一路任务最多挂载 16 个 OM。通过 `model_path_1`、`classes_path_1` 和 `model_id_1` 等配置附加模型。
- 本机控制端点包含 `/health`、`/metrics` 和 `/detections`。首帧推理成功且解码持续推进时，`/health` 返回 HTTP 200，`runtime_target` 为 `ascend300iduo`，`soc` 为 `Ascend310P3`，并包含当前实例的 `device_id` 与可用 `device_count`。
- 解码方式由 `[ascend] decoder` 控制：`auto`（默认，优先 DVPP VDEC，创建失败时回退 FFmpeg 软解码）、`dvpp`（仅 DVPP VDEC）、`ffmpeg`（仅 FFmpeg 软解码）。软解码后的 NV12 帧仍经过 DVPP VPC 与 AscendCL 推理，`/health` 的 `decode_ep` 为 `ffmpeg-soft`。`preflight`/`--check-device` 会探测 VDEC 并输出 `ASCEND_PREFLIGHT_OK <SoC> VDEC_OK` 或 `VDEC_UNAVAILABLE <错误>`。

[CANN 安装指南](https://www.hiascend.com/en-sg/document/detail/en/CANNCommunityEdition/850/softwareinst/instg/instg_0008.html) · [ATC 芯片型号参数](https://www.hiascend.com/document/detail/zh/CANNCommunityEdition/910beta3/devaids/atctool/atlasatcparam_16_0036.html)
