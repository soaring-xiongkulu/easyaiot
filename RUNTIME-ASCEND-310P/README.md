# RUNTIME-ASCEND-310P

面向昇腾 310P1（`Ascend310P1`）与 Atlas 300V（内部 SoC 为 `Ascend310P4`，芯片组 `Ascend310P`）的本机实时视频运行时。两者共用本模块，Atlas 300V 任务仍保留独立的 `ascend300v` 产品目标，用于 VIDEO 选择、任务配置与模型解析。使用对应的 CANN Toolkit、驱动与算子包。VDEC 通道编号为 0 到 255，`vdec_channel=auto` 时自动选取空闲通道；VPC 输出与静态 AIPP 输入宽度须为 16 的倍数，VDEC 使用线性 NV12 帧（`HI_COMPRESS_MODE_NONE` / `HI_VIDEO_FORMAT_LINEAR`）。

本模块已随仓库附带 `3rdparty/cpp-httplib/httplib.h`，可单独拷贝本目录到目标机构建；也可以安装提供 `cpp-httplib` pkg-config 配置的开发包，或构建时传入 `-DEASYAIOT_HTTPLIB_DIR=/包含httplib.h的目录`。

## 接入 WEB「边缘计算」（可选）

本机推理任务可独立运行。需要在中心查看盒子状态时，按[边缘纳管说明](../RUNTIME/edge-management.md)准备 `edge.json`，在仓库根目录执行以下命令。

```bash
sudo bash RUNTIME-ASCEND-310P/install_linux.sh edge-check ./edge.json
sudo bash RUNTIME-ASCEND-310P/install_linux.sh edge-enable ./edge.json
```

## 构建和独立部署

在目标机准备对应芯片的 CANN Toolkit、驱动和算子包。构建需要 C++17、CMake（3.16 及以上即可）、pkg-config、FFmpeg、libcurl 和 JsonCpp 开发包。非默认 CANN 安装可用 `ASCEND_CANN_ENV` 指定 `set_env.sh`。

通过 `npu-smi info` 确认具体 SoC，并用对应型号编译 OM。310P1 的 SoC 为 `Ascend310P1`，Atlas 300V 的 SoC 为 `Ascend310P4`，可用 `npu-smi info -l` 查询 NPU ID，再用 `npu-smi info -t product -i <NPU ID>` 确认产品类型为 `Atlas 300V`（部分机器 NPU ID 不是 0）。以下示例在 Ascend310P1（aarch64、Ubuntu 22.04、CANN 8.0.0、FFmpeg 4.4）和 Atlas 300V（`Ascend310P4`、aarch64、银河麒麟 V10、CANN 8.2.RC1、FFmpeg 4.2）上验证过。其他 310P 型号需替换 ATC 的 SoC 参数。`atc` 依赖带 numpy 的 Python。若缺少 `RUNTIME/models/yolov8n.onnx`，可按 [RUNTIME 的模型导出说明](../RUNTIME/README.md) 生成。

```bash
bash RUNTIME-ASCEND-310P/install_linux.sh build
bash RUNTIME-ASCEND-310P/install_linux.sh preflight
bash RUNTIME-ASCEND-310P/scripts/convert_om.sh RUNTIME/models/yolov8n.onnx RUNTIME-ASCEND-310P/models/yolov8n.om Ascend310P4 images 640 640
cp RUNTIME-ASCEND-310P/config/config.example.ini RUNTIME-ASCEND-310P/config/gate-a.ini
```

在完整仓库根目录可先用内置视频验证硬解和推理。默认逐帧推理，运行至文件结束后检查输出中的 `decoded_frames` 和 `inferred_frames` 均为 984，`decode_errors` 为 0。

```bash
cd RUNTIME-ASCEND-310P
sed 's|^rtsp_url=.*|rtsp_url=../../VIDEO/video/video2.mp4|' config/config.example.ini > config/smoke.ini
bash install_linux.sh run config/smoke.ini
cd ..
```

编辑 `gate-a.ini` 中的 RTSP、模型和告警地址后安装任务。

```bash
sudo bash RUNTIME-ASCEND-310P/install_linux.sh install RUNTIME-ASCEND-310P/config/gate-a.ini gate-a
bash RUNTIME-ASCEND-310P/install_linux.sh verify gate-a 8200
```

systemd 实例为 `easyaiot-runtime-ascend-310p@gate-a.service`，配置目录为 `/etc/easyaiot/runtime-ascend-310p/`。安装器链接源 INI，模型相对路径以源 INI 所在目录为准。可在该目录下的 `cann.env` 为服务设置 `ASCEND_CANN_ENV`。

用 `config-check <任务.ini>` 检查配置文件，或用 `run <任务.ini>` 在前台启动。每路视频对应一个实例和独立的控制端口。升级旧版 systemd 服务时，先停止原来的 `easyaiot-runtime-ascend@任务名.service`，再用本模块注册匹配芯片的任务 INI。

## 单机平台与集群部署

单机只跑运行时适合隔离网络、无人值守或本地已有 HTTP 告警接收端的点位；需要摄像头接入、任务/模型管理和告警展示时，可在一台 300V / 310P 盒子上用 `edge` 形态同时安装 WEB + VIDEO + 运行时：

```bash
# 准备 CANN Toolkit、驱动、算子包；平台单机另需 Docker 与 Huawei Ascend Docker Runtime
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=ascend300v bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh status
```

银河麒麟 ARM64 将 `.scripts/docker/install_linux.sh` 换成 `.scripts/docker/install_linux_kylin.sh`，其他 ARM 主机换成 `install_linux_arm.sh`。310P 任务把 `EASYAIOT_RUNTIME_TARGET` 改为 `ascend310p`。

集群模式下，中心平台使用 `standard` 或 `full` 统一管理节点、任务、模型和告警；每台 300V / 310P 算力节点只需安装 CANN/驱动并发布运行时到 `/opt/easyaiot/RUNTIME-ASCEND-310P`，不重复部署整套中心平台。节点运行时检查会读取该目录下的 `bin/RUNTIME`、`bin/cann_env.sh` 和内置 `models/yolov8n.om`，因此先转换或放入目标 SoC 的 OM 再执行 `install-runtime`：

```bash
# 中心平台
sudo EASYAIOT_DEPLOY_PROFILE=standard bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh start

# 每台 300V 算力节点（Ascend310P4）
bash RUNTIME-ASCEND-310P/install_linux.sh build
bash RUNTIME-ASCEND-310P/install_linux.sh preflight
bash RUNTIME-ASCEND-310P/scripts/convert_om.sh RUNTIME/models/yolov8n.onnx RUNTIME-ASCEND-310P/models/yolov8n.om Ascend310P4 images 640 640
sudo bash RUNTIME-ASCEND-310P/install_linux.sh install-runtime
```

`install-runtime` 仅安装二进制、运行脚本、CANN 环境脚本和 `models/` 下已有权重（`.om` / `.names`），不创建 systemd 任务。随后在中心 WEB「集群管理 → 服务器节点」用 SSH 添加节点，在「实时视频分析（低时延）」中选择 **昇腾 300V · DVPP + AscendCL**，调度策略选「指定节点」并选中对应节点及 Ascend310P4 的 OM。节点通过 HTTP 向中心回传告警与任务心跳，原始视频留在边缘解码和推理，适合多点位统一运营与横向扩容；`ascend300v` 与 `ascend310p` 保留独立产品目标以按产品路由模型和任务，但共用本模块同一套源码，避免 310P/300V 版本分叉。

## 算法任务

在安装 VIDEO 时，昇腾 310P1 设置 `EASYAIOT_RUNTIME_TARGET=ascend310p`，Atlas 300V 设置 `EASYAIOT_RUNTIME_TARGET=ascend300v`；两者都会使用本模块和 `RUNTIME_ASCEND_310P_*` 环境变量。在 WEB 摄像头的算法任务中选择 **昇腾 310P · DVPP + AscendCL** 或 **昇腾 300V · DVPP + AscendCL**，创建本机实时低时延任务，选择为目标 SoC 编译的 OM。内置 YOLOv8n 默认读取本模块的 `models/yolov8n.om`，也可通过 `RUNTIME_ASCEND_310P_MODEL_PATH` 指定。Atlas 300V 任务生成的运行配置保留 `target=ascend300v`，本模块同时接受 `target=ascend310p`、`target=ascend300v` 和旧任务值 `ascend`。

旧任务值 `ascend` 会根据 VIDEO 配置或本机唯一可识别的芯片系列解析；Atlas 300V 机器会按 `npu-smi` 产品类型识别为 `ascend300v`，310P1 设备保持 `ascend310p`。升级时把自定义二进制、模型和配置路径改为 `RUNTIME_ASCEND_310P_BIN`、`RUNTIME_ASCEND_310P_MODEL_PATH` 和 `RUNTIME_ASCEND_310P_CONFIG_DIR`。

## 视频和模型约束

- 输入支持 H.264/H.265 的 RTSP 或本地视频，要求 8 位 4:2:0、偶数宽高，范围为 128×128 到 4096×4096。RTSP 使用 TCP；RTSP live 流直接使用 SDP 轨道信息，跳过耗时的 `avformat_find_stream_info` 探测。
- 使用未融合 NMS 的静态 YOLOv8/YOLO11 检测模型。导出 ONNX 时使用 RGB FP32 的 NCHW 输入和 batch 1，输出为 `[1,4+C,N]` 或 `[1,N,4+C]`。转换脚本插入 NV12 AIPP，并输出 FP32。类别文件顺序应与训练标签一致。
- 可向转换脚本追加 `bt709-limited`（默认）、`bt601-limited`、`bt709-full` 或 `bt601-full`，使 AIPP 匹配视频色域。
- 一路任务最多挂载 16 个 OM。通过 `model_path_1`、`classes_path_1` 和 `model_id_1` 等配置附加模型。
- 本机控制端点包含 `/health`、`/metrics` 和 `/detections`。首帧推理成功且解码持续推进时，`/health` 返回 HTTP 200，`runtime_target` 为 `ascend310p`，`soc` 为实际设备 SoC（Atlas 300V 为 `Ascend310P4`）。
- 解码方式由 `[ascend] decoder` 控制：`auto`（默认，优先 DVPP VDEC，创建失败时回退 FFmpeg 软解码）、`dvpp`（仅 DVPP VDEC）、`ffmpeg`（仅 FFmpeg 软解码）。软解码后的 NV12 帧仍经过 DVPP VPC 与 AscendCL 推理，`/health` 的 `decode_ep` 为 `ffmpeg-soft`。`preflight`/`--check-device` 会探测 VDEC 并输出 `ASCEND_PREFLIGHT_OK <SoC> VDEC_OK` 或 `VDEC_UNAVAILABLE <错误>`。

[CANN 安装指南](https://www.hiascend.com/en-sg/document/detail/en/CANNCommunityEdition/850/softwareinst/instg/instg_0008.html) · [ATC 芯片型号参数](https://www.hiascend.com/document/detail/zh/CANNCommunityEdition/910beta3/devaids/atctool/atlasatcparam_16_0036.html)
