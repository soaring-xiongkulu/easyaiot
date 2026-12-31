<template>
  <div id="algorithm-task">
    <!-- 表格模式 -->
    <BasicTable v-if="viewMode === 'table'" @register="registerTable">
      <template #toolbar>
        <div class="toolbar-buttons">
          <Button type="primary" @click="handleCreate">
            <template #icon>
              <PlusOutlined />
            </template>
            新建算法任务
          </Button>
          <Button @click="handleToggleViewMode" type="default">
            <template #icon>
              <SwapOutlined />
            </template>
            切换视图
          </Button>
        </div>
      </template>
      <template #bodyCell="{ column, record }">
        <template v-if="column.dataIndex === 'action'">
          <TableAction :actions="getTableActions(record)" />
        </template>
      </template>
    </BasicTable>

    <!-- 卡片模式 -->
    <div v-else class="algorithm-task-card-list-wrapper p-2">
      <div class="p-4 bg-white" style="margin-bottom: 10px">
        <BasicForm @register="registerForm" @reset="handleSubmit"/>
      </div>
      <div class="p-2 bg-white">
        <Spin :spinning="loading">
          <List
            :grid="{ gutter: 12, xs: 1, sm: 1, md: 2, lg: 2, xl: 3, xxl: 4 }"
            :data-source="taskList"
            :pagination="paginationProp"
          >
            <template #header>
              <div
                style="display: flex;align-items: center;justify-content: space-between;flex-direction: row;">
                <span style="padding-left: 7px;font-size: 16px;font-weight: 500;line-height: 24px;">算法任务列表</span>
                <div style="display: flex; gap: 8px;">
                  <Button type="primary" @click="handleCreate">
                    <template #icon>
                      <PlusOutlined />
                    </template>
                    新建算法任务
                  </Button>
                  <Button @click="handleOpenMergedPipeline">
                    <template #icon>
                      <ApartmentOutlined />
                    </template>
                    合并流水线
                  </Button>
                  <Button @click="handleToggleViewMode" type="default">
                    <template #icon>
                      <SwapOutlined />
                    </template>
                    切换视图
                  </Button>
                </div>
              </div>
            </template>
            <template #renderItem="{ item }">
              <ListItem :class="item.is_enabled ? 'task-item normal' : 'task-item error'">
                <div class="task-info">
                  <div class="status">{{ item.is_enabled ? '运行中' : '已停止' }}</div>
                  <div class="title-row">
                    <div class="title o2">{{ item.task_name || item.id }}</div>
                    <span
                      class="task-id"
                      title="点击复制任务 ID"
                      @click.stop="handleCopyTaskId(item)"
                    >#{{ item.id }}</span>
                  </div>
                  <div
                    v-if="item.merged_group_id"
                    class="merged-badge"
                    :title="mergedGroupTooltip(item)"
                  >
                    <Icon icon="ant-design:apartment-outlined" :size="12" />
                    <span>{{ item.merged_is_primary ? '合并流水线 · 主任务' : '合并流水线' }} ×{{ item.merged_member_count }}</span>
                    <span v-if="item.merged_shared_pid" class="merged-pid">PID {{ item.merged_shared_pid }}</span>
                    <span v-else class="merged-pid">进程未启动</span>
                    <span v-if="item.merged_shared_stream_key" class="merged-stream">· {{ item.merged_shared_stream_key }}</span>
                  </div>
                  <div class="props">
                    <div class="flex" style="justify-content: space-between;">
                      <div class="prop">
                        <div class="label">任务类型</div>
                        <div class="value">{{ formatTaskTypeLabel(item) }}</div>
                      </div>
                      <div class="prop" v-if="item.device_names && item.device_names.length > 0">
                        <div class="label">关联摄像头</div>
                        <div class="value" style="display: flex; align-items: center; gap: 4px;">
                          <span>{{ item.device_names.length > 1 ? item.device_names[0] + '...' : item.device_names[0] }}</span>
                          <CopyOutlined 
                            :size="14" 
                            color="#666"
                            style="cursor: pointer; flex-shrink: 0;"
                            @click.stop="handleCopyDeviceNames(item)"
                            :title="'复制所有摄像头名称'"
                          />
                        </div>
                      </div>
                    </div>
                    <div class="flex" style="justify-content: space-between;">
                      <div class="prop">
                        <div class="label">关联模型</div>
                        <div class="value">{{ item.model_names || '--' }}</div>
                      </div>
                      <div class="prop" v-if="item.algorithm_services && item.algorithm_services.length > 0 && !item.model_names">
                        <div class="label">关联算法服务</div>
                        <div class="value">{{ item.algorithm_services.map(s => s.service_name).join(', ') }}</div>
                      </div>
                    </div>
                  </div>
                  <div class="monitoring-entry">
                    <span>{{ summarizeMonitoringRules(item.post_pipeline) }}</span>
                    <Button size="small" type="link" :disabled="!hasCameras(item)" @click="handleOpenRegions(item)">配置线 / 区域与规则</Button>
                  </div>
                  <div class="btns">
                    <div class="btn" @click="handleView(item)">
                      <Icon icon="ant-design:eye-filled" :size="15" color="#3B82F6" />
                    </div>
                    <div 
                      class="btn" 
                      :class="{ disabled: item.is_enabled }"
                      @click="!item.is_enabled && handleEdit(item)"
                      :title="item.is_enabled ? '任务运行中，无法编辑' : '编辑'"
                    >
                      <Icon icon="ant-design:edit-filled" :size="15" color="#3B82F6" />
                    </div>
                    <div
                      class="btn"
                      :class="{ disabled: !hasCameras(item) }"
                      @click="hasCameras(item) && handleOpenRegions(item)"
                      title="监测规则：画线 / 区域、绑定规则与统计"
                    >
                      <Icon icon="ant-design:border-outer-outlined" :size="15" color="#3B82F6" />
                    </div>
                    <div
                      class="btn"
                      @click="handleOpenPostProcess(item)"
                      :title="item.post_process_enabled ? '编辑业务脚本' : '编辑业务脚本（需先在任务配置中开启）'"
                    >
                      <Icon icon="ant-design:code-outlined" :size="15" color="#3B82F6" />
                    </div>
                    <div
                      class="btn llm-queue-btn"
                      :class="{ disabled: !hasLlmPostProcess(item) }"
                      @click="hasLlmPostProcess(item) && handleOpenLlmQueue(item)"
                      :title="hasLlmPostProcess(item) ? '查看大模型研判队列' : '未启用大模型后处理，暂无研判队列'"
                    >
                      <Icon icon="ant-design:robot-outlined" :size="16" :color="hasLlmPostProcess(item) ? '#3B82F6' : '#b7bdc8'" />
                    </div>
                    <div class="btn" @click="openBusinessResultsDrawer(true, item)" title="后处理业务看板">
                      <Icon icon="ant-design:bar-chart-outlined" :size="15" color="#3B82F6" />
                    </div>
                    <div class="btn" @click="handleManageServices(item)" title="心跳信息">
                      <Icon icon="ant-design:heart-outlined" :size="15" color="#3B82F6" />
                    </div>
                    <div
                      class="btn task-stream-btn"
                      :class="{ disabled: !canPlayTaskStream(item) }"
                      @click="canPlayTaskStream(item) && handlePlayStream(item)"
                      :title="taskStreamTooltip(item)"
                    >
                      <Icon icon="ant-design:video-camera-outlined" :size="15" color="#3B82F6" />
                    </div>
                    <div 
                      v-if="item.task_type === 'snap'"
                      class="btn snap-space-btn" 
                      :class="{ disabled: !hasCameras(item) }"
                      @click="hasCameras(item) && handleOpenSnapSpace(item)" 
                      :title="!hasCameras(item) ? '请先配置摄像头列表' : '查看抓拍空间'"
                    >
                      <Icon icon="ant-design:folder-outlined" :size="15" color="#3B82F6" />
                    </div>
                    <div
                      class="btn"
                      :class="{ disabled: isTaskPending(item.id) }"
                      v-if="item.is_enabled"
                      @click="!isTaskPending(item.id) && handleStop(item)"
                      :title="isTaskPending(item.id) ? '处理中…' : '停止'"
                    >
                      <Icon
                        :icon="isTaskPending(item.id) ? 'ant-design:loading-outlined' : 'ant-design:pause-circle-outlined'"
                        :spin="isTaskPending(item.id)"
                        :size="15"
                        color="#3B82F6"
                      />
                    </div>
                    <div
                      class="btn"
                      :class="{ disabled: isTaskPending(item.id) }"
                      v-else
                      @click="!isTaskPending(item.id) && handleStart(item)"
                      :title="isTaskPending(item.id) ? '处理中…' : '启动'"
                    >
                      <Icon
                        :icon="isTaskPending(item.id) ? 'ant-design:loading-outlined' : 'ant-design:play-circle-outlined'"
                        :spin="isTaskPending(item.id)"
                        :size="15"
                        color="#3B82F6"
                      />
                    </div>
                    <Popconfirm
                      title="是否确认删除？"
                      ok-text="是"
                      cancel-text="否"
                      :disabled="item.is_enabled"
                      @confirm="handleDelete(item)"
                    >
                      <div 
                        class="btn delete-btn"
                        :class="{ disabled: item.is_enabled }"
                        :title="item.is_enabled ? '任务运行中，无法删除' : '删除'"
                      >
                        <Icon icon="material-symbols:delete-outline-rounded" :size="15" color="#DC2626" />
                      </div>
                    </Popconfirm>
                  </div>
                </div>
                <div class="task-img">
                  <img
                    :src="getTaskImage(item.task_type)"
                    alt="" 
                    class="img" 
                    @click="handleView(item)">
                </div>
              </ListItem>
            </template>
          </List>
        </Spin>
      </div>
    </div>

    <!-- 创建/编辑模态框 -->
    <AlgorithmTaskModal @register="registerModal" @success="handleSuccess" />

    <!-- 独立区域配置入口：运行中的任务也允许热更新区域 -->
    <DeviceRegionDetectionDrawer @register="registerRegionDrawer" @saved="handleSuccess" />

    <!-- 服务管理抽屉 -->
    <ServiceManageDrawer @register="registerServiceDrawer" @success="handleSuccess" />

    <!-- 合并流水线配置抽屉：按摄像头合并同流多算法，保存后后台重启 -->
    <MergedPipelineDrawer @register="registerMergedDrawer" @success="handleSuccess" />

    <!-- 大模型后处理运行结果：与任务配置分离的独立入口 -->
    <LlmJudgeQueueDrawer @register="registerLlmQueueDrawer" />
    <PostBusinessResultsDrawer @register="registerBusinessResultsDrawer" />
    
    <!-- 抓拍空间抽屉 -->
    <SnapSpaceDrawer @register="registerSnapSpaceDrawer" />
    
    <!-- 视频播放模态框 -->
    <DialogPlayer @register="registerPlayerModal" />
    
    <!-- 摄像头选择模态框 -->
    <CameraStreamSelectModal
      v-model:open="cameraSelectVisible"
      :streams="cameraStreams"
      :task-name="currentTask?.task_name"
      @confirm="playCameraStream"
    />
  </div>
</template>

<script lang="ts" setup>
import { ref, onMounted, nextTick } from 'vue';
import {
  PlusOutlined,
  ApartmentOutlined,
  EyeOutlined,
  EditOutlined,
  DeleteOutlined,
  MoreOutlined,
  PlayCircleOutlined,
  StopOutlined,
  SwapOutlined,
  CopyOutlined,
} from '@ant-design/icons-vue';
import { List, Popconfirm, Spin } from 'ant-design-vue';
import { useDrawer } from '@/components/Drawer';
import { BasicForm, useForm } from '@/components/Form';
import { BasicTable, TableAction, useTable } from '@/components/Table';
import { useMessage } from '@/hooks/web/useMessage';
import { Icon } from '@/components/Icon';
import { copyText } from '@/utils/copyTextToClipboard';
import { useModal } from '@/components/Modal';
import {
  listAlgorithmTasks,
  deleteAlgorithmTask,
  startAlgorithmTask,
  stopAlgorithmTask,
  updateAlgorithmTask,
  getTaskStreams,
  getPostProcessIdeUrl,
  type AlgorithmTask,
  type CameraStreamInfo,
} from '@/api/device/algorithm_task';
import AlgorithmTaskModal from './AlgorithmTaskModal.vue';
import DeviceRegionDetectionDrawer from './DeviceRegionDetectionDrawer.vue';
import ServiceManageDrawer from './ServiceManageDrawer.vue';
import MergedPipelineDrawer from './MergedPipelineDrawer.vue';
import LlmJudgeQueueDrawer from './LlmJudgeQueueDrawer.vue';
import PostBusinessResultsDrawer from './PostBusinessResultsDrawer.vue';
import { summarizeMonitoringRules } from './postPipelineTypes';
import SnapSpaceDrawer from './SnapSpaceDrawer.vue';
import DialogPlayer from '@/components/VideoPlayer/DialogPlayer.vue';
import CameraStreamSelectModal from '../CameraStreamSelectModal/index.vue';
import { getBasicColumns, getFormConfig } from './Data';
import AI_TASK_IMAGE from '@/assets/images/video/ai-task.png';
import SNAP_TASK_IMAGE from '@/assets/images/video/snap-task.png';
import { Button } from '@/components/Button'
import { useGo } from '@/hooks/web/usePage';
import {
  buildTaskStreamDialogRecord,
  setPreferredAiTaskForDevice,
} from '@/views/camera/utils/devicePlay';
const ListItem = List.Item;

defineOptions({ name: 'AlgorithmTask' });

const { createMessage } = useMessage();
const go = useGo();

// 视图模式（默认卡片模式）
const viewMode = ref<'table' | 'card'>('card');

// 卡片模式相关
const taskList = ref<AlgorithmTask[]>([]);
const loading = ref(false);

// 启动/停止请求进行中的任务 ID（防止接口未返回前重复点击导致多次调用）
const pendingTaskIds = ref<number[]>([]);
const isTaskPending = (id: number) => pendingTaskIds.value.includes(id);
const setTaskPending = (id: number, pending: boolean) => {
  if (pending) {
    if (!pendingTaskIds.value.includes(id)) {
      pendingTaskIds.value = [...pendingTaskIds.value, id];
    }
  } else {
    pendingTaskIds.value = pendingTaskIds.value.filter((x) => x !== id);
  }
};
const [registerModal, { openDrawer }] = useDrawer();
const [registerRegionDrawer, { openDrawer: openRegionDrawer }] = useDrawer();
const [registerServiceDrawer, { openDrawer: openServiceDrawer }] = useDrawer();
const [registerMergedDrawer, { openDrawer: openMergedDrawer }] = useDrawer();

// 合并流水线管理入口：按摄像头把同流多算法合并到同一进程
// 注意：useDrawer 的 openDrawer 必须传第二个参数才会触发子组件 useDrawerInner 回调，
// 否则子抽屉不会加载数据（传空对象即可）
function handleOpenMergedPipeline() {
  openMergedDrawer(true, {});
}
const [registerLlmQueueDrawer, { openDrawer: openLlmQueueDrawer }] = useDrawer();
const [registerBusinessResultsDrawer, { openDrawer: openBusinessResultsDrawer }] = useDrawer();
const [registerSnapSpaceDrawer, { openDrawer: openSnapSpaceDrawer }] = useDrawer();
const [registerPlayerModal, { openModal: openPlayerModal }] = useModal();

// 摄像头选择和播放相关
const cameraSelectVisible = ref(false);
const cameraStreams = ref<CameraStreamInfo[]>([]);
const currentTask = ref<AlgorithmTask | null>(null);

// 分页相关
const page = ref(1);
const pageSize = ref(8);
const total = ref(0);

// 搜索参数
const searchParams = ref<{
  search?: string;
  task_type?: 'realtime' | 'snap' | 'patrol';
  is_enabled?: boolean;
}>({});

function formatTaskTypeLabel(item: { task_type?: string; executor?: string; runtime_target?: string }) {
  const base =
    item.task_type === 'realtime'
      ? '实时视频分析'
      : item.task_type === 'patrol'
        ? '周期巡检分析'
        : '事件抓拍分析';
  const ex = String(item.executor || 'python').toLowerCase();
  if (ex === 'cpp' || ex === 'c++' || ex === 'runtime' || ex === 'cxx') {
    const target = String(item.runtime_target || '').toLowerCase();
    if (target === 'rk3568' || target === 'rk3576' || target === 'rk3588') {
      return `${base}（低时延 · ${target.toUpperCase()}）`;
    }
    if (target === 'bm1684' || target === 'bm1688') {
      return `${base}（低时延 · ${target.toUpperCase()}）`;
    }
    if (target === 'nvidia') return `${base}（低时延 · NVIDIA）`;
    if (target === 'amd') return `${base}（低时延 · AMD GPU）`;
    if (target === 'amd-npu') return `${base}（低时延 · AMD NPU）`;
    if (target === 'ascend310b' || target === 'ascend310p' || target === 'ascend300v' || target === 'ascend300iduo') {
      const label = target === 'ascend300iduo' ? '300I DUO' : target.slice(-4).toUpperCase();
      return `${base}（低时延 · 昇腾 ${label}）`;
    }
    if (target === 'hi3519dv500') return `${base}（低时延 · Hi3519DV500）`;
    if (target === 'hi3516dv500') return `${base}（低时延 · Hi3516DV500）`;
    if (target === 'sunrise5') return `${base}（低时延 · RDK X5）`;
    return `${base}（低时延）`;
  }
  return `${base}（全功能）`;
}

// 合并流水线提示：同组任务共享一次解码、一次推理与一路编码，进程由主任务承载
function mergedGroupTooltip(item: AlgorithmTask): string {
  const memberIds = (item.merged_group_task_ids || []).join(', ');
  const primaryName = item.merged_primary_task_name || `任务 ${item.merged_primary_task_id}`;
  const pidText = item.merged_shared_pid ? `PID ${item.merged_shared_pid}（节点内进程号）` : '进程未启动';
  return [
    `合并流水线：组内 ${item.merged_member_count || 0} 个任务共用一个推理进程`,
    `主任务：${primaryName}（${pidText}）`,
    `输出流：${item.merged_shared_stream_key || '--'}`,
    `成员任务 ID：${memberIds}`,
    '注意：停止任一成员会同时停止整组',
  ].join('\n');
}

// 表格模式配置
const [registerTable, { reload }] = useTable({
  canResize: true,
  showIndexColumn: false,
  title: '算法任务列表',
  api: listAlgorithmTasks,
  beforeFetch: (params) => {
    // 转换参数格式
    let is_enabled = undefined;
    if (params.is_enabled !== '' && params.is_enabled !== undefined) {
      // 将布尔值转换为整数：true -> 1, false -> 0
      is_enabled = params.is_enabled === true || params.is_enabled === 'true' ? 1 : 0;
    }
    return {
      pageNo: params.page,
      pageSize: params.pageSize,
      search: params.search || undefined,
      task_type: params.task_type || undefined,
      is_enabled: is_enabled,
    };
  },
  columns: getBasicColumns(),
  useSearchForm: true,
  showTableSetting: false,
  pagination: true,
  formConfig: getFormConfig(),
  fetchSetting: {
    listField: 'data',
    totalField: 'total',
  },
  rowKey: 'id',
});

// 检查任务是否有摄像头列表
const hasCameras = (record: AlgorithmTask) => {
  return (record.device_ids && record.device_ids.length > 0) || 
         (record.device_names && record.device_names.length > 0);
};

const canPlayTaskStream = (record: AlgorithmTask) =>
  record.task_type === 'realtime' && !!record.is_enabled && hasCameras(record);

const taskStreamTooltip = (record: AlgorithmTask) => {
  if (record.task_type !== 'realtime') return '仅实时算法任务支持查看画框流';
  if (!hasCameras(record)) return '请先配置摄像头列表';
  if (!record.is_enabled) return '任务未运行，请先启动任务';
  return '查看画框流';
};

const hasLlmPostProcess = (record: AlgorithmTask) => record.llm_post_process_enabled === true || Number(record.llm_post_process_enabled) === 1;

const handleOpenLlmQueue = (record: AlgorithmTask) => {
  if (!hasLlmPostProcess(record)) {
    createMessage.info('该任务未启用大模型后处理');
    return;
  }
  openLlmQueueDrawer(true, { taskId: record.id, taskName: record.task_name });
};

// 复制摄像头名称
const handleCopyDeviceNames = (item: AlgorithmTask) => {
  if (!item.device_names || item.device_names.length === 0) {
    createMessage.warning('无摄像头名称可复制');
    return;
  }
  const deviceNamesText = item.device_names.join(', ');
  copyText(deviceNamesText, '摄像头名称已复制到剪贴板');
};

// 任务 ID 便于与后端日志/数据库记录对齐，点击直接复制
const handleCopyTaskId = (item: AlgorithmTask) => {
  if (item.id === undefined || item.id === null) {
    createMessage.warning('该任务暂无 ID');
    return;
  }
  copyText(String(item.id), `任务 ID 已复制：#${item.id}`);
};

// 获取表格操作按钮
const getTableActions = (record: AlgorithmTask) => {
  const actions = [
    { icon: 'ant-design:bar-chart-outlined', tooltip: '后处理业务看板', onClick: () => openBusinessResultsDrawer(true, record) },
    {
      icon: 'ant-design:eye-filled',
      tooltip: '查看',
      onClick: () => handleView(record),
    },
    {
      icon: 'ant-design:edit-filled',
      tooltip: record.is_enabled ? '任务运行中，无法编辑' : '编辑',
      disabled: record.is_enabled,
      onClick: () => {
        if (record.is_enabled) {
          createMessage.warning('任务运行中，无法编辑，请先停止任务');
          return;
        }
        handleEdit(record);
      },
    },
    {
      icon: 'ant-design:border-outer-outlined',
      tooltip: '监测规则：画线 / 区域、绑定规则与统计',
      disabled: !hasCameras(record),
      onClick: () => handleOpenRegions(record),
    },
    {
      icon: 'ant-design:code-outlined',
      tooltip: record.post_process_enabled ? '编辑业务脚本' : '编辑业务脚本（需先在任务配置中开启）',
      onClick: () => handleOpenPostProcess(record),
    },
    {
      icon: 'ant-design:robot-outlined',
      tooltip: hasLlmPostProcess(record) ? '大模型研判队列' : '未启用大模型后处理，暂无研判队列',
      disabled: !hasLlmPostProcess(record),
      onClick: () => handleOpenLlmQueue(record),
    },
    {
      icon: 'ant-design:folder-outlined',
      tooltip: '心跳信息',
      onClick: () => handleManageServices(record),
    },
    {
      icon: 'ant-design:video-camera-outlined',
      tooltip: taskStreamTooltip(record),
      disabled: !canPlayTaskStream(record),
      onClick: () => handlePlayStream(record),
    },
  ];

  // 抓拍算法任务添加抓拍空间按钮
  if (record.task_type === 'snap') {
    actions.push({
      icon: 'ant-design:folder-outlined',
      tooltip: !hasCameras(record) ? '请先配置摄像头列表' : '查看抓拍空间',
      disabled: !hasCameras(record),
      onClick: () => {
        if (!hasCameras(record)) {
          createMessage.warning('请先配置摄像头列表');
          return;
        }
        handleOpenSnapSpace(record);
      },
    });
  }

  if (record.is_enabled) {
    actions.push({
      // pending 时隐藏静态图标，改用 a-button 自带 loading 转圈，避免出现双图标
      icon: isTaskPending(record.id) ? undefined : 'ant-design:pause-circle-outlined',
      loading: isTaskPending(record.id),
      tooltip: isTaskPending(record.id) ? '处理中…' : '停止',
      disabled: isTaskPending(record.id),
      onClick: () => handleStop(record),
    });
  } else {
    actions.push({
      icon: isTaskPending(record.id) ? undefined : 'ant-design:play-circle-outlined',
      loading: isTaskPending(record.id),
      tooltip: isTaskPending(record.id) ? '处理中…' : '启动',
      disabled: isTaskPending(record.id),
      onClick: () => handleStart(record),
    });
  }

  actions.push({
    icon: 'material-symbols:delete-outline-rounded',
    tooltip: record.is_enabled ? '任务运行中，无法删除' : '删除',
    disabled: record.is_enabled,
    popConfirm: {
      title: '确定删除此算法任务？',
      confirm: () => handleDelete(record),
    },
  });

  return actions;
};

// 切换视图模式
const handleToggleViewMode = () => {
  viewMode.value = viewMode.value === 'table' ? 'card' : 'table';
  if (viewMode.value === 'card') {
    loadTasks();
  }
};

// 卡片模式加载任务
const loadTasks = async () => {
  loading.value = true;
  try {
    // 转换搜索参数中的布尔值为整数
    const params: any = {
      pageNo: page.value,
      pageSize: pageSize.value,
      ...searchParams.value
    };
    if (params.is_enabled !== undefined && params.is_enabled !== '') {
      params.is_enabled = params.is_enabled === true || params.is_enabled === 'true' ? 1 : 0;
    }
    const response = await listAlgorithmTasks(params);
    if (response.code === 0) {
      taskList.value = response.data || [];
      total.value = response.total || 0;
    } else {
      createMessage.error(response.msg || '加载算法任务列表失败');
      taskList.value = [];
      total.value = 0;
    }
  } catch (error) {
    console.error('加载算法任务列表失败', error);
    createMessage.error('加载算法任务列表失败');
    taskList.value = [];
    total.value = 0;
  } finally {
    loading.value = false;
  }
};

// 分页变化
const handlePageChange = (p: number, pz: number) => {
  page.value = p;
  pageSize.value = pz;
  loadTasks();
};

const handlePageSizeChange = (_current: number, size: number) => {
  pageSize.value = size;
  page.value = 1;
  loadTasks();
};

// 分页配置
const paginationProp = ref({
  showSizeChanger: false,
  showQuickJumper: true,
  pageSize,
  current: page,
  total,
  showTotal: (total: number) => `总 ${total} 条`,
  onChange: handlePageChange,
  onShowSizeChange: handlePageSizeChange,
});

// 根据任务类型获取图片
const getTaskImage = (taskType: string) => {
  return taskType === 'snap' ? SNAP_TASK_IMAGE : AI_TASK_IMAGE;
};

// 表单提交
async function handleSubmit() {
  const params = await validate();
  searchParams.value = params || {};
  page.value = 1;
  if (viewMode.value === 'card') {
    await loadTasks();
  } else {
    reload();
  }
}

const [registerForm, { validate }] = useForm({
  schemas: [
    {
      field: 'search',
      label: '任务名称',
      component: 'Input',
      componentProps: {
        placeholder: '请输入任务名称',
      },
    },
    {
      field: 'task_type',
      label: '任务类型',
      component: 'Select',
      componentProps: {
        placeholder: '请选择任务类型',
        options: [
          { value: '', label: '全部' },
          { value: 'realtime', label: '实时视频分析' },
          { value: 'snap', label: '事件抓拍分析' },
        ],
      },
    },
    {
      field: 'is_enabled',
      label: '启用状态',
      component: 'Select',
      componentProps: {
        placeholder: '请选择启用状态',
        options: [
          { value: '', label: '全部' },
          { value: 1, label: '已启用' },
          { value: 0, label: '已禁用' },
        ],
      },
    },
  ],
  labelWidth: 80,
  baseColProps: { span: 6 },
  // 将按钮放到第一行，与第三个字段同一行
  actionColOptions: { span: 6, offset: 0, style: { textAlign: 'right' } },
  autoSubmitOnEnter: true,
  submitFunc: handleSubmit,
});

const handleCreate = () => {
  openDrawer(true, { type: 'add' });
};

const handleView = (record: AlgorithmTask) => {
  openDrawer(true, { type: 'view', record });
};

const handleEdit = (record: AlgorithmTask) => {
  // 校验：只有在停用状态下才能编辑
  if (record.is_enabled) {
    createMessage.warning('任务运行中，无法编辑，请先停止任务');
    return;
  }
  openDrawer(true, { type: 'edit', record });
};

const handleOpenRegions = (record: AlgorithmTask) => {
  const deviceIds = Array.isArray(record.device_ids)
    ? record.device_ids.map(String).filter(Boolean)
    : [];
  if (!deviceIds.length) {
    createMessage.warning('任务未关联摄像头');
    return;
  }

  const deviceLabels: Record<string, string> = {};
  deviceIds.forEach((deviceId, index) => {
    deviceLabels[deviceId] = record.device_names?.[index] || deviceId;
  });
  const modelNames = String(record.model_names || '')
    .split(',')
    .map((name) => name.trim())
    .filter(Boolean);
  const taskModels = (Array.isArray(record.model_ids) ? record.model_ids : [])
    .map((id, index) => ({
      id: Number(id),
      name: modelNames[index] || String(id),
    }))
    .filter((model) => Number.isFinite(model.id) && model.id !== 0);

  openRegionDrawer(true, {
    taskId: record.id,
    deviceIds,
    deviceLabels,
    taskModels,
  });
};

const handleManageServices = (record: AlgorithmTask) => {
  openServiceDrawer(true, { taskId: record.id });
};

const handleOpenSnapSpace = (record: AlgorithmTask) => {
  if (!record.device_ids || record.device_ids.length === 0) {
    createMessage.warning('任务未关联摄像头');
    return;
  }
  openSnapSpaceDrawer(true, { 
    taskId: record.id,
    deviceIds: record.device_ids,
    deviceNames: record.device_names || []
  });
};

const parsePostProcessIdeUrl = (ideUrl: string) => {
  const normalized = ideUrl.startsWith('/') ? ideUrl : `/${ideUrl}`;
  const qIndex = normalized.indexOf('?');
  const basePath = qIndex >= 0 ? normalized.slice(0, qIndex) : normalized;
  const search = qIndex >= 0 ? normalized.slice(qIndex + 1) : '';
  const folder = search ? new URLSearchParams(search).get('folder') || '' : '';
  return { basePath, folder };
};

const handleOpenPostProcess = async (record: AlgorithmTask) => {
  try {
    const response = await getPostProcessIdeUrl(record.id);
    const ideUrl = response?.ide_url;
    if (!ideUrl) {
      createMessage.error('获取后处理 IDE 地址失败');
      return;
    }
    const { basePath, folder } = parsePostProcessIdeUrl(ideUrl);
    go({
      path: `/algorithm-post-process/${record.id}`,
      query: {
        path: basePath,
        ...(folder ? { folder } : {}),
        title: record.task_name || String(record.id),
      },
    });
  } catch (error) {
    console.error('打开后处理 IDE 失败', error);
    createMessage.error('打开后处理 IDE 失败');
  }
};

const handleDelete = async (record: AlgorithmTask) => {
  // 校验：只有在停用状态下才能删除
  if (record.is_enabled) {
    createMessage.warning('任务运行中，无法删除，请先停止任务');
    return;
  }
  try {
    const response = await deleteAlgorithmTask(record.id);
    if (response.code === 0) {
      createMessage.success('删除成功');
      handleSuccess();
    } else {
      createMessage.error(response.msg || '删除失败');
    }
  } catch (error) {
    console.error('删除算法任务失败', error);
    createMessage.error('删除失败');
  }
};

const handleStart = async (record: AlgorithmTask) => {
  if (isTaskPending(record.id)) return;
  setTaskPending(record.id, true);
  try {
    const response = await startAlgorithmTask(record.id);
    // 由于 isTransformResponse: true，成功时返回的是任务对象（data.data），而不是包含 code 的响应对象
    if (response && (response as any).id) {
      // 检查是否有 already_running 字段
      if ((response as any).already_running) {
        createMessage.warning('任务运行中');
      } else {
        createMessage.success('启动成功');
      }
      handleSuccess();
    } else if (response && typeof response === 'object' && 'code' in response) {
      // 如果返回的是完整响应对象（包含 code）
      if ((response as any).code === 0) {
        const data = (response as any).data || response;
        if (data && data.already_running) {
          createMessage.warning('任务运行中');
        } else {
          createMessage.success('启动成功');
        }
        handleSuccess();
      } else {
        createMessage.error((response as any).msg || '启动失败');
      }
    } else {
      createMessage.error('启动失败');
    }
  } catch (error) {
    console.error('启动算法任务失败', error);
    createMessage.error('启动失败');
  } finally {
    setTaskPending(record.id, false);
  }
};

const handleStop = async (record: AlgorithmTask) => {
  if (isTaskPending(record.id)) return;
  setTaskPending(record.id, true);
  try {
    const response = await stopAlgorithmTask(record.id);
    // 由于 isTransformResponse: true，成功时返回的是任务对象，而不是包含 code 的响应对象
    if (response && (response as any).id) {
      createMessage.success('停止成功');
      handleSuccess();
    } else if (response && typeof response === 'object' && 'code' in response) {
      // 如果返回的是完整响应对象（包含 code）
      if ((response as any).code === 0) {
        createMessage.success('停止成功');
        handleSuccess();
      } else {
        createMessage.error((response as any).msg || '停止失败');
      }
    } else {
      createMessage.error('停止失败');
    }
  } catch (error) {
    console.error('停止算法任务失败', error);
    createMessage.error('停止失败');
  } finally {
    setTaskPending(record.id, false);
  }
};

const handleToggleEnabled = async (record: AlgorithmTask) => {
  try {
    // 将布尔值转换为整数：true -> 1, false -> 0
    const newValue = record.is_enabled ? 0 : 1;
    const response = await updateAlgorithmTask(record.id, {
      is_enabled: newValue,
    });
    if (response.code === 0) {
      createMessage.success('更新成功');
      handleSuccess();
    } else {
      createMessage.error(response.msg || '更新失败');
    }
  } catch (error) {
    console.error('更新算法任务状态失败', error);
    createMessage.error('更新失败');
  }
};

const handleSuccess = async () => {
  if (viewMode.value === 'table') {
    await nextTick();
    try {
      await reload();
    } catch (error) {
      // BasicTable 未挂载时（v-if 切换/tab 切换）会抛错，避免 Uncaught promise
      console.warn('算法任务表格未就绪，跳过刷新', error);
    }
  } else {
    await loadTasks();
  }
};

// 播放推流
const handlePlayStream = async (record: AlgorithmTask) => {
  if (record.task_type !== 'realtime') {
    createMessage.warning('仅实时算法任务支持查看画框流');
    return;
  }
  if (!hasCameras(record)) {
    createMessage.warning('该任务未关联摄像头');
    return;
  }
  if (!record.is_enabled) {
    createMessage.warning('任务未运行，无法查看画框流');
    return;
  }

  try {
    const response = await getTaskStreams(record.id);
    let streams: CameraStreamInfo[] = [];
    if (Array.isArray(response)) {
      streams = response;
    } else if (response && typeof response === 'object' && 'code' in response) {
      if (response.code === 0 && response.data && Array.isArray(response.data)) {
        streams = response.data;
      } else {
        createMessage.warning(response.msg || '该任务未关联摄像头或暂无推流地址');
        return;
      }
    } else {
      createMessage.warning('该任务未关联摄像头或暂无推流地址');
      return;
    }

    if (streams.length === 0) {
      createMessage.warning('该任务未关联摄像头或暂无推流地址');
      return;
    }

    cameraStreams.value = streams;
    currentTask.value = record;

    // 优先保留带任务级画框流地址的摄像头
    const availableStreams = streams.filter(
      (s) =>
        s.ai_http_stream ||
        s.ai_rtmp_stream ||
        s.pusher_rtmp_url ||
        s.rtmp_stream ||
        s.pusher_http_url ||
        s.http_stream,
    );
    if (availableStreams.length === 0) {
      createMessage.warning('该任务关联的摄像头暂无推流地址');
      return;
    }

    if (availableStreams.length === 1) {
      playCameraStream(availableStreams[0]);
    } else {
      cameraStreams.value = availableStreams;
      cameraSelectVisible.value = true;
    }
  } catch (error) {
    console.error('获取推流地址失败', error);
    createMessage.error('获取推流地址失败');
  }
};

// 播放摄像头推流
const playCameraStream = (stream: CameraStreamInfo) => {
  setPreferredAiTaskForDevice(stream.device_id, stream.task_id);
  // 原始流/任务级画框流分别写入 http_stream/ai_http_stream，供弹窗内切换“启用 AI”重新解析；
  // 不得把 AI 地址塞进 http_stream，否则取消勾选后仍解析回 AI 流
  const record = buildTaskStreamDialogRecord(stream);
  if (!record) {
    createMessage.warning(`摄像头 ${stream.device_name} 暂无推流地址`);
    return;
  }

  openPlayerModal(true, record);
};

// 暴露刷新方法给父组件
defineExpose({
  refresh: () => {
    if (viewMode.value === 'table') {
      reload();
    } else {
      loadTasks();
    }
  }
});

onMounted(() => {
  if (viewMode.value === 'card') {
    loadTasks();
  }
});
</script>

<style scoped lang="less">
.monitoring-entry { display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 4px; padding: 6px 0; font-size: 12px; color: #64748b; }
#algorithm-task {
  .toolbar-buttons {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  /* 操作列是固定列，图标数量最多 10 个：列宽不够时必须换行，
     否则横向溢出部分会被表格右边界裁掉（表现为“最后一个操作图标显示不全”） */
  :deep(.vben-basic-table-action) {
    flex-wrap: wrap;
    justify-content: flex-start;
    row-gap: 2px;
  }
}

.algorithm-task-card-list-wrapper {
  :deep(.ant-list-header) {
    border-block-end: 0;
  }
  :deep(.ant-list-header) {
    padding-top: 0;
    padding-bottom: 8px;
  }
  :deep(.ant-list) {
    padding: 6px;
  }
  :deep(.ant-list-item) {
    margin: 6px;
  }
  :deep(.task-item) {
    overflow: hidden;
    box-shadow: 0 0 4px #00000026;
    border-radius: 8px;
    padding: 16px 0;
    position: relative;
    background-color: #fff;
    background-repeat: no-repeat;
    background-position: center center;
    background-size: 104% 104%;
    transition: all 0.5s;
    min-height: 264px;
    height: 100%;

    &.normal {
      background-image: url('@/assets/images/product/blue-bg.719b437a.png');

      .task-info .status {
        background: #d9dffd;
        color: #266CFBFF;
      }
    }

    &.error {
      background-image: url('@/assets/images/product/red-bg.101af5ac.png');

      .task-info .status {
        background: #fad7d9;
        color: #d43030;
      }
    }

    .task-info {
      flex-direction: column;
      box-sizing: border-box;
      width: 100%;
      min-width: 0;
      padding: 0 16px 48px;

      .merged-badge {
        display: inline-flex;
        align-items: center;
        gap: 4px;
        max-width: 100%;
        margin: 2px 0 4px;
        padding: 2px 8px;
        border-radius: 10px;
        border: 1px solid #99f6e4;
        background: #ecfdf5;
        color: #0f766e;
        font-size: 12px;
        line-height: 18px;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
        cursor: default;

        .merged-pid {
          color: #b45309;
        }

        .merged-stream {
          opacity: 0.75;
        }
      }

      .status {
        min-width: 90px;
        height: 25px;
        border-radius: 6px 0 0 6px;
        font-size: 12px;
        font-weight: 500;
        line-height: 25px;
        text-align: center;
        position: absolute;
        right: 0;
        top: 16px;
        padding: 0 8px;
        white-space: nowrap;
      }

      .title-row {
        display: flex;
        align-items: flex-start;
        gap: 6px;
        padding-right: 90px;
      }

      .task-id {
        flex: 0 0 auto;
        margin-top: 1px;
        padding: 0 6px;
        font-size: 12px;
        font-weight: 500;
        line-height: 18px;
        color: #6b7280;
        background: #f2f4f7;
        border: 1px solid #e5e7eb;
        border-radius: 4px;
        cursor: pointer;
        user-select: none;
        white-space: nowrap;

        &:hover {
          color: #1677ff;
          border-color: #91caff;
          background: #e6f4ff;
        }
      }

      .title {
        font-size: 16px;
        font-weight: 600;
        color: #050708;
        line-height: 20px;
        height: 40px;
        flex: 1;
        min-width: 0;
        overflow: hidden;
        display: -webkit-box;
        -webkit-box-orient: vertical;
        -webkit-line-clamp: 2;
        word-break: break-word;
      }

      .props {
        margin-top: 10px;
        padding-right: 124px;

        > .flex {
          gap: 8px;
          min-width: 0;
        }

        .prop {
          flex: 1;
          min-width: 0;
          margin-bottom: 10px;

          .label {
            font-size: 12px;
            font-weight: 400;
            color: #666;
            line-height: 14px;
          }

          .value {
            font-size: 14px;
            font-weight: 600;
            color: #050708;
            line-height: 14px;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
            margin-top: 6px;

            span {
              min-width: 0;
              overflow: hidden;
              text-overflow: ellipsis;
            }
          }
        }
      }

      .btns {
        display: flex;
        position: absolute;
        left: 16px;
        bottom: 16px;
        margin-top: 20px;
        box-sizing: border-box;
        width: calc(100% - 32px);
        max-width: 280px;
        height: 28px;
        border-radius: 45px;
        justify-content: space-around;
        padding: 0 10px;
        align-items: center;
        border: 2px solid #266cfbff;

        .btn {
          flex: 1 1 0;
          width: auto;
          min-width: 20px;
          max-width: 28px;
          text-align: center;
          position: relative;
          cursor: pointer;

          &:before {
            content: '';
            display: block;
            position: absolute;
            width: 1px;
            height: 7px;
            background-color: #e2e2e2;
            left: 0;
            top: 9px;
          }

          &:first-child:before {
            display: none;
          }

          :deep(.anticon) {
            display: flex;
            align-items: center;
            justify-content: center;
            color: #3B82F6;
            transition: color 0.3s;
          }

          &:hover :deep(.anticon) {
            color: #5BA3F5;
          }

          &.disabled {
            cursor: not-allowed;
            opacity: 0.4;

            :deep(.anticon) {
              color: #ccc;
            }

            &:hover :deep(.anticon) {
              color: #ccc;
            }
          }

          &.delete-btn {
            :deep(.anticon) {
              color: #DC2626;
            }

            &:hover :deep(.anticon) {
              color: #DC2626;
            }
          }

          &.snap-space-btn {
            position: relative;
            
            :deep(.anticon) {
              color: #10B981;
              transition: all 0.3s ease;
            }

            &:hover:not(.disabled) :deep(.anticon) {
              color: #059669;
              transform: scale(1.1);
            }

            &.disabled {
              :deep(.anticon) {
                color: #ccc;
              }
            }

            // 添加一个小的背景高亮效果
            &::after {
              content: '';
              position: absolute;
              top: 50%;
              left: 50%;
              transform: translate(-50%, -50%);
              width: 24px;
              height: 24px;
              border-radius: 50%;
              background: rgba(16, 185, 129, 0.1);
              opacity: 0;
              transition: opacity 0.3s ease;
            }

            &:hover:not(.disabled)::after {
              opacity: 1;
            }
          }
        }
      }
    }

    .task-img {
      position: absolute;
      right: 20px;
      top: 50px;

      img {
        cursor: pointer;
        width: 120px;
      }
    }
  }
}
</style>
