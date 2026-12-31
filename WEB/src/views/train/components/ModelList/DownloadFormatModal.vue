<template>
  <BasicModal
    @register="register"
    title="下载模型"
    :width="560"
    :canFullscreen="false"
    okText="下载"
    @ok="handleOk"
    :okButtonProps="{ disabled: !formats.length }"
  >
    <div class="download-format-modal">
      <div class="model-line">
        模型：<b>{{ record?.name || '-' }}</b>
        <span v-if="record?.version" class="version">（v{{ record.version }}）</span>
      </div>
      <template v-if="formats.length">
        <div class="tip">该模型存在以下权重格式，请选择要下载的文件：</div>
        <a-radio-group v-model:value="selected" class="format-list">
          <a-radio v-for="item in formats" :key="item.key" :value="item.key" class="format-item">
            <span class="format-label">{{ item.label }}</span>
            <span class="format-ext">{{ item.ext }}</span>
          </a-radio>
        </a-radio-group>
      </template>
      <a-alert
        v-else
        type="warning"
        show-icon
        message="该模型没有可下载的权重文件"
        description="模型记录里没有登记任何权重路径（.pt / .onnx / .engine / .rknn / .bmodel / .om 等），请先上传权重重试。"
      />
    </div>
  </BasicModal>
</template>

<script lang="ts" setup>
import { ref } from 'vue';
import { BasicModal, useModalInner } from '@/components/Modal';
import { RadioGroup, Radio, Alert } from 'ant-design-vue';
import { resolveModelFormats, type ModelFormatKey, type ModelFormatOption } from '../../utils/modelFormatUtils';

const ARadioGroup = RadioGroup;
const ARadio = Radio;
const AAlert = Alert;

defineOptions({ name: 'DownloadFormatModal' });

const emit = defineEmits(['download']);

const record = ref<any>(null);
const formats = ref<ModelFormatOption[]>([]);
const selected = ref<ModelFormatKey | null>(null);

const [register, { closeModal }] = useModalInner((data) => {
  record.value = data?.record || null;
  formats.value = resolveModelFormats(record.value);
  selected.value = formats.value[0]?.key || null;
});

function handleOk() {
  if (!record.value || !selected.value) return;
  emit('download', { record: record.value, format: selected.value });
  closeModal();
}
</script>

<style lang="less" scoped>
.download-format-modal {
  padding: 4px 0;

  .model-line {
    font-size: 14px;
    margin-bottom: 12px;
    color: rgba(0, 0, 0, 0.85);

    .version {
      color: rgba(0, 0, 0, 0.45);
    }
  }

  .tip {
    font-size: 13px;
    color: rgba(0, 0, 0, 0.45);
    margin-bottom: 12px;
  }

  .format-list {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .format-item {
    display: flex;
    align-items: center;
    margin: 0;
    padding: 8px 12px;
    border: 1px solid rgba(0, 0, 0, 0.08);
    border-radius: 6px;

    :deep(.ant-radio-wrapper) {
      margin: 0;
    }
  }

  .format-label {
    font-weight: 500;
    margin-right: 8px;
  }

  .format-ext {
    color: rgba(0, 0, 0, 0.45);
    font-family: Menlo, Consolas, monospace;
  }
}
</style>