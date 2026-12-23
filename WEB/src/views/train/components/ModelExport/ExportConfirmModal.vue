<template>
  <BasicModal
    @register="register"
    title="导出模型"
    :width="660"
    :canFullscreen="false"
    :confirmLoading="submitting"
    :okButtonProps="{ disabled: !canSubmit }"
    @ok="handleConfirm"
  >
    <a-form layout="vertical">
      <a-form-item label="源模型" required>
        <a-select
          v-model:value="modelId"
          :options="modelOptions"
          placeholder="选择已登记的 PT 或 ONNX 模型"
          show-search
          option-filter-prop="label"
        />
      </a-form-item>
      <a-form-item label="导出目标" required>
        <a-select
          v-model:value="target"
          :options="options"
          :loading="loading"
          placeholder="选择芯片或通用格式"
        />
      </a-form-item>
      <a-alert v-if="message" :type="alertType" :message="message" show-icon class="mb-4" />
      <a-form-item v-if="capability?.requires_calibration" label="INT8 校准图片" required>
        <input type="file" accept="image/jpeg,image/png" multiple @change="selectCalibration" />
        <div class="mt-2 text-secondary">上传 1 至 100 张 JPEG 或 PNG 样本，总大小不超过 64 MB。</div>
        <div v-if="calibrationError" class="mt-2 text-red-500">{{ calibrationError }}</div>
      </a-form-item>
    </a-form>
  </BasicModal>
</template>

<script lang="ts" setup>
import { computed, ref, watch } from 'vue';
import { BasicModal, useModalInner } from '@/components/Modal';
import { getModelExportTarget, getModelExportTargets, type ModelExportTarget } from '@/api/device/model';
import { exportFormatLabel } from './formats';

const props = defineProps<{
  modelOptions: { label: string; value: number }[];
  submitting: boolean;
}>();
const emit = defineEmits<{
  (event: 'confirm', data: { modelId: number; target: string; calibration: File[] }): void;
}>();

const modelId = ref<number>();
const target = ref<string>();
const capabilities = ref<ModelExportTarget[]>([]);
const selected = ref<ModelExportTarget>();
const files = ref<File[]>([]);
const loading = ref(false);
const checking = ref(false);
const loadError = ref('');

const options = computed(() => capabilities.value.map((item) => ({
  label: exportFormatLabel(item.target),
  value: item.target,
})));
const capability = computed(() => selected.value || capabilities.value.find((item) => item.target === target.value));
const calibrationError = computed(() => {
  if (files.value.length > 100) return '最多上传 100 张图片';
  if (files.value.reduce((total, file) => total + file.size, 0) > 64 * 1024 * 1024) return '图片总大小超过 64 MB';
  return '';
});
const canSubmit = computed(() => Boolean(
  modelId.value && target.value && capability.value?.ready && !checking.value && !props.submitting &&
  (!capability.value.requires_calibration || (files.value.length && !calibrationError.value)),
));
const message = computed(() => {
  if (loadError.value) return loadError.value;
  if (checking.value) return '正在检测所选转换环境';
  const item = capability.value;
  if (!item) return '';
  if (item.ready === false) return item.message || '转换环境未就绪';
  if (item.ready) return [item.extension, item.precision, item.detail].filter(Boolean).join(' · ');
  return '';
});
const alertType = computed(() => loadError.value || capability.value?.ready === false ? 'warning' : 'info');

const [register] = useModalInner(async () => {
  modelId.value = undefined;
  target.value = undefined;
  selected.value = undefined;
  files.value = [];
  capabilities.value = [];
  loadError.value = '';
  loading.value = true;
  try {
    capabilities.value = await getModelExportTargets();
  } catch {
    loadError.value = '无法读取导出目标，请重新打开后重试';
  } finally {
    loading.value = false;
  }
});

watch(target, async (value, _previous, onCleanup) => {
  files.value = [];
  selected.value = undefined;
  checking.value = false;
  if (!value || value === 'onnx') return;
  let stale = false;
  onCleanup(() => { stale = true; });
  checking.value = true;
  try {
    const result = await getModelExportTarget(value);
    if (!stale) selected.value = result;
  } catch {
    const item = capabilities.value.find((candidate) => candidate.target === value);
    if (!stale && item) selected.value = { ...item, ready: false, message: '无法检测转换环境' };
  } finally {
    if (!stale) checking.value = false;
  }
});

function selectCalibration(event: Event) {
  files.value = Array.from((event.target as HTMLInputElement).files || []);
}

function handleConfirm() {
  if (canSubmit.value && modelId.value && target.value) {
    emit('confirm', { modelId: modelId.value, target: target.value, calibration: files.value });
  }
}
</script>
