# RUNTIME-ASCEND-310B

面向 Atlas 200I/500 A2、Orange Pi AIpro 等昇腾 310B 设备（如 `Ascend310B1`、`Ascend310B4`）的本机实时视频运行时。使用对应的 CANN Toolkit、驱动与算子包。VDEC 通道编号为 0 到 127，`vdec_channel=auto` 时自动选取空闲通道。

## 接入 WEB「边缘计算」（可选）

本机推理任务可独立运行。需要在中心查看盒子状态时，按[边缘纳管说明](../RUNTIME/edge-management.md)准备 `edge.json`，在仓库根目录执行以下命令。

```bash
sudo bash RUNTIME-ASCEND-310B/install_linux.sh edge-check ./edge.json
sudo bash RUNTIME-ASCEND-310B/install_linux.sh edge-enable ./edge.json
```

## 单机与集群部署

### 单机部署（Orange Pi AIpro / Ascend310B4）

在目标机准备对应芯片的 CANN Toolkit、驱动和算子包。构建需要 C++17、CMake、pkg-config、FFmpeg、libcurl 和 JsonCpp 开发包。从完整仓库构建时可使用仓库里的 cpp-httplib 头文件。只拷贝本模块时，安装提供 `cpp-httplib` pkg-config 配置的开发包，或构建时传入 `-DEASYAIOT_HTTPLIB_DIR=/包含httplib.h的目录`。非默认 CANN 安装可用 `ASCEND_CANN_ENV` 指定 `set_env.sh`。

通过 `npu-smi info` 确认具体 SoC，并用对应型号编译 OM。下列 ATC 命令中的 `Ascend310B4` 对应 Orange Pi AIpro；其他 310B 设备（如 `Ascend310B1`）请按实际型号替换。`atc` 依赖带 numpy 的 Python；若默认 `python3` 缺少 numpy（部分 Orange Pi AIpro 镜像的 `/usr/bin/python3` 未安装），先将带 numpy 的 Python 目录加入 `PATH`，例如 `export PATH=/usr/local/miniconda3/bin:$PATH`，再运行转换脚本。

```bash
# 编译并预检：期望输出 ASCEND_PREFLIGHT_OK Ascend310B4 VDEC_OK
bash RUNTIME-ASCEND-310B/install_linux.sh build
bash RUNTIME-ASCEND-310B/install_linux.sh preflight

# 编译目标 SoC 的 OM（YOLOv8n 示例）
export PATH=/usr/local/miniconda3/bin:$PATH
bash RUNTIME-ASCEND-310B/scripts/convert_om.sh model.onnx RUNTIME-ASCEND-310B/models/yolov8n.om Ascend310B4 images 640 640

# 方式 A：单盒只装 310B4 运行时，本机 systemd 拉起任务
cp RUNTIME-ASCEND-310B/config/config.example.ini RUNTIME-ASCEND-310B/config/gate-a.ini
# 编辑 gate-a.ini 中的 RTSP、模型和告警/心跳地址
sudo bash RUNTIME-ASCEND-310B/install_linux.sh install RUNTIME-ASCEND-310B/config/gate-a.ini gate-a
bash RUNTIME-ASCEND-310B/install_linux.sh verify gate-a 8200

# 方式 B：单盒平台闭环（WEB + VIDEO + 310B 运行时；需 Docker 与 Huawei Ascend Docker Runtime）
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=ascend310b bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh status
```

systemd 实例为 `easyaiot-runtime-ascend-310b@gate-a.service`，配置目录为 `/etc/easyaiot/runtime-ascend-310b/`。安装器链接源 INI，模型相对路径以源 INI 所在目录为准。可在该目录下的 `cann.env` 为服务设置 `ASCEND_CANN_ENV`。

用 `config-check <任务.ini>` 检查配置文件，或用 `run <任务.ini>` 在前台启动。每路视频对应一个实例和独立的控制端口。升级旧版 systemd 服务时，先停止原来的 `easyaiot-runtime-ascend@任务名.service`，再用本模块注册匹配芯片的任务 INI。

### 集群部署（中心平台 + 多台 310B4 算力节点）

中心平台统一管理业务、算法任务、模型与告警；每台 310B4 节点只部署运行时与节点 Agent，由中心按「指定节点」下发任务；告警和任务心跳通过 HTTP 回传中心 VIDEO。

```bash
# 中心平台：standard / full 任选一档
sudo EASYAIOT_DEPLOY_PROFILE=standard bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh start

# 每台 310B4 算力节点：安装 CANN/驱动后编译并安装运行时就位
bash RUNTIME-ASCEND-310B/install_linux.sh build
sudo install -Dm0755 RUNTIME-ASCEND-310B/build/RUNTIME /opt/easyaiot/RUNTIME-ASCEND-310B/bin/RUNTIME
sudo install -Dm0644 RUNTIME-ASCEND-310B/scripts/cann_env.sh /opt/easyaiot/RUNTIME-ASCEND-310B/bin/cann_env.sh
bash RUNTIME-ASCEND-310B/install_linux.sh preflight

# 中心 WEB「集群管理 → 服务器节点」新建节点并填写 SSH，平台自动安装 Agent
# 中心 WEB 算法任务选择「昇腾 310B · DVPP + AscendCL」、目标 SoC 的 OM，调度策略选「指定节点」并选中该 310B4 节点
```

### 业务价值

单机部署把 DVPP 硬解、AscendCL 推理和本地告警闭环放在一台 Orange Pi AIpro 上，适合门店、工地等单点场景低成本快速试点，实测 1080p H.264 平均单帧耗时约 13.9 ms；集群部署由中心平台统一纳管任务、模型和告警，多台 310B4 节点横向扩展并行分析路数，原始视频留在边缘、仅回传告警与心跳，降低上行带宽和中心算力压力。两种形态共用同一套 RUNTIME、OM 与配置资产，可从单机试点平滑升级到多节点集群，避免重复适配和版本分叉。

## 算法任务

在安装 VIDEO 时设置 `EASYAIOT_RUNTIME_TARGET=ascend310b`。在 WEB 摄像头的算法任务中选择 **昇腾 310B · DVPP + AscendCL**，创建本机实时低时延任务，选择为目标 SoC 编译的 OM。内置 YOLOv8n 默认读取本模块的 `models/yolov8n.om`，也可通过 `RUNTIME_ASCEND_310B_MODEL_PATH` 指定。

旧任务值 `ascend` 会根据 VIDEO 配置或本机唯一可识别的芯片系列解析。升级时把自定义二进制、模型和配置路径改为 `RUNTIME_ASCEND_310B_BIN`、`RUNTIME_ASCEND_310B_MODEL_PATH` 和 `RUNTIME_ASCEND_310B_CONFIG_DIR`。

## 视频和模型约束

- 输入支持 H.264/H.265 的 RTSP 或本地视频，要求 8 位 4:2:0、偶数宽高，范围为 128×128 到 4096×4096。RTSP 使用 TCP。
- 使用未融合 NMS 的静态 YOLOv8/YOLO11 检测模型。导出 ONNX 时使用 RGB FP32 的 NCHW 输入和 batch 1，输出为 `[1,4+C,N]` 或 `[1,N,4+C]`。转换脚本插入 NV12 AIPP，并输出 FP32。类别文件顺序应与训练标签一致。
- 可向转换脚本追加 `bt709-limited`（默认）、`bt601-limited`、`bt709-full` 或 `bt601-full`，使 AIPP 匹配视频色域。
- 一路任务最多挂载 16 个 OM。通过 `model_path_1`、`classes_path_1` 和 `model_id_1` 等配置附加模型。
- 本机控制端点包含 `/health`、`/metrics` 和 `/detections`。首帧推理成功且解码持续推进时，`/health` 返回 HTTP 200。
- 解码方式由 `[ascend] decoder` 控制：`auto`（默认，优先 DVPP VDEC，创建失败时回退 FFmpeg 软解码）、`dvpp`（仅 DVPP VDEC）、`ffmpeg`（仅 FFmpeg 软解码）。软解码后的 NV12 帧仍经过 DVPP VPC 与 AscendCL 推理，`/health` 的 `decode_ep` 为 `ffmpeg-soft`。部分 Orange Pi AIpro 20T 镜像的内核 DVPP 驱动会拒绝 VDEC 固件内存映射（`hi_mpi_vdec_create_chn` 返回 `0xA0058010`，内核日志 `dvpp_prot_mem_map`/`iommu_map failed -34`），此时可配置 `decoder=ffmpeg` 直接使用软解码。`preflight`/`--check-device` 会探测 VDEC 并输出 `ASCEND_PREFLIGHT_OK <SoC> VDEC_OK` 或 `VDEC_UNAVAILABLE <错误>`，新机器可据此先确认解码后端。

[CANN 安装指南](https://www.hiascend.com/en-sg/document/detail/en/CANNCommunityEdition/850/softwareinst/instg/instg_0008.html) · [ATC 芯片型号参数](https://www.hiascend.com/document/detail/zh/CANNCommunityEdition/910beta3/devaids/atctool/atlasatcparam_16_0036.html)
