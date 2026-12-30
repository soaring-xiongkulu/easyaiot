<template>
  <Drawer
    :open="open"
    :title="drawerTitle"
    width="1180"
    placement="right"
    destroy-on-close
    @close="handleClose"
  >
    <div v-if="loading" class="viewer-loading">
      <Spin tip="正在读取包内清单..." />
    </div>
    <Empty v-else-if="error" :description="error" class="viewer-empty" />
    <div v-else class="viewer-body">
      <div class="viewer-summary">
        <Tag color="blue">{{ actualCount }}/{{ expectedCount }} 张</Tag>
        <span v-if="missingCount > 0" class="summary-danger">缺帧 {{ missingCount }}</span>
        <span>包大小 {{ formatSize(packageRow?.file_size || 0) }}</span>
        <span>窗口 {{ formatRange }}</span>
        <span>清单来源 {{ sourceLabel }}</span>
        <Tag v-if="packageRow" :color="packageStatusColor(packageRow.status)">
          {{ packageStatusLabel(packageRow.status) }}
        </Tag>
      </div>

      <div class="viewer-timeline">
        <div class="timeline-labels">
          <span>{{ firstSlotLabel }}</span>
          <span class="timeline-current">{{ currentSlotLabel }}</span>
          <span>{{ lastSlotLabel }}</span>
        </div>
        <Slider
          v-model:value="currentIndex"
          :min="0"
          :max="Math.max(0, entries.length - 1)"
          :disabled="entries.length === 0"
          :tip-formatter="timelineTip"
        />
      </div>

      <div v-if="missingSlots.length" class="viewer-missing">
        <span class="missing-label">缺帧时间点：</span>
        <Tag v-for="slot in missingSlots" :key="slot" color="default">{{ formatSlot(slot) }}</Tag>
      </div>

      <div class="viewer-main">
        <div class="grid-panel">
          <div class="grid-toolbar">
            <span class="grid-count">共 {{ entries.length }} 张</span>
            <span class="grid-hint">←/→ 切换，滚动懒加载缩略图</span>
          </div>
          <div class="thumb-grid">
            <div
              v-for="(entry, index) in entries"
              :key="entry.name"
              class="thumb-item"
              :class="{ active: index === currentIndex, selected: selectedNames.includes(entry.name) }"
              @click="selectIndex(index)"
            >
              <Checkbox
                class="thumb-check"
                :checked="selectedNames.includes(entry.name)"
                @click.stop
                @change="toggleSelect(entry.name)"
              />
              <img
                v-if="!brokenNames.includes(entry.name)"
                :src="thumbUrl(entry.name)"
                :alt="entry.name"
                loading="lazy"
                @error="markBroken(entry.name)"
              />
              <div v-else class="thumb-broken">读取失败</div>
              <span class="thumb-time">{{ formatSlot(entry.slot_ts) }}</span>
            </div>
          </div>
          <Empty v-if="entries.length === 0" description="包内暂无可用帧（可能仍在传输或已过期）" />
        </div>

        <div class="preview-panel">
          <div class="preview-stage">
            <img
              v-if="currentEntry && !brokenNames.includes(currentEntry.name)"
              :src="memberUrl(currentEntry.name)"
              :alt="currentEntry.name"
              @error="markBroken(currentEntry.name)"
            />
            <div v-else class="preview-empty">选择左侧缩略图查看大图</div>
          </div>
          <div v-if="currentEntry" class="preview-meta">
            <div>槽位：{{ currentEntry.slot_ts ? formatDateTime(currentEntry.slot_ts) : formatSlot(currentEntry.slot_ts) }}</div>
            <div v-if="currentEntry.fetch_ms">抓拍耗时：{{ currentEntry.fetch_ms }}ms</div>
            <div>大小：{{ formatSize(currentEntry.bytes) }}</div>
            <div v-if="currentEntry.sha256" class="preview-sha">sha256：{{ currentEntry.sha256.slice(0, 16) }}…</div>
          </div>
          <div class="preview-actions">
            <Button :disabled="selectedNames.length === 0" :loading="exporting" @click="handleExport">
              导出选中 ({{ selectedNames.length }})
            </Button>
            <Button type="primary" :loading="downloading" @click="handleDownload">下载整包</Button>
          </div>
        </div>
      </div>
    </div>
  </Drawer>
</template>

<script lang="ts" setup>
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue';
import { Checkbox, Drawer, Empty, Slider, Spin, Tag } from 'ant-design-vue';
import dayjs from 'dayjs';
import { Button } from '@/components/Button';
import { useMessage } from '@/hooks/web/useMessage';
import { resolveAlertImageDisplayUrl } from '@/utils/alertMinioImage';
import {
  buildSnapPackageMemberUrl,
  getSnapPackageDetail,
  getSnapPackageDownloadUrl,
  type SnapPackageDetail,
  type SnapPackageEntry,
  type SnapPackageItem,
} from '@/api/device/snap';

defineOptions({ name: 'SnapPackageViewer' });

const props = defineProps<{
  open: boolean;
  packageId: number | null;
}>();

const emit = defineEmits<{
  (e: 'update:open', value: boolean): void;
}>();

const { createMessage } = useMessage();

const loading = ref(false);
const error = ref('');
const detail = ref<SnapPackageDetail | null>(null);
const currentIndex = ref(0);
const selectedNames = ref<string[]>([]);
const brokenNames = ref<string[]>([]);
const exporting = ref(false);
const downloading = ref(false);

const packageRow = computed<SnapPackageItem | null>(() => detail.value?.package || null);
const entries = computed<SnapPackageEntry[]>(() => detail.value?.entries || []);
const expectedCount = computed(() => packageRow.value?.expected_count || 0);
const actualCount = computed(() => packageRow.value?.actual_count || entries.value.length);
const missingCount = computed(() => packageRow.value?.missing_count || 0);
const missingSlots = computed<string[]>(() => {
  const slots = detail.value?.manifest?.missing_slots;
  return Array.isArray(slots) ? slots.filter((item) => typeof item === 'string') : [];
});
const currentEntry = computed<SnapPackageEntry | null>(() => entries.value[currentIndex.value] || null);
const sourceLabel = computed(() => {
  const source = detail.value?.source;
  if (source === 'manifest') return 'manifest';
  if (source === 'zip') return 'zip 中央目录';
  if (source === 'single') return '单帧对象';
  return '-';
});

const drawerTitle = computed(() => {
  const row = packageRow.value;
  if (!row) return '包内浏览';
  return `包内浏览：box${row.node_id} / ${row.device_id} / ${formatSlot(row.window_start)}–${formatSlot(row.window_end)}`;
});

const formatRange = computed(() => {
  const row = packageRow.value;
  if (!row?.window_start || !row?.window_end) return '-';
  return `${formatDateTime(row.window_start)} ~ ${formatDateTime(row.window_end)}`;
});

const firstSlotLabel = computed(() => (entries.value[0]?.slot_ts ? formatSlot(entries.value[0].slot_ts) : '-'));
const lastSlotLabel = computed(() => {
  const last = entries.value[entries.value.length - 1];
  return last?.slot_ts ? formatSlot(last.slot_ts) : '-';
});
const currentSlotLabel = computed(() =>
  currentEntry.value?.slot_ts ? formatSlot(currentEntry.value.slot_ts) : '-',
);

function formatSlot(value?: string | null) {
  if (!value) return '-';
  return dayjs(value).format('HH:mm:ss');
}

function formatDateTime(value?: string | null) {
  if (!value) return '-';
  return dayjs(value).format('YYYY-MM-DD HH:mm:ss');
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

function timelineTip(value?: number) {
  const entry = entries.value[value || 0];
  return entry?.slot_ts ? formatSlot(entry.slot_ts) : '';
}

function memberUrl(name: string) {
  if (!props.packageId) return '';
  return resolveAlertImageDisplayUrl(buildSnapPackageMemberUrl(props.packageId, name));
}

function thumbUrl(name: string) {
  if (!props.packageId) return '';
  return resolveAlertImageDisplayUrl(buildSnapPackageMemberUrl(props.packageId, name, true));
}

function markBroken(name: string) {
  if (!brokenNames.value.includes(name)) brokenNames.value = [...brokenNames.value, name];
}

function selectIndex(index: number) {
  currentIndex.value = index;
}

function toggleSelect(name: string) {
  selectedNames.value = selectedNames.value.includes(name)
    ? selectedNames.value.filter((item) => item !== name)
    : [...selectedNames.value, name];
}

function handleKeydown(event: KeyboardEvent) {
  if (!props.open || entries.value.length === 0) return;
  if (event.key === 'ArrowLeft' && currentIndex.value > 0) {
    currentIndex.value -= 1;
  } else if (event.key === 'ArrowRight' && currentIndex.value < entries.value.length - 1) {
    currentIndex.value += 1;
  }
}

function handleClose() {
  emit('update:open', false);
}

async function loadDetail() {
  if (!props.packageId) return;
  loading.value = true;
  error.value = '';
  detail.value = null;
  selectedNames.value = [];
  brokenNames.value = [];
  currentIndex.value = 0;
  try {
    const response: any = await getSnapPackageDetail(props.packageId);
    // 响应拦截器已把 {code,msg,data} 解包成 data.data；兼容未解包（含 code 字段）的情况
    const payload = response?.code !== undefined ? response?.data : response;
    if (payload && (payload.entries || payload.package)) {
      detail.value = payload as SnapPackageDetail;
    } else {
      error.value = response?.msg || '加载包详情失败';
    }
  } catch (e: any) {
    console.error('加载包详情失败', e);
    error.value = e?.response?.data?.msg || '加载包详情失败';
  } finally {
    loading.value = false;
  }
}

async function handleExport() {
  if (!props.packageId || selectedNames.value.length === 0) return;
  exporting.value = true;
  try {
    const token = localStorage.getItem('jwt_token');
    const response = await fetch(resolveAlertImageDisplayUrl('/video/snap/package/export'), {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-Authorization': `Bearer ${token}`,
      },
      body: JSON.stringify({ package_id: props.packageId, members: selectedNames.value }),
    });
    if (!response.ok) {
      const data = await response.json().catch(() => ({}));
      throw new Error(data?.msg || `导出失败: ${response.statusText}`);
    }
    const blob = await response.blob();
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `snap_package_${props.packageId}_export.zip`;
    document.body.appendChild(link);
    link.click();
    setTimeout(() => {
      document.body.removeChild(link);
      URL.revokeObjectURL(url);
    }, 100);
    createMessage.success(`已导出 ${selectedNames.value.length} 张`);
  } catch (e: any) {
    console.error('导出失败', e);
    createMessage.error(e?.message || '导出失败');
  } finally {
    exporting.value = false;
  }
}

async function handleDownload() {
  if (!props.packageId) return;
  downloading.value = true;
  try {
    const response: any = await getSnapPackageDownloadUrl(props.packageId);
    // 拦截器已解包：优先同源代理地址（https 页面直接下载 http:9000 会被浏览器拦截）
    const url = response?.proxy_url || response?.url || response?.data?.proxy_url || response?.data?.url;
    if (!url) {
      throw new Error(response?.msg || '下载地址无效');
    }
    window.open(url, '_blank');
  } catch (e: any) {
    console.error('获取下载地址失败', e);
    createMessage.error(e?.message || '获取下载地址失败');
  } finally {
    downloading.value = false;
  }
}

watch(
  () => [props.open, props.packageId],
  ([open]) => {
    if (open) {
      void loadDetail();
    }
  },
);

onMounted(() => {
  window.addEventListener('keydown', handleKeydown);
});

onBeforeUnmount(() => {
  window.removeEventListener('keydown', handleKeydown);
});
</script>

<style lang="less" scoped>
.viewer-loading {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 120px 0;
}

.viewer-empty {
  padding: 80px 0;
}

.viewer-body {
  display: flex;
  flex-direction: column;
  gap: 12px;
  min-height: 0;
}

.viewer-summary {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px;
  font-size: 13px;
  color: #595959;

  .summary-danger {
    color: #cf1322;
    font-weight: 500;
  }
}

.viewer-timeline {
  padding: 0 8px;

  .timeline-labels {
    display: flex;
    justify-content: space-between;
    font-size: 12px;
    color: #8c8c8c;

    .timeline-current {
      color: #1677ff;
      font-weight: 500;
    }
  }
}

.viewer-missing {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
  font-size: 12px;

  .missing-label {
    color: #8c8c8c;
  }
}

.viewer-main {
  display: flex;
  gap: 16px;
  min-height: 0;
  height: calc(100vh - 320px);
}

.grid-panel {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;

  .grid-toolbar {
    display: flex;
    justify-content: space-between;
    font-size: 12px;
    color: #8c8c8c;
    padding-bottom: 8px;
  }

  .thumb-grid {
    flex: 1;
    overflow-y: auto;
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(132px, 1fr));
    gap: 10px;
    align-content: start;
    padding-right: 4px;
  }
}

.thumb-item {
  position: relative;
  border: 2px solid transparent;
  border-radius: 6px;
  overflow: hidden;
  background: #fafafa;
  cursor: pointer;

  &:hover {
    border-color: #91caff;
  }

  &.active {
    border-color: #1677ff;
  }

  &.selected {
    box-shadow: 0 0 0 2px rgba(22, 119, 255, 0.25);
  }

  img {
    display: block;
    width: 100%;
    height: 92px;
    object-fit: cover;
  }

  .thumb-broken {
    height: 92px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 12px;
    color: #bfbfbf;
  }

  .thumb-check {
    position: absolute;
    top: 4px;
    left: 6px;
    z-index: 2;
  }

  .thumb-time {
    display: block;
    padding: 2px 6px;
    font-size: 12px;
    color: #595959;
    text-align: center;
    background: #fff;
  }
}

.preview-panel {
  width: 46%;
  display: flex;
  flex-direction: column;
  gap: 10px;

  .preview-stage {
    flex: 1;
    min-height: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    background: #000;
    border-radius: 6px;
    overflow: hidden;

    img {
      max-width: 100%;
      max-height: 100%;
      object-fit: contain;
    }
  }

  .preview-empty {
    color: #bfbfbf;
    font-size: 13px;
  }

  .preview-meta {
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    font-size: 13px;
    color: #595959;

    .preview-sha {
      color: #8c8c8c;
    }
  }

  .preview-actions {
    display: flex;
    justify-content: flex-end;
    gap: 8px;
  }
}
</style>