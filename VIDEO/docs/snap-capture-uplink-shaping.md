# 抓拍 / 补传 / 上行限流 / 带宽监测（全链路）

本模块把「盒子侧采集 + 分层上行整形 + 断网补传 + 带宽指标回流 + 平台侧曲线与策略」串成一条链路：
盒子上行带宽被显式切分为信令、视频、抓拍、补传四类，任何一类突发都不会挤掉另外三类；
节点的上行容量、实发速率、整形档位与补传积压每 60 秒回流到平台，可在节点详情直接看到曲线。

## 1. 带宽口径

单盒上行按 **15Mbps** 规划：控制面信令 **5Mbps**（P0，会话信令 / 策略配额 / 机器人指令，不承载视频码率）
\+ 业务承载 **10Mbps**（P1 视频 / P2 实时抓拍 / P3 断网补传）。

- 各层「上限」是天花板，**不叠加成可用带宽**；抓拍预算只按业务承载折算：`10Mbps × 70% ≈ 7Mbps`（约 75.6GB/天）。
- 总池：`pool = min(uplink_total_kbps, 实测可用 × 0.7)`。
- 实测可用为被动探测：一次 PUT 的实测吞吐低于限速目标 85% 判为拥塞，取实测吞吐作为可用估值；
  否则按业务承载满额处理，避免自己压自己。
- 弱网五档：`≥8 / 6~8 / 4~6 / 2~4 / <2 Mbps`（`full / high / normal / weak / critical`）。
  连续两个 60 秒窗口低于阈值才降档，每级停留 ≥60 秒，恢复逐级回退。
- P2 抓拍令牌桶：容量 = `snapshot_burst_kbps` 的 1 秒额度，补充速率 = 容量/5（每 5 秒一个桶）。
- P3 补传令牌桶：速率与 `upload_rate_limit_kbps` 取小（不放大既有产能），
  仅在档位较好且 P1+P2 占用 < 业务承载 70% 时准入。

## 2. 端侧组件

### RUNTIME（C++）capture 模式

`task_type=capture` 时不推理、不推流、不告警，只做「采集 → 打包 → 限速上传」：

| 文件 | 职责 |
| --- | --- |
| `RUNTIME/src/capture/CaptureAgent.*` | 采集主循环、事件窗口、抽样帧、状态落盘 |
| `RUNTIME/src/capture/PolicyClient.*` | 拉取策略 / 事件窗口，领取上传凭证 |
| `RUNTIME/src/capture/UplinkShaper.*` | 分层整形执行面（P1/P2/P3 令牌桶、60 秒滑窗、五档） |
| `RUNTIME/src/capture/SqliteSpool.*` | 本地断网队列（断网补传的来源） |
| `RUNTIME/src/capture/ZipStore.*` `Sha256.*` | 单路一包 zip 与 sha256 校验 |

运行配置见 `RUNTIME/config/config.example.ini` 的 `[capture]` 段：控制面地址、令牌、
本地缓冲根目录、策略 / 事件轮询周期、采集 tick、ffmpeg 路径。也可用
`SNAP_CAPTURE_API_BASE` / `SNAP_CAPTURE_TOKEN` / `AGENT_TOKEN` / `SNAP_CAPTURE_ROOT` / `FFMPEG_BIN` 覆盖。

### SENTINEL（Python）snap_capture

ONVIF 快照路径的实现，与 C++ 版口径逐条一致（便于两种载体互换）：

- `snap_capture/agent.py`：采集调度、事件窗口、上传串行化；
- `snap_capture/shaper.py`：P2/P3 令牌桶 + 滑窗 + 五档（与 `UplinkShaper` 同口径）；
- `snap_capture/packer.py` / `store.py` / `transport.py`：单路一包、本地队列、预签名 PUT；
- `bandwidth_probe.py`：只读采集容量（`/etc/easyaiot/uplink-shaper.env` 的 `UPLINK_TOTAL` / `UPLINK_DEV`）、
  实发（`/sys/class/net/<dev>/statistics/tx_bytes` 差分）、应用层额度与补传积压（capture-agent 落盘的
  `state/status.json`）。任一项取不到就留空，**不影响心跳**。
- `run_sentinel.py` 心跳新增结构化 `bandwidth` 字段，并保留兼容字段 `bandwidthMbps`。

## 3. 平台侧

- 策略与预算：`VIDEO/app/services/snap_package_service.py` 新增 `uplink_total_kbps` /
  `video_rate_limit_kbps` / `snapshot_burst_kbps` / `backfill_rate_limit_kbps`，保存时校验
  「单队列上限 ≤ 业务承载总池」，预算兜底仍为 >90% 拒绝。
- 采集任务下发：`VIDEO/app/services/snap_capture_dispatch_service.py` +
  `/video/snap/capture-task/{targets,ini,dispatch,stop,status}`，把 `[capture]` 运行配置经
  节点 Agent `/workload/deploy` 下发到盒子。
- 带宽指标：`iot-node` 心跳接收结构化 `bandwidth`，按 60 秒抽稀写入窄表 `edge_bandwidth_metric`
  （事务提交后写，失败不影响心跳），并提供 `GET /node/bandwidth-trend` 曲线接口。
- 前端：节点详情新增「带宽负载」面板（容量 / 实发 / 档位 / 补传积压 + 曲线）；
  抓拍包页新增「采集任务」「采集策略」两个抽屉。

## 4. 部署

1. **内核查整形（P0/P1 与总量兜底）**：把 `RUNTIME/scripts/uplink_shaper_tc.sh` 与
   `easyaiot-uplink-shaper.service` 安装到 `/opt/easyaiot/uplink-shaper/`，
   按现场填写 `VIDEO_DST` / `SNAP_DST` / `SIGNAL_DST`（分类依据是「目的地址:端口」）；
   `/etc/easyaiot/uplink-shaper.env` 放 `UPLINK_DEV` / `UPLINK_TOTAL`。
   先 `./uplink_shaper_tc.sh dry-run` 打印命令，再 `apply`（幂等），`status` 查看 class 与统计。
2. **抓拍采集任务**：平台「抓拍包 → 采集任务」选择节点，先预览 `[capture]` 配置，再下发启动；
   也可在盒子上直接以 `task_type=capture` 运行 RUNTIME。
3. **SENTINEL 抓拍 Agent**：`SENTINEL/install.sh install` 现在会额外安装
   `easyaiot-snap-capture-agent`（端口默认 9171），可单独 start/stop。
4. **数据库**：`.scripts/postgresql/20261230_edge_bandwidth_metric.sql`、
   `20261230_node_metric_bandwidth.sql`（或在全量 dump `iot-node10.sql` 中已包含）。

## 5. 观测与排障

- 盒子上：`/var/lib/easyaiot/snap-capture/state/status.json`（档位、可用、总池、P2 均值、P3 速率、积压）；
  `uplink_shaper_tc.sh status` 看内核 class 与丢包。
- 平台上：节点详情「带宽负载」曲线；心跳 `bandwidth` 字段；窄表 `edge_bandwidth_metric`。
- 常见现象：
  - 曲线空 —— 节点 Agent 未上报 `bandwidth`（未启用整形或采集任务未运行）；
  - 档位长期 `weak/critical` —— 实测可用低于阈值，先看 tc 是否误分类（`status` 里 P3 抢占）；
  - 补传一直不动 —— P1+P2 占用高于业务承载 70%，属预期准入控制。

## 6. 测试

- `SENTINEL/test_snap_capture_agent.py`：采集/打包/队列/整形口径（25 用例）。
- `VIDEO/test_snap_package_api.py`：策略与预算、采集任务下发路由、包索引。
- 前端：`NodeBandwidthPanel`、`SnapCapturePolicyDrawer`、`SnapCaptureTaskDrawer` 随抓拍包页构建校验。

## 7. 已知边界

- tc 脚本按「目的地址:端口」分类，出口看不到进程归属，必须按现场填写 `*_DST`，否则全部流量落到 best-effort；
- 部分内核（如 JetPack 5.10.104-tegra）未编入 `sch_fq_codel` / `sch_cake`，脚本自动回退 `pfifo`，
  此时只有 HTB 限速、没有 AQM；
- 实测可用为被动探测，不主动发探测流量；链路空闲时按业务承载满额处理。
