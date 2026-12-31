<template>
  <BasicDrawer
    v-bind="$attrs"
    @register="register"
    title="合并流水线配置"
    width="1000"
    :maskClosable="true"
    @close="handleClose"
  >
    <Spin :spinning="loading">
      <Alert
        type="info"
        show-icon
        class="mb-3"
        message="合并流水线：同一摄像头的多个算法任务共用一次解码、一次模型加载与一路编码，进程由主任务承载。保存或解散后会在后台重启该流水线（约 30-60 秒）。"
      />

      <div class="section-title">现有合并流水线</div>
      <Table
        :data-source="groups"
        :columns="groupColumns"
        :pagination="false"
        row-key="group_id"
        size="small"
        :locale="{ emptyText: '暂无合并流水线' }"
      >
        <template #bodyCell="{ column, record }">
          <template v-if="column.dataIndex === 'members'">
            <div class="member-list">
              <Tooltip v-for="tid in record.task_ids" :key="tid" placement="top">
                <template #title>
                  <div v-for="line in memberTooltip(tid)" :key="line">{{ line }}</div>
                </template>
                <Tag :color="tid === record.primary_task_id ? 'green' : 'default'">#{{ tid }}</Tag>
              </Tooltip>
            </div>
          </template>
          <template v-else-if="column.dataIndex === 'primary'">
            <div>{{ record.primary_task_name || `任务 #${record.primary_task_id}` }}</div>
            <div class="sub-text">
              {{ record.shared_pid ? `PID ${record.shared_pid}` : '进程未启动' }}
              <span v-if="record.shared_stream_key"> · {{ record.shared_stream_key }}</span>
            </div>
          </template>
          <template v-else-if="column.dataIndex === 'running'">
            <Tag :color="record.running ? 'green' : 'default'">{{ record.running ? '运行中' : '已停止' }}</Tag>
          </template>
          <template v-else-if="column.dataIndex === 'action'">
            <Popconfirm
              title="解散后该组任务将各自独立拉流、独立编码，确认解散？"
              ok-text="确认解散"
              cancel-text="取消"
              @confirm="handleDissolve(record)"
            >
              <Button type="link" danger size="small">解散</Button>
            </Popconfirm>
          </template>
        </template>
      </Table>

      <div class="section-title mt-4">新建 / 更新</div>
      <div class="form-row">
        <div class="form-item">
          <div class="form-label">摄像头</div>
          <Select
            v-model:value="form.deviceId"
            style="width: 100%"
            placeholder="选择需要合并的摄像头"
            show-search
            option-filter-prop="label"
            :options="deviceOptions"
            @change="handleDeviceChange"
          />
        </div>
        <div class="form-item">
          <div class="form-label">分组名称（可选）</div>
          <Input v-model:value="form.groupName" placeholder="例如：76-中心合并流水线" allow-clear />
        </div>
      </div>

      <div v-if="form.deviceId" class="form-block">
        <div class="form-label">成员任务（至少勾选 2 个）</div>
        <CheckboxGroup v-model:value="form.taskIds" style="width: 100%">
          <div v-for="task in deviceTasks" :key="task.id" class="task-option">
            <Checkbox :value="task.id">
              <span class="task-name">{{ task.task_name || `#${task.id}` }}</span>
              <span class="sub-text">
                #{{ task.id }} · {{ task.model_names || '未关联模型' }} ·
                {{ task.is_enabled ? '运行中' : '已停止' }}
              </span>
            </Checkbox>
          </div>
        </CheckboxGroup>
        <Empty v-if="deviceTasks.length === 0" description="该摄像头暂无可用于合并的算法任务" />
      </div>

      <div v-if="form.taskIds.length >= 2" class="form-row mt-3">
        <div class="form-item">
          <div class="form-label">主任务（承载推理进程，输出流以其任务号命名）</div>
          <Select v-model:value="form.primaryId" style="width: 100%" :options="primaryOptions" />
        </div>
        <div class="form-item form-item--action">
          <Button type="primary" :loading="saving" @click="handleSave">保存并重启流水线</Button>
        </div>
      </div>
    </Spin>
  </BasicDrawer>
</template>

<script lang="ts" setup>
  import { computed, ref } from 'vue';
  import { Alert, Button, Checkbox, Empty, Input, Popconfirm, Select, Spin, Table, Tag, Tooltip, message } from 'ant-design-vue';
  import { BasicDrawer, useDrawerInner } from '@/components/Drawer';
  import { getModelPage } from '@/api/device/model';
  import {
    listAlgorithmTasks,
    listMergedPipelines,
    createMergedPipeline,
    deleteMergedPipeline,
    type AlgorithmTask,
    type MergedPipelineGroup,
  } from '@/api/device/algorithm_task';

  const CheckboxGroup = Checkbox.Group;

  const emit = defineEmits(['register', 'close', 'success']);

  const loading = ref(false);
  const saving = ref(false);
  const groups = ref<MergedPipelineGroup[]>([]);
  const tasks = ref<AlgorithmTask[]>([]);
  // 模型 id -> 模型信息（中文名 + 英文类别），用于成员任务 Tag 的悬停提示
  const modelMap = ref<Map<number, any>>(new Map());
  const form = ref<{ deviceId?: string; taskIds: number[]; primaryId?: number; groupName: string }>({
    deviceId: undefined,
    taskIds: [],
    primaryId: undefined,
    groupName: '',
  });

  const groupColumns = [
    { title: '摄像头', dataIndex: 'device_id', width: 180 },
    { title: '成员任务', dataIndex: 'members' },
    { title: '主任务', dataIndex: 'primary', width: 240 },
    { title: '状态', dataIndex: 'running', width: 90 },
    { title: '操作', dataIndex: 'action', width: 80 },
  ];

  // 只展示有算法任务的摄像头：合并的对象就是这些流
  const deviceOptions = computed(() => {
    const map = new Map<string, string>();
    for (const task of tasks.value) {
      const deviceId = task.device_ids?.[0];
      if (!deviceId || map.has(deviceId)) {
        continue;
      }
      const deviceName = task.device_names?.[0] || deviceId;
      map.set(deviceId, `${deviceName}（${deviceId}）`);
    }
    return Array.from(map.entries()).map(([value, label]) => ({ value, label }));
  });

  const deviceTasks = computed(() => {
    if (!form.value.deviceId) {
      return [];
    }
    return tasks.value.filter((task) => task.device_ids?.[0] === form.value.deviceId);
  });

  const primaryOptions = computed(() =>
    form.value.taskIds.map((id) => {
      const task = tasks.value.find((item) => item.id === id);
      return { value: id, label: `${task?.task_name || `#${id}`}（#${id}）` };
    }),
  );

  // 模型类别字段可能是 JSON 字符串或数组，统一解析为字符串数组
  function parseClassNames(raw: any): string[] {
    if (!raw) {
      return [];
    }
    try {
      const value = typeof raw === 'string' ? JSON.parse(raw) : raw;
      return Array.isArray(value) ? value.map((item: any) => String(item)) : [];
    } catch (e) {
      return [];
    }
  }

  // 成员任务悬停内容：任务名 + 模型中文名 + 模型英文类别
  function memberTooltip(taskId: number): string[] {
    const task = tasks.value.find((item) => item.id === taskId);
    if (!task) {
      return [`任务 #${taskId}`];
    }
    const lines = [`任务 #${taskId}：${task.task_name || ''}`];
    const modelIds: number[] = (task as any).model_ids || [];
    const fallbackNames = String(task.model_names || '')
      .split(',')
      .map((item) => item.trim())
      .filter(Boolean);
    if (!modelIds.length) {
      lines.push(fallbackNames.length ? `模型：${fallbackNames.join('、')}` : '未关联模型');
      return lines;
    }
    modelIds.forEach((mid, index) => {
      const model: any = modelMap.value.get(mid);
      const nameCn = model?.name || fallbackNames[index] || fallbackNames[0] || `模型 #${mid}`;
      const selected = parseClassNames(model?.selected_class_names);
      const allClasses = selected.length ? selected : parseClassNames(model?.class_names);
      const nameEn = allClasses.length
        ? `${allClasses.slice(0, 8).join(', ')}${allClasses.length > 8 ? ` 等 ${allClasses.length} 类` : ''}`
        : '--';
      lines.push(`模型 ${mid}：${nameCn}（${nameEn}）`);
    });
    return lines;
  }

  async function loadData() {
    loading.value = true;
    try {
      const [groupRes, taskRes] = await Promise.all([
        listMergedPipelines(),
        listAlgorithmTasks({ pageNo: 1, pageSize: 200 }),
      ]);
      // 合并组接口无 total 字段，非空时被 defHttp 解包为数组，这里两种形态都兼容
      const groupList = Array.isArray(groupRes) ? groupRes : groupRes?.data;
      groups.value = groupList || [];
      tasks.value = taskRes?.data || [];
      // 模型中英文名仅用于 tooltip，加载失败不影响主流程
      try {
        const modelRes: any = await getModelPage({ pageNo: 1, pageSize: 1000, family_grouped: 1 });
        const modelList = Array.isArray(modelRes) ? modelRes : modelRes?.data || [];
        const map = new Map<number, any>();
        modelList.forEach((item: any) => map.set(item.id, item));
        modelMap.value = map;
      } catch (e) {
        console.warn('加载模型列表失败，成员任务提示将仅显示中文名', e);
      }
    } catch (e: any) {
      message.error(e?.message || '加载合并流水线失败');
    } finally {
      loading.value = false;
    }
  }

  function handleDeviceChange(deviceId: string) {
    const existing = groups.value.find((group) => group.device_id === deviceId);
    if (existing) {
      form.value.taskIds = [...(existing.task_ids || [])];
      form.value.primaryId = existing.primary_task_id;
      form.value.groupName = '';
      return;
    }
    // 默认全选该摄像头的任务，主任务取第一个
    const ids = deviceTasks.value.map((task) => task.id!);
    form.value.taskIds = ids;
    form.value.primaryId = ids[0];
    form.value.groupName = '';
  }

  async function handleSave() {
    if (!form.value.deviceId) {
      message.warning('请选择摄像头');
      return;
    }
    if (form.value.taskIds.length < 2) {
      message.warning('至少勾选 2 个任务');
      return;
    }
    if (!form.value.primaryId || !form.value.taskIds.includes(form.value.primaryId)) {
      message.warning('主任务必须在已勾选成员中');
      return;
    }
    // 主任务排在首位，后端以首项为主任务
    const ordered = [form.value.primaryId, ...form.value.taskIds.filter((id) => id !== form.value.primaryId)];
    saving.value = true;
    try {
      const res = await createMergedPipeline({
        device_id: form.value.deviceId,
        task_ids: ordered,
        group_name: form.value.groupName || undefined,
      });
      message.success(res?.msg || '已保存，正在后台重启流水线');
      await loadData();
      emit('success');
    } catch (e: any) {
      message.error(e?.message || '保存失败');
    } finally {
      saving.value = false;
    }
  }

  async function handleDissolve(record: MergedPipelineGroup) {
    try {
      const res = await deleteMergedPipeline(record.group_id);
      message.success(res?.msg || '已解散，正在后台重启为独立进程');
      if (record.device_id === form.value.deviceId) {
        form.value.taskIds = [];
        form.value.primaryId = undefined;
      }
      await loadData();
      emit('success');
    } catch (e: any) {
      message.error(e?.message || '解散失败');
    }
  }

  function handleClose() {
    emit('close');
    emit('success');
  }

  const [register] = useDrawerInner(async () => {
    form.value = { deviceId: undefined, taskIds: [], primaryId: undefined, groupName: '' };
    await loadData();
  });
</script>

<style lang="less" scoped>
  .section-title {
    font-size: 14px;
    font-weight: 600;
    margin-bottom: 8px;
  }

  .member-list {
    display: flex;
    flex-wrap: wrap;
    gap: 4px;
  }

  .sub-text {
    color: #94a3b8;
    font-size: 12px;
  }

  .form-row {
    display: flex;
    gap: 16px;
  }

  .form-item {
    flex: 1;
    min-width: 0;

    &--action {
      display: flex;
      align-items: flex-end;
      flex: 0 0 auto;
    }
  }

  .form-label {
    margin-bottom: 6px;
    font-size: 13px;
    color: #475569;
  }

  .form-block {
    margin-top: 16px;
  }

  .task-option {
    padding: 4px 0;
  }

  .task-name {
    margin-right: 8px;
  }
</style>