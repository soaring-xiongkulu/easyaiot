<template>
  <Drawer
    :open="open"
    title="采集策略配置"
    width="720"
    placement="right"
    destroy-on-close
    @close="handleClose"
  >
    <div v-if="loading" class="policy-loading">
      <Spin tip="正在读取策略..." />
    </div>
    <div v-else class="policy-body">
      <div class="policy-scope">
        <RadioGroup v-model:value="scope" button-style="solid" @change="handleScopeChange">
          <RadioButton value="global">全局默认</RadioButton>
          <RadioButton value="node">节点覆盖</RadioButton>
        </RadioGroup>
        <Select
          v-if="scope === 'node'"
          v-model:value="selectedNodeId"
          class="node-select"
          placeholder="选择节点"
          :options="nodeOptions"
          @change="handleNodeChange"
        />
        <span v-if="scope === 'node' && config?.camera_count !== undefined" class="scope-hint">
          该节点相机 {{ config?.camera_count ?? 0 }} 路
        </span>
      </div>

      <Alert
        :type="budgetAlertType"
        show-icon
        :closable="false"
        class="budget-alert"
      >
        <template #message>
          <div class="budget-line">
            <span>日增 {{ formatBytes(budget.daily) }}</span>
            <span>占单盒上行预算 {{ (budget.ratio * 100).toFixed(1) }}%</span>
            <span>单包 {{ formatBytes(budget.packageBytes) }}</span>
            <span>预计上传 {{ formatSeconds(budget.uploadSeconds) }}</span>
          </div>
        </template>
        <template #description>
          <span v-if="budget.ratio > 0.9">超过 90% 预算，禁止保存：请降低画质档位或放宽采集间隔。</span>
          <span v-else-if="budget.ratio >= 0.7">已超过 70% 预算，链路余量偏小，事件帧突发时可能积压。</span>
          <span v-else>预算充足（按业务承载 10Mbps × 70% ≈ 7Mbps 折算）。</span>
        </template>
      </Alert>

      <Form label-align="left" :label-col="{ span: 9 }" :wrapper-col="{ span: 15 }" class="policy-form">
        <Divider orientation="left">全量帧</Divider>
        <FormItem label="启用全量帧">
          <Switch v-model:checked="form.full_enabled" />
        </FormItem>
        <FormItem label="采集间隔（秒）">
          <InputNumber v-model:value="form.full_capture_interval_sec" :min="1" :max="60" class="w-full" />
        </FormItem>
        <FormItem label="打包上传周期（秒）">
          <InputNumber v-model:value="form.full_upload_interval_sec" :min="60" :max="3600" class="w-full" />
        </FormItem>
        <FormItem label="画质档位">
          <Select v-model:value="form.full_resolution_tier" :options="tierOptions" class="w-full" />
        </FormItem>
        <FormItem label="保留天数">
          <InputNumber v-model:value="form.full_retention_days" :min="1" :max="30" class="w-full" />
        </FormItem>
        <FormItem label="上行限速（kbps）">
          <InputNumber v-model:value="form.upload_rate_limit_kbps" :min="256" :max="1024" class="w-full" />
        </FormItem>
        <FormItem label="单包上限（MB）">
          <InputNumber v-model:value="form.max_package_mb" :min="8" :max="52" class="w-full" />
        </FormItem>

        <Divider orientation="left">带宽分层整形</Divider>
        <FormItem label="业务承载总池（kbps）">
          <InputNumber v-model:value="form.uplink_total_kbps" :min="2000" :max="20000" class="w-full" />
        </FormItem>
        <FormItem label="视频上限（kbps）">
          <InputNumber v-model:value="form.video_rate_limit_kbps" :min="512" :max="20000" class="w-full" />
        </FormItem>
        <FormItem label="抓拍突发（kbps）">
          <InputNumber v-model:value="form.snapshot_burst_kbps" :min="256" :max="20000" class="w-full" />
        </FormItem>
        <FormItem label="补传上限（kbps）">
          <InputNumber v-model:value="form.backfill_rate_limit_kbps" :min="256" :max="20000" class="w-full" />
        </FormItem>
        <div class="policy-warning">
          各队列上限是天花板、不叠加成可用带宽；补传仅在视频+抓拍占用低于 70% 时启动且图片优先。当前仅下发配置，盒子侧整形执行面未落地。
        </div>

        <Divider orientation="left">事件帧</Divider>
        <FormItem label="启用事件帧">
          <Switch v-model:checked="form.event_enabled" />
        </FormItem>
        <FormItem label="事件内抓拍间隔（秒）">
          <InputNumber v-model:value="form.event_capture_interval_sec" :min="1" :max="60" class="w-full" />
        </FormItem>
        <FormItem label="保留天数">
          <InputNumber v-model:value="form.event_retention_days" :min="1" :max="30" class="w-full" />
        </FormItem>

        <Divider orientation="left">抽样帧</Divider>
        <FormItem label="启用抽样帧">
          <Switch v-model:checked="form.sample_enabled" />
        </FormItem>
        <FormItem label="抽样间隔（秒）">
          <InputNumber v-model:value="form.sample_sample_interval_sec" :min="60" :max="3600" class="w-full" />
        </FormItem>
        <FormItem label="保留天数">
          <InputNumber v-model:value="form.sample_retention_days" :min="1" :max="30" class="w-full" />
        </FormItem>
        <FormItem label="自动分析抽样帧">
          <Switch v-model:checked="form.sample_auto_analyze" />
        </FormItem>
        <FormItem label="分析模型 ID（0=默认）">
          <InputNumber v-model:value="form.sample_analysis_model_id" :min="0" :max="999999" class="w-full" />
        </FormItem>
      </Form>

      <div v-if="validationMessage" class="policy-warning">{{ validationMessage }}</div>

      <Divider orientation="left">批量应用（节点覆盖）</Divider>
      <div class="batch-panel">
        <div class="batch-actions">
          <Button :loading="previewing" :disabled="saving" @click="handlePreviewAll">预览全部节点</Button>
          <Button type="primary" :loading="applying" :disabled="saving || !canSave" @click="handleApplyAll">
            应用到全部节点
          </Button>
        </div>
        <div v-if="batchResults.length" class="batch-results">
          <div
            v-for="item in batchResults"
            :key="item.node_id"
            class="batch-item"
            :class="{ failed: !item.ok }"
          >
            <span>box{{ item.node_id }}</span>
            <span v-if="item.ok">
              相机 {{ item.camera_count ?? 0 }} 路 · 预算
              {{ ((item.budget?.budget_ratio || 0) * 100).toFixed(1) }}%
            </span>
            <span v-else>{{ item.msg }}</span>
          </div>
        </div>
      </div>

      <div class="policy-footer">
        <Button @click="handleClose">取消</Button>
        <Button type="primary" :loading="saving" :disabled="!canSave" @click="handleSave">保存策略</Button>
      </div>
    </div>
  </Drawer>
</template>

<script lang="ts" setup>
import { computed, reactive, ref, watch } from 'vue';
import {
  Alert,
  Divider,
  Drawer,
  Form,
  InputNumber,
  RadioButton,
  RadioGroup,
  Select,
  Spin,
  Switch,
} from 'ant-design-vue';
import { Button } from '@/components/Button';
import { useMessage } from '@/hooks/web/useMessage';
import {
  applySnapCapturePolicyBatch,
  getSnapCapturePolicyConfig,
  saveSnapCapturePolicyConfig,
  type SnapCapturePolicyConfig,
  type SnapPolicyNodePreview,
} from '@/api/device/snap';

defineOptions({ name: 'SnapCapturePolicyDrawer' });

const props = defineProps<{
  open: boolean;
  nodeId?: number | null;
}>();

const emit = defineEmits<{
  (e: 'update:open', value: boolean): void;
  (e: 'saved'): void;
}>();

const { createMessage } = useMessage();

const FormItem = Form.Item;

const loading = ref(false);
const saving = ref(false);
const previewing = ref(false);
const applying = ref(false);
const config = ref<SnapCapturePolicyConfig | null>(null);
const scope = ref<'global' | 'node'>('global');
const selectedNodeId = ref<number | undefined>(undefined);
const validationMessage = ref('');
const batchResults = ref<SnapPolicyNodePreview[]>([]);

const form = reactive({
  full_enabled: true,
  full_capture_interval_sec: 10,
  full_upload_interval_sec: 600,
  full_resolution_tier: '1080p',
  full_retention_days: 3,
  upload_rate_limit_kbps: 700,
  max_package_mb: 52,
  uplink_total_kbps: 10000,
  video_rate_limit_kbps: 5000,
  snapshot_burst_kbps: 5000,
  backfill_rate_limit_kbps: 3000,
  event_enabled: true,
  event_capture_interval_sec: 5,
  event_retention_days: 4,
  sample_enabled: true,
  sample_sample_interval_sec: 300,
  sample_retention_days: 5,
  sample_auto_analyze: false,
  sample_analysis_model_id: 0,
});

const nodeOptions = computed(() =>
  (config.value?.nodes || []).map((node) => ({
    label: `box${node.id} · ${node.name}`,
    value: node.id,
  })),
);

const tierOptions = computed(() => {
  const tiers = config.value?.tiers || {};
  return Object.keys(tiers).map((tier) => ({
    label: `${tier}（约 ${Math.round((tiers[tier] || 0) / 1024)}KB/张）`,
    value: tier,
  }));
});

const cameraCount = computed(() => {
  if (scope.value !== 'node') return 1;
  return Math.max(1, config.value?.camera_count || 1);
});

const budget = computed(() => {
  const tierBytes = config.value?.tiers?.[form.full_resolution_tier] || 250 * 1024;
  const budgetBytes = Math.max(1, form.uplink_total_kbps || 10000) * 1000 * 0.7 * 86400 / 8;
  const interval = Math.max(1, form.full_capture_interval_sec || 10);
  const uploadInterval = Math.max(60, form.full_upload_interval_sec || 600);
  const daily = cameraCount.value * (86400 / interval) * tierBytes;
  const ratio = budgetBytes > 0 ? daily / budgetBytes : 0;
  const packageBytes = Math.floor(uploadInterval / interval) * tierBytes;
  const rateKbps = Math.max(1, form.upload_rate_limit_kbps || 700);
  return {
    daily,
    ratio,
    packageBytes,
    uploadSeconds: (packageBytes * 8) / (rateKbps * 1000),
  };
});

const budgetAlertType = computed<'success' | 'warning' | 'error'>(() => {
  if (budget.value.ratio > 0.9) return 'error';
  if (budget.value.ratio >= 0.7) return 'warning';
  return 'success';
});

const canSave = computed(() => !validationMessage.value && budget.value.ratio <= 0.9);

function formatBytes(bytes: number) {
  if (!bytes) return '-';
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(0)} KB`;
  if (bytes < 1024 * 1024 * 1024) return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
  return `${(bytes / (1024 * 1024 * 1024)).toFixed(2)} GB`;
}

function formatSeconds(seconds: number) {
  if (!seconds) return '-';
  if (seconds < 60) return `${seconds.toFixed(0)} 秒`;
  return `${(seconds / 60).toFixed(1)} 分钟`;
}

function applyEffective(effective: Record<string, any> | undefined) {
  if (!effective) return;
  const full = effective.full || {};
  const event = effective.event || {};
  const sample = effective.sample || {};
  form.full_enabled = full.enabled !== false;
  form.full_capture_interval_sec = Number(full.capture_interval_sec || 10);
  form.full_upload_interval_sec = Number(full.upload_interval_sec || 600);
  form.full_resolution_tier = String(full.resolution_tier || '1080p');
  form.full_retention_days = Number(full.retention_days || 3);
  form.upload_rate_limit_kbps = Number(effective.upload_rate_limit_kbps || 700);
  form.max_package_mb = Number(effective.max_package_mb || 52);
  form.uplink_total_kbps = Number(effective.uplink_total_kbps || 10000);
  form.video_rate_limit_kbps = Number(effective.video_rate_limit_kbps || 5000);
  form.snapshot_burst_kbps = Number(effective.snapshot_burst_kbps || 5000);
  form.backfill_rate_limit_kbps = Number(effective.backfill_rate_limit_kbps || 3000);
  form.event_enabled = event.enabled !== false;
  form.event_capture_interval_sec = Number(event.capture_interval_sec || 5);
  form.event_retention_days = Number(event.retention_days || 4);
  form.sample_enabled = sample.enabled !== false;
  form.sample_sample_interval_sec = Number(sample.sample_interval_sec || 300);
  form.sample_retention_days = Number(sample.retention_days || 5);
  form.sample_auto_analyze = Boolean(sample.auto_analyze);
  form.sample_analysis_model_id = Number(sample.analysis_model_id || 0);
}

function validateLocally() {
  const interval = form.full_capture_interval_sec;
  const uploadInterval = form.full_upload_interval_sec;
  if (86400 % uploadInterval !== 0) {
    validationMessage.value = '打包上传周期必须能整除 86400 秒';
    return;
  }
  if (uploadInterval % interval !== 0) {
    validationMessage.value = '打包上传周期必须是采集间隔的整数倍';
    return;
  }
  if (budget.value.packageBytes > form.max_package_mb * 1024 * 1024) {
    validationMessage.value = '单包体积超过单包上限，请缩短上传周期或降低画质档位';
    return;
  }
  if (
    form.video_rate_limit_kbps > form.uplink_total_kbps
    || form.snapshot_burst_kbps > form.uplink_total_kbps
    || form.backfill_rate_limit_kbps > form.uplink_total_kbps
  ) {
    validationMessage.value = '各队列上限（视频/抓拍突发/补传）不能大于业务承载总池';
    return;
  }
  validationMessage.value = '';
}

watch(
  () => [form.full_capture_interval_sec, form.full_upload_interval_sec, form.full_resolution_tier, form.max_package_mb,
    form.uplink_total_kbps, form.video_rate_limit_kbps, form.snapshot_burst_kbps, form.backfill_rate_limit_kbps],
  () => validateLocally(),
);

async function loadConfig() {
  loading.value = true;
  validationMessage.value = '';
  try {
    const nodeId = scope.value === 'node' ? selectedNodeId.value || undefined : undefined;
    const response = await getSnapCapturePolicyConfig(nodeId);
    if (response?.code !== 0) {
      createMessage.error(response?.msg || '读取采集策略失败');
      return;
    }
    config.value = response.data as SnapCapturePolicyConfig;
    applyEffective(scope.value === 'node' ? config.value.effective : config.value.effective_global);
    validateLocally();
  } catch (e: any) {
    console.error('读取采集策略失败', e);
    createMessage.error(e?.response?.data?.msg || '读取采集策略失败');
  } finally {
    loading.value = false;
  }
}

function handleScopeChange() {
  if (scope.value === 'node' && !selectedNodeId.value) {
    selectedNodeId.value = props.nodeId || config.value?.nodes?.[0]?.id || undefined;
  }
  void loadConfig();
}

function handleNodeChange() {
  void loadConfig();
}

function buildPayload() {
  return {
    full: {
      enabled: form.full_enabled,
      capture_interval_sec: form.full_capture_interval_sec,
      upload_interval_sec: form.full_upload_interval_sec,
      resolution_tier: form.full_resolution_tier,
      retention_days: form.full_retention_days,
    },
    event: {
      enabled: form.event_enabled,
      capture_interval_sec: form.event_capture_interval_sec,
      retention_days: form.event_retention_days,
    },
    sample: {
      enabled: form.sample_enabled,
      sample_interval_sec: form.sample_sample_interval_sec,
      retention_days: form.sample_retention_days,
      auto_analyze: form.sample_auto_analyze,
      analysis_model_id: form.sample_analysis_model_id,
    },
    upload_rate_limit_kbps: form.upload_rate_limit_kbps,
    max_package_mb: form.max_package_mb,
    uplink_total_kbps: form.uplink_total_kbps,
    video_rate_limit_kbps: form.video_rate_limit_kbps,
    snapshot_burst_kbps: form.snapshot_burst_kbps,
    backfill_rate_limit_kbps: form.backfill_rate_limit_kbps,
  };
}

function allNodeIds(): number[] {
  return (config.value?.nodes || []).map((node) => node.id);
}

async function handlePreviewAll() {
  const nodeIds = allNodeIds();
  if (!nodeIds.length) {
    createMessage.warning('暂无可预览的节点');
    return;
  }
  previewing.value = true;
  try {
    const response = await applySnapCapturePolicyBatch({
      node_ids: nodeIds,
      payload: buildPayload(),
      dry_run: true,
    });
    if (response?.code === 0) {
      batchResults.value = (response.data?.results || []) as SnapPolicyNodePreview[];
    } else {
      createMessage.error(response?.msg || '预览失败');
    }
  } catch (e: any) {
    console.error('批量预览策略失败', e);
    createMessage.error(e?.response?.data?.msg || e?.message || '预览失败');
  } finally {
    previewing.value = false;
  }
}

async function handleApplyAll() {
  const nodeIds = allNodeIds();
  if (!nodeIds.length) {
    createMessage.warning('暂无可应用的节点');
    return;
  }
  applying.value = true;
  try {
    const response = await applySnapCapturePolicyBatch({
      node_ids: nodeIds,
      payload: buildPayload(),
      dry_run: false,
    });
    if (response?.code === 0) {
      batchResults.value = (response.data?.results || []) as SnapPolicyNodePreview[];
      const saved = response.data?.saved_count ?? 0;
      const rejected = response.data?.rejected_count ?? 0;
      createMessage.success(`已应用 ${saved} 个节点${rejected ? `，${rejected} 个被预算拦截` : ''}`);
      emit('saved');
    } else {
      createMessage.error(response?.msg || '批量应用失败');
    }
  } catch (e: any) {
    console.error('批量应用策略失败', e);
    createMessage.error(e?.response?.data?.msg || e?.message || '批量应用失败');
  } finally {
    applying.value = false;
  }
}

async function handleSave() {
  validateLocally();
  if (validationMessage.value) {
    createMessage.warning(validationMessage.value);
    return;
  }
  if (budget.value.ratio > 0.9) {
    createMessage.error('带宽预算超过 90%，禁止保存');
    return;
  }
  if (scope.value === 'node' && !selectedNodeId.value) {
    createMessage.warning('请选择节点');
    return;
  }
  saving.value = true;
  try {
    const payload = buildPayload();
    const response = await saveSnapCapturePolicyConfig({
      scope: scope.value,
      node_id: scope.value === 'node' ? selectedNodeId.value : null,
      payload,
    });
    if (response?.code === 0) {
      config.value = response.data as SnapCapturePolicyConfig;
      applyEffective(scope.value === 'node' ? config.value.effective : config.value.effective_global);
      createMessage.success(`策略已保存（版本 ${response.data?.saved?.policy_version ?? '-'}）`);
      emit('saved');
    } else {
      createMessage.error(response?.msg || '保存失败');
    }
  } catch (e: any) {
    console.error('保存采集策略失败', e);
    createMessage.error(e?.response?.data?.msg || e?.message || '保存失败');
  } finally {
    saving.value = false;
  }
}

function handleClose() {
  emit('update:open', false);
}

watch(
  () => props.open,
  (open) => {
    if (!open) return;
    batchResults.value = [];
    scope.value = props.nodeId ? 'node' : 'global';
    selectedNodeId.value = props.nodeId || undefined;
    void loadConfig();
  },
);
</script>

<style lang="less" scoped>
.policy-loading {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 120px 0;
}

.policy-body {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.policy-scope {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px;

  .node-select {
    min-width: 220px;
  }

  .scope-hint {
    font-size: 12px;
    color: #8c8c8c;
  }
}

.budget-line {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
  font-size: 13px;
}

.policy-form {
  :deep(.ant-form-item) {
    margin-bottom: 12px;
  }
}

.w-full {
  width: 100%;
}

.policy-warning {
  padding: 8px 12px;
  border-radius: 4px;
  background: #fff2f0;
  color: #cf1322;
  font-size: 13px;
}

.batch-panel {
  display: flex;
  flex-direction: column;
  gap: 8px;

  .batch-actions {
    display: flex;
    gap: 8px;
  }

  .batch-results {
    display: flex;
    flex-direction: column;
    gap: 4px;
    max-height: 160px;
    overflow-y: auto;
    padding: 8px 10px;
    border-radius: 4px;
    background: #fafafa;
    font-size: 12px;
    color: #595959;
  }

  .batch-item {
    display: flex;
    gap: 10px;

    &.failed {
      color: #cf1322;
    }
  }
}

.policy-footer {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  padding-top: 8px;
  border-top: 1px solid #f0f0f0;
}
</style>