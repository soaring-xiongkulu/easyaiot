-- 2026-12-31 媒体栈监控：心跳与哨兵快照增加媒体栈版本/自检结构
-- 依据：SENTINEL run_sentinel.py 的 collect_media_stack（版本、基线差异、status/verify 自检结果）
-- 说明：列可空且带默认值，历史行不受影响；Agent 未上报时保持默认 '{}'。
ALTER TABLE public.node_metric_snapshot
    ADD COLUMN IF NOT EXISTS media_stack jsonb DEFAULT '{}'::jsonb;

COMMENT ON COLUMN public.node_metric_snapshot.media_stack IS
    '媒体栈快照：version/expectedVersion/versionMismatch/statusOk/verifyOk/detail/checkedAt';

ALTER TABLE public.node_sentinel_snapshot
    ADD COLUMN IF NOT EXISTS media_stack jsonb DEFAULT '{}'::jsonb;

UPDATE public.node_sentinel_snapshot SET media_stack = '{}'::jsonb WHERE media_stack IS NULL;

ALTER TABLE public.node_sentinel_snapshot
    ALTER COLUMN media_stack SET NOT NULL;

COMMENT ON COLUMN public.node_sentinel_snapshot.media_stack IS
    '媒体栈快照：版本与自检结果，随哨兵探测更新，供节点详情历史展示';
