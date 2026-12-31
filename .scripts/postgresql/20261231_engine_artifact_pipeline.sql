-- 2026-12-31 自研 TensorRT 引擎制品与管线部署（AI 库）
-- 依据：AI/db_models.py 的 ModelEngineArtifact / ModelFileArtifact / EngineBuildTask
--       与 AIService 的 engine_spec/input_source/push_url/engine_mode
-- 说明：全部为新增列/新增表，历史数据不受影响；AI 服务启动时也会由 ensure_* 函数幂等补齐，
--       本脚本用于 DBA 先行执行或离线环境对齐（两者等价，可重复执行）。

-- 1. 模型表：编译后制品登记位（平台只托管与下载，转换在目标盒子本机完成）
ALTER TABLE public.model
    ADD COLUMN IF NOT EXISTS bmodel_path VARCHAR(500);
ALTER TABLE public.model
    ADD COLUMN IF NOT EXISTS om_model_path VARCHAR(500);

COMMENT ON COLUMN public.model.bmodel_path IS 'BM1684/BM1688 编译产物路径（.bmodel）';
COMMENT ON COLUMN public.model.om_model_path IS '昇腾编译产物路径（.om）';

-- 2. TensorRT engine 制品：六项元数据（TRT/CUDA/GPU 架构/精度/输入形状/ONNX 哈希）任一不匹配即视为未命中
CREATE TABLE IF NOT EXISTS public.model_engine_artifact (
    id SERIAL PRIMARY KEY,
    model_id INTEGER NOT NULL REFERENCES public.model(id),
    object_key VARCHAR(500) NOT NULL,
    target VARCHAR(32) DEFAULT 'nvidia',
    env_fingerprint VARCHAR(255),
    trt_version VARCHAR(32),
    cuda_version VARCHAR(32),
    gpu_arch VARCHAR(64),
    precision VARCHAR(16),
    input_shape VARCHAR(64),
    onnx_hash VARCHAR(64),
    md5 VARCHAR(32),
    soc VARCHAR(64),
    jetpack VARCHAR(32),
    source VARCHAR(32) DEFAULT 'box-build',
    file_size BIGINT,
    build_duration_ms INTEGER,
    built_at TIMESTAMP WITHOUT TIME ZONE,
    notes TEXT,
    created_at TIMESTAMP WITHOUT TIME ZONE,
    updated_at TIMESTAMP WITHOUT TIME ZONE
);

CREATE INDEX IF NOT EXISTS ix_model_engine_artifact_model_id ON public.model_engine_artifact (model_id);
CREATE INDEX IF NOT EXISTS ix_model_engine_artifact_md5 ON public.model_engine_artifact (md5);

COMMENT ON TABLE public.model_engine_artifact IS 'TensorRT engine 制品：同一模型可按 JetPack/TRT/精度各存一份';
COMMENT ON COLUMN public.model_engine_artifact.target IS '芯片目标键：nvidia/rk3588/bm1688/ascend310b 等';
COMMENT ON COLUMN public.model_engine_artifact.env_fingerprint IS '构建环境指纹；为空表示环境未登记，不得跨环境复用';

-- 3. 统一制品库：按 md5 去重，相同内容只存一份对象（秒传复用）
CREATE TABLE IF NOT EXISTS public.model_file_artifact (
    id SERIAL PRIMARY KEY,
    md5 VARCHAR(32) NOT NULL UNIQUE,
    object_key VARCHAR(500) NOT NULL,
    file_name VARCHAR(255),
    file_size BIGINT,
    format VARCHAR(32),
    created_at TIMESTAMP WITHOUT TIME ZONE
);

CREATE UNIQUE INDEX IF NOT EXISTS ix_model_file_artifact_md5 ON public.model_file_artifact (md5);

COMMENT ON TABLE public.model_file_artifact IS '模型文件统一制品库：md5 命中即秒传，不重复存储';

-- 4. 节点构建任务：平台发起 → 盒子 build_engine.sh 执行 → 自动回填制品
CREATE TABLE IF NOT EXISTS public.engine_build_task (
    id SERIAL PRIMARY KEY,
    model_id INTEGER NOT NULL REFERENCES public.model(id),
    node_id BIGINT,
    node_host VARCHAR(128),
    node_task_id VARCHAR(64),
    status VARCHAR(20) NOT NULL DEFAULT 'queued',
    precision VARCHAR(16) DEFAULT 'fp16',
    alias VARCHAR(64),
    engine_path VARCHAR(500),
    engine_md5 VARCHAR(32),
    engine_size BIGINT,
    scripts_version VARCHAR(32),
    log_cursor INTEGER DEFAULT 0,
    log_tail TEXT,
    register VARCHAR(32),
    artifact_id INTEGER,
    error TEXT,
    duration_ms INTEGER,
    started_at TIMESTAMP WITHOUT TIME ZONE,
    finished_at TIMESTAMP WITHOUT TIME ZONE,
    created_at TIMESTAMP WITHOUT TIME ZONE,
    updated_at TIMESTAMP WITHOUT TIME ZONE
);

CREATE INDEX IF NOT EXISTS ix_engine_build_task_model_id ON public.engine_build_task (model_id);
CREATE INDEX IF NOT EXISTS ix_engine_build_task_node_task_id ON public.engine_build_task (node_task_id);
CREATE INDEX IF NOT EXISTS ix_engine_build_task_artifact_id ON public.engine_build_task (artifact_id);

COMMENT ON TABLE public.engine_build_task IS '节点上 TensorRT engine 构建任务：进度游标、日志尾部与最终制品';

-- 5. 部署服务：自研 TensorRT 引擎的 service / pipeline 两种模式配置
ALTER TABLE public.ai_service
    ADD COLUMN IF NOT EXISTS engine_spec TEXT;
ALTER TABLE public.ai_service
    ADD COLUMN IF NOT EXISTS input_source VARCHAR(500);
ALTER TABLE public.ai_service
    ADD COLUMN IF NOT EXISTS push_url VARCHAR(500);
ALTER TABLE public.ai_service
    ADD COLUMN IF NOT EXISTS engine_mode VARCHAR(20);

COMMENT ON COLUMN public.ai_service.engine_spec IS '引擎清单 JSON（pipeline 模式：多模型 + 输入输出配置）';
COMMENT ON COLUMN public.ai_service.input_source IS '视频源：rtsp://... 或 /dev/video0（pipeline 模式）';
COMMENT ON COLUMN public.ai_service.push_url IS '推流地址 rtmp://...（pipeline 模式）';
COMMENT ON COLUMN public.ai_service.engine_mode IS 'trt_service（单模型 /inference）| pipeline（多模型 + 推流）';

-- 6. 既有制品行补默认值（历史数据为空视为未登记，不得参与命中）
UPDATE public.model_engine_artifact SET target = 'nvidia' WHERE target IS NULL;
UPDATE public.model_engine_artifact SET source = 'manual' WHERE source IS NULL;
UPDATE public.ai_service SET engine_mode = 'trt_service' WHERE engine_mode IS NULL;
