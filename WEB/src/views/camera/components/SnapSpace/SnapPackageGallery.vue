<template>
  <div class="snap-package-gallery">
    <div class="package-toolbar">
      <div class="toolbar-filters">
        <RangePicker
          v-model:value="dateRange"
          value-format="YYYY-MM-DD"
          :placeholder="['开始日期', '结束日期']"
          class="filter-range"
          @change="handleDateRangeChange"
        />
        <Select
          v-model:value="statusFilter"
          :options="statusOptions"
          placeholder="上传状态"
          allow-clear
          class="filter-select"
        />
        <div class="quick-dates">
          <span
            v-for="chip in quickDateOptions"
            :key="chip.key"
            class="date-chip"
            :class="{ active: activeQuickDate === chip.key }"
            @click="applyQuickDate(chip.key)"
          >
            {{ chip.label }}
          </span>
        </div>
      </div>
      <div class="toolbar-actions">
        <Button @click="handleReset">重置</Button>
        <Button type="primary" @click="handleSearch">查询</Button>
        <Button @click="handleRefresh">刷新</Button>
        <Button @click="taskOpen = true">采集任务</Button>
        <Button @click="policyOpen = true">采集策略</Button>
      </div>
    </div>

    <div v-if="stats" class="stats-bar">
      <span>包 {{ stats.totals.package_count }}</span>
      <span>应有 {{ stats.totals.expected }}</span>
      <span>实有 {{ stats.totals.actual }}</span>
      <span :class="{ danger: stats.totals.missing > 0 }">缺帧 {{ stats.totals.missing }}</span>
      <span>占用 {{ formatSize(stats.totals.bytes) }}</span>
    </div>

    <div class="table-wrapper">
      <Table
        :columns="columns"
        :data-source="packageList"
        :loading="loading"
        :pagination="paginationProp"
        :row-key="(record: SnapPackageItem) => record.id"
        size="middle"
        :scroll="{ y: 'calc(100vh - 360px)' }"
      >
        <template #bodyCell="{ column, record }">
          <template v-if="column.key === 'window'">
            <div class="window-cell" :title="`${formatDateTime(record.window_start)} ~ ${formatDateTime(record.window_end)}`">
              <div>{{ formatDateTime(record.window_end) }}</div>
              <div class="window-sub">{{ formatSlot(record.window_start) }} ~ {{ formatSlot(record.window_end) }}</div>
            </div>
          </template>
          <template v-else-if="column.key === 'nodeDevice'">
            <span>box{{ record.node_id }} / {{ record.device_id }}</span>
          </template>
          <template v-else-if="column.key === 'frames'">
            <span>{{ record.expected_count }}/{{ record.actual_count }}</span>
            <span v-if="record.missing_count > 0" class="missing-count">缺 {{ record.missing_count }}</span>
          </template>
          <template v-else-if="column.key === 'size'">
            <div>{{ formatSize(record.file_size) }}</div>
            <div class="window-sub">{{ record.actual_count || 0 }} 张</div>
          </template>
          <template v-else-if="column.key === 'status'">
            <Tag :color="packageStatusColor(record.status)">{{ packageStatusLabel(record.status) }}</Tag>
          </template>
          <template v-else-if="column.key === 'action'">
            <div class="row-actions">
              <Button type="link" size="small" :disabled="record.status !== 'ready'" @click="openViewer(record)">
                浏览
              </Button>
              <Button type="link" size="small" :disabled="record.status !== 'ready'" @click="handleDownload(record)">
                下载
              </Button>
            </div>
          </template>
        </template>
        <template #emptyText>
          <Empty description="暂无抓拍包（全量帧按 10 分钟窗口打包，上传成功后在此展示）" />
        </template>
      </Table>
    </div>

    <SnapPackageViewer v-model:open="viewerOpen" :package-id="activePackageId" />
    <SnapCapturePolicyDrawer v-model:open="policyOpen" :node-id="policyNodeId" />
    <SnapCaptureTaskDrawer v-model:open="taskOpen" :node-id="policyNodeId" @changed="handleRefresh" />
  </div>
</template>

<script lang="ts" setup>
import { computed, ref, watch } from 'vue';
import { Empty, Select, Table, Tag, DatePicker } from 'ant-design-vue';
import type { TableColumnsType } from 'ant-design-vue';
import dayjs from 'dayjs';
import type { Dayjs } from 'dayjs';
import { Button } from '@/components/Button';
import { useMessage } from '@/hooks/web/useMessage';
import {
  getSnapPackageDownloadUrl,
  getSnapPackageList,
  getSnapPackageStats,
  type SnapPackageItem,
  type SnapPackageStats,
  type SnapPackageStatus,
} from '@/api/device/snap';
import SnapPackageViewer from './SnapPackageViewer.vue';
import SnapCapturePolicyDrawer from './SnapCapturePolicyDrawer.vue';
import SnapCaptureTaskDrawer from './SnapCaptureTaskDrawer.vue';

defineOptions({ name: 'SnapPackageGallery' });

const props = defineProps<{
  deviceId?: string;
}>();

const { createMessage } = useMessage();
const { RangePicker } = DatePicker;

const columns: TableColumnsType<SnapPackageItem> = [
  { title: '时间窗', key: 'window', width: 190 },
  { title: '节点 / 设备', key: 'nodeDevice', width: 190, ellipsis: true },
  { title: '应有/实有', key: 'frames', width: 130 },
  { title: '包大小 / 张数', key: 'size', width: 130 },
  { title: '上传状态', key: 'status', width: 100 },
  { title: '操作', key: 'action', width: 130, fixed: 'right' },
];

const statusOptions = [
  { label: '完成', value: 'ready' },
  { label: '传输中', value: 'uploading' },
  { label: '失败', value: 'failed' },
  { label: '已过期', value: 'expired' },
];

const quickDateOptions = [
  { key: 'today', label: '今天' },
  { key: 'yesterday', label: '昨天' },
  { key: 'last7', label: '近7天' },
] as const;

type QuickDateKey = (typeof quickDateOptions)[number]['key'];

const packageList = ref<SnapPackageItem[]>([]);
const stats = ref<SnapPackageStats | null>(null);
const loading = ref(false);
const dateRange = ref<[string, string] | null>(null);
const statusFilter = ref<SnapPackageStatus | ''>('');
const activeQuickDate = ref<QuickDateKey | ''>('');
const page = ref(1);
const pageSize = ref(20);
const total = ref(0);
const viewerOpen = ref(false);
const activePackageId = ref<number | null>(null);
const policyOpen = ref(false);
const taskOpen = ref(false);

const policyNodeId = computed<number | null>(() => packageList.value[0]?.node_id ?? null);

const paginationProp = computed(() => {
  if (total.value === 0) return false;
  return {
    showSizeChanger: true,
    showQuickJumper: true,
    pageSize: pageSize.value,
    current: page.value,
    total: total.value,
    pageSizeOptions: ['10', '20', '50', '100'],
    showTotal: (count: number) => `共 ${count} 个包`,
    onChange: pageChange,
    onShowSizeChange: pageSizeChange,
  };
});

function pageChange(nextPage: number, nextSize: number) {
  page.value = nextPage;
  pageSize.value = nextSize;
  loadPackageList();
}

function pageSizeChange(_current: number, size: number) {
  pageSize.value = size;
  page.value = 1;
  loadPackageList();
}

function buildTimeRange(): { startTime?: string; endTime?: string } {
  if (!dateRange.value?.[0] || !dateRange.value?.[1]) return {};
  return {
    startTime: `${dateRange.value[0]}T00:00:00`,
    endTime: `${dateRange.value[1]}T23:59:59`,
  };
}

function applyQuickDate(key: QuickDateKey) {
  activeQuickDate.value = key;
  const today = dayjs();
  let start: Dayjs;
  let end: Dayjs = today;
  if (key === 'today') {
    start = today;
  } else if (key === 'yesterday') {
    start = today.subtract(1, 'day');
    end = today.subtract(1, 'day');
  } else {
    start = today.subtract(6, 'day');
  }
  dateRange.value = [start.format('YYYY-MM-DD'), end.format('YYYY-MM-DD')];
  handleSearch();
}

function handleDateRangeChange() {
  activeQuickDate.value = '';
}

function formatSlot(value?: string | null) {
  if (!value) return '-';
  return dayjs(value).format('HH:mm:ss');
}

function formatDateTime(value?: string | null) {
  if (!value) return '-';
  return dayjs(value).format('MM-DD HH:mm');
}

function formatSize(bytes: number) {
  if (!bytes) return '-';
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

function packageStatusLabel(status: string) {
  const labels: Record<string, string> = {
    uploading: '传输中',
    ready: '完成',
    expired: '已过期',
    failed: '失败',
  };
  return labels[status] || status;
}

function packageStatusColor(status: string) {
  if (status === 'ready') return 'green';
  if (status === 'uploading') return 'blue';
  if (status === 'failed') return 'red';
  return 'default';
}

async function loadStats() {
  if (!props.deviceId) {
    stats.value = null;
    return;
  }
  try {
    const response = await getSnapPackageStats({
      device_id: props.deviceId,
      ...buildTimeRange(),
    });
    if (response?.code === 0) {
      stats.value = response.data as SnapPackageStats;
    }
  } catch (e) {
    console.error('加载抓拍包统计失败', e);
  }
}

async function loadPackageList() {
  if (!props.deviceId) {
    packageList.value = [];
    stats.value = null;
    total.value = 0;
    return;
  }
  void loadStats();
  loading.value = true;
  try {
    const response = await getSnapPackageList({
      kind: 'full',
      device_id: props.deviceId,
      status: statusFilter.value || '',
      pageNo: page.value,
      pageSize: pageSize.value,
      ...buildTimeRange(),
    });
    if (response?.code === 0 && Array.isArray(response.data)) {
      packageList.value = response.data;
      total.value = response.total ?? 0;
    } else {
      createMessage.error(response?.msg || '加载抓拍包列表失败');
      packageList.value = [];
      total.value = 0;
    }
  } catch (e) {
    console.error('加载抓拍包列表失败', e);
    createMessage.error('加载抓拍包列表失败');
    packageList.value = [];
    total.value = 0;
  } finally {
    loading.value = false;
  }
}

function handleSearch() {
  page.value = 1;
  loadPackageList();
}

function handleReset() {
  dateRange.value = null;
  statusFilter.value = '';
  activeQuickDate.value = '';
  page.value = 1;
  loadPackageList();
}

function handleRefresh() {
  loadPackageList();
}

function openViewer(record: SnapPackageItem) {
  activePackageId.value = record.id;
  viewerOpen.value = true;
}

async function handleDownload(record: SnapPackageItem) {
  try {
    const response: any = await getSnapPackageDownloadUrl(record.id);
    // 拦截器已解包：优先同源代理地址（https 页面直接打开 http:9000 会被浏览器拦截）
    const url = response?.proxy_url || response?.url || response?.data?.proxy_url || response?.data?.url;
    if (!url) throw new Error(response?.msg || '下载地址无效');
    window.open(url, '_blank');
  } catch (e: any) {
    console.error('获取下载地址失败', e);
    createMessage.error(e?.message || '获取下载地址失败');
  }
}

watch(
  () => props.deviceId,
  () => {
    dateRange.value = null;
    statusFilter.value = '';
    activeQuickDate.value = '';
    page.value = 1;
    loadPackageList();
  },
  { immediate: true },
);

defineExpose({ refresh: handleRefresh });
</script>

<style lang="less" scoped>
.snap-package-gallery {
  display: flex;
  flex-direction: column;
  height: 100%;
  min-height: 0;
  overflow: hidden;
}

.package-toolbar {
  flex-shrink: 0;
  padding-bottom: 12px;
  margin-bottom: 12px;
  border-bottom: 1px solid #e8e8e8;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.toolbar-filters {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;

  .filter-range {
    width: 260px;
  }

  .filter-select {
    width: 140px;
  }
}

.quick-dates {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;

  .date-chip {
    font-size: 12px;
    padding: 2px 10px;
    border-radius: 4px;
    background: #f5f5f5;
    cursor: pointer;
    user-select: none;

    &:hover,
    &.active {
      background: #e6f4ff;
      color: #1677ff;
    }
  }
}

.toolbar-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.stats-bar {
  display: flex;
  flex-wrap: wrap;
  gap: 18px;
  padding: 8px 12px;
  margin-bottom: 8px;
  border-radius: 4px;
  background: #fafafa;
  font-size: 13px;
  color: #595959;

  .danger {
    color: #cf1322;
  }
}

.table-wrapper {
  flex: 1;
  min-height: 0;
  overflow: hidden;

  :deep(.ant-table-wrapper) {
    height: 100%;
  }

  :deep(.ant-spin-nested-loading),
  :deep(.ant-spin-container) {
    height: 100%;
  }
}

.window-cell {
  line-height: 1.5;

  .window-sub {
    font-size: 12px;
    color: #8c8c8c;
  }
}

.missing-count {
  margin-left: 8px;
  color: #cf1322;
  font-size: 12px;
}

.row-actions {
  display: flex;
  gap: 0;
}
</style>