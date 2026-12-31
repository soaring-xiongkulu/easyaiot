-- 2026-12-30 端侧带宽指标 V1：node_metric_snapshot 增加结构化带宽快照列
-- 依据：docs/开发规范/端侧限流技术实现-专题文档.md（端侧限流指标采集）
-- 说明：列可空，历史行不受影响；Agent 未上报时写入 NULL。
ALTER TABLE public.node_metric_snapshot
    ADD COLUMN IF NOT EXISTS bandwidth jsonb;

COMMENT ON COLUMN public.node_metric_snapshot.bandwidth IS
    '带宽结构化指标：uplinkTotalKbps/txKbps/availableKbps/tier/poolKbps/p2MeanKbps/p3RateKbps/backfillBytes';
