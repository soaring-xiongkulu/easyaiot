<template>
  <BasicModal
    v-model:open="modalOpen"
    title="图片分析"
    width="960px"
    :footer="null"
    destroy-on-close
    centered
  >
    <div class="snap-analysis">
      <div class="analysis-toolbar">
        <span class="file-name" :title="image?.filename">{{ image?.filename || '-' }}</span>
        <div class="toolbar-right">
          <Select
            v-model:value="selectedModelId"
            :options="modelOptions"
            :loading="modelsLoading"
            placeholder="选择模型（需有 PT/ONNX 等可本机推理权重）"
            class="service-select"
            show-search
            option-filter-prop="label"
          />
          <Button type="primary" :loading="analyzing" :disabled="!canAnalyze" @click="handleAnalyze">
            {{ result ? '重新分析' : '开始分析' }}
          </Button>
        </div>
      </div>

      <Spin :spinning="analyzing" tip="正在调用模型推理…">
        <div class="analysis-content">
          <div class="image-panel">
            <img v-if="previewUrl" :src="previewUrl" class="preview-img" alt="分析图片" />
            <Empty v-else description="暂无图片" />
            <div class="image-caption">{{ result ? '标注结果' : '原图' }}</div>
          </div>
          <div class="result-panel">
            <template v-if="result">
              <div class="result-summary">
                <Tag color="blue">检测数：{{ result.detection_count ?? detections.length }}</Tag>
                <Tag v-if="avgConfidence !== null" color="green">平均置信度：{{ avgConfidence }}%</Tag>
                <a v-if="jsonUrl" :href="jsonUrl" target="_blank" rel="noopener" class="json-link">
                  查看 JSON
                </a>
              </div>
              <div v-if="detections.length" class="detection-list">
                <div v-for="(det, index) in detections" :key="index" class="detection-item">
                  <span class="det-index">{{ index + 1 }}</span>
                  <span class="det-class" :title="detectionLabel(det)">{{ detectionLabel(det) }}</span>
                  <span class="det-confidence">{{ formatConfidence(det.confidence) }}</span>
                </div>
              </div>
              <Empty
                v-else
                :image="Empty.PRESENTED_IMAGE_SIMPLE"
                description="未检测到目标"
              />
            </template>
            <Empty
              v-else
              :image="Empty.PRESENTED_IMAGE_SIMPLE"
              :description="errorMsg || '选择模型后开始分析'"
            />
          </div>
        </div>
      </Spin>
    </div>
  </BasicModal>
</template>

<script lang="ts" setup>
import { computed, ref, watch } from 'vue';
import { Select, Spin, Tag, Empty } from 'ant-design-vue';
import { BasicModal } from '@/components/Modal';
import { Button } from '@/components/Button';
import { useMessage } from '@/hooks/web/useMessage';
import { getDeployServicePage, getModelPage, runClusterInference } from '@/api/device/model';
import type { SnapImage } from '@/api/device/snap';
import { resolveAlertImageDisplayUrl } from '@/utils/alertMinioImage';

defineOptions({ name: 'SnapImageAnalysisModal' });

interface ModelItem {
  id: number;
  name?: string;
  version?: string;
  model_path?: string;
  onnx_model_path?: string;
  torchscript_model_path?: string;
  openvino_model_path?: string;
}

interface ClusterInferenceResult {
  image_url?: string;
  result_url?: string;
  json_url?: string;
  detections?: Array<Record<string, any>>;
  detection_count?: number;
}

const props = defineProps<{
  open: boolean;
  image: SnapImage | null;
  imageUrl?: string;
}>();

const emit = defineEmits<{
  (e: 'update:open', value: boolean): void;
}>();

const { createMessage } = useMessage();

const modalOpen = computed({
  get: () => props.open,
  set: (value: boolean) => emit('update:open', value),
});

const models = ref<ModelItem[]>([]);
const modelsLoading = ref(false);
/** 已有 running 部署服务（Nacos 已注册）的模型 ID：集群推理必须命中服务实例 */
const runningModelIds = ref<Set<number>>(new Set());
const selectedModelId = ref<number | undefined>(undefined);
const analyzing = ref(false);
const result = ref<ClusterInferenceResult | null>(null);
const errorMsg = ref('');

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

const canAnalyze = computed(
  () => !!selectedModelId.value && !!props.image?.bucket_name && !analyzing.value,
);

const detections = computed<Array<Record<string, any>>>(() => {
  const list = result.value?.detections;
  return Array.isArray(list) ? list : [];
});

const avgConfidence = computed(() => {
  if (!detections.value.length) return null;
  const total = detections.value.reduce((sum, det) => sum + (Number(det.confidence) || 0), 0);
  return Math.round((total / detections.value.length) * 100);
});

const previewUrl = computed(() => {
  const resultUrl = result.value?.result_url;
  if (resultUrl) return resolveAlertImageDisplayUrl(resultUrl);
  return props.imageUrl ? resolveAlertImageDisplayUrl(props.imageUrl) : '';
});

const jsonUrl = computed(() => {
  const url = result.value?.json_url;
  return url ? resolveAlertImageDisplayUrl(url) : '';
});

function detectionLabel(det: Record<string, any>) {
  const name = det.class_name ?? det.label ?? det.name ?? det.category;
  if (name !== undefined && name !== null && name !== '') return String(name);
  const classId = det.class_id ?? det.cls;
  return classId !== undefined && classId !== null ? String(classId) : '未知类别';
}

function formatConfidence(value: unknown) {
  const num = Number(value);
  if (!Number.isFinite(num)) return '-';
  return `${(num * 100).toFixed(1)}%`;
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

async function handleAnalyze() {
  const image = props.image;
  const modelId = selectedModelId.value;
  if (!image || !modelId) {
    createMessage.warning('请选择可分析的模型');
    return;
  }
  if (!image.bucket_name) {
    errorMsg.value = '当前图片缺少存储桶信息，暂不支持分析';
    createMessage.warning(errorMsg.value);
    return;
  }
  if (!runningModelIds.value.has(modelId)) {
    errorMsg.value = '该模型还没有运行中的推理服务，请先在「模型部署」里部署该模型后再分析';
    createMessage.warning(errorMsg.value);
    return;
  }
  analyzing.value = true;
  errorMsg.value = '';
  try {
    const inputSource = `/api/v1/buckets/${image.bucket_name}/objects/download?prefix=${encodeURIComponent(
      image.object_name,
    )}`;
    const formData = new FormData();
    formData.append('inference_type', 'image');
    formData.append('input_source', inputSource);
    const response = await runClusterInference(modelId, formData);
    const payload = response?.data && typeof response.data === 'object' ? response.data : response;
    if (payload?.code !== 0) {
      throw new Error(payload?.msg || '分析失败');
    }
    result.value = (payload.data?.result || null) as ClusterInferenceResult | null;
    if (!result.value) throw new Error('推理结果为空');
  } catch (error: any) {
    console.error('图片分析失败', error);
    errorMsg.value = error?.response?.data?.msg || error?.message || '图片分析失败';
    createMessage.error(errorMsg.value);
  } finally {
    analyzing.value = false;
  }
}

watch(
  () => props.open,
  (visible) => {
    if (!visible) return;
    result.value = null;
    errorMsg.value = '';
    analyzing.value = false;
    loadModels();
  },
);
</script>

<style lang="less" scoped>
.snap-analysis {
  .analysis-toolbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    margin-bottom: 12px;

    .file-name {
      flex: 1;
      overflow: hidden;
      color: #333;
      font-weight: 500;
      text-overflow: ellipsis;
      white-space: nowrap;
    }

    .toolbar-right {
      display: flex;
      align-items: center;
      gap: 8px;

      .service-select {
        width: 260px;
      }
    }
  }

  .analysis-content {
    display: flex;
    gap: 16px;
    min-height: 360px;
  }

  .image-panel {
    position: relative;
    flex: 1 1 60%;
    display: flex;
    align-items: center;
    justify-content: center;
    min-height: 360px;
    padding: 8px;
    background: #fff;
    border: 1px solid #f0f0f0;
    border-radius: 6px;

    .preview-img {
      max-width: 100%;
      max-height: 460px;
      object-fit: contain;
      border-radius: 4px;
    }

    .image-caption {
      position: absolute;
      top: 8px;
      left: 8px;
      padding: 0 8px;
      color: #fff;
      font-size: 12px;
      line-height: 20px;
      background: rgb(0 0 0 / 45%);
      border-radius: 4px;
    }
  }

  .result-panel {
    flex: 0 0 300px;
    display: flex;
    flex-direction: column;
    gap: 8px;
    min-height: 360px;
    padding: 8px;
    border: 1px solid #f0f0f0;
    border-radius: 6px;

    .result-summary {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 8px;
      padding-bottom: 8px;
      border-bottom: 1px solid #f0f0f0;

      .json-link {
        margin-left: auto;
        font-size: 12px;
      }
    }

    .detection-list {
      flex: 1;
      max-height: 380px;
      overflow-y: auto;
    }

    .detection-item {
      display: flex;
      align-items: center;
      gap: 8px;
      padding: 6px 4px;
      border-bottom: 1px dashed #f0f0f0;

      .det-index {
        flex: 0 0 22px;
        color: rgba(0, 0, 0, 0.45);
        font-size: 12px;
        text-align: center;
      }

      .det-class {
        flex: 1;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }

      .det-confidence {
        color: #1677ff;
        font-size: 12px;
      }
    }
  }
}
</style>