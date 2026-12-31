<template>
  <BasicModal
    v-bind="$attrs"
    @register="register"
    title="模型部署"
    @cancel="handleCancel"
    :width="formState.engine_mode === 'pipeline' ? 920 : 650"
    @ok="handleSubmit"
    :canFullscreen="false"
    :confirmLoading="deploying"
    :okButtonProps="{ disabled: !isFormValid }"
  >
    <div class="deploy-confirm-modal" :class="{ 'is-view': isView }">
      <div v-if="isView" class="view-banner">
        <span>只读查看：以下为该服务当前的实际部署配置，不可编辑</span>
        <a-button type="primary" ghost size="small" @click="handleCopyAsNew">复制为新建</a-button>
      </div>
      <a-form :model="formState" :label-col="{ span: 5 }" :wrapper-col="{ span: 19 }" class="deploy-form">
        <a-form-item label="模型列表" :required="true" class="form-item-input">
          <a-select
            v-model:value="formState.model_id"
            placeholder="模型列表"
            :options="modelOptions"
            show-search
            :filter-option="filterOption"
            allow-clear
            :disabled="isView"
            @change="handleModelChange"
          />
        </a-form-item>
        <a-form-item v-if="selectedModel" label="模型格式" class="form-item-input">
          <div class="deploy-format">
            <a-tag v-for="item in selectedModelFormats" :key="item.key" color="blue">
              {{ item.label }}
            </a-tag>
            <span v-if="selectedModelFormats.length === 0" class="format-path">无权重文件</span>
            <span class="format-path" :title="selectedDeployPath">
              部署权重：{{ selectedDeployPath || '无可用权重（仅编译后制品）' }}
            </span>
          </div>
          <div v-if="selectedModelNotDeployable" class="format-warn">
            该模型只登记了 .rknn / .bmodel / .om 制品，不能作为通用推理服务部署；请在目标设备的管线里直接引用这些制品。
          </div>
        </a-form-item>
        <a-form-item label="服务名" class="form-item-input">
          <template #extra>
            <span class="port-tip">留空自动生成 model_{模型id}_{格式}_{版本}；同名部署会合并成一张卡片</span>
          </template>
          <a-input
            v-model:value="formState.service_name"
            placeholder="如 hk138_111_pipeline（可留空）"
            allow-clear
            :disabled="isView"
          />
        </a-form-item>
        <a-form-item label="部署模式" class="form-item-input">
          <a-radio-group v-model:value="formState.engine_mode" :disabled="isView" @change="handleModeChange">
            <a-radio-button value="service">通用推理服务</a-radio-button>
            <a-radio-button value="pipeline">视频分析管线</a-radio-button>
          </a-radio-group>
        </a-form-item>
        <a-form-item label="部署目标" class="form-item-input">
          <a-select
            v-model:value="formState.deploy_target"
            :options="deployTargetOptions"
            :disabled="isView"
            @change="handleDeployTargetChange"
          />
        </a-form-item>
        <a-form-item
          v-if="formState.deploy_target === 'auto'"
          label="优先 GPU"
          class="form-item-input"
        >
          <a-switch v-model:checked="formState.prefer_gpu" :disabled="isView" checked-children="是" un-checked-children="否" />
          <span class="port-tip" style="margin-left: 8px">自动调度时优先选择 GPU 节点</span>
        </a-form-item>
        <a-form-item
          v-if="formState.deploy_target === 'node'"
          label="目标节点"
          :required="true"
          class="form-item-input"
        >
          <a-select
            v-model:value="formState.target_node_id"
            placeholder="选择在线计算节点"
            :options="nodeOptions"
            show-search
            :filter-option="filterOption"
            allow-clear
            :disabled="isView"
          />
        </a-form-item>
        <a-form-item
          v-if="formState.deploy_target === 'node'"
          label="盒子环境预检"
          class="form-item-input"
        >
          <div class="preflight-head">
            <a-button
              size="small"
              :loading="preflight.loading"
              :disabled="!formState.target_node_id || isView"
              @click="runPreflight"
            >
              盒子环境预检
            </a-button>
            <span class="port-tip">检测 trtexec 是否在 PATH（JetPack 自带）、显存是否够、磁盘缓存目录可写</span>
          </div>
          <div v-if="preflight.error" class="preflight-error">{{ preflight.error }}</div>
          <div v-else-if="preflight.checked" class="preflight-panel">
            <div class="preflight-summary" :class="preflight.ok ? 'is-ok' : 'is-bad'">
              <span>{{ preflight.ok ? '预检通过' : '预检未通过' }}</span>
              <span v-if="preflight.socModel"> · {{ preflight.socModel }}</span>
              <span v-if="preflight.jetpack"> · JetPack {{ preflight.jetpack }}</span>
              <span v-if="preflight.trt_version"> · TensorRT {{ preflight.trt_version }}</span>
              <span v-if="preflight.cuda_version"> · CUDA {{ preflight.cuda_version }}</span>
              <span v-if="preflight.gpu_arch"> · {{ preflight.gpu_arch }}</span>
            </div>
            <div
              v-for="item in preflight.checks"
              :key="item.key"
              class="preflight-check"
              :class="item.ok ? 'is-ok' : 'is-bad'"
            >
              <span class="check-label">{{ item.label }}</span>
              <span class="check-detail">{{ item.detail }}</span>
              <span v-if="!item.ok && item.hint" class="check-hint">{{ item.hint }}</span>
            </div>
          </div>
          <a-alert
            v-if="engineMatch.checked"
            class="engine-match-alert"
            :type="engineMatch.type"
            show-icon
            :message="engineMatch.title"
            :description="engineMatch.description"
          />
        </a-form-item>
        <a-form-item label="端口" :required="true" class="form-item-input">
          <template #extra>
            <span class="port-tip">端口占用时自动寻找未占用端口</span>
          </template>
          <a-input-number
            v-model:value="formState.start_port"
            placeholder="请输入端口"
            :min="8000"
            :max="65535"
            :disabled="isView"
          />
        </a-form-item>

        <template v-if="formState.engine_mode === 'pipeline'">
          <a-divider orientation="left">管线配置</a-divider>
          <a-form-item label="管线模板" class="form-item-input">
            <a-select v-model:value="pipelineProfileKey" :disabled="isView" @change="handleProfileChange">
              <a-select-option v-for="opt in profileOptions" :key="opt.value" :value="opt.value">
                {{ opt.label }}
              </a-select-option>
            </a-select>
            <div class="mode-tip">
              单摄机型选「单路」，双摄机型选「双路」；已加载 {{ pipelineProfiles.length }} 个模板，选中后自动带出各路参数，仍可手工微调
            </div>
          </a-form-item>
          <a-form-item label="管线形态" class="form-item-input">
            <a-radio-group v-model:value="pipeline.mode" :disabled="isView" @change="handlePipelineModeChange">
              <a-radio-button value="single">单路</a-radio-button>
              <a-radio-button value="multi">多路（单进程共享引擎）</a-radio-button>
            </a-radio-group>
            <div class="mode-tip">
              多路模式下多路流由同一个进程承载，共享同一份 CUDA 上下文与引擎实例，
              第二路只增加解码缓冲开销；同名同参数的模型只加载一次。
            </div>
            <div class="mode-tip warn">
              管线模式仅支持 TensorRT 格式（.engine / .plan）模型；ONNX 等其它格式请选择「通用推理服务」。
            </div>
          </a-form-item>

          <a-form-item label="模型目录" class="form-item-input">
            <a-auto-complete
              v-model:value="pipeline.modelDir"
              :options="modelDirOptions"
              placeholder="/opt/easyaiot/GPU-PIPELINE/models"
              :disabled="isView"
            />
            <div class="mode-tip">
              {{ assetsTip }}（该目录仅用于扫描已有文件，不参与引擎路径拼接）
              <a-button
                v-if="!isView && formState.target_node_id"
                type="link"
                size="small"
                :loading="assets.loading"
                @click="refreshNodeAssets"
              >
                重新检测
              </a-button>
            </div>
          </a-form-item>

          <a-form-item v-if="pipelineAssetIssues.length > 0" label=" " class="form-item-input">
            <a-alert
              type="warning"
              show-icon
              message="节点上未发现以下文件，提交会被拦下"
              :description="`${pipelineAssetIssueText}。若文件在 MinIO 上，请改用 http(s) 或 /api/v1/buckets/... 形式引用。`"
            />
          </a-form-item>

          <a-form-item label="推流基地址" class="form-item-input">
            <a-input v-model:value="pipeline.pushBase" placeholder="rtmp://192.168.0.240:1935/ai" allow-clear :disabled="isView" />
            <div class="mode-tip">各路推流地址按「基地址/流名称」生成，例如 …/ai/cam1、…/ai/usb</div>
          </a-form-item>

          <div v-for="(stream, index) in pipeline.streams" :key="index" class="stream-card">
            <div class="stream-head">
              <span class="stream-title">第 {{ index + 1 }} 路</span>
              <a-button
                v-if="!isView && pipeline.mode === 'multi' && pipeline.streams.length > 1"
                type="link"
                danger
                size="small"
                @click="removeStream(index)"
              >
                删除该路
              </a-button>
            </div>

            <a-row :gutter="12">
              <a-col v-if="pipeline.mode === 'multi'" :span="12">
                <a-form-item label="流名称" :label-col="{ span: 8 }" :wrapper-col="{ span: 16 }">
                  <a-input v-model:value="stream.name" :placeholder="`如 hk${index + 1}`" :disabled="isView" />
                </a-form-item>
              </a-col>
              <a-col :span="pipeline.mode === 'multi' ? 12 : 24">
                <a-form-item label="视频源" :label-col="{ span: pipeline.mode === 'multi' ? 8 : 4 }" :wrapper-col="{ span: pipeline.mode === 'multi' ? 16 : 20 }">
                  <a-input v-model:value="stream.input" placeholder="rtsp://… 或 /dev/video0" :disabled="isView" />
                </a-form-item>
              </a-col>
            </a-row>

            <a-row :gutter="12">
              <a-col :span="5">
                <a-form-item label="宽" :label-col="{ span: 8 }" :wrapper-col="{ span: 16 }">
                  <a-input-number v-model:value="stream.width" :min="64" :step="16" style="width: 100%" :disabled="isView" />
                </a-form-item>
              </a-col>
              <a-col :span="5">
                <a-form-item label="高" :label-col="{ span: 8 }" :wrapper-col="{ span: 16 }">
                  <a-input-number v-model:value="stream.height" :min="64" :step="16" style="width: 100%" :disabled="isView" />
                </a-form-item>
              </a-col>
              <a-col :span="4">
                <a-form-item label="帧率" :label-col="{ span: 10 }" :wrapper-col="{ span: 14 }">
                  <a-input-number v-model:value="stream.fps" :min="1" :max="60" style="width: 100%" :disabled="isView" />
                </a-form-item>
              </a-col>
              <a-col :span="5">
                <a-form-item label="推理间隔" :label-col="{ span: 12 }" :wrapper-col="{ span: 12 }">
                  <a-input-number v-model:value="stream.inferEvery" :min="1" :max="30" style="width: 100%" :disabled="isView" />
                </a-form-item>
              </a-col>
            </a-row>

            <a-form-item label="推流地址" :label-col="{ span: 4 }" :wrapper-col="{ span: 20 }">
              <a-input v-model:value="stream.pushUrl" placeholder="rtmp://中心服务器/live/xxx，留空则不推流" :disabled="isView" />
            </a-form-item>

            <a-form-item
              v-if="isDeviceInput(stream.input)"
              label="USB 曝光"
              :label-col="{ span: 4 }"
              :wrapper-col="{ span: 20 }"
            >
              <a-input
                v-model:value="stream.v4l2Ctrl"
                placeholder="exposure_auto=1,exposure_absolute=150,gain=60（USB 摄像头建议填写，避免自动曝光压帧率）"
                :disabled="isView"
              />
            </a-form-item>

            <div class="model-block">
              <div class="model-head">
                <span class="model-title">选择算法（勾选后自动带出引擎、类别文件与阈值）</span>
              </div>
              <a-checkbox-group
                :value="stream.presetKeys"
                class="preset-group"
                :disabled="isView"
                @change="(keys) => handlePresetsChange(stream, keys as string[])"
              >
                <a-checkbox v-for="preset in MODEL_PRESETS" :key="preset.key" :value="preset.key"
                  :disabled="presetStatus[preset.key]?.ok === false"
                  :title="presetStatus[preset.key]?.tip">
                  {{ preset.label }}
                  <span v-if="presetStatus[preset.key]?.ok === false" class="preset-missing">（节点缺文件）</span>
                </a-checkbox>
              </a-checkbox-group>

              <a-collapse ghost class="advanced-collapse" v-model:activeKey="activeKeys">
                <a-collapse-panel key="advanced" header="高级：手工调整模型参数">
                  <div v-for="(model, mIndex) in stream.models" :key="mIndex" class="model-row">
                    <a-input
                      v-model:value="model.engine"
                      class="model-engine"
                      placeholder="引擎：绝对路径，或相对 GPU-PIPELINE 的路径（如 models/xxx-fp16.engine）"
                      :disabled="isView"
                    />
                    <a-input
                      v-model:value="model.classes"
                      class="model-classes"
                      placeholder="类别：绝对路径，或相对 GPU-PIPELINE 的路径（如 models/onnx/xxx.names）"
                      :disabled="isView"
                    />
                    <a-input-number v-model:value="model.conf" :min="0.01" :max="0.99" :step="0.01" class="model-num" placeholder="conf" :disabled="isView" />
                    <a-input-number v-model:value="model.nms" :min="0.01" :max="0.99" :step="0.01" class="model-num" placeholder="nms" :disabled="isView" />
                    <a-input v-model:value="model.tag" class="model-tag" placeholder="标签" :disabled="isView" />
                    <a-button
                      v-if="!isView"
                      type="link"
                      danger
                      size="small"
                      :disabled="stream.models.length <= 1"
                      @click="removeModel(index, mIndex)"
                    >
                      删除
                    </a-button>
                  </div>
                  <a-button v-if="!isView" type="link" size="small" @click="addModel(index)">+ 添加自定义模型</a-button>
                </a-collapse-panel>
              </a-collapse>
            </div>
          </div>

          <a-button
            v-if="!isView && pipeline.mode === 'multi'"
            type="dashed"
            block
            style="margin-top: 8px"
            @click="addStream"
          >
            + 添加一路
          </a-button>
          <div class="mode-tip" style="margin-top: 8px">
            「模型目录」只用于扫描节点已有文件；引擎/类别按节点侧路径解析——绝对路径直接使用，相对路径以 GPU-PIPELINE
            根目录为基准（填 models/xxx.engine 即 /opt/easyaiot/GPU-PIPELINE/models/xxx.engine，不会重复拼 models）。
            引擎与 TensorRT 版本、GPU 架构强绑定，需在目标节点本机构建。
          </div>
        </template>
      </a-form>
    </div>
  </BasicModal>
</template>

<script lang="ts" setup>
import { computed, reactive, ref, watch, onMounted } from 'vue';
import { BasicModal, useModalInner } from '@/components/Modal';
import {
  Form,
  FormItem,
  Select,
  InputNumber,
  Switch,
  Input,
  Radio,
  Button,
  Divider,
  Row,
  Col,
  Checkbox,
  Collapse,
  AutoComplete,
  Alert,
  Tag,
} from 'ant-design-vue';
import { useMessage } from '@/hooks/web/useMessage';
import {
  deployModel,
  getModelPage,
  getNodeAssets,
  getPipelineProfiles,
  getBoxPreflight,
  matchEngineArtifact,
} from '@/api/device/model';
import { getNodePage } from '@/api/device/node';
import { nodeHasAnyFunction } from '@/views/node/utils/constants';
import { resolveModelFormats } from '@/views/train/utils/modelFormatUtils';

const AForm = Form;
const AFormItem = FormItem;
const ASelect = Select;
const ASelectOption = Select.Option;
const AInputNumber = InputNumber;
const ASwitch = Switch;
const AInput = Input;
const ARadioGroup = Radio.Group;
const ARadioButton = Radio.Button;
const AButton = Button;
const ADivider = Divider;
const ARow = Row;
const ACol = Col;
const ACheckboxGroup = Checkbox.Group;
const ACheckbox = Checkbox;
const ACollapse = Collapse;
const ACollapsePanel = Collapse.Panel;
const AAutoComplete = AutoComplete;
const AAlert = Alert;
const ATag = Tag;

// 常用算法模板：勾选后自动带出引擎、类别文件与阈值（路径按"模型目录"拼接）
interface ModelPreset {
  key: string;
  label: string;
  engine: string;
  classes: string;
  conf: number;
  nms: number;
  tag: string;
}

const MODEL_PRESETS: ModelPreset[] = [
  { key: 'person', label: '人', engine: 'yolov11n-fp16.engine', classes: 'coco.names', conf: 0.35, nms: 0.45, tag: 'person' },
  { key: 'fire', label: '火焰（火+烟）', engine: 'fire-fp16.engine', classes: 'onnx/fire.names', conf: 0.35, nms: 0.45, tag: 'fire,smoke' },
  { key: 'face', label: '人脸检测', engine: 'face-fp16.engine', classes: 'onnx/face.names', conf: 0.45, nms: 0.45, tag: 'face' },
  { key: 'plate', label: '车牌', engine: 'plate-fp16.engine', classes: 'onnx/plate.names', conf: 0.35, nms: 0.45, tag: 'plate' },
  { key: 'fall', label: '跌倒', engine: 'fall-fp16.engine', classes: 'onnx/fall.names', conf: 0.4, nms: 0.45, tag: 'fall' },
  { key: 'helmet', label: '安全帽', engine: 'helmet-fp16.engine', classes: 'onnx/helmet.names', conf: 0.35, nms: 0.45, tag: 'helmet' },
  { key: 'vest', label: '反光衣', engine: 'vest-fp16.engine', classes: 'onnx/vest.names', conf: 0.35, nms: 0.45, tag: 'vest' },
  { key: 'mask', label: '口罩', engine: 'mask-fp16.engine', classes: 'onnx/mask.names', conf: 0.35, nms: 0.45, tag: 'mask' },
  { key: 'sleep', label: '睡岗', engine: 'sleep-fp16.engine', classes: 'onnx/sleep.names', conf: 0.35, nms: 0.45, tag: 'sleep' },
  { key: 'smoking', label: '吸烟', engine: 'smoking-fp16.engine', classes: 'onnx/smoking.names', conf: 0.35, nms: 0.45, tag: 'smoking' },
  { key: 'phone', label: '打电话', engine: 'phone-fp16.engine', classes: 'onnx/phone.names', conf: 0.35, nms: 0.45, tag: 'phone' },
  { key: 'ponding', label: '道路积水', engine: 'ponding-fp16.engine', classes: 'onnx/ponding.names', conf: 0.35, nms: 0.45, tag: 'ponding' },
  { key: 'overflow', label: '垃圾桶满溢', engine: 'overflow-fp16.engine', classes: 'onnx/overflow.names', conf: 0.35, nms: 0.45, tag: 'overflow' },
  { key: 'vehicle', label: '车辆', engine: 'vehicle-fp16.engine', classes: 'onnx/vehicle.names', conf: 0.35, nms: 0.45, tag: 'vehicle' },
];

const DEFAULT_MODEL_DIR = '/opt/easyaiot/GPU-PIPELINE/models';

const { createMessage } = useMessage();

// 查看态：只读展示已有服务的实际部署配置，可一键复制为新建
const isView = ref(false);
// 高级参数折叠面板：查看态默认展开，便于对照
const activeKeys = ref<string[]>([]);

interface ModelRow {
  engine: string;
  classes: string;
  conf: number;
  nms: number;
  tag: string;
}

interface StreamRow {
  name: string;
  input: string;
  width: number;
  height: number;
  fps: number;
  inferEvery: number;
  pushUrl: string;
  v4l2Ctrl: string;
  models: ModelRow[];
  presetKeys: string[];
  pushSuffix?: string;
}

const modelOptions = ref<Array<{ label: string; value: number }>>([]);
// 模型原始记录：用于在弹窗里显示「这个模型是什么格式、会部署哪份权重」
const modelRecords = ref<Record<number, any>>({});
const nodeOptions = ref<Array<{ label: string; value: number }>>([]);

// 当前选中模型：格式标签 + 实际会被部署的权重路径
const selectedModel = computed(() =>
  formState.model_id ? modelRecords.value[formState.model_id] || null : null,
);
const selectedModelFormats = computed(() =>
  selectedModel.value ? resolveModelFormats(selectedModel.value) : [],
);
// 与后端 deploy_service.deploy_model 的取值顺序保持一致
const selectedDeployPath = computed(() => {
  const model = selectedModel.value;
  if (!model) return '';
  return (
    model.model_path
    || model.onnx_model_path
    || model.torchscript_model_path
    || model.tensorrt_model_path
    || model.openvino_model_path
    || ''
  );
});
// 只登记了 rknn/bmodel/om 的模型无法作为推理服务部署，提前提示而不是等到后端报错
const selectedModelNotDeployable = computed(
  () => !!selectedModel.value && !selectedDeployPath.value && selectedModelFormats.value.length > 0,
);
// 实际部署的是不是 TensorRT 引擎（口径与后端 _infer_model_format 一致：含 onnx 的路径优先判 onnx）
const selectedDeployIsEngine = computed(() => {
  const path = String(selectedDeployPath.value || '').toLowerCase();
  if (!path || path.includes('onnx')) return false;
  return path.includes('tensorrt') || /\.(engine|plan)$/.test(path);
});

const deployTargetOptions = [
  { label: '本机部署', value: 'local' },
  { label: '自动调度节点', value: 'auto' },
  { label: '指定节点', value: 'node' },
];

const formState = reactive({
  model_id: null as number | null,
  service_name: '' as string,
  start_port: 9999 as number,
  deploy_target: 'local' as string,
  prefer_gpu: true,
  target_node_id: null as number | null,
  engine_mode: 'service' as 'service' | 'pipeline',
});

const pipeline = reactive({
  mode: 'single' as 'single' | 'multi',
  modelDir: DEFAULT_MODEL_DIR,
  pushBase: '',
  streams: [] as StreamRow[],
});

// ============ 节点资产自动发现：选中目标节点后读取节点上的 .engine / .names ============
interface NodeAssetDir {
  path: string;
  engines: string[];
  names: string[];
}

const assets = reactive({
  loading: false,
  available: false,
  reason: '',
  root: '',
  byDir: {} as Record<string, NodeAssetDir>,
});

function normalizeDir(dir: string) {
  return (dir || DEFAULT_MODEL_DIR).trim().replace(/\/+$/, '');
}

const modelDirOptions = computed(() => Object.keys(assets.byDir).map((dir) => ({
  value: dir,
  label: `${dir}（${assets.byDir[dir].engines.length} 个引擎）`,
})));

const assetsTip = computed(() => {
  if (!formState.target_node_id) {
    return '节点上存放 .engine 与 .names 的目录；选择目标节点后自动读取该节点已有文件';
  }
  if (assets.loading) {
    return '正在读取节点资产…';
  }
  if (!assets.available) {
    return `未连上节点资产服务（${assets.reason || '不可用'}），可手工填写目录`;
  }
  const dirCount = Object.keys(assets.byDir).length;
  const engineCount = Object.values(assets.byDir)
    .reduce((sum, item) => sum + item.engines.length, 0);
  return `已发现 ${dirCount} 个模型目录 / ${engineCount} 个引擎；算法勾选项按节点实际文件启用`;
});

const presetStatus = computed<Record<string, { ok: boolean; tip: string }>>(() => {
  const dir = normalizeDir(pipeline.modelDir);
  const entry = assets.byDir[dir];
  const result: Record<string, { ok: boolean; tip: string }> = {};
  MODEL_PRESETS.forEach((preset) => {
    if (!assets.available) {
      // 未拿到节点清单时保持原行为：全部可选
      result[preset.key] = { ok: true, tip: `${dir}/${preset.engine}` };
      return;
    }
    if (!entry) {
      result[preset.key] = { ok: false, tip: `节点目录 ${dir} 下未发现引擎文件` };
      return;
    }
    const missing: string[] = [];
    if (!entry.engines.includes(preset.engine)) {
      missing.push(preset.engine);
    }
    if (!entry.names.includes(preset.classes)) {
      missing.push(preset.classes);
    }
    result[preset.key] = missing.length
      ? { ok: false, tip: `节点缺少：${missing.join(' / ')}` }
      : { ok: true, tip: `${dir}/${preset.engine}` };
  });
  return result;
});

// ============ 提交前节点资产存在性校验（仅管线模式 + 指定节点） ============
// 远端引用（http(s) / MinIO 对象地址）由后端下载解析，不做本地存在性校验
function isRemoteAssetRef(ref: string): boolean {
  const value = (ref || '').trim();
  if (!value) return false;
  return (
    /^https?:\/\//i.test(value)
    || value.startsWith('//')
    || value.startsWith('/api/v1/buckets/')
    || value.includes('?prefix=')
  );
}

function assetBasename(ref: string): string {
  const value = (ref || '').trim().replace(/[?#].*$/, '');
  const parts = value.split('/');
  return parts[parts.length - 1] || '';
}

interface MissingAssetIssue {
  stream: string;
  kind: 'engine' | 'classes';
  ref: string;
}

/** 节点已扫描到的引擎/类别文件名（跨目录取并集，兼容相对路径写法） */
function collectNodeAssetNames() {
  const engines = new Set<string>();
  const names = new Set<string>();
  Object.values(assets.byDir).forEach((entry) => {
    entry.engines.forEach((item) => engines.add(item));
    entry.names.forEach((item) => names.add(assetBasename(item)));
  });
  return { engines, names };
}

// 提交前要拦下的缺失文件：节点上确实没有，且后端也不会去 MinIO 拉
const pipelineAssetIssues = computed<MissingAssetIssue[]>(() => {
  if (formState.engine_mode !== 'pipeline' || formState.deploy_target !== 'node') return [];
  if (!assets.available) return [];
  const { engines, names } = collectNodeAssetNames();
  const issues: MissingAssetIssue[] = [];
  pipeline.streams.forEach((stream, index) => {
    const streamName = stream.name || `第${index + 1}路`;
    stream.models.forEach((model) => {
      const engineRef = (model.engine || '').trim();
      if (engineRef && !isRemoteAssetRef(engineRef)) {
        const base = assetBasename(engineRef);
        if (base && !engines.has(base)) {
          issues.push({ stream: streamName, kind: 'engine', ref: engineRef });
        }
      }
      const classesRef = (model.classes || '').trim();
      if (classesRef && !isRemoteAssetRef(classesRef)) {
        const base = assetBasename(classesRef);
        if (base && !names.has(base)) {
          issues.push({ stream: streamName, kind: 'classes', ref: classesRef });
        }
      }
    });
  });
  return issues;
});

const pipelineAssetIssueText = computed(() =>
  pipelineAssetIssues.value
    .map((item) => `${item.stream} · ${item.kind === 'engine' ? '引擎' : '类别文件'} ${item.ref}`)
    .join('；'),
);

function resetAssets(reason = '') {
  assets.loading = false;
  assets.available = false;
  assets.reason = reason;
  assets.root = '';
  assets.byDir = {};
}

function pickModelDir(dirs: string[]) {
  if (!dirs.length || dirs.includes(normalizeDir(pipeline.modelDir))) {
    return;
  }
  const preferred = dirs.find((dir) => assets.byDir[dir].engines.includes('yolov11n-fp16.engine'))
    || [...dirs].sort((a, b) => assets.byDir[b].engines.length - assets.byDir[a].engines.length)[0];
  pipeline.modelDir = preferred;
}

async function loadNodeAssets(nodeId: number | null) {
  if (!nodeId) {
    resetAssets();
    return;
  }
  assets.loading = true;
  try {
    const raw: any = (await getNodeAssets(nodeId)) || {};
    // defHttp 默认已解包到 data；此处兼容直接返回整个响应体的情况
    const data: any = (raw.dirs || raw.available !== undefined) ? raw : (raw.data || {});
    const dirs: any[] = Array.isArray(data.dirs) ? data.dirs : [];
    if (!data.available || !dirs.length) {
      resetAssets(data.reason || '节点上未发现 .engine 文件');
      return;
    }
    const byDir: Record<string, NodeAssetDir> = {};
    dirs.forEach((item: any) => {
      if (item?.path) {
        byDir[item.path] = { path: item.path, engines: item.engines || [], names: item.names || [] };
      }
    });
    assets.available = true;
    assets.reason = '';
    assets.root = data.root || '';
    assets.byDir = byDir;
    pickModelDir(Object.keys(byDir));
  } catch (error: any) {
    resetAssets(error?.message || '读取节点资产失败');
  } finally {
    assets.loading = false;
  }
}

// ============ 盒子环境预检：trtexec / 显存 / 缓存目录 ============
const preflight = reactive({
  loading: false,
  checked: false,
  ok: false,
  soc: '',
  socModel: '',
  jetpack: '',
  trt_version: '',
  cuda_version: '',
  gpu_arch: '',
  cache_dir: '',
  checks: [] as Array<{ key: string; label: string; detail: string; ok: boolean; hint?: string }>,
  error: '',
});

// ============ engine 制品命中校验：六项元数据任一不匹配即未命中 ============
const engineMatch = reactive({
  checked: false,
  // hit=命中 mismatch=明确不匹配 none=该模型还没登记制品
  state: 'none' as 'hit' | 'mismatch' | 'none',
  type: 'success' as 'success' | 'warning' | 'error',
  title: '',
  description: '',
});

function resetPreflight() {
  preflight.loading = false;
  preflight.checked = false;
  preflight.ok = false;
  preflight.soc = '';
  preflight.socModel = '';
  preflight.jetpack = '';
  preflight.trt_version = '';
  preflight.cuda_version = '';
  preflight.gpu_arch = '';
  preflight.cache_dir = '';
  preflight.checks = [];
  preflight.error = '';
  engineMatch.checked = false;
  engineMatch.state = 'none';
  engineMatch.type = 'success';
  engineMatch.title = '';
  engineMatch.description = '';
}

/** 从已选引擎文件名推断精度（fp16 / int8 / fp32） */
function detectPrecision(): string {
  const engines = formState.engine_mode === 'pipeline'
    ? pipeline.streams.flatMap((stream) => stream.models.map((model) => model.engine || ''))
    : [];
  const joined = engines.join(' ').toLowerCase();
  if (joined.includes('int8')) return 'INT8';
  if (joined.includes('fp32')) return 'FP32';
  if (joined.includes('fp16')) return 'FP16';
  return '';
}

/** 设备侧元数据：预检拿到的版本/架构 + 部署意图里的精度 */
function buildEngineRequirement(): Record<string, string> {
  const requirement: Record<string, string> = {};
  if (preflight.trt_version) requirement.trt_version = preflight.trt_version;
  if (preflight.cuda_version) requirement.cuda_version = preflight.cuda_version;
  if (preflight.gpu_arch) requirement.gpu_arch = preflight.gpu_arch;
  // jetpack/soc 不参与六项硬命中，但同一模型有多个 JetPack 制品时用于挑对“这一台”的引擎文件
  if (preflight.jetpack) requirement.jetpack = preflight.jetpack;
  if (preflight.soc) requirement.soc = preflight.soc;
  const precision = detectPrecision();
  if (precision) requirement.precision = precision;
  return requirement;
}

const engineMatchDisabled = computed(
  () => selectedDeployIsEngine.value
    && formState.deploy_target !== 'local'
    && (engineMatch.state === 'mismatch' || engineMatch.state === 'none'),
);

async function refreshEngineMatch() {
  engineMatch.checked = false;
  engineMatch.state = 'none';
  engineMatch.type = 'success';
  engineMatch.title = '';
  engineMatch.description = '';
  if (!preflight.checked || !formState.model_id) {
    return;
  }
  // 只有实际部署 TensorRT 引擎时才做制品命中校验（其余格式没有 engine 制品）
  if (!selectedDeployIsEngine.value) {
    return;
  }
  const requirement = buildEngineRequirement();
  if (!Object.keys(requirement).length) {
    return;
  }
  try {
    const raw: any = (await matchEngineArtifact(formState.model_id, requirement)) || {};
    const data: any = raw.hit !== undefined ? raw : (raw.data || {});
    engineMatch.checked = true;
    const candidates: any[] = Array.isArray(data.candidates) ? data.candidates : [];
    const rows: any[] = Array.isArray(data.mismatches) ? data.mismatches : [];
    if (data.hit) {
      engineMatch.state = 'hit';
      engineMatch.type = 'success';
      engineMatch.title = 'TensorRT engine 制品命中';
      const missing: any[] = Array.isArray(data.unverified) ? data.unverified : [];
      const suffix = missing.length
        ? `（未参与校验：${missing.map((item) => item.label).join('、')}）`
        : '';
      engineMatch.description = `已命中制品 ${data.artifact?.object_key || ''}${suffix}`;
    } else if (rows.length > 0) {
      engineMatch.state = 'mismatch';
      engineMatch.type = 'error';
      engineMatch.title = 'TensorRT engine 制品未命中';
      engineMatch.description = rows
        .map((item) => `${item.label}：制品 ${item.expected} / 设备 ${item.actual}`)
        .join('；');
    } else {
      // 该模型还没登记制品，无法判定命中：提示补齐元数据，但不阻塞部署
      engineMatch.state = 'none';
      engineMatch.type = 'warning';
      engineMatch.title = '该模型尚未登记 TensorRT engine 制品';
      engineMatch.description =
        data.reason || '请在目标盒子上构建 engine 后上报六项元数据（TRT/CUDA/架构/精度/输入形状/ONNX 哈希）';
    }
    if (candidates.length === 0 && engineMatch.state === 'none') {
      engineMatch.description = `${engineMatch.description}；当前可用制品 0 份`;
    }
  } catch (error: any) {
    console.warn('engine 制品命中校验失败', error);
  }
}

async function runPreflight() {
  const nodeId = formState.target_node_id;
  if (!nodeId) {
    createMessage.warning('请先选择目标节点');
    return;
  }
  preflight.loading = true;
  preflight.error = '';
  preflight.checked = false;
  try {
    const raw: any = (await getBoxPreflight(nodeId)) || {};
    const data: any = raw.available !== undefined ? raw : (raw.data || {});
    if (!data.available) {
      preflight.error = `未连上节点资产服务（${data.reason || '不可用'}）：请先在盒子上部署 SENTINEL assets 服务（9170 端口）`;
      return;
    }
    preflight.checked = true;
    preflight.ok = !!data.ok;
    preflight.soc = data.soc || '';
    preflight.socModel = data.soc_model || data.soc || '';
    preflight.jetpack = data.jetpack || '';
    preflight.trt_version = data.trt_version || '';
    preflight.cuda_version = data.cuda_version || '';
    preflight.gpu_arch = data.gpu_arch || '';
    preflight.cache_dir = data.cache_dir || '';
    preflight.checks = Array.isArray(data.checks) ? data.checks : [];
    await refreshEngineMatch();
  } catch (error: any) {
    preflight.error = error?.message || '盒子环境预检失败';
  } finally {
    preflight.loading = false;
  }
}

function refreshNodeAssets() {
  loadNodeAssets(formState.target_node_id ?? null);
}

// 切换目标节点后自动读取该节点资产
watch(() => formState.target_node_id, (nodeId) => {
  // 换了节点，之前的预检结论与制品命中结论都失效
  resetPreflight();
  if (formState.deploy_target !== 'node' || !nodeId) {
    resetAssets();
    return;
  }
  loadNodeAssets(nodeId);
});

function presetToModel(preset: ModelPreset, modelDir: string): ModelRow {
  const dir = (modelDir || DEFAULT_MODEL_DIR).replace(/\/+$/, '');
  return {
    engine: `${dir}/${preset.engine}`,
    classes: `${dir}/${preset.classes}`,
    conf: preset.conf,
    nms: preset.nms,
    tag: preset.tag,
  };
}

function handlePresetsChange(stream: StreamRow, keys: string[]) {
  const selected = MODEL_PRESETS.filter((preset) => keys.includes(preset.key));
  const isPresetRow = (model: ModelRow) => MODEL_PRESETS.some(
    (preset) => model.engine.endsWith(`/${preset.engine}`) || model.engine.endsWith(preset.engine),
  );
  // 移除未勾选模板对应的行，保留手工填写且非空的行
  const manualRows = stream.models.filter(
    (model) => model.engine.trim() && !isPresetRow(model),
  );
  const presetRows = selected.map((preset) => presetToModel(preset, pipeline.modelDir));
  stream.models = [...presetRows, ...manualRows];
  stream.presetKeys = keys;
  if (!stream.models.length) {
    stream.models = [createModelRow()];
  }
}

// 模型目录变化时，重新按新目录生成模板行
watch(() => pipeline.modelDir, () => {
  pipeline.streams.forEach((stream) => {
    if (stream.presetKeys?.length) {
      handlePresetsChange(stream, [...stream.presetKeys]);
    }
  });
});

// 节点资产变化后，剔除节点上已不存在的模板勾选
watch(presetStatus, (status) => {
  pipeline.streams.forEach((stream) => {
    const keys = stream.presetKeys || [];
    const keep = keys.filter((key) => status[key]?.ok !== false);
    if (keep.length !== keys.length) {
      handlePresetsChange(stream, keep);
    }
  });
});

// ============ 管线模板：单路 / 双路由后端 AI/config/pipeline_profiles.json 定义 ============
const pipelineProfiles = ref<any[]>([]);
const pipelineProfileKey = ref<string>('custom');
let pipelinePushBaseDefault = '';

const profileOptions = computed(() => [
  { label: '自定义', value: 'custom' },
  ...pipelineProfiles.value.map((item: any) => ({ label: item.name, value: item.key })),
]);

function buildPushUrl(suffix: string) {
  const base = (pipeline.pushBase || '').trim().replace(/\/+$/, '');
  return base && suffix ? `${base}/${suffix}` : '';
}

function applyPushBase() {
  pipeline.streams.forEach((stream) => {
    if (stream.pushSuffix) {
      stream.pushUrl = buildPushUrl(stream.pushSuffix);
    }
  });
}

function streamFromProfile(item: any, modelKeys: string[]): StreamRow {
  const stream = createStream(0);
  stream.name = item.name || stream.name;
  stream.input = item.input || '';
  stream.width = Number(item.width) || 704;
  stream.height = Number(item.height) || 576;
  stream.fps = Number(item.fps) || 25;
  stream.inferEvery = Number(item.inferEvery) || 2;
  stream.v4l2Ctrl = item.v4l2Ctrl || '';
  stream.pushSuffix = item.pushSuffix || stream.name;
  stream.pushUrl = buildPushUrl(stream.pushSuffix);
  handlePresetsChange(stream, [...modelKeys]);
  return stream;
}

function handleProfileChange(key: string) {
  if (key === 'custom') {
    return;
  }
  const profile = pipelineProfiles.value.find((item: any) => item.key === key);
  if (!profile) {
    return;
  }
  pipeline.mode = profile.mode === 'multi' ? 'multi' : 'single';
  if (!pipeline.pushBase) {
    pipeline.pushBase = pipelinePushBaseDefault;
  }
  const modelKeys: string[] = Array.isArray(profile.modelKeys) ? profile.modelKeys : [];
  pipeline.streams = (profile.streams || [])
    .map((item: any) => streamFromProfile(item, modelKeys));
  if (!pipeline.streams.length) {
    pipeline.streams = [createStream(0)];
  }
}

async function loadPipelineProfiles() {
  try {
    const res: any = await getPipelineProfiles();
    const payload: any = res?.profiles ? res : (res?.data || {});
    pipelineProfiles.value = Array.isArray(payload.profiles) ? payload.profiles : [];
    pipelinePushBaseDefault = payload.pushBaseDefault || '';
    if (!pipeline.pushBase) {
      pipeline.pushBase = pipelinePushBaseDefault;
    }
  } catch (error) {
    console.error('获取管线模板失败:', error);
    pipelineProfiles.value = [];
  }
}

// 改了推流基地址，按「基地址/流名称」刷新各路推流地址
watch(() => pipeline.pushBase, () => {
  applyPushBase();
});

function createModelRow(): ModelRow {
  return { engine: '', classes: '', conf: 0.35, nms: 0.45, tag: '' };
}

function createStream(index: number): StreamRow {
  return {
    name: `stream${index + 1}`,
    input: '',
    width: 704,
    height: 576,
    fps: 25,
    inferEvery: 2,
    pushUrl: '',
    v4l2Ctrl: '',
    models: [createModelRow()],
    presetKeys: [],
    pushSuffix: '',
  };
}

// 从引擎绝对路径反推模型目录，查看态用于展示
function deriveModelDir(streams: StreamRow[]) {
  for (const stream of streams) {
    for (const model of stream.models) {
      const engine = (model.engine || '').trim();
      if (engine.includes('/')) {
        return engine.slice(0, engine.lastIndexOf('/'));
      }
    }
  }
  return DEFAULT_MODEL_DIR;
}

// 按引擎文件名反查命中的算法勾选项（查看态需要把已配置的模型打上勾）
function matchPresetKeys(models: ModelRow[]): string[] {
  const keys: string[] = [];
  models.forEach((model) => {
    const fileName = (model.engine || '').split('/').pop();
    if (!fileName) {
      return;
    }
    const preset = MODEL_PRESETS.find((item) => item.engine === fileName);
    if (preset && !keys.includes(preset.key)) {
      keys.push(preset.key);
    }
  });
  return keys;
}

// engine_spec 的一路数据 -> 表单行
function normalizeViewStream(item: any, index: number): StreamRow {
  const models = (Array.isArray(item?.models) ? item.models : []).map((model: any) => ({
    engine: String(model.engine || ''),
    classes: String(model.classes || ''),
    conf: Number(model.conf ?? 0.35),
    nms: Number(model.nms ?? 0.45),
    tag: String(model.tag || model.name || ''),
  }));
  return {
    name: String(item?.name || `stream${index + 1}`),
    input: String(item?.input || ''),
    width: Number(item?.width) || 704,
    height: Number(item?.height) || 576,
    fps: Number(item?.fps) || 25,
    inferEvery: Number(item?.infer_every ?? 2),
    pushUrl: String(item?.push_url || ''),
    v4l2Ctrl: String(item?.v4l2_ctrl || ''),
    models: models.length ? models : [createModelRow()],
    presetKeys: matchPresetKeys(models),
    pushSuffix: '',
  };
}

// 用服务记录回填表单（只读）
function applyViewRecord(record: any) {
  isView.value = true;
  formState.model_id = record?.model_id ?? null;
  formState.service_name = record?.service_name || '';
  formState.start_port = Number(record?.port) || 9999;
  formState.target_node_id = record?.node_id ?? null;
  // 查看态展示实际值：有 node_id 即指定节点，否则按本机/自动部署展示
  formState.deploy_target = record?.node_id ? 'node' : 'local';
  formState.engine_mode = record?.engine_mode === 'pipeline' ? 'pipeline' : 'service';

  let spec: any = record?.engine_spec;
  if (typeof spec === 'string') {
    try {
      spec = JSON.parse(spec);
    } catch (e) {
      spec = null;
    }
  }
  if (formState.engine_mode === 'pipeline' && spec) {
    const rawStreams = Array.isArray(spec.streams) && spec.streams.length ? spec.streams : [spec];
    pipeline.mode = rawStreams.length > 1 ? 'multi' : 'single';
    pipeline.streams = rawStreams.map((item: any, index: number) => normalizeViewStream(item, index));
    pipelineProfileKey.value = 'custom';
    // 记录里的 input_source / push_url 是实际生效值，优先展示
    if (record?.input_source) {
      pipeline.streams[0].input = String(record.input_source);
    }
    if (record?.push_url) {
      pipeline.streams[0].pushUrl = String(record.push_url);
    }
    pipeline.modelDir = deriveModelDir(pipeline.streams);
  }

  activeKeys.value = ['advanced'];
  setModalProps({
    title: `查看部署配置：${record?.service_name || ''}`,
    showOkBtn: false,
    showCancelBtn: true,
    cancelText: '关闭',
    width: formState.engine_mode === 'pipeline' ? 920 : 650,
  });
}

// 查看态 -> 新建：保留已回填的配置，仅恢复可编辑与提交按钮
function handleCopyAsNew() {
  isView.value = false;
  formState.service_name = `${formState.service_name || 'service'}_copy`;
  setModalProps({
    title: '模型部署（复制自已有服务）',
    showOkBtn: true,
    showCancelBtn: true,
    cancelText: '取消',
    okText: '确定',
  });
  createMessage.info('已带入原服务配置，确认后点击确定即可部署为新服务');
}

const state = reactive({
  deploying: false,
});

const deploying = computed(() => state.deploying);

function isDeviceInput(input: string) {
  return /^\/dev\/video/.test((input || '').trim());
}

const pipelineValid = computed(() => {
  if (formState.engine_mode !== 'pipeline') {
    return true;
  }
  if (!pipeline.streams.length) {
    return false;
  }
  return pipeline.streams.every((stream) => {
    if (!stream.input.trim() || !stream.name.trim()) {
      return false;
    }
    if (!stream.width || !stream.height || !stream.fps || !stream.inferEvery) {
      return false;
    }
    return stream.models.length > 0 && stream.models.every(
      (model) => model.engine.trim() && model.classes.trim() && model.tag.trim(),
    );
  });
});

// 验证表单是否有效
const isFormValid = computed(() => {
  const base = formState.model_id !== null
    && formState.start_port >= 8000
    && formState.start_port <= 65535;
  const target = formState.deploy_target === 'node'
    ? formState.target_node_id !== null
    : true;
  // 已确认制品未命中时禁止提交，避免白跑一次部署
  return base && target && pipelineValid.value && !engineMatchDisabled.value;
});

const loadModelOptions = async () => {
  try {
    const res = await getModelPage({ pageNo: 1, pageSize: 1000 });
    const models = res.data || [];
    const records: Record<number, any> = {};
    modelOptions.value = models.map((model) => {
      records[model.id] = model;
      const formats = resolveModelFormats(model);
      // 下拉直接带出主格式，避免用户选完不知道自己要部署的是 .pt 还是 .engine
      const formatText = formats.length ? ` · ${formats[0].label}` : ' · 无权重';
      return {
        label: `${model.name} (${model.version})${formatText}`,
        value: model.id,
      };
    });
    modelRecords.value = records;
  } catch (error) {
    console.error('获取模型列表失败:', error);
    modelOptions.value = [];
    modelRecords.value = {};
  }
};

const loadNodeOptions = async () => {
  try {
    const res = await getNodePage({ pageNo: 1, pageSize: 200, status: 'online' });
    const page = res?.data || res;
    const list = (page?.list || []).filter(
      (node: any) => nodeHasAnyFunction(node, ['infer', 'llm']),
    );
    nodeOptions.value = list.map((node: any) => ({
      label: `${node.name} (${node.host})`,
      value: node.id,
    }));
  } catch (error) {
    console.error('获取节点列表失败:', error);
    nodeOptions.value = [];
  }
};

onMounted(() => {
  loadModelOptions();
  loadNodeOptions();
  loadPipelineProfiles();
});

const [register, { closeModal, setModalProps }] = useModalInner(async (data: any) => {
  isView.value = false;
  activeKeys.value = [];
  setModalProps({
    title: '模型部署',
    showOkBtn: true,
    showCancelBtn: true,
    cancelText: '取消',
    okText: '确定',
  });
  formState.model_id = null;
  formState.service_name = '';
  formState.start_port = 9999;
  formState.deploy_target = 'local';
  formState.prefer_gpu = true;
  formState.target_node_id = null;
  formState.engine_mode = 'service';
  pipeline.mode = 'single';
  pipeline.modelDir = DEFAULT_MODEL_DIR;
  pipeline.pushBase = pipelinePushBaseDefault;
  pipelineProfileKey.value = 'custom';
  pipeline.streams = [createStream(0)];
  resetAssets();
  resetPreflight();
  state.deploying = false;
  setModalProps({ confirmLoading: false });
  await Promise.all([loadModelOptions(), loadNodeOptions()]);
  // 查看态：用服务记录回填并切换为只读
  if (data?.isView && data?.service) {
    applyViewRecord(data.service);
  }
});

function handleDeployTargetChange() {
  if (formState.deploy_target !== 'node') {
    formState.target_node_id = null;
  }
  resetPreflight();
}

function handleModeChange() {
  if (formState.engine_mode === 'pipeline' && !pipeline.streams.length) {
    pipeline.streams = [createStream(0)];
  }
}

function handlePipelineModeChange() {
  if (pipeline.mode === 'single' && pipeline.streams.length > 1) {
    pipeline.streams = [pipeline.streams[0]];
  }
}

function addStream() {
  pipeline.streams.push(createStream(pipeline.streams.length));
}

function removeStream(index: number) {
  pipeline.streams.splice(index, 1);
  if (!pipeline.streams.length) {
    pipeline.streams.push(createStream(0));
  }
}

function addModel(streamIndex: number) {
  pipeline.streams[streamIndex].models.push(createModelRow());
}

function removeModel(streamIndex: number, modelIndex: number) {
  const models = pipeline.streams[streamIndex].models;
  models.splice(modelIndex, 1);
  if (!models.length) {
    models.push(createModelRow());
  }
}

// 监听部署状态，更新弹框按钮的 loading 状态
watch(() => state.deploying, (loading) => {
  setModalProps({ confirmLoading: loading });
});

// 过滤选项
const filterOption = (input: string, option: any) => {
  return option?.label?.toLowerCase().indexOf(input.toLowerCase()) >= 0;
};

// 模型选择变化
const handleModelChange = () => {
  // 换模型后重新做 engine 制品命中校验
  refreshEngineMatch();
};

function handleCancel() {
  if (!state.deploying) {
    closeModal();
  }
}

function buildStreamPayload(stream: StreamRow) {
  const payload: Record<string, unknown> = {
    name: stream.name.trim(),
    input: stream.input.trim(),
    width: stream.width,
    height: stream.height,
    fps: stream.fps,
    infer_every: stream.inferEvery,
    push_url: stream.pushUrl.trim(),
    models: stream.models.map((model) => ({
      engine: model.engine.trim(),
      classes: model.classes.trim(),
      conf: Number(model.conf),
      nms: Number(model.nms),
      tag: model.tag.trim(),
    })),
  };
  if (stream.v4l2Ctrl.trim()) {
    payload.v4l2_ctrl = stream.v4l2Ctrl.trim();
  }
  return payload;
}

const emit = defineEmits(['success', 'register']);

const handleSubmit = async () => {
  if (isView.value) {
    return;
  }
  if (state.deploying) {
    return; // 如果正在部署，不允许重复点击
  }

  // 验证表单
  if (!isFormValid.value) {
    createMessage.warning('请填写必填字段');
    return; // 表单验证失败，不执行部署
  }
  if (engineMatchDisabled.value) {
    if (engineMatch.state === 'mismatch') {
      createMessage.error(`engine 制品未命中：${engineMatch.description}`);
    } else if (engineMatch.checked) {
      createMessage.error(
        `该模型尚未登记 TensorRT engine 制品，不允许部署：${engineMatch.description}`,
      );
    } else {
      createMessage.error(
        '部署 TensorRT 引擎前请先点击「盒子环境预检」，未命中已登记制品不允许部署',
      );
    }
    return;
  }
  // 节点资产存在性校验：节点上找不到、且不是远端引用时直接拦下，避免起服务后才失败
  if (pipelineAssetIssues.value.length > 0) {
    createMessage.error(
      `节点上未发现：${pipelineAssetIssueText.value}。请先把引擎/类别文件上传到节点模型目录，`
      + '或改用 http(s)、/api/v1/buckets/... 形式引用 MinIO 上的文件',
    );
    return;
  }

  try {
    state.deploying = true;
    const values: Record<string, unknown> = {
      model_id: formState.model_id,
      start_port: formState.start_port,
      auto_schedule: formState.deploy_target === 'auto',
    };
    // 自定义服务名（留空则由后端按 model_{模型id}_{格式}_{版本} 生成）
    const customServiceName = (formState.service_name || '').trim();
    if (customServiceName) {
      values.service_name = customServiceName;
    }
    if (formState.deploy_target === 'auto') {
      values.prefer_gpu = formState.prefer_gpu;
    }
    if (formState.deploy_target === 'node' && formState.target_node_id) {
      values.target_node_id = formState.target_node_id;
      // 携带预检采集到的设备侧元数据，后端据此校验 engine 制品命中
      const requirement = buildEngineRequirement();
      if (Object.keys(requirement).length > 0) {
        values.engine_requirement = requirement;
      }
    }

    if (formState.engine_mode === 'pipeline') {
      const first = pipeline.streams[0];
      values.engine_mode = 'pipeline';
      if (pipeline.mode === 'single') {
        // 单路沿用平台既有顶层契约（width/height/fps/infer_every/models）
        const streamPayload = buildStreamPayload(first);
        values.engine_spec = {
          width: streamPayload.width,
          height: streamPayload.height,
          fps: streamPayload.fps,
          infer_every: streamPayload.infer_every,
          models: streamPayload.models,
        };
      } else {
        values.engine_spec = {
          streams: pipeline.streams.map(buildStreamPayload),
        };
      }
      values.input_source = first.input.trim();
      values.push_url = first.pushUrl.trim();
    }

    const response = await deployModel(values);
    // 检查响应中是否有警告标记
    if (response && (response as any).warning) {
      // 显示警告信息（模型下载失败但服务记录已创建）
      const warningMsg = (response as any).msg || '模型文件下载失败，请检查模型文件路径和MinIO配置';
      createMessage.warning(warningMsg);
      closeModal();
      emit('success');
    } else {
      const msg = (response as any)?.msg;
      createMessage.success(msg || '部署成功');
      closeModal();
      emit('success');
    }
  } catch (error: any) {
    console.error('部署失败:', error);
    // 直接显示后端返回的错误信息
    const errorMsg = error.response?.data?.msg || error.message || '部署失败';
    createMessage.error(errorMsg);
  } finally {
    state.deploying = false;
  }
};
</script>

<style lang="less" scoped>
.deploy-format {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px 8px;
  margin-bottom: 4px;

  .format-path {
    font-size: 12px;
    color: rgba(0, 0, 0, 0.45);
    word-break: break-all;
  }
}

.format-warn {
  font-size: 12px;
  color: #b91c1c;
  line-height: 1.6;
}

.preflight-head {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.preflight-panel {
  margin-top: 8px;
  border: 1px solid #f0f0f0;
  border-radius: 6px;
  background: #fafafa;
  padding: 8px 10px;
}

.preflight-summary {
  font-size: 13px;
  font-weight: 500;
  margin-bottom: 6px;

  &.is-ok {
    color: #15803d;
  }

  &.is-bad {
    color: #b91c1c;
  }
}

.preflight-check {
  display: flex;
  flex-wrap: wrap;
  gap: 4px 10px;
  font-size: 12px;
  line-height: 1.6;
  padding: 2px 0;

  .check-label {
    min-width: 132px;
    color: rgba(0, 0, 0, 0.65);
  }

  .check-detail {
    color: rgba(0, 0, 0, 0.85);
    word-break: break-all;
  }

  .check-hint {
    color: #b91c1c;
  }

  &.is-bad .check-label::before {
    content: '✕ ';
    color: #b91c1c;
  }

  &.is-ok .check-label::before {
    content: '✓ ';
    color: #15803d;
  }
}

.preflight-error {
  margin-top: 6px;
  font-size: 12px;
  color: #b91c1c;
}

.engine-match-alert {
  margin-top: 8px;
}

.view-banner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 12px;
  padding: 8px 12px;
  background: #eff6ff;
  border: 1px solid #bfdbfe;
  border-radius: 6px;
  color: #1d4ed8;
  font-size: 13px;
}

.deploy-confirm-modal {
  padding: 8px 0;

  :deep(.ant-descriptions-item-label) {
    font-weight: 500;
    width: 120px;
  }

  .port-tip {
    color: #999;
    font-size: 12px;
  }

  .mode-tip {
    color: #999;
    font-size: 12px;
    line-height: 1.6;
    margin-top: 4px;

    &.warn {
      color: #d46b08;
    }
  }

  .deploy-form {
    max-width: 100%;
    margin: 0 auto;

    :deep(.ant-form-item-label) {
      text-align: center;
    }

    .form-item-input {
      :deep(.ant-select),
      :deep(.ant-input-number) {
        width: 100%;
      }
    }
  }

  .stream-card {
    border: 1px solid #f0f0f0;
    border-radius: 6px;
    padding: 12px;
    margin-bottom: 12px;
    background: #fafafa;

    .stream-head {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 8px;

      .stream-title {
        font-weight: 600;
      }
    }

    .model-block {
      margin-top: 4px;
      padding-top: 8px;
      border-top: 1px dashed #e8e8e8;

      .model-head {
        display: flex;
        justify-content: space-between;
        align-items: center;

        .model-title {
          color: #666;
          font-size: 12px;
        }
      }

      .preset-group {
        display: flex;
        flex-wrap: wrap;
        gap: 6px 14px;
        margin: 6px 0 2px;

        :deep(.ant-checkbox-wrapper) {
          margin-inline-start: 0;
          font-size: 13px;
        }
      }

      .preset-missing {
        color: #bfbfbf;
        font-size: 12px;
      }

      .advanced-collapse {
        margin-top: 4px;

        :deep(.ant-collapse-header) {
          padding: 4px 0 !important;
          color: #999;
          font-size: 12px;
        }

        :deep(.ant-collapse-content-box) {
          padding: 0 !important;
        }
      }

      .model-row {
        display: flex;
        gap: 6px;
        align-items: center;
        margin-top: 6px;

        .model-engine {
          flex: 3;
        }

        .model-classes {
          flex: 2;
        }

        .model-num {
          width: 80px;
        }

        .model-tag {
          width: 110px;
        }
      }
    }
  }
}
</style>