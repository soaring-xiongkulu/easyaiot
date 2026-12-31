<template>
  <Drawer :open="open" title="抓拍采集任务" width="640" placement="right" destroy-on-close @close="handleClose">
    <Spin :spinning="loading" tip="正在读取节点...">
      <div class="task-body">
        <div class="task-row">
          <span class="row-label">节点</span>
          <Select
            v-model:value="selectedNodeId"
            class="row-control"
            :options="nodeOptions"
            placeholder="选择节点"
            show-search
            option-filter-prop="label"
            @change="handleNodeChange"
          />
          <Button size="small" @click="loadTargets">刷新节点</Button>
        </div>

        <Alert
          v-if="!currentTarget?.ready"
          type="info"
          show-icon
          :closable="false"
          message="该节点未登记 Agent 地址"
          description="EdgeComputeNode 由盒子心跳写入；未上报时请手工填写节点编号与主机，令牌由平台侧统一注入。"
        />

        <div v-if="!currentTarget?.host" class="manual-panel">
          <Input v-model:value="manual.nodeId" placeholder="节点编号，如 1001" class="manual-item" />
          <Input v-model:value="manual.host" placeholder="盒子主机，如 192.168.2.111" class="manual-item" />
          <InputNumber v-model:value="manual.port" :min="1" :max="65535" class="manual-port" />
        </div>

        <div class="status-row">
          <Tag :color="statusColor">{{ statusText }}</Tag>
          <span v-if="status?.pid" class="status-meta">pid {{ status.pid }}</span>
          <span class="status-meta">workload {{ workloadId }}</span>
          <Button type="link" size="small" :loading="statusLoading" @click="refreshStatus">刷新状态</Button>
        </div>

        <div class="meta-list">
          <div class="meta-row"><span class="row-label">控制面地址</span><span>{{ resolvedApiBase }}</span></div>
          <div class="meta-row"><span class="row-label">运行配置</span><span>{{ iniPath || '-' }}</span></div>
        </div>

        <Divider orientation="left">操作</Divider>
        <div class="action-row">
          <Button type="primary" :loading="dispatching" :disabled="!canOperate" @click="handleDispatch">
            启动采集
          </Button>
          <Button danger :loading="stopping" :disabled="!canOperate" @click="handleStop">停止采集</Button>
          <Button :loading="previewLoading" :disabled="!canOperate" @click="handlePreviewIni">查看运行配置</Button>
        </div>
        <div class="hint">
          启动后盒子按采集策略抓拍/打包/限速上传；策略的间隔、画质档位与保留天数在「采集策略」中调整，修改后盒子 60 秒内热加载。
        </div>
      </div>
    </Spin>

    <Modal v-model:open="iniOpen" title="运行配置（下发到盒子）" :footer="null" width="680">
      <pre class="ini-pre">{{ iniText }}</pre>
    </Modal>
  </Drawer>
</template>

<script lang="ts" setup>
import { computed, reactive, ref, watch } from 'vue';
import { Alert, Divider, Drawer, Input, InputNumber, Modal, Select, Spin, Tag } from 'ant-design-vue';
import { Button } from '@/components/Button';
import { useMessage } from '@/hooks/web/useMessage';
import {
  dispatchSnapCaptureTask,
  getSnapCaptureTargets,
  getSnapCaptureTaskIni,
  getSnapCaptureTaskStatus,
  stopSnapCaptureTask,
  type SnapCaptureTarget,
  type SnapCaptureTaskAddress,
  type SnapCaptureTaskStatus,
} from '@/api/device/snap';

defineOptions({ name: 'SnapCaptureTaskDrawer' });

const props = defineProps<{
  open: boolean;
  nodeId?: number | null;
}>();

const emit = defineEmits<{
  (e: 'update:open', value: boolean): void;
  (e: 'changed'): void;
}>();

const { createMessage } = useMessage();

const MANUAL_KEY = 'snap-capture-manual-target';

const loading = ref(false);
const statusLoading = ref(false);
const dispatching = ref(false);
const stopping = ref(false);
const previewLoading = ref(false);
const iniOpen = ref(false);
const iniText = ref('');
const iniPath = ref('');
const apiBase = ref('');
const targets = ref<SnapCaptureTarget[]>([]);
const selectedNodeId = ref<string | undefined>(undefined);
const status = ref<SnapCaptureTaskStatus | null>(null);

const manual = reactive({
  nodeId: '',
  host: '',
  port: 9100,
});

const currentTarget = computed<SnapCaptureTarget | undefined>(() =>
  targets.value.find((item) => item.node_id === selectedNodeId.value),
);

const nodeOptions = computed(() =>
  targets.value.map((item) => ({
    label: `box${item.node_id} · ${item.name}${item.registered ? '' : '（未登记）'}`,
    value: item.node_id,
    disabled: false,
  })),
);

const workloadId = computed(() => {
  const nodeId = currentTarget.value?.node_id || selectedNodeId.value || manual.nodeId;
  return nodeId ? `snap-capture-${nodeId}` : '-';
});

const resolvedApiBase = computed(() => apiBase.value || '按平台地址自动推导');

const canOperate = computed(() => Boolean(buildAddress().host));

const statusText = computed(() => {
  if (!canOperate.value) return '地址未填写';
  if (statusLoading.value) return '查询中';
  if (!status.value) return '未查询';
  return status.value.running ? '采集运行中' : '采集已停止';
});

const statusColor = computed(() => {
  if (!canOperate.value) return 'default';
  if (!status.value) return 'default';
  return status.value.running ? 'green' : 'default';
});

function unwrap(response: any) {
  return response?.code === 0 ? response.data : response;
}

function loadManual() {
  try {
    const raw = localStorage.getItem(MANUAL_KEY);
    if (!raw) return;
    const saved = JSON.parse(raw);
    manual.nodeId = String(saved.nodeId || '');
    manual.host = String(saved.host || '');
    manual.port = Number(saved.port || 9100);
  } catch (e) {
    console.warn('读取手工节点信息失败', e);
  }
}

function saveManual() {
  try {
    localStorage.setItem(MANUAL_KEY, JSON.stringify({ ...manual }));
  } catch (e) {
    console.warn('保存手工节点信息失败', e);
  }
}

function buildAddress(): SnapCaptureTaskAddress {
  const target = currentTarget.value;
  if (target?.host) {
    return {
      node_id: target.node_id,
      host: target.host,
      agent_port: target.agent_port,
      api_base: apiBase.value || undefined,
    };
  }
  return {
    node_id: manual.nodeId || undefined,
    host: manual.host || undefined,
    agent_port: manual.port || 9100,
    api_base: apiBase.value || undefined,
  };
}

async function loadTargets() {
  loading.value = true;
  try {
    const data = unwrap(await getSnapCaptureTargets()) as any;
    targets.value = Array.isArray(data?.items) ? data.items : [];
    apiBase.value = data?.api_base || '';
    if (!selectedNodeId.value) {
      const preferred = props.nodeId ? String(props.nodeId) : '';
      const hit = targets.value.find((item) => item.node_id === preferred);
      selectedNodeId.value = hit?.node_id || targets.value[0]?.node_id;
      if (!hit && preferred) {
        // 节点未在清单中：回填手工编号，等待补主机
        manual.nodeId = manual.nodeId || preferred;
      }
    }
  } catch (e: any) {
    console.error('加载采集节点失败', e);
    createMessage.error(e?.message || '加载采集节点失败');
  } finally {
    loading.value = false;
  }
}

async function refreshStatus() {
  if (!canOperate.value) {
    status.value = null;
    return;
  }
  statusLoading.value = true;
  try {
    const data = unwrap(await getSnapCaptureTaskStatus(buildAddress())) as any;
    status.value = data?.node_id ? (data as SnapCaptureTaskStatus) : null;
  } catch (e: any) {
    status.value = null;
    createMessage.error(e?.response?.data?.msg || e?.message || '查询采集状态失败');
  } finally {
    statusLoading.value = false;
  }
}

function handleNodeChange() {
  status.value = null;
  void refreshStatus();
}

async function handleDispatch() {
  dispatching.value = true;
  try {
    const data = unwrap(await dispatchSnapCaptureTask(buildAddress())) as any;
    iniPath.value = data?.ini_path || '';
    createMessage.success(`采集任务已启动${data?.pid ? `（pid ${data.pid}）` : ''}`);
    emit('changed');
    await refreshStatus();
  } catch (e: any) {
    createMessage.error(e?.response?.data?.msg || e?.message || '启动采集失败');
  } finally {
    dispatching.value = false;
  }
}

async function handleStop() {
  stopping.value = true;
  try {
    unwrap(await stopSnapCaptureTask(buildAddress()));
    createMessage.success('采集任务已停止');
    emit('changed');
    await refreshStatus();
  } catch (e: any) {
    createMessage.error(e?.response?.data?.msg || e?.message || '停止采集失败');
  } finally {
    stopping.value = false;
  }
}

async function handlePreviewIni() {
  previewLoading.value = true;
  try {
    const data = unwrap(await getSnapCaptureTaskIni(buildAddress())) as any;
    iniText.value = data?.ini || '';
    iniPath.value = data?.ini_path || '';
    iniOpen.value = true;
  } catch (e: any) {
    createMessage.error(e?.response?.data?.msg || e?.message || '读取运行配置失败');
  } finally {
    previewLoading.value = false;
  }
}

function handleClose() {
  emit('update:open', false);
}

watch(
  () => props.open,
  (open) => {
    if (!open) return;
    status.value = null;
    iniPath.value = '';
    loadManual();
    void loadTargets().then(() => refreshStatus());
  },
);

watch(
  () => ({ ...manual }),
  () => saveManual(),
  { deep: true },
);
</script>

<style lang="less" scoped>
.task-body {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.task-row {
  display: flex;
  align-items: center;
  gap: 10px;

  .row-control {
    flex: 1;
  }
}

.row-label {
  flex: 0 0 84px;
  font-size: 13px;
  color: #595959;
}

.manual-panel {
  display: flex;
  gap: 8px;

  .manual-item {
    flex: 1;
  }

  .manual-port {
    width: 110px;
  }
}

.status-row {
  display: flex;
  align-items: center;
  gap: 10px;

  .status-meta {
    font-size: 12px;
    color: #8c8c8c;
  }
}

.meta-list {
  display: flex;
  flex-direction: column;
  gap: 4px;
  padding: 8px 12px;
  border-radius: 4px;
  background: #fafafa;
  font-size: 12px;
  color: #595959;

  .meta-row {
    display: flex;
    gap: 8px;
    word-break: break-all;
  }
}

.action-row {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.hint {
  font-size: 12px;
  color: #8c8c8c;
  line-height: 1.6;
}

.ini-pre {
  max-height: 420px;
  overflow: auto;
  padding: 12px;
  border-radius: 4px;
  background: #fafafa;
  font-size: 12px;
  line-height: 1.6;
  white-space: pre-wrap;
  word-break: break-all;
}
</style>