-- 2026-12-30 端侧带宽指标 V2：新增窄表 edge_bandwidth_metric（60 秒抽稀落库，供曲线查询）
-- 依据：docs/开发规范/端侧限流技术实现-专题文档.md §12
-- 说明：仅存带宽维度，独立于 node_metric_snapshot（后者 10 秒一条，直查 jsonb 不适合画曲线）
CREATE TABLE IF NOT EXISTS public.edge_bandwidth_metric (
    id bigserial NOT NULL,
    node_id bigint NOT NULL,
    collected_at timestamp without time zone NOT NULL,
    -- 容量（tc root rate，= 实测瓶颈 × 0.85~0.9）
    uplink_total_kbps integer,
    uplink_dev character varying(64),
    -- 实际发送（网卡 tx_bytes 差分，含所有业务）
    tx_kbps integer,
    -- 应用层整形额度（来自 RUNTIME capture-agent 的 status.json）
    available_kbps integer,
    pool_kbps integer,
    tier integer,
    tier_name character varying(64),
    p2_mean_kbps integer,
    p3_rate_kbps integer,
    -- 补传积压（spool 未上传字节）
    backfill_bytes bigint,
    creator character varying(64),
    create_time timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    updater character varying(64),
    update_time timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    deleted smallint DEFAULT 0,
    CONSTRAINT edge_bandwidth_metric_pkey PRIMARY KEY (id)
);

CREATE INDEX IF NOT EXISTS idx_edge_bandwidth_metric_node_time
    ON public.edge_bandwidth_metric USING btree (node_id, collected_at DESC);

COMMENT ON TABLE public.edge_bandwidth_metric IS '端侧上行带宽指标窄表：每节点 60 秒一条，供带宽负载曲线与档位展示';
COMMENT ON COLUMN public.edge_bandwidth_metric.node_id IS '计算节点 ID（compute_node.id）';
COMMENT ON COLUMN public.edge_bandwidth_metric.collected_at IS '采样时间（服务端落库时间）';
COMMENT ON COLUMN public.edge_bandwidth_metric.uplink_total_kbps IS '上行容量 kbps（tc root rate）';
COMMENT ON COLUMN public.edge_bandwidth_metric.uplink_dev IS '上行网卡名';
COMMENT ON COLUMN public.edge_bandwidth_metric.tx_kbps IS '实际发送 kbps（网卡 tx_bytes 差分）';
COMMENT ON COLUMN public.edge_bandwidth_metric.available_kbps IS '应用层可用额度 kbps';
COMMENT ON COLUMN public.edge_bandwidth_metric.pool_kbps IS '当前档位总池 kbps';
COMMENT ON COLUMN public.edge_bandwidth_metric.tier IS '整形档位（五档阶梯 0~4）';
COMMENT ON COLUMN public.edge_bandwidth_metric.tier_name IS '整形档位名称';
COMMENT ON COLUMN public.edge_bandwidth_metric.p2_mean_kbps IS 'P2 突发桶 60 秒滑窗平均码率 kbps';
COMMENT ON COLUMN public.edge_bandwidth_metric.p3_rate_kbps IS 'P3 补传当前速率 kbps';
COMMENT ON COLUMN public.edge_bandwidth_metric.backfill_bytes IS '补传积压字节（spool 未上传）';
