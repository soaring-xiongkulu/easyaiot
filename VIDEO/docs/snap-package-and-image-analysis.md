# 抓拍包空间与图库图片分析（云端侧）

本文说明 VIDEO 模块中「抓拍包（全量帧/事件帧/抽样帧）云端索引」与「图库图片分析（单张 + 批量）」两个能力的
设计、接口与配置。两个能力都只依赖对象存储 + 平台已有 AI 推理接口，不引入新的推理后端。

> 范围：本文描述**云端侧**实现（VIDEO 接口 + 索引 + WEB 页面）。
> 盒子侧采集载体（SENTINEL `snap_capture` / RUNTIME `capture` 任务）与「采集任务下发」接口不属于本次提交范围，
> 云端接口契约保持稳定，盒子端可独立演进。

---

## 1. 为什么需要「包索引」

抓拍链路按窗口产出帧：一路相机 10 分钟窗口通常几百张，1000 路相机一天就是 690 万级对象。
如果每张帧都写一条图库记录（`snap_image`），列表分页、清理、配额统计都会被拖垮。

因此全量帧只落**包级元数据** `snap_package`（一窗口一包一行），一个包 = 一个 zip 对象 + 一条记录：

| 维度 | 逐帧入库 | 包索引（本方案） |
|------|----------|------------------|
| 记录量/天（1000 路） | 690 万 | 万级 |
| 列表查询 | 需要按帧分页 + 聚合 | 单表分页 |
| 清理 | 逐条删除 | 按包过期 + 桶前缀生命周期 |
| 缺帧定位 | 需比对全量帧 | 包内 `expected/actual/missing` 直接可见 |

全量帧指按固定间隔采集的全部照片，默认每 10 秒抓一张，每 10 分钟约 60 张打成一个 ZIP。
事件帧在告警窗口内默认每 5 秒采集一张，抽样帧默认每 5 分钟采集一张。两者均以独立 JPEG 上传，
图库索引引用原对象。告警图片由原告警流程保存。云端不会将旧图库照片重新打包，也不会对不同上传路径的相同画面去重。

普通抓拍默认写入 `snap-space`。盒子上传的三类对象共用独立桶 `snap-capture`，即使是盒子先为设备创建图库，
普通抓拍仍写入 `snap-space`。手动删除按图库图片 ID 查出实际桶和路径，旧客户端可继续按路径删除唯一匹配项。
旧图库的定时清理和归档只处理本桶普通图片，事件帧与抽样帧随包过期退出图库。

接入前检查 `SNAP_CAPTURE_BUCKET` 是否被已有抓拍空间占用。若已混用，请为新采集指定空的独立桶，
保留旧图片的原始桶和索引。遇到图库或归档桶冲突时，服务拒绝新采集上传、扫描和生命周期下发。
遇到其他业务的生命周期规则或读取规则失败时，服务保留已有规则。

## 2. 数据模型

| 表 | 说明 |
|----|------|
| `snap_capture_policy` | 抓拍策略：`scope=global` 为默认，`node` 为节点覆盖；`payload` 为 JSON 文本，`policy_version` 供盒子热加载 |
| `snap_package` | 包索引：`kind/node_id/device_id/object_key/manifest_key/window_start/window_end/expected_count/actual_count/missing_count/status/expires_at` |
| `snap_sample_analysis` | 抽样帧自动分析记录（`package_id` 唯一，重试原地更新） |
| `image_analysis_batch` | 批量分析批次（选图方式、模型、总数、成功/失败/dead、并发、进度） |
| `image_analysis_item` | 批次子项（一张图一行：尝试次数、检测数、标注图地址、结果 JSON 地址、失败原因） |

对象前缀固定为 `snap-full` / `snap-event` / `snap-sample`，生命周期规则按前缀生效，
所以保留天数按**全局默认值**配置，节点级策略覆盖不影响对象过期。

## 3. 接口

### 3.1 盒子侧（内部令牌 `MEDIA_INTERNAL_TOKEN` + `X-Node-Id`）

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/video/snap/capture-policy` | 拉取生效策略（采集/上报间隔、画质档位、限速、保留天数、相机清单、槽位排名） |
| GET | `/video/snap/event/active` | 当前事件窗口（有告警时提高采样率） |
| POST | `/video/snap/upload-ticket` | 申请预签名 PUT 凭证（盒子不持有对象存储凭证） |
| POST | `/video/snap/upload-complete` | 上传完成回执：校验大小、写包索引、必要时回写图库 |

### 3.2 管理页面（沿用 VIDEO 现有网关鉴权）

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/video/snap/package/list` | 包列表（按类别/节点/设备/状态/时间窗分页） |
| GET | `/video/snap/package/stats` | 包统计（总量、按类别、按日、按节点；缺帧与占用字节） |
| GET | `/video/snap/package/detail` | 包详情（manifest 条目，缺失时回退解析 zip 中央目录） |
| GET | `/video/snap/package/member` | 包内成员图片（`thumb=1` 走服务端缩略图 + 磁盘缓存） |
| GET | `/video/snap/package/download-url` | 整包下载（预签名 GET，浏览器直连对象存储） |
| POST | `/video/snap/package/export` | 导出选中成员为 zip 流 |
| GET/PUT | `/video/snap/capture-policy/config` | 策略配置读写（全局片段 + 节点覆盖片段 + 生效策略 + 预算） |
| GET | `/video/snap/capture-policy/preview` | 多节点策略预览（批量下发前对账） |
| POST | `/video/snap/capture-policy/batch` | 策略批量下发（支持 `dry_run`） |
| POST | `/video/snap/sample/scan` | 扫描抽样帧对象并可选自动提交分析 |
| GET | `/video/snap/sample/analysis/list` | 抽样帧分析结果列表 |
| POST | `/video/snap/sample/analysis/retry` | 抽样帧分析重试 |

### 3.3 图库图片分析

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/video/snap/analysis/limits` | 批次上限（张数/字节/并发/重试/限速），前端提交前校验 |
| POST | `/video/snap/analysis/batch` | 创建批次：图库多选（`objects`）或「设备 + 时间范围」（服务端展开 `snap_image`） |
| GET | `/video/snap/analysis/batch/list` | 批次列表（含进度百分比） |
| GET | `/video/snap/analysis/batch/detail` | 批次详情 |
| POST | `/video/snap/analysis/batch/cancel` | 取消批次（pending/running 子项置 cancelled） |
| GET | `/video/snap/analysis/item/list` | 子项列表（可按状态过滤/分页） |
| POST | `/video/snap/analysis/item/retry` | 失败子项重跑（按 item_ids 或 batch_id） |

## 4. 关键实现要点

1. **推理不重复加载模型**：批量分析统一调用 AI 集群单图接口
   `/model/cluster/{model_id}/inference/run`，`input_source` 直接给对象存储下载地址，
   VIDEO 侧只负责选图、并发调度、重试与进度汇总。
2. **提交前强制限流**：单批次默认上限 500 张 / 2 GiB（`IMAGE_ANALYSIS_MAX_ITEMS` / `MAX_BYTES`），
   避免一次勾选把三个月数据塞进队列；worker 侧另有全局 QPS 限速（默认 60/min）。
3. **失败重试**：默认最多 3 次尝试（指数退避），耗尽后置 `dead` 而不是无限重试。
4. **进程重启续跑**：定时任务每 5 分钟把孤儿 `running` 子项复位并续跑（`resume_interrupted_batches`），
   避免批次卡死。
5. **包内成员按需读取**：成员图片从 zip 里按中央目录偏移读取（`_S3RangeFile` + Range GET），
   不整包下载；缩略图与成员读取有磁盘缓存和并发上限，避免页面浏览打爆内存。
6. **过期分两层**：应用侧只标记/清理索引（`expire_packages`，每 30 分钟），
   真实对象删除交给桶前缀生命周期规则（`apply_snap_lifecycle`，每 24 小时校准一次）。

## 5. 配置

| 环境变量 | 默认 | 说明 |
|----------|------|------|
| `SNAP_CAPTURE_BUCKET` | `snap-capture` | 抓拍对象存储 bucket |
| `SNAP_CAPTURE_MAX_CAMERAS` | 8 | 单节点策略允许的最大相机数（预算校验用） |
| `SNAP_EVENT_ACTIVE_WINDOW_SEC` | 120 | 事件窗口活跃判定秒数 |
| `SNAP_FULL_RETENTION_DAYS` / `SNAP_EVENT_RETENTION_DAYS` / `SNAP_SAMPLE_RETENTION_DAYS` | 3 / 4 / 5 | 三类前缀的保留天数（生命周期规则，覆盖策略默认值） |
| `SNAP_LIFECYCLE_ENABLED` | `true` | 是否下发桶生命周期规则 |
| `SNAP_MEMBER_CACHE_DIR` / `SNAP_MEMBER_CACHE_BYTES` | 系统临时目录 / 2 GiB | 包内成员磁盘缓存目录与总量上限 |
| `SNAP_MEMBER_CONCURRENCY` | 4 | 成员读取并发上限 |
| `SNAP_SAMPLE_SCAN_LOOKBACK_DAYS` | 7 | 抽样帧回溯扫描天数 |
| `SNAP_SAMPLE_ANALYSIS_TIMEOUT_SEC` | 30 | 抽样帧分析提交超时 |
| `IMAGE_ANALYSIS_MAX_ITEMS` | 500 | 单批次最大张数 |
| `IMAGE_ANALYSIS_MAX_BYTES` | 2 GiB | 单批次预估字节上限 |
| `IMAGE_ANALYSIS_CONCURRENCY` / `IMAGE_ANALYSIS_MAX_CONCURRENCY` | 4 / 8 | 批次并发与并发上限 |
| `IMAGE_ANALYSIS_MAX_ATTEMPTS` | 3 | 单张最大尝试次数 |
| `IMAGE_ANALYSIS_RETRY_BACKOFF_SEC` | 2 | 重试退避基数 |
| `IMAGE_ANALYSIS_RATE_PER_MIN` | 60 | 全局推理 QPS（每分钟） |
| `IMAGE_ANALYSIS_TIMEOUT_SEC` | 120 | 单张推理超时 |

## 6. 定时任务

| 任务 ID | 周期 | 作用 |
|---------|------|------|
| `expire_snap_packages` | 30 分钟 | 标记/清理过期包索引 |
| `apply_snap_lifecycle` | 24 小时 | 校准三类前缀的桶生命周期规则 |
| `scan_snap_samples` | 30 分钟 | 扫描抽样帧对象，必要时提交自动分析 |
| `resume_image_analysis_batches` | 5 分钟 | 复位孤儿子项并续跑未完成批次 |

## 7. 运维与验证

```bash
# 单元测试（SQLite 内存库 + Fake MinIO，无需外部依赖）
cd VIDEO && python -m pytest test_snap_package_api.py test_snap_lifecycle.py test_image_analysis_batch.py -q

# 手工核验：列出最近 1 天的包
curl -s 'http://127.0.0.1:5000/video/snap/package/list?kind=full&pageNo=1&pageSize=20' | jq '.total'

# 手工核验：包统计（缺帧/占用字节）
curl -s 'http://127.0.0.1:5000/video/snap/package/stats' | jq '.data.totals'
```

WEB 侧入口：`设备空间 → 抓拍图库`（单张「分析」/勾选后「批量分析」）、`抓拍空间管理 → 全量帧`（包浏览/导出）。

## 8. 已知边界

- 包内成员浏览只支持 zip 包与单对象包；包超过 `SNAP_MEMBER_CACHE_BYTES` 时缓存自动淘汰，回退到 Range 直读。
- 批量分析按「一张图一次推理」调度，不做多图批推理；大模型（如 VLM 类）建议降低
  `IMAGE_ANALYSIS_CONCURRENCY` 并提高 `IMAGE_ANALYSIS_TIMEOUT_SEC`。
- 盒子侧采集载体与采集任务下发接口为后续提交，云端已按契约预留（策略/凭证/回执三段）。
