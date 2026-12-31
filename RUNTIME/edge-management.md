# 将独立运行的盒子接入 WEB「边缘计算」

盒子只安装对应芯片的运行时和模型。摄像头、模型与任务由本机配置，中心通过轻量 Agent 查看资源和管线，按需执行运维命令。纳管默认关闭。启停纳管服务不会停止本地推理，也无需在盒子上安装 VIDEO 或集群调度服务。

## 按运行时选择入口

| 设备 | 运行时目录 | 上报目标 | 任务来源 |
| --- | --- | --- | --- |
| RK3568、RK3576、RK3588 | [RK3568](../RUNTIME-RK3568/README.md)、[RK3576](../RUNTIME-RK3576/README.md)、[RK3588](../RUNTIME-RK3588/README.md) | 各自的 `rknn-rk*` | 使用原有 JSON 任务清单，启用 `control_plane` 后执行模块的 `install` 或 `update` |
| 算能 BM1684、BM1688（CV186X） | `RUNTIME-BM1684`、`RUNTIME-BM1688` | `bm1684`、`bm1688` | 逐路安装的 INI |
| 昇腾 310B、310P、Atlas 300V | `RUNTIME-ASCEND-310B`、`RUNTIME-ASCEND-310P` | `ascend310b`、`ascend310p`、`ascend300v` | Atlas 300V 共用 310P 模块，INI 中设 `[task] target=ascend300v` |
| Atlas 300I Duo | `RUNTIME-ASCEND-300I-DUO` | `ascend300iduo` | 逐路安装的 INI，默认两颗芯片 |
| NVIDIA 独显、Jetson | `RUNTIME-NVIDIA` | `nvidia` | 逐路安装的 INI |
| AMD GPU、Ryzen AI NPU | `RUNTIME-AMD-GPU`、`RUNTIME-AMD-NPU` | 暂未接入边缘 Agent 纳管 | 通过独立 `install_linux.sh` 或站点本机 VIDEO 编排管理与监控 |
| 海思 Hi3519DV500 | `RUNTIME-HI3519DV500` | 暂未接入边缘 Agent 纳管 | 逐路安装的 INI，通过独立 `install_linux.sh` 或站点本机 VIDEO 编排管理与监控 |
| 海思 Hi3516DV500 | `RUNTIME-HI3516DV500` | 暂未接入边缘 Agent 纳管 | 逐路安装的 INI，通过独立 `install_linux.sh` 或站点本机 VIDEO 编排管理与监控 |
| 地瓜 RDK X5（Sunrise 5） | `RUNTIME-SUNRISE5` | 暂未接入边缘 Agent 纳管 | 逐路安装的 JSON 清单，通过独立 `install_linux.sh` 或站点本机 VIDEO 编排管理与监控 |
| 通用主机 | `RUNTIME` | `generic` | 安装目录的 `config/*.ini`，仅监控，本机管理进程 |

Atlas 300V 也可在准备好下文的 `edge.json` 后，通过统一安装脚本显式指定型号。服务沿用 310P 的任务目录和 systemd 模板。

```bash
sudo bash .scripts/docker/install_linux.sh ascend300v edge-check ./edge.json
sudo bash .scripts/docker/install_linux.sh ascend300v edge-enable ./edge.json
```

## 示例：已有 NVIDIA 任务的盒子

在仓库根目录执行。把模块路径换成表中的对应目录即可使用其他非瑞芯微模块。芯片运行时的 `install`、`add` 命令先安装推理任务，以下命令单独管理 Agent。保留仓库中的 `RUNTIME/scripts/` 供安装脚本复制公共文件。单独分发模块时带上 `RUNTIME/scripts/edge_agent.py`、`RUNTIME/scripts/install_edge_agent.sh` 和配置示例，保持相对目录结构。启用后服务使用本机副本。

```bash
cp RUNTIME/config/edge-agent.example.json ./edge.json
chmod 600 ./edge.json
# 编辑 edge.json，将 enabled 改为 true，填写中心地址、节点名和接入口令。
# 只做本地检查，输出硬件与各路 /health 的快照，不向中心注册
sudo bash RUNTIME-NVIDIA/install_linux.sh edge-check ./edge.json

# Debian / Ubuntu 示例，其他系统请为 /usr/bin/python3 安装 paho-mqtt 1.6–2.x
sudo apt-get install -y python3-paho-mqtt
sudo bash RUNTIME-NVIDIA/install_linux.sh edge-enable ./edge.json
sudo bash RUNTIME-NVIDIA/install_linux.sh edge-status
curl -fsS http://127.0.0.1:9100/health
```

1. 在[配置示例](config/edge-agent.example.json)的 `control_plane` 中设置 `enabled=true`。将 `url` 换成盒子可访问的中心网关地址，保留 `/admin-api/video/edge` 路径。直连中心 VIDEO 时使用 `http://<VIDEO主机>:<端口>/video/edge`。生产环境建议使用 HTTPS。中心设置了 `EDGE_ENROLL_TOKEN` 时，将相同口令填入 `join_token`。
2. 中心 VIDEO 负责首次注册及重启时刷新凭据。设备需能访问中心返回的 `MQTT_BROKER_URLS`。确认 EMQX 和 iot-sink 正常，中心与盒子时间同步。在盒子执行 `edge-enable` 后，检查本地 `/health` 的 `mqttConnected` 和 `nodeId`，再在中心 WEB 的「边缘计算」按节点名查询。
3. 每路任务在 `[task]` 配置唯一的 `control_port`。端口重复的管线会显示「控制端口冲突」，只计入已配置总数。Agent 按模块扫描已安装的 INI，文件名作为管线名。增删任务会在下一次采样时生效。昇腾模块使用 `/health` 和 `/metrics`，其他模块读取 `/health`。FPS 由相邻两次采样的推理帧数计算，第一轮或进程重启后可能显示 `—`。节点在线且管线离线时，检查本地服务和控制端口。
4. 「更多」可查询状态或重启运行时。重启仅作用于本机对应模块已安装且正在运行的 systemd 任务。签名命令通过 MQTT 传输，任务清单仍由盒子维护。单独上报 VIDEO 算法任务心跳、告警或视频流，需要另行配置运行时的业务接口。

## 负载与型号

NVIDIA 使用 `nvidia-smi`，Jetson 可从系统 GPU 负载文件读取。昇腾使用 `npu-smi`，算能读取驱动提供的 TPU 负载文件，支持 SoC 和 PCIe 接口。参见[算能驱动接口说明](https://doc.sophgo.com/sdk-docs/v23.09.01-lts-sp5/docs_latest_release/docs/libsophon/guide/html/3_3_sysfs_interface_description.html)。驱动未提供读数时，中心显示 `—`，盒子继续上报 CPU、内存、磁盘和推理状态。可在 `control_plane` 中用 `soc_model` 指定整机型号、`accelerator_count` 指定芯片数、`runtime_version` 记录已安装版本。

## 更新与停用

再次运行 `edge-enable ./edge.json` 更新 Agent 和配置。注册凭据保存在 `/var/lib/easyaiot/edge-<目标>/edge-agent-state.json`，配置位于 `/etc/easyaiot/edge-<目标>/`。300V 与 310P 共享 `ascend310p` 服务和目录。执行 `sudo bash RUNTIME-NVIDIA/install_linux.sh edge-disable` 停止并取消开机纳管，保留身份供下次启用。一台盒子使用一个纳管身份。迁移中心前先核对原有身份和凭据。

示例使用 `9100` 作为 Agent 本地监听端口，只绑定回环地址。摄像头的控制端口需与它错开。
