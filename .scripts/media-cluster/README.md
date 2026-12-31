# 媒体栈声明式部署（media_deployer）

边缘媒体栈（SRS / ZLM）的统一部署入口：**主路径直接调 docker API/CLI，compose 仅作可选后端**。

## 为什么不用 compose 作为前置要求

- compose 是 CLI 插件（arm64 v2 约 60MB 磁盘、**常驻内存 0**），资源不是问题，问题是"每台盒子必须版本一致"的长期依赖；
- 无插件的盒子（如 170 现场的 Orin Nano）会让 `install_media_stack.sh` 直接不可用；
- 批量部署的真正杠杆是幂等 apply、健康自检、状态回报、版本巡检，这些 compose 都不提供。

因此：`media_deployer.py` 为默认路径；探测到 compose 时可显式 `--backend compose` 走兼容层，探测失败不影响主路径。

`install_media_stack.sh` 已按此改造：探测不到 compose 插件时不再报错退出，而是自动回退到 `media_deployer.py apply --backend docker` 完成部署。

## 文件

| 文件 | 说明 |
|---|---|
| `media-profile.json` | 期望状态：镜像、网络、端口探测、卷、环境变量、健康检查、数据目录、磁盘阈值 |
| `media_deployer.py` | `status` / `apply` / `verify` 三个子命令，纯标准库，Python 3.8 可用 |
| `edge-on-demand.conf.tpl` | 控制面「按需回源」边缘 SRS 配置模板（`apply --service edge` 时渲染） |
| `docker-compose.media-node.yml` | compose 兼容后端使用（需插件） |
| `.state/media-stack-state.json` | 上次应用结果，供平台巡检 |

## 用法

```bash
cd /opt/easyaiot/media-cluster
export MEDIA_NODE_ID=box-nano-170 \
       MEDIA_CLUSTER_ROOT=/opt/easyaiot/media-cluster \
       MEDIA_RECORDING_ROOT=/opt/easyaiot/media-cluster

python3 media_deployer.py status            # 现状 + compose 可用性探测
python3 media_deployer.py apply --dry-run   # 只报差异（有差异退出码 3）
python3 media_deployer.py apply             # 幂等应用（默认 docker 后端）
python3 media_deployer.py verify            # 只做健康自检
python3 media_deployer.py stop              # 停止媒体栈（--service srs 只停单个）
python3 media_deployer.py apply --backend compose   # 兼容层（需插件且已渲染配置）
```

退出码：`0` 成功；`1` 失败；`3` dry-run 且存在差异。

`--service <name>` 可限定只处理某个服务（`srs` / `zlm` / `edge`），apply 与 stop 都支持。站点参数写在同目录 `media-cluster.env`（`KEY=VALUE`），部署器启动时自动加载，优先级低于显式环境变量。

## 按需回源边缘（edge 服务）

用于「盒子常驻落流、控制面按需回源」：盒子 SRS 一直持有主码流（局域网内，成本低），控制面只在有人播放时才从盒子回源拉流，空闲时断开、不占跨网带宽。

```bash
# 控制面（x86 主机）上只部署 edge，不碰 srs/zlm
cat >> /opt/easyaiot/media-cluster/media-cluster.env <<'EOF'
MEDIA_EDGE_ORIGIN=192.168.2.170:1935   # 盒子 SRS 地址（origin）
MEDIA_EDGE_SRS_IMAGE=5a4b3440626f      # 必须与本机架构一致，见下
EOF
python3 media_deployer.py apply --service edge
python3 media_deployer.py verify
```

| 变量 | 默认 | 说明 |
|---|---|---|
| `MEDIA_EDGE_ORIGIN` | 空 | **必填**，为空则该服务自动跳过（盒子上不会部署 edge） |
| `MEDIA_EDGE_SRS_IMAGE` | `ossrs/srs:5` | x86 控制面务必钉住 amd64 镜像 |
| `MEDIA_EDGE_CONTAINER` | `srs-edge-ondemand` | 容器名 |
| `MEDIA_EDGE_RTMP_PORT` / `MEDIA_EDGE_HTTP_PORT` / `MEDIA_EDGE_API_PORT` | 1937 / 8088 / 1987 | 与生产 SRS（1935/8080/1985）隔离 |

`edge-on-demand.conf.tpl` 在 `apply` 时渲染到 `${MEDIA_RECORDING_ROOT}/conf/edge-on-demand.conf` 并只读挂入容器；模板内容参与服务签名，改模板即触发重建。

⚠️ **架构坑**：`ossrs/srs:5` 在 x86_64 上可能拉到 arm64 镜像并走 QEMU 模拟，边缘回源自检会出现 `avc demux annexb : not annexb` 并反复重连（低码率流几乎拉不到数据）。请用本机已有的 amd64 镜像（`docker image inspect <id>` 确认 `Architecture=amd64`）填入 `MEDIA_EDGE_SRS_IMAGE`。

播放地址形如 `http://<控制面>:8088/live/<device_id>.flv`，由 VIDEO 侧 `MEDIA_EDGE_ON_DEMAND=1` + `CONTROL_PLANE_EDGE_*` 生成。

## 平台触发

| 入口 | 路径 |
|---|---|
| 前端一键部署 / 哨兵自愈 | `POST /node/media/deploy-ssh` → SSH 执行 `install_media_stack.sh`（内部回退本部署器） |
| Agent HTTP | `POST /media/deploy`（9100，`X-Agent-Token`）→ `MediaStackManager.deploy` → 本部署器 `apply` |
| 状态 / 自检 | `GET /media/status`、`POST /media/verify` |

容器名前缀 `MEDIA_NODE_ID` 的取值优先级：显式环境变量 > 既有容器反推 > profile 默认 > 主机名。因此平台下发数字节点 ID 时不会新建 `1002-srs` 之类的重复容器。

## 幂等与回滚

1. 每个服务计算签名 `sha256(image/env/volumes/command/network/restart/workdir)[:16]`，写入容器标签 `ai.easyaiot.media.sig`；
2. 签名一致且探测通过 → `[SKIP]`，不动容器；
3. 签名变化 → 旧容器 `rename` 为 `.bak-<ts>` → 创建新容器 → 健康检查；
4. 健康检查失败 → 删除新容器、恢复旧容器并 `start`，返回非 0；
5. 成功后删除备份容器，写 `.state/media-stack-state.json`。

容器同时打 `com.docker.compose.project` / `com.docker.compose.service` 标签，`docker ps` 可读性、将来切 compose 均不受影响。

## 配置渲染

`conf/docker.conf`、`conf/config.ini` 仍由 `install_media_stack.sh` 用 `envsubst` 渲染（含 hook 地址、候选 IP、ZLM secret 等）。部署器只校验其存在，缺失时明确报错：

```
[FAIL] 缺少已渲染配置 /opt/easyaiot/media-cluster/conf/docker.conf，请先执行 install_media_stack.sh 渲染模板
```

## 多厂商兼容

| 场景 | 处理 |
|---|---|
| Orin Nano 等 arm64 盒子 | profile 默认值，docker 后端 |
| RK3588 / Ascend / BM1684 | 媒体栈为纯 CPU，profile 不变；芯片差异只影响 AI runtime |
| 有 compose 插件 | `--backend compose`，要求 `conf/*` 已渲染 |
| x86 盒子 | 覆盖 `services[].image`（`images/amd64`）即可，不改代码 |

## 100 台批量

1. 镜像离线分发（`images/<arch>/*.tar` + sha256 校验），部署器不做外网拉取；
2. 由平台工作负载下发通道触发一次 `apply`（无需人工登录 100 台）；
3. 每台执行后读 `.state/media-stack-state.json` 与 `verify` 结果做汇总；
4. 分批灰度：先 5 台 `apply` + `verify`，再全量；
5. 版本巡检：把 `media-profile.json` 的 `version` 与平台基线比对，不一致只告警不阻断。