# 自研 TensorRT 算法管线（JetPack 5.x / Orin 盒子的 opt-in 推理能力）

面向 **JetPack 5.1.4、Orin Nano 一类版本较低、没有 NVIDIA Container Runtime 那套契约的盒子**，
提供一条「自研 TensorRT 引擎 + GPU 流水线」的端侧推理通路：节点本地用 TensorRT 构建的 engine
做推理，平台侧仍走既有的「分配节点 → 下发 workload → 心跳回写」链路。

**这是一条旁路，不是替换。** 不接入、不修改官方 `RUNTIME(C++)` 与 `runtime_config_service`
的运行时解析逻辑；不使用它的用户完全感知不到本模块存在。同一批次里的 NVIDIA RUNTIME 组件、
RUNTIME-RK3588/RK3576 等既有部署方式保持原样，可同时在平台内选择使用。

---

## 1. 适用与不适用

| 场景 | 是否合适 |
|---|---|
| Orin Nano / JetPack 5.1.4，装不了 NVIDIA container runtime，但能用 `trtexec` 构建 engine | 合适 |
| 希望一个进程拉多路流、共享一次解码、按 `infer_every` 降频推理 | 合适 |
| 图片批量/单图离线推理（跑完即退出） | 合适（`mode=offline`） |
| 已有 NVIDIA RUNTIME 环境、走官方容器化部署 | 不需要本模块，继续用官方 RUNTIME |
| 需要平台页面上的容器/副本管理 | 本模块只有 workload 级生命周期，没有副本概念 |

## 2. 组成

| 位置 | 作用 |
|---|---|
| `.scripts/gpu-pipeline/run_pipeline.py` | 端侧统一入口：读 `pipeline.json`、渲染既有二进制需要的 `multi.conf`、管 FIFO 与取流进程、监督推理进程、转发事件、上报心跳 |
| `.scripts/gpu-pipeline/pipeline.schema.json` | `pipeline.json` 的字段契约（唯一事实来源） |
| `.scripts/gpu-pipeline/multi_conf_to_pipeline.py` | 旧 `multi.conf` → `pipeline.json` 的兼容转换（迁移期用） |
| `VIDEO/app/blueprints/gpu_pipeline.py` | 平台接口：`deploy` / `stop` / `list` / `heartbeat` |
| `VIDEO/app/services/gpu_pipeline_service.py` | 平台编排：生成配置、按 `gpu_pipeline` workload 下发、心跳存活判定、停止回收调度绑定 |
| `AI/services/ai_service/run_trt_deploy.py` | 部署契约壳：把 `MODEL_PATH` 解析成节点本地 engine、拉起自研 TRT 进程、暴露 `/health`、`/inference`，向 AI 模块回写心跳 |

平台侧没有任何新表：管线任务登记在 `VIDEO/data/gpu_pipeline_tasks.json`（可用 `GPU_PIPELINE_REGISTRY` 改路径）。

## 3. 端侧安装（一次性）

推理后端二进制（`gpu_pipeline` / `gpu_pipeline.multi`）由现场按盒子型号自行编译，并连同入口脚本放进同一目录：

```bash
# 控制面仓库根目录
scp .scripts/gpu-pipeline/run_pipeline.py .scripts/gpu-pipeline/multi_conf_to_pipeline.py \
    <盒子用户>@<盒子IP>:/tmp/
ssh <盒子用户>@<盒子IP> 'sudo mkdir -p /opt/easyaiot/GPU-PIPELINE \
    && sudo cp /tmp/run_pipeline.py /tmp/multi_conf_to_pipeline.py /opt/easyaiot/GPU-PIPELINE/ \
    && sudo chmod 755 /opt/easyaiot/GPU-PIPELINE/run_pipeline.py'
```

目录约定（均可用环境变量覆盖）：

| 变量 | 默认值 | 说明 |
|---|---|---|
| `GPU_PIPELINE_ROOT` | `/opt/easyaiot/GPU-PIPELINE` | 脚本、engine、日志根目录 |
| `GPU_PIPELINE_BIN` | `<ROOT>/build/gpu_pipeline.multi` | 推理后端二进制；缺省值不存在时改这里 |
| `GPU_PIPELINE_PYTHON` | `/usr/bin/python3` | 拉起入口脚本的解释器 |
| `GPU_PIPELINE_RUN_ROOT` | `/run/easyaiot` | FIFO 与渲染后 `multi.conf` 的落盘目录 |
| `GPU_PIPELINE_HEARTBEAT_URL` | 自动探测控制面 | 端侧心跳回平台地址 |
| `GPU_PIPELINE_HEARTBEAT_TIMEOUT` | `90` | 超过该秒数没心跳即判 `stale` |

> 二进制不在仓库内发布。没有二进制时平台下发会成功但端侧推理进程起不来，
> `logs/pipeline_<taskId>/workload.log` 会直接给出 `can't open file` 或 `No such file`。

## 4. 平台下发

```bash
curl -s -X POST http://<控制面>:6000/video/gpu-pipeline/deploy \
  -H 'Content-Type: application/json' -d '{
    "taskId": "gp-170-hk76",
    "nodeId": 1002,
    "mode": "live",
    "inputs": [{"name": "hk76", "type": "rtsp",
                "url": "rtsp://<用户>:<密码>@<相机IP>:554/Streaming/Channels/102",
                "width": 704, "height": 576, "fps": 25, "infer_every": 3}],
    "models": [{"input": "hk76",
                "engine": "/opt/easyaiot/GPU-PIPELINE/models/yolov11n-fp16.engine",
                "labels": "/opt/easyaiot/GPU-PIPELINE/models/coco.names",
                "conf": 0.35, "nms": 0.45, "tags": ["person"]}]
  }'

curl -s 'http://<控制面>:6000/video/gpu-pipeline/list?taskId=gp-170-hk76'
curl -s -X POST http://<控制面>:6000/video/gpu-pipeline/stop \
  -H 'Content-Type: application/json' -d '{"taskId": "gp-170-hk76"}'
```

要点：

1. `nodeId` 省略时交给 iot-node 调度器（带 `algorithm_realtime` 能力位、`prefer_gpu`）；显式指定则绑定并在 `stop` 时释放。
2. 平台把 `pipeline.json` 内容通过 `deploy_workload` 落到节点 `pipelines/<taskId>.json`，再以
   `python3 run_pipeline.py --config <json> --node-id <节点名> --task-id <taskId> --heartbeat-url <平台>` 拉起。
3. 同一 `taskId` 重复下发会先停旧实例，避免两个进程抢同一批 FIFO。
4. `mode=offline` 且只有一路 `type=image` 时，端侧走引擎原生单图模式（不建 FIFO、不起取流进程），跑完自行退出并上报 `status=completed`。
5. `list` 里的 `alive` 由心跳新鲜度决定；超过 `GPU_PIPELINE_HEARTBEAT_TIMEOUT` 标 `stale`，不自动杀进程。
6. 只降推理频率时**不要改 `type`**：保持 `rtsp`，把 `infer_every` 调大（25fps + `infer_every=5` ≈ 5fps 推理）。

## 5. 迁移旧 `multi.conf`

```bash
cd /opt/easyaiot/GPU-PIPELINE
python3 multi_conf_to_pipeline.py multi.conf \
    --url hk76=rtsp://<用户>:<密码>@<相机IP>:554/Streaming/Channels/102 \
    --node-id <盒子名> -o pipeline.json
python3 run_pipeline.py --config pipeline.json --dry-run    # 先看渲染结果
python3 run_pipeline.py --config pipeline.json
```

`--dry-run` 渲染出的 `multi.conf` 与旧配置语义一致后再切换；新旧可以并行比对事件后再下线旧脚本。

## 6. 部署契约壳 `run_trt_deploy.py`

平台按模型格式分流：`MODEL_FORMAT` 为 `tensorrt` / `trt` / `engine` / `plan`（含 `.engine` / `.plan`
后缀）时，本地守护进程与远程节点都改为拉起 `run_trt_deploy.py`；其它格式仍走 `run_deploy.py`，
行为不变。脚本只依赖标准库，远程节点默认用 `/usr/bin/python3`（可用 `NODE_REMOTE_PYTHON_TRT` 覆盖），
不必等 AI bundle 的第三方环境安装完成。

平台注入的环境变量同 `run_deploy.py`（`MODEL_PATH` / `SERVICE_ID` / `PORT` / `MINIO_*` / `AI_SERVICE_API` …）。
引擎侧契约：

| 变量 | 说明 |
|---|---|
| `TRT_ENGINE_CMD` | 启动命令模板，占位符 `{model}` `{model_dir}` `{classes}` `{port}` `{service_id}` `{model_id}`；`cli` 模式另支持 `{image}` `{conf}` `{iou}` |
| `TRT_ENGINE_CLASSES_PATH` | 类别名文件，`{classes}` 取值 |
| `TRT_ENGINE_MODE` | `service`（默认，子进程自带 HTTP）/ `cli`（每请求执行一次命令） |
| `TRT_ENGINE_BASE_URL` | 已运行引擎的 HTTP 地址；设置后不再拉子进程 |
| `TRT_ENGINE_READY_TIMEOUT` / `TRT_ENGINE_RESTART_LIMIT` | 就绪等待秒数（默认 180）/ 异常退出自动重启上限（默认 5） |
| `TRT_ENGINE_MODEL_DIR` | engine 缓存目录，默认 `<AI_ROOT>/models/<MODEL_ID>` |

`pipeline` 模式（`TRT_PIPELINE_MODE=1`，一路流 + 一组引擎 + 画框推流）由
`TRT_PIPELINE_SPEC`（引擎清单 JSON）、`TRT_PIPELINE_INPUT`（`rtsp://` 或 `/dev/video0`）、
`TRT_PIPELINE_OUTPUT`（推流地址）、`TRT_PIPELINE_BIN` / `TRT_PIPELINE_BIN_MULTI`（单路/多路推理后端）驱动。

`MODEL_PATH` 支持本地绝对路径、`http(s)://` 与 MinIO 对象地址，后两者会先下载到 `TRT_ENGINE_MODEL_DIR`
再交给引擎；`GET /health`、`POST /inference` 的语义与 `run_deploy.py` 一致，平台侧 `inference_endpoint`
回写与状态流转无需改动。

## 7. 与官方运行时并存

| 约束 | 说明 |
|---|---|
| 不参与运行时解析 | 未修改 `runtime_config_service` / `runtime_placement_service`，官方 RUNTIME 的目标选择、下载、分发流程不受影响 |
| workload 类型独立 | 平台侧固定使用 `gpu_pipeline` 类型，与 `ai_service`、`runtime-cpp` 分开调度与回收 |
| 端口独立 | 只使用 `VIDEO` 的 `/video/gpu-pipeline/*` 与端侧 `run_dir`（默认 `/run/easyaiot`），不占用媒体栈端口 |
| 拉流权唯一 | 与媒体栈同机混跑时，管线必须从本地媒体栈取流，禁止二次直连相机 |
| 能力位 | 调度时要求 `algorithm_realtime`；没有该能力位或没有可用 GPU 的节点不会被选中 |

## 8. 回滚

1. 停管线：`POST /video/gpu-pipeline/stop`（Agent 结束进程树），必要时 `pgrep -af run_pipeline.py` 后 `kill -9` 兜底。
2. 退回旧入口：改回 `run_multi.sh` + `multi.conf`（兼容转换器仍在，`multi.conf` 语义未变）。
3. 退回通用部署：把模型格式改回非 TensorRT（如 ONNX/PyTorch），`run_deploy.py` 链路原样可用。
4. 完全移除：删 `/opt/easyaiot/GPU-PIPELINE` 与平台侧 `VIDEO/data/gpu_pipeline_tasks.json`，其它模块无残留依赖。

## 9. 排障

| 现象 | 原因 | 处理 |
|---|---|---|
| 下发成功但节点没有 `run_pipeline.py` 进程 | 节点未装入口脚本 | 按第 3 节安装后重新下发；`workload.log` 会显示 `can't open file` |
| `list` 显示 `stale` | 心跳超时或节点不可达 | 查 `pgrep -af run_pipeline`；确认节点能访问 `http://<控制面>:6000/video/gpu-pipeline/heartbeat` |
| 反复 `推理后端退出(rc=1)` | engine/标签路径错、FIFO 被另一实例占用 | 核对 `pipelines/<taskId>.json` 的 `runtime.bin` 与 `models[].engine`；同 `taskId` 只允许一个实例 |
| 平台显示成功但推理无结果 | 节点缺推理二进制 | 设置 `GPU_PIPELINE_BIN` 指向实际二进制 |
| `offline` 单图任务一直 `running` | 未走原生单图模式 | 确认 `mode=offline` 且只有一路 `type=image` |
