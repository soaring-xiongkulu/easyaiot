<template>
  <BasicModal
    v-model:open="modalOpen"
    title="批量图片分析"
    width="1080px"
    :footer="null"
    destroy-on-close
    centered
  >
    <div class="batch-analysis">
      <div class="submit-panel">
        <Tabs v-model:activeKey="mode" size="small" class="mode-tabs">
          <TabPane key="objects">
            <template #tab>已选图片（{{ images.length }}）</template>
            <div class="mode-hint">
              在图库中勾选图片后提交；单批上限 {{ limits.max_items }} 张 /
              {{ formatBytes(limits.max_bytes) }}，推理由服务端并发调度。
            </div>
          </TabPane>
          <TabPane key="device">
            <template #tab>按设备 + 时间范围</template>
            <div class="device-form">
              <Input
                v-model:value="deviceId"
                placeholder="设备ID，例如 hk138_sub"
                class="device-input"
                allow-clear
              />
              <RangePicker
                v-model:value="deviceRange"
                show-time
                format="YYYY-MM-DD HH:mm:ss"
                :placeholder="['开始时间', '结束时间']"
                class="device-range"
              />
              <Select
                v-model:value="rangeSource"
                :options="sourceOptions"
                placeholder="来源（可选）"
                allow-clear
                class="device-source"
              />
            </div>
          </TabPane>
        </Tabs>

        <div class="submit-bar">
          <Select
            v-model:value="selectedModelId"
            :options="modelOptions"
            :loading="modelsLoading"
            placeholder="选择模型（需有 PT/ONNX 等可本机推理权重）"
            class="service-select"
            show-search
            option-filter-prop="label"
          />
          <span class="concurrency-label">并发</span>
          <InputNumber
            v-model:value="concurrency"
            :min="1"
            :max="limits.max_concurrency"
            class="concurrency-input"
          />
          <Button type="primary" :loading="submitting" @click="handleSubmit">创建批次</Button>
          <Button :loading="batchesLoading" @click="loadBatches">刷新批次</Button>
        </div>
      </div>

      <div class="batch-table">
        <Table
          :columns="batchColumns"
          :data-source="batches"
          :loading="batchesLoading"
          :pagination="batchPagination"
          row-key="id"
          size="small"
          :scroll="{ x: 900 }"
        >
          <template #bodyCell="{ column, record }">
            <template v-if="column.key === 'status'">
              <Tag :color="batchStatusColor(record.status)">{{ batchStatusText(record.status) }}</Tag>
            </template>
            <template v-else-if="column.key === 'progress'">
              <Progress
                :percent="record.progress"
                size="small"
                :status="record.status === 'failed' ? 'exception' : undefined"
              />
              <span class="progress-text">
                {{ record.succeeded }}/{{ record.total }} 成功，失败 {{ record.failed }}
              </span>
            </template>
            <template v-else-if="column.key === 'service'">
              {{ record.service_name || `模型 #${record.model_id}` }}
            </template>
            <template v-else-if="column.key === 'mode'">
              {{ record.input_mode === 'device_range' ? '设备+时间' : '图库多选' }}
            </template>
            <template v-else-if="column.key === 'created_at'">
              {{ formatTime(record.created_at) }}
            </template>
            <template v-else-if="column.key === 'action'">
              <div class="row-actions">
                <Button type="link" size="small" @click="openItems(record)">子项</Button>
                <Button
                  type="link"
                  size="small"
                  :disabled="!['pending', 'running'].includes(record.status)"
                  @click="handleCancel(record)"
                >
                  取消
                </Button>
                <Button
                  type="link"
                  size="small"
                  :disabled="record.failed === 0"
                  @click="handleRetry(record)"
                >
                  重跑失败
                </Button>
              </div>
            </template>
          </template>
          <template #emptyText>
            <Empty description="暂无批量分析批次" />
          </template>
        </Table>
      </div>

      <BasicModal
        v-model:open="itemsOpen"
        :title="itemsTitle"
        width="1000px"
        :footer="null"
        destroy-on-close
        centered
      >
        <div class="item-toolbar">
          <Select
            v-model:value="itemStatusFilter"
            :options="itemStatusOptions"
            placeholder="全部状态"
            allow-clear
            class="item-status-select"
            @change="loadItems(true)"
          />
          <span class="item-summary">{{ itemSummary }}</span>
        </div>
        <Table
          :columns="itemColumns"
          :data-source="items"
          :loading="itemsLoading"
          :pagination="itemPagination"
          row-key="id"
          size="small"
          :scroll="{ y: 420 }"
        >
          <template #bodyCell="{ column, record }">
            <template v-if="column.key === 'status'">
              <Tag :color="itemStatusColor(record.status)">
                {{ itemStatusText(record.status) }}
              </Tag>
            </template>
            <template v-else-if="column.key === 'filename'">
              <span :title="record.object_name">{{ record.filename || record.object_name }}</span>
            </template>
            <template v-else-if="column.key === 'captured_at'">
              {{ formatTime(record.captured_at) }}
            </template>
            <template v-else-if="column.key === 'detection'">
              {{ record.detection_count ?? '-' }}
            </template>
            <template v-else-if="column.key === 'result'">
              <a
                v-if="record.annotated_url"
                :href="resolveUrl(record.annotated_url)"
                target="_blank"
                rel="noopener"
              >
                标注图
              </a>
              <a
                v-if="record.result_json_url"
                :href="resolveUrl(record.result_json_url)"
                target="_blank"
                rel="noopener"
                class="json-link"
              >
                JSON
              </a>
              <span v-if="!record.annotated_url && !record.result_json_url">-</span>
            </template>
            <template v-else-if="column.key === 'attempts'">
              {{ record.attempts }}
            </template>
            <template v-else-if="column.key === 'error'">
              <span class="error-text" :title="record.error || ''">{{ record.error || '-' }}</span>
            </template>
          </template>
          <template #emptyText>
            <Empty description="暂无子项" />
          </template>
        </Table>
      </BasicModal>
    </div>
  </BasicModal>
</template>

<script lang="ts" setup>
import { computed, onBeforeUnmount, ref, watch } from 'vue';
import {
  DatePicker,
  Tabs,
  TabPane,
  Select,
  Input,
  InputNumber,
  Table,
  Tag,
  Progress,
  Empty,
} from 'ant-design-vue';
import type { TableColumnsType } from 'ant-design-vue';
import dayjs, { type Dayjs } from 'dayjs';
import { BasicModal } from '@/components/Modal';
import { Button } from '@/components/Button';
import { useMessage } from '@/hooks/web/useMessage';
import { getDeployServicePage, getModelPage } from '@/api/device/model';
import {
  cancelSnapAnalysisBatch,
  createSnapAnalysisBatch,
  getSnapAnalysisBatchList,
  getSnapAnalysisItemList,
  getSnapAnalysisLimits,
  retrySnapAnalysisItems,
  type ImageAnalysisBatchItem,
  type ImageAnalysisBatchStatus,
  type ImageAnalysisItem,
  type ImageAnalysisItemStatus,
  type ImageAnalysisLimits,
  type SnapImage,
} from '@/api/device/snap';
import { SNAP_IMAGE_SOURCE_OPTIONS } from '@/views/camera/utils/snapImageSource';
import type { SnapImageSource } from '@/api/device/snap';
import { resolveAlertImageDisplayUrl } from '@/utils/alertMinioImage';

defineOptions({ name: 'SnapImageBatchAnalysisModal' });

interface ModelItem {
  id: number;
  name?: string;
  version?: string;
  model_path?: string;
  onnx_model_path?: string;
  torchscript_model_path?: string;
  openvino_model_path?: string;
}

const props = defineProps<{
  open: boolean;
  spaceId: number | null;
  images: SnapImage[];
}>();

const emit = defineEmits<{
  (e: 'update:open', value: boolean): void;
  (e: 'created'): void;
}>();

const { createMessage } = useMessage();
const { RangePicker } = DatePicker;

const modalOpen = computed({
  get: () => props.open,
  set: (value: boolean) => emit('update:open', value),
});

const limits = ref<ImageAnalysisLimits>({
  max_items: 500,
  max_bytes: 2 * 1024 * 1024 * 1024,
  default_concurrency: 4,
  max_concurrency: 8,
  max_attempts: 3,
  rate_per_minute: 60,
});

const mode = ref<string>('objects');
const deviceId = ref('');
const deviceRange = ref<[Dayjs, Dayjs] | null>(null);
const rangeSource = ref<SnapImageSource | ''>('');
const sourceOptions = SNAP_IMAGE_SOURCE_OPTIONS.filter((item) => item.value !== '').map((item) => ({
  label: item.label,
  value: item.value,
}));

const models = ref<ModelItem[]>([]);
const modelsLoading = ref(false);
/** 已有 running 部署服务（Nacos 已注册）的模型 ID：集群推理必须命中服务实例 */
const runningModelIds = ref<Set<number>>(new Set());
const selectedModelId = ref<number | undefined>(undefined);
const concurrency = ref(4);
const submitting = ref(false);

const batches = ref<ImageAnalysisBatchItem[]>([]);
const batchesLoading = ref(false);
const batchPage = ref(1);
const batchPageSize = ref(10);
const batchTotal = ref(0);

const itemsOpen = ref(false);
const items = ref<ImageAnalysisItem[]>([]);
const itemsLoading = ref(false);
const itemsBatchId = ref<number | null>(null);
const itemsTitle = ref('批次子项');
const itemPage = ref(1);
const itemPageSize = ref(20);
const itemTotal = ref(0);
const itemStatusFilter = ref<ImageAnalysisItemStatus | ''>('');
const itemSummary = ref('');

let pollTimer: ReturnType<typeof setInterval> | null = null;

/** 只有带可本机推理权重（PT/ONNX/TorchScript/OpenVINO）的模型才能用于图片分析 */
function hasLocalWeights(model: ModelItem) {
  return !!(
    model.model_path ||
    model.onnx_model_path ||
    model.torchscript_model_path ||
    model.openvino_model_path
  );
}

const modelOptions = computed(() =>
  models.value.map((model) => ({
    label: `${model.name || `模型 #${model.id}`}${model.version ? ` (${model.version})` : ''}${
      runningModelIds.value.has(model.id) ? '' : '（未部署服务）'
    }`,
    value: model.id,
  })),
);

const batchColumns: TableColumnsType<ImageAnalysisBatchItem> = [
  { title: '批次', key: 'id', dataIndex: 'id', width: 80 },
  { title: '状态', key: 'status', width: 100 },
  { title: '进度', key: 'progress', width: 240 },
  { title: '模型', key: 'service', width: 200, ellipsis: true },
  { title: '选图方式', key: 'mode', width: 100 },
  { title: '创建时间', key: 'created_at', width: 160 },
  { title: '操作', key: 'action', width: 200, fixed: 'right' },
];

const itemColumns: TableColumnsType<ImageAnalysisItem> = [
  { title: '文件名', key: 'filename', ellipsis: true },
  { title: '状态', key: 'status', width: 90 },
  { title: '抓拍时间', key: 'captured_at', width: 160 },
  { title: '检测数', key: 'detection', width: 80 },
  { title: '结果', key: 'result', width: 120 },
  { title: '尝试', key: 'attempts', width: 70 },
  { title: '失败原因', key: 'error', width: 200, ellipsis: true },
];

const itemStatusOptions = [
  { label: '待处理', value: 'pending' },
  { label: '处理中', value: 'running' },
  { label: '成功', value: 'done' },
  { label: '失败', value: 'dead' },
  { label: '已取消', value: 'cancelled' },
];

const batchPagination = computed(() => ({
  current: batchPage.value,
  pageSize: batchPageSize.value,
  total: batchTotal.value,
  showSizeChanger: true,
  pageSizeOptions: ['10', '20', '50'],
  onChange: (page: number, size: number) => {
    batchPage.value = page;
    batchPageSize.value = size;
    loadBatches();
  },
}));

const itemPagination = computed(() => ({
  current: itemPage.value,
  pageSize: itemPageSize.value,
  total: itemTotal.value,
  showSizeChanger: true,
  pageSizeOptions: ['10', '20', '50', '100'],
  onChange: (page: number, size: number) => {
    itemPage.value = page;
    itemPageSize.value = size;
    loadItems();
  },
}));

function formatBytes(bytes: number) {
  if (!bytes) return '-';
  if (bytes >= 1024 * 1024 * 1024) return `${(bytes / 1024 ** 3).toFixed(1)}GB`;
  if (bytes >= 1024 * 1024) return `${(bytes / 1024 ** 2).toFixed(0)}MB`;
  return `${(bytes / 1024).toFixed(0)}KB`;
}

function formatTime(value?: string | null) {
  if (!value) return '-';
  return dayjs(value).format('MM-DD HH:mm:ss');
}

function resolveUrl(url?: string | null) {
  return url ? resolveAlertImageDisplayUrl(url) : '';
}

function batchStatusText(status: ImageAnalysisBatchStatus) {
  const map: Record<string, string> = {
    pending: '排队中',
    running: '执行中',
    completed: '已完成',
    failed: '失败',
    cancelled: '已取消',
  };
  return map[status] || status;
}

function batchStatusColor(status: ImageAnalysisBatchStatus) {
  const map: Record<string, string> = {
    pending: 'default',
    running: 'processing',
    completed: 'success',
    failed: 'error',
    cancelled: 'warning',
  };
  return map[status] || 'default';
}

function itemStatusText(status: ImageAnalysisItemStatus) {
  const map: Record<string, string> = {
    pending: '待处理',
    running: '处理中',
    done: '成功',
    dead: '失败',
    cancelled: '已取消',
  };
  return map[status] || status;
}

function itemStatusColor(status: ImageAnalysisItemStatus) {
  const map: Record<string, string> = {
    pending: 'default',
    running: 'processing',
    done: 'success',
    dead: 'error',
    cancelled: 'warning',
  };
  return map[status] || 'default';
}

async function loadLimits() {
  try {
    const response: any = await getSnapAnalysisLimits();
    // 拦截器已解包：payload 直接是数据对象；兼容未解包的 {code,msg,data}
    const payload = response?.code !== undefined ? response?.data : response;
    if (payload) {
      limits.value = { ...limits.value, ...payload };
      concurrency.value = limits.value.default_concurrency;
    }
  } catch (error) {
    console.error('加载批量分析上限失败', error);
  }
}

async function loadModels() {
  modelsLoading.value = true;
  try {
    const [modelResponse, serviceResponse] = await Promise.all([
      getModelPage({ pageNo: 1, pageSize: 200 }),
      getDeployServicePage({ pageNo: 1, pageSize: 100 }).catch(() => null),
    ]);
    const serviceList = Array.isArray(serviceResponse?.data) ? serviceResponse.data : [];
    runningModelIds.value = new Set(
      serviceList
        .filter((service: any) => service.status === 'running' && service.model_id)
        .map((service: any) => Number(service.model_id)),
    );
    const list: ModelItem[] = Array.isArray(modelResponse?.data) ? modelResponse.data : [];
    models.value = list.filter(hasLocalWeights);
    if (selectedModelId.value && !models.value.some((m) => m.id === selectedModelId.value)) {
      selectedModelId.value = undefined;
    }
  } catch (error) {
    console.error('加载模型列表失败', error);
    createMessage.error('加载模型列表失败');
    models.value = [];
  } finally {
    modelsLoading.value = false;
  }
}

async function loadBatches() {
  batchesLoading.value = true;
  try {
    const response = await getSnapAnalysisBatchList({
      pageNo: batchPage.value,
      pageSize: batchPageSize.value,
    });
    if (response?.code === 0 && Array.isArray(response.data)) {
      batches.value = response.data;
      batchTotal.value = response.total ?? response.data.length;
      startPollingIfNeeded();
    } else {
      createMessage.error(response?.msg || '加载批次失败');
    }
  } catch (error) {
    console.error('加载批次失败', error);
    createMessage.error('加载批次失败');
  } finally {
    batchesLoading.value = false;
  }
}

function startPollingIfNeeded() {
  const active = batches.value.some((batch) => ['pending', 'running'].includes(batch.status));
  if (active && !pollTimer) {
    pollTimer = setInterval(() => {
      loadBatches();
      if (itemsOpen.value) loadItems();
    }, 3000);
  } else if (!active && pollTimer) {
    stopPolling();
  }
}

function stopPolling() {
  if (pollTimer) {
    clearInterval(pollTimer);
    pollTimer = null;
  }
}

function buildPayload() {
  const modelId = selectedModelId.value;
  if (!modelId) {
    createMessage.warning('请选择可分析的模型');
    return null;
  }
  if (!runningModelIds.value.has(modelId)) {
    createMessage.warning('该模型还没有运行中的推理服务，请先在「模型部署」里部署该模型后再分析');
    return null;
  }
  const base = {
    model_id: modelId,
    concurrency: concurrency.value,
  };
  if (mode.value === 'objects') {
    if (!props.images.length) {
      createMessage.warning('请先在图库中勾选图片');
      return null;
    }
    if (props.images.length > limits.value.max_items) {
      createMessage.warning(`单批最多 ${limits.value.max_items} 张`);
      return null;
    }
    return {
      ...base,
      objects: props.images.map((image) => ({
        object_name: image.object_name,
        bucket_name: image.bucket_name,
        captured_at: image.captured_at,
        size: image.size,
      })),
    };
  }
  if (!deviceId.value.trim()) {
    createMessage.warning('请填写设备ID');
    return null;
  }
  if (!deviceRange.value?.[0] || !deviceRange.value?.[1]) {
    createMessage.warning('请选择时间范围');
    return null;
  }
  return {
    ...base,
    device_id: deviceId.value.trim(),
    start_time: deviceRange.value[0].format('YYYY-MM-DD HH:mm:ss'),
    end_time: deviceRange.value[1].format('YYYY-MM-DD HH:mm:ss'),
    source: rangeSource.value || undefined,
    space_id: props.spaceId ?? undefined,
  };
}

async function handleSubmit() {
  const payload = buildPayload();
  if (!payload) return;
  submitting.value = true;
  try {
    const response: any = await createSnapAnalysisBatch(payload);
    // 拦截器已解包：成功时直接返回批次对象；未接包时仍是 {code,msg,data}
    const created = response?.code !== undefined ? response?.data : response;
    if (response?.code !== undefined && response.code !== 0) {
      throw new Error(response?.msg || '创建批次失败');
    }
    createMessage.success(`批次 #${created?.id} 已创建，共 ${created?.total} 张`);
    emit('created');
    batchPage.value = 1;
    await loadBatches();
  } catch (error: any) {
    createMessage.error(error?.response?.data?.msg || error?.message || '创建批次失败');
  } finally {
    submitting.value = false;
  }
}

async function handleCancel(record: ImageAnalysisBatchItem) {
  try {
    const response: any = await cancelSnapAnalysisBatch(record.id);
    if (response?.code !== undefined && response.code !== 0) throw new Error(response?.msg || '取消失败');
    createMessage.success(`批次 #${record.id} 已取消`);
    await loadBatches();
  } catch (error: any) {
    createMessage.error(error?.response?.data?.msg || error?.message || '取消失败');
  }
}

async function handleRetry(record: ImageAnalysisBatchItem) {
  try {
    const response: any = await retrySnapAnalysisItems({ batch_id: record.id });
    if (response?.code !== undefined && response.code !== 0) throw new Error(response?.msg || '重跑失败');
    createMessage.success(`已重跑 ${response?.reset ?? response?.data?.reset ?? 0} 个子项`);
    await loadBatches();
  } catch (error: any) {
    createMessage.error(error?.response?.data?.msg || error?.message || '重跑失败');
  }
}

async function openItems(record: ImageAnalysisBatchItem) {
  itemsBatchId.value = record.id;
  itemsTitle.value = `批次 #${record.id} 子项（成功 ${record.succeeded} / 失败 ${record.failed} / 共 ${record.total}）`;
  itemPage.value = 1;
  itemStatusFilter.value = '';
  itemsOpen.value = true;
  await loadItems();
}

async function loadItems(resetPage = false) {
  if (!itemsBatchId.value) return;
  if (resetPage) itemPage.value = 1;
  itemsLoading.value = true;
  try {
    const response = await getSnapAnalysisItemList({
      batch_id: itemsBatchId.value,
      status: itemStatusFilter.value || undefined,
      pageNo: itemPage.value,
      pageSize: itemPageSize.value,
    });
    if (response?.code === 0 && Array.isArray(response.data)) {
      items.value = response.data;
      itemTotal.value = response.total ?? response.data.length;
      itemSummary.value = `共 ${itemTotal.value} 条`;
    } else {
      createMessage.error(response?.msg || '加载子项失败');
    }
  } catch (error) {
    console.error('加载子项失败', error);
    createMessage.error('加载子项失败');
  } finally {
    itemsLoading.value = false;
  }
}

watch(
  () => props.open,
  (visible) => {
    if (!visible) {
      stopPolling();
      return;
    }
    itemsOpen.value = false;
    loadLimits();
    loadModels();
    batchPage.value = 1;
    loadBatches();
  },
);

onBeforeUnmount(stopPolling);
</script>

<style lang="less" scoped>
.batch-analysis {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.submit-panel {
  border: 1px solid #f0f0f0;
  border-radius: 6px;
  padding: 8px 12px 12px;

  .mode-hint {
    font-size: 12px;
    color: #8c8c8c;
    padding: 4px 0 8px;
  }

  .device-form {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    padding: 4px 0 8px;

    .device-input {
      width: 220px;
    }

    .device-range {
      width: 380px;
    }

    .device-source {
      width: 150px;
    }
  }
}

.submit-bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;

  .service-select {
    width: 280px;
  }

  .concurrency-label {
    font-size: 13px;
    color: #595959;
  }

  .concurrency-input {
    width: 80px;
  }
}

.batch-table {
  .progress-text {
    display: block;
    font-size: 12px;
    color: #8c8c8c;
  }
}

.row-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0;
}

.item-toolbar {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 8px;

  .item-status-select {
    width: 140px;
  }

  .item-summary {
    font-size: 12px;
    color: #8c8c8c;
  }
}

.json-link {
  margin-left: 8px;
}

.error-text {
  color: #cf1322;
}
</style>