# 算法任务合并流水线（同摄像头多算法共用一个推理进程）

同一路摄像头配置多个算法任务时，官方实现是「一个任务一条流水线」：每个任务各自解码、
各自加载模型、各自编码推流。3 个算法就是 3 条独立管线，9 个任务就是 9 条。

本模块把**同一摄像头的多个算法任务聚合到一个进程**：一次解码、一次模型加载、一路编码，
每个算法只在共享帧上跑自己的推理。进程由组内首个任务（主任务）承载，其余成员不再单独起进程。

---

## 1. 为什么值得做

以单个 NVENC 编码器约 437 MB 固定显存开销估算，同一摄像头 9 个独立任务大约占用 9 GB 显存，
是边缘盒子/显卡显存被超配的主要原因；同时每路都要重复解码同一帧，GPU 解码单元被打满。

合并后单设备的进程数从 `N + N`（算法进程 + 后处理进程）降到 `1 + 1`：

| 指标 | 独立流水线（N=3） | 合并流水线 |
|------|------------------|------------|
| 解码 | 3 次 | 1 次 |
| 模型加载 | 3 份上下文 | 每模型 1 份，同模型复用 |
| 编码/NVENC | 3 路 | 1 路 |
| 进程数 | 3（+3 后处理） | 1（+1 后处理） |
| 显存（同摄像头 9 任务实测） | ~9 GB | 约降 75% |

## 2. 分组从哪来

优先级从高到低：

1. **数据库表 `algorithm_task_merged_group`**（推荐）：按摄像头维度唯一，`task_ids` 为 JSON 数组，**首项即主任务**；支持启用/停用，改名与解散都走接口。
2. 环境变量 `ALGORITHM_MERGED_GROUPS`：`;` 分隔多组、`,` 分隔任务 ID，作为未迁移部署的兜底。
3. 环境变量 `ALGORITHM_MERGED_TASK_IDS`：单组形式，兼容更早的部署脚本。

解析结果有 5 秒进程内缓存，避免健康检查与列表接口反复查库。

## 3. 运行机制

| 环节 | 行为 |
|------|------|
| 启动 | 启动组成员时统一转交给主任务启动；`AUTO_START` 批量拉起时跳过非主任务，结束后把成员统一标记为运行中 |
| 停止 | 停任一成员即停整组（实际停的是主任务进程），避免界面状态互相矛盾 |
| 健康检查 | 非主任务不单独探测，健康状态递归取主任务，防止恢复线程反复拉起 |
| 环境变量 | 守护进程注入 `TASK_ID=<主任务ID>` 与 `ALGORITHM_MERGED_TASK_IDS=<组内全部ID>`；推理进程据此只建一条流水线 |
| 输出流 | 合并后只有一路输出，流 key 默认由组内首个任务生成，可用 `ALGORITHM_MERGED_STREAM_KEY` 覆盖 |

推理进程（`VIDEO/services/realtime_algorithm_service/run_deploy.py`）在 `ALGORITHM_MERGED_TASK_IDS`
为空时行为与官方完全一致，因此该能力可以灰度：不配置合并组即等同未启用。

## 4. 接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/video/algorithm/task/merged-groups` | 分组概要（可选 `task_ids=a,b` 过滤），只读展示 |
| POST | `/video/algorithm/task/merged-groups` | 创建/更新分组（`task_ids` 首项为主任务，按摄像头唯一），落库后后台重启受影响流水线 |
| DELETE | `/video/algorithm/task/merged-groups/{group_id}` | 解散分组，成员恢复为独立进程 |
| GET | `/video/algorithm/task/list` / `task/{id}` | 任务列表与详情额外返回 `merged_*` 只读字段 |

任务对象上的只读字段：`merged_group_id`、`merged_group_task_ids`、`merged_member_count`、
`merged_is_primary`、`merged_primary_task_id/name`、`merged_primary_running`、
`merged_shared_pid`、`merged_shared_node_id`、`merged_shared_stream_key`、`merged_shared_output_url`。

## 5. 使用方式

WEB：`设备管理 → 算法任务 → 合并流水线`，勾选同一摄像头下的多个任务保存即可；
任务列表中合并成员会显示「合并流水线 · 主任务」徽标、成员数、共用进程 PID 与输出流 key。

接口：

```bash
# 建组：任务 12 为主任务，13/14 为成员（必须属于同一摄像头）
curl -s -X POST 'http://127.0.0.1:6000/video/algorithm/task/merged-groups' \
  -H 'Content-Type: application/json' \
  -d '{"device_id":"cam_103","task_ids":[12,13,14],"group_name":"103 三算法合并"}'

# 查看分组概要
curl -s 'http://127.0.0.1:6000/video/algorithm/task/merged-groups'

# 解散
curl -s -X DELETE 'http://127.0.0.1:6000/video/algorithm/task/merged-groups/1'
```

保存后接口立即返回，流水线在后台重启（约 30–60 秒），期间不建议重复操作。

## 6. 约束与边界

- 只能合并**同一摄像头**的任务：不同分辨率的流共用一路解码会互相受限，因此接口直接拒绝跨设备组。
- 一个任务只能属于一个合并组，跨组重叠会被拒绝，需先解散原组。
- 合并组内各任务的算法模型不同是正常用法（本就是省解码/编码），但**同一模型**会被复用上下文。
- 组成员不单独持有进程，因此按任务看「本机进程」为空属预期，进程请以主任务/PID 字段为准。
- 解散或换组都会触发重启；重启窗口内该摄像头短时无告警，属预期行为。

## 7. 验证

```bash
cd VIDEO
python -m pytest test_algorithm_merge_groups.py -q   # 8 passed
```

覆盖：建组与双向解析、非成员默认值、展示字段、快照过滤、非法输入拦截、
解散恢复独立、环境变量兜底、模型表名断言。
