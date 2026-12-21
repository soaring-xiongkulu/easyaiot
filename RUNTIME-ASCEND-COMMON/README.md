# 昇腾运行时共用实现

[RUNTIME-ASCEND-310B](../RUNTIME-ASCEND-310B/README.md) 和 [RUNTIME-ASCEND-310P](../RUNTIME-ASCEND-310P/README.md) 各自构建、部署并加载对应芯片的 OM 模型。本目录存放复用的 DVPP、AscendCL、检测后处理及安装脚本。

升级旧版独立服务时，先停止原来的 `easyaiot-runtime-ascend@任务名.service`，再用实际芯片的部署命令注册原任务 INI。注册前确认 INI 引用的 OM 与该芯片匹配，并保留原 INI 与模型文件。

## 1. 准备设备和模型

在目标设备安装芯片匹配的驱动、固件、CANN 8.5.0 Toolkit 和对应的 310B 或 310P ops，并加载 CANN 环境。请用 `npu-smi info` 确定设备和具体 SoC，例如 `Ascend310B1`、`Ascend310P1` 或 `Ascend310P3`。ATC 转换时填写目标设备的型号。自定义安装目录可用 `ASCEND_CANN_ENV` 指定绝对路径的 `set_env.sh`。[CANN 8.5.0 官方安装指南](https://www.hiascend.com/en-sg/document/detail/en/CANNCommunityEdition/850/softwareinst/instg/instg_0008.html) · [ATC 芯片型号参数](https://www.hiascend.com/document/detail/zh/CANNCommunityEdition/910beta3/devaids/atctool/atlasatcparam_16_0036.html)

Debian/Ubuntu 构建依赖为 `g++ cmake pkg-config libavformat-dev libavcodec-dev libavutil-dev libcurl4-openssl-dev libjsoncpp-dev`，部署验收还需要 `curl`。安装脚本由用户预先准备系统与 CANN 依赖。

准备静态 NCHW YOLO ONNX，输入是 RGB FP32、batch 1，单输出为 `[1, 4+类别数, N]` 或 `[1, N, 4+类别数]`。前四个通道使用模型输入像素单位的中心点与宽高 `cx, cy, w, h`，剩余通道为 0 至 1 的逐类别置信度。使用未融合 NMS 的 YOLOv8/YOLO11 检测导出。ATC 添加静态 NV12 AIPP，模型输出设置为 FP32。本模块内置 COCO 类别表，需自行提供对应模型，类别文件顺序要与训练标签一致。

```bash
bash RUNTIME-ASCEND-310P/scripts/convert_om.sh \
  ./yolov8n.onnx RUNTIME-ASCEND-310P/models/yolov8n.om Ascend310P3 images 640 640
```

310P 的 NV12 设备帧行步幅按 16 字节向上对齐，VPC 粘贴区域的宽度和左偏移也按 16 像素对齐。检测框使用对齐后的实际缩放尺寸和留边位置换算。310P 的静态 AIPP 输入宽度须为 16 的倍数，以便 VPC 将紧凑 NV12 数据直接写入模型输入。310B 的静态 AIPP 输入宽高使用偶数即可。[CANN 8.5.0 VPC 格式与对齐约束](https://www.hiascend.com/document/detail/en/canncommercial/850/API/appdevgapi/aclcppdevg_03_0637.html)

输入节点名 `images` 与尺寸应和 ONNX 导出一致。末尾可加 `bt709-limited`（默认）、`bt601-limited`、`bt709-full` 或 `bt601-full`，使 AIPP 矩阵和量化范围与视频匹配。可以用 FFprobe 查看 `color_space` 和 `color_range`。AIPP 执行 NV12 转 RGB 和 `1/255` 归一化，VPC 负责几何变换。准备多个模型时，各模型都应使用与该路视频一致的色彩设置。[华为 ATC 迁移示例](https://www.hiascend.com/developer/techArticles/20260227-1) · [CANN AIPP 色域转换](https://www.hiascend.com/document/detail/en/canncommercial/850/devaids/atctool/atlasatc_16_0021.html)

## 在 VIDEO 中运行

以下命令以 310P 为例。在昇腾节点准备好 CANN 和 OM 模型后，执行 `bash RUNTIME-ASCEND-310P/install_linux.sh build`，再在同一节点运行 VIDEO。VIDEO 通过可见的 NPU 和 `npu-smi info` 识别 310B 或 310P，也可在启动 VIDEO 时设置 `EASYAIOT_RUNTIME_TARGET=ascend310p`。默认使用 ACL 设备 0，可用 `RUNTIME_ASCEND_310P_DEVICE_ID` 修改。

在 WEB 新建「实时视频分析（低时延）」任务，运行时选择「自动识别本机芯片」或当前节点对应的「昇腾 310B」或「昇腾 310P」，调度策略选择本机，并绑定 RTSP 摄像头。选择内置 YOLOv8n 前需生成该芯片的 `RUNTIME-ASCEND-310P/models/yolov8n.om`，也可用 `RUNTIME_ASCEND_310P_MODEL_PATH` 指定文件。业务模型在模型管理中上传 `.om`，按训练输出索引登记类别，任务启动时会读取模型。VIDEO 为每路生成 INI 并管理进程，VDEC 通道由运行时按芯片范围选择。[CANN VDEC 通道约束](https://www.hiascend.com/doc_center/source/en/CANNCommunityEdition/900/API/dvpp/aclcppdevg_03_0688.html)

如果 VIDEO 通过 Docker 运行，宿主机需安装并注册华为 Ascend Docker Runtime，并准备与 VIDEO 镜像兼容的构建环境。通过 `EASYAIOT_RUNTIME_TARGET=ascend310p bash VIDEO/scripts/ensure_runtime_cpp.sh install` 构建并生成挂载配置，`ASCEND_VISIBLE_DEVICES` 默认挂载物理设备 0。容器内启动进程时会加载挂载的 CANN 环境。自定义部署需确保 `set_env.sh` 引用的目录在容器中可见。[华为容器挂载说明](https://www.hiascend.com/document/detail/en/mindcluster/2610/clustersched/schedulingug/docs/en/scheduling/api/environment_variable_description.md)

## 2. 独立启动一路任务

以下命令在仓库根目录执行。示例 INI 的模型路径相对于 INI 文件解析，把它复制到同目录可以直接沿用示例模型路径。

```bash
bash RUNTIME-ASCEND-310P/install_linux.sh preflight
bash RUNTIME-ASCEND-310P/install_linux.sh build
cp RUNTIME-ASCEND-310P/config/config.example.ini RUNTIME-ASCEND-310P/config/gate-a.ini
# 在 gate-a.ini 填入真实 RTSP 地址。
bash RUNTIME-ASCEND-310P/install_linux.sh config-check RUNTIME-ASCEND-310P/config/gate-a.ini
bash RUNTIME-ASCEND-310P/install_linux.sh preflight 0
bash RUNTIME-ASCEND-310P/install_linux.sh run RUNTIME-ASCEND-310P/config/gate-a.ini
```

`config-check` 检查配置项与文件路径，实际模型张量和芯片在启动时校验。构建后的 `preflight` 会打开选定的 ACL 设备、验证 SoC 并创建 DVPP VPC 通道。码流要求 8 位 4:2:0、已知且为偶数的宽高，当前配置范围为 128×128 至 4096×4096。RTSP 使用 TCP，异常中断后由 systemd 重启实例。处理本地视频文件时，排空 EOS 后打印统计并退出。

增加一路时创建一份新的 INI，为各进程分配独立的 `task.control_port`。`ascend.vdec_channel=auto` 会依次尝试可用通道，也可指定一个空闲通道号。310B 的 VDEC 通道号范围为 0–127，310P 为 0–255。增加同一路的模型时配置 `model_path_1`、`classes_path_1`、`model_id_1` 等，最多 16 个。用 `decode_buffers` 限制设备帧池，含较多参考帧或 B 帧的源需要足够的帧缓冲。用 `packet_limit_mib` 设置单个 Annex B 访问单元上限，`frame_skip` 控制推理采样间隔，完整码流仍交给硬解。[CANN 8.5.0 VDEC 通道约束](https://www.hiascend.com/document/detail/en/CANNCommunityEdition/850/API/appdevgapi/aclcppdevg_03_0700.html)

### systemd 独立部署

```bash
sudo bash .scripts/docker/install_linux.sh ascend310p install RUNTIME-ASCEND-310P/config/gate-a.ini gate-a
bash RUNTIME-ASCEND-310P/install_linux.sh verify gate-a 8200
bash RUNTIME-ASCEND-310P/install_linux.sh status gate-a
bash RUNTIME-ASCEND-310P/install_linux.sh logs gate-a
```

安装器把任务 INI 链接到 `/etc/easyaiot/runtime-ascend-310p/`，源文件和模型需要位于服务可访问的持久路径。使用自定义 CANN 目录时，在 `/etc/easyaiot/runtime-ascend-310p/cann.env` 写入 `ASCEND_CANN_ENV=/绝对路径/set_env.sh`，再重启服务。通过 `add <任务名> <任务.ini>` 增加任务。通过 `remove <任务名>` 停止并移除服务注册，源任务文件和模型继续保留。

## 3. 验收

```bash
curl -fsS http://127.0.0.1:8200/health
curl -fsS http://127.0.0.1:8200/metrics
curl -fsS http://127.0.0.1:8200/detections
curl -fsS -X POST http://127.0.0.1:8200/stop
```

`/health` 在首帧完成推理且解码持续推进时返回 200。验收时确认 `soc` 对应设备，`decode_ep=cann-dvpp-vdec`、`preprocess_ep=cann-dvpp-vpc-aipp`、`infer_ep=cann-ascendcl`，并观察 `decoded_frames`、`inferred_frames` 持续增加。检测框使用原始帧像素坐标 `[left, top, right, bottom]`。启用告警需设置 `alarm.enable=true`、`alarm.alert_hook_url` 与 `video_task.device_id`。给 VIDEO 上报任务心跳时，`task.id` 应对应中心的真实实时任务 ID。

无 NPU 的环境可运行配置和后处理契约测试。

```bash
cmake -S RUNTIME-ASCEND-310P -B /tmp/easyaiot-ascend-tests -DASCEND_HOST_TESTS_ONLY=ON
cmake --build /tmp/easyaiot-ascend-tests
ctest --test-dir /tmp/easyaiot-ascend-tests --output-on-failure
```
