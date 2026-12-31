<template>
  <BasicDrawer
    v-bind="$attrs"
    @register="register"
    title="管线模型明细"
    width="920"
    :maskClosable="true"
    @close="handleClose"
  >
    <div v-if="!hasSpec" class="empty-tip">
      <Empty description="该服务不是管线模式（无 engine_spec），没有模型明细" />
    </div>

    <template v-else>
      <!-- 汇总：口径与卡片一致，模型数按引擎文件去重 -->
      <div class="summary">
        <div class="summary-item">
          <span class="label">服务</span>
          <span class="value" :title="serviceName">{{ serviceName || '--' }}</span>
        </div>
        <div class="summary-item">
          <span class="label">节点</span>
          <span class="value">{{ serverIp || '--' }}</span>
        </div>
        <div class="summary-item">
          <span class="label">状态</span>
          <span class="value">{{ statusText }}</span>
        </div>
        <div class="summary-item">
          <span class="label">唯一模型</span>
          <span class="value highlight">{{ uniqueModels.length }} 个</span>
        </div>
        <div class="summary-item">
          <span class="label">数据路</span>
          <span class="value highlight">{{ streams.length }} 路</span>
        </div>
        <div class="summary-item summary-item--action">
          <Button size="small" type="link" @click="toggleSecret">
            {{ showSecret ? '隐藏明文地址' : '显示明文地址' }}
          </Button>
        </div>
      </div>

      <div class="unique-models">
        <span class="label">模型清单：</span>
        <Tag v-for="model in uniqueModels" :key="modelKey(model)" color="blue">
          {{ model.name || baseName(model.engine) }}
        </Tag>
      </div>

      <!-- 按数据路分组展示 -->
      <div v-for="(stream, index) in streams" :key="stream.key" class="stream-block">
        <div class="stream-title">
          <span class="stream-name">{{ stream.name || `路 ${index + 1}` }}</span>
          <span class="stream-meta">
            {{ stream.width || '--' }}×{{ stream.height || '--' }} ·
            {{ stream.fps || '--' }}fps · 跳帧 {{ stream.infer_every ?? '--' }} ·
            {{ (stream.models || []).length }} 个模型
          </span>
        </div>
        <div class="stream-url">
          <div class="url-line">
            <span class="label">输入：</span>
            <span class="mono">{{ maskUrl(stream.input) }}</span>
          </div>
          <div class="url-line">
            <span class="label">输出：</span>
            <span class="mono">{{ maskUrl(stream.push_url) }}</span>
          </div>
        </div>
        <Table
          :data-source="stream.models || []"
          :columns="modelColumns"
          :pagination="false"
          :row-key="modelKey"
          size="small"
          :locale="{ emptyText: '该路未配置模型' }"
        >
          <template #bodyCell="{ column, record }">
            <template v-if="column.dataIndex === 'engine'">
              <span class="mono" :title="record.engine">{{ baseName(record.engine) }}</span>
            </template>
            <template v-else-if="column.dataIndex === 'classes'">
              <span class="mono" :title="record.classes">{{ baseName(record.classes) }}</span>
            </template>
            <template v-else-if="column.dataIndex === 'tag'">
              <Tag color="green">{{ record.tag || record.name || '--' }}</Tag>
            </template>
            <template v-else-if="column.dataIndex === 'threshold'">
              {{ record.conf ?? '--' }} / {{ record.nms ?? '--' }}
            </template>
          </template>
        </Table>
      </div>
    </template>
  </BasicDrawer>
</template>

<script lang="ts" setup>
  import { computed, ref } from 'vue';
  import { Button, Empty, Table, Tag } from 'ant-design-vue';
  import { BasicDrawer, useDrawerInner } from '@/components/Drawer';

  defineOptions({ name: 'PipelineDetailDrawer' });

  const emit = defineEmits(['register', 'close']);

  const serviceName = ref<string>('');
  const serverIp = ref<string>('');
  const status = ref<string>('');
  const spec = ref<any>(null);
  // 单路管线的 engine_spec 不含 input/push_url，实际值在服务记录的同名列上
  const inputSource = ref<string>('');
  const pushUrl = ref<string>('');
  const showSecret = ref(false);

  const modelColumns = [
    { title: '模型名', dataIndex: 'name', width: 130 },
    { title: '告警标签', dataIndex: 'tag', width: 150 },
    { title: '引擎文件', dataIndex: 'engine' },
    { title: '类别文件', dataIndex: 'classes', width: 170 },
    { title: 'conf / nms', dataIndex: 'threshold', width: 110 },
  ];

  const hasSpec = computed(() => !!spec.value);

  const statusText = computed(() => {
    const map: Record<string, string> = {
      running: '运行中',
      stopped: '已停止',
      starting: '启动中',
      error: '异常',
      offline: '离线',
    };
    return map[status.value] || status.value || '--';
  });

  // engine_spec 支持两种形态：多路 {streams:[...]} 与单路 {models:[...]}
  const streams = computed(() => {
    const value = spec.value;
    if (!value) {
      return [];
    }
    if (Array.isArray(value.streams) && value.streams.length) {
      return value.streams.map((item: any, index: number) => ({
        ...item,
        key: `${item.name || 'stream'}-${index}`,
        models: Array.isArray(item.models) ? item.models : [],
      }));
    }
    return [
      {
        key: 'single',
        name: '单路',
        input: value.input || inputSource.value,
        push_url: value.push_url || pushUrl.value,
        width: value.width,
        height: value.height,
        fps: value.fps,
        infer_every: value.infer_every,
        models: Array.isArray(value.models) ? value.models : [],
      },
    ];
  });

  // 唯一模型：按引擎文件去重，与卡片上的「管线模型 X 个」口径一致
  const uniqueModels = computed(() => {
    const map = new Map<string, any>();
    streams.value.forEach((stream: any) => {
      (stream.models || []).forEach((model: any) => {
        const key = modelKey(model);
        if (!map.has(key)) {
          map.set(key, model);
        }
      });
    });
    return Array.from(map.values());
  });

  function modelKey(model: any) {
    return String(model?.engine || model?.name || '');
  }

  function baseName(path?: string) {
    if (!path) {
      return '--';
    }
    const parts = String(path).split('/');
    return parts[parts.length - 1] || path;
  }

  // 默认脱敏 RTSP 账号密码，点击「显示明文地址」后原文展示
  function maskUrl(url?: string) {
    if (!url) {
      return '--';
    }
    if (showSecret.value) {
      return url;
    }
    return String(url).replace(/(\/\/[^:/@]+):([^@]+)@/, '$1:***@');
  }

  function toggleSecret() {
    showSecret.value = !showSecret.value;
  }

  function handleClose() {
    emit('close');
  }

  const [register] = useDrawerInner((data: any) => {
    const record = data?.service || {};
    serviceName.value = record.service_name || '';
    serverIp.value = record.server_ip || '';
    status.value = record.status || '';
    inputSource.value = record.input_source || '';
    pushUrl.value = record.push_url || '';
    showSecret.value = false;
    let parsed: any = record.engine_spec;
    if (typeof parsed === 'string') {
      try {
        parsed = JSON.parse(parsed);
      } catch (e) {
        parsed = null;
      }
    }
    spec.value = parsed && typeof parsed === 'object' ? parsed : null;
  });
</script>

<style lang="less" scoped>
  .empty-tip {
    padding: 48px 0;
    text-align: center;
  }

  .summary {
    display: flex;
    flex-wrap: wrap;
    gap: 8px 24px;
    padding: 12px 16px;
    background: #f8fafc;
    border-radius: 8px;

    .summary-item {
      display: flex;
      align-items: center;
      gap: 6px;
      font-size: 13px;

      &--action {
        margin-left: auto;
      }
    }

    .label {
      color: #94a3b8;
    }

    .value {
      color: #1e293b;

      &.highlight {
        color: #1677ff;
        font-weight: 600;
      }
    }
  }

  .unique-models {
    margin: 12px 0 4px;
    font-size: 13px;

    .label {
      color: #94a3b8;
      margin-right: 6px;
    }
  }

  .stream-block {
    margin-top: 16px;
    padding: 12px 16px;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
  }

  .stream-title {
    display: flex;
    align-items: baseline;
    gap: 12px;
    margin-bottom: 8px;

    .stream-name {
      font-size: 14px;
      font-weight: 600;
      color: #0f172a;
    }

    .stream-meta {
      font-size: 12px;
      color: #64748b;
    }
  }

  .stream-url {
    margin-bottom: 10px;
    font-size: 12px;

    .url-line {
      display: flex;
      gap: 6px;
      line-height: 20px;
    }

    .label {
      color: #94a3b8;
      flex: 0 0 auto;
    }
  }

  .mono {
    font-family: Menlo, Consolas, monospace;
    color: #334155;
    word-break: break-all;
  }
</style>