<template>
  <BasicDrawer
    v-bind="$attrs"
    @register="register"
    :title="getTitle"
    width="1400"
    placement="right"
    :showFooter="true"
    :showCancelBtn="false"
    :showOkBtn="false"
    destroy-on-close
  >
    <template #footer>
      <div class="footer-buttons">
        <Button @click="handleCancel">{{ state.isView ? '关闭' : '取消' }}</Button>
        <Button v-if="!state.isView" type="primary" :loading="state.editLoading" @click="handleOk">
          保存
        </Button>
      </div>
    </template>

    <Spin :spinning="state.editLoading">
      <div class="model-drawer-content">
        <BasicForm @register="registerForm" />

        <Divider orientation="left">模型资源</Divider>
        <Form
          :label-col="{ style: { width: '150px' } }"
          :wrapper-col="{ span: 21 }"
          :disabled="state.isView"
          class="resource-form"
        >
          <FormItem label="模型图片" required>
            <Upload
              name="file"
              :action="state.imageUploadUrl"
              :headers="headers"
              :show-upload-list="false"
              accept=".jpg,.jpeg,.png"
              :disabled="state.isView"
              @change="handleImageUpload"
            >
              <Button type="primary" :disabled="state.isView">
                {{ state.isView ? '已上传' : '上传模型图片' }}
              </Button>
            </Upload>
            <div v-if="modelRef.imageUrl" class="preview-wrap">
              <img :src="resolveModelImageDisplayUrl(modelRef.imageUrl)" alt="模型图片" class="preview-image" />
            </div>
          </FormItem>

          <FormItem label="模型文件">
            <Upload
              name="file"
              :action="state.modelUploadUrl"
              :headers="headers"
              :show-upload-list="false"
              accept=".pt,.onnx,.rknn,.bmodel,.om,.bin,.engine,.plan"
              :disabled="state.isView"
              @change="handleFileUpload"
            >
              <Button type="primary" :disabled="state.isView">
                {{ state.isView ? '已上传' : '上传模型文件' }}
              </Button>
            </Upload>
            <div v-if="modelRef.filePath" class="form-extra" :title="fileName">
              已上传：{{ fileName }}
            </div>
            <div class="form-hint">支持 .pt、.onnx、.rknn、.bmodel、.om、.bin、.engine 和 .plan。请按执行节点的芯片选择编译权重；地瓜 RDK X5 请选择 .bin 并填写或导入类别文件。</div>
          </FormItem>

          <FormItem label="检测类别">
            <div class="class-tags-panel">
              <div v-if="state.classNames.length > 0" class="class-tag-list">
                <Tag v-for="name in state.classNames" :key="name" color="blue">{{ name }}</Tag>
              </div>
              <div v-if="state.classNames.length > 0" class="form-hint">
                共 {{ state.classNames.length }} 个检测类别
              </div>
              <span v-else-if="!isCompiledChipModel" class="form-hint">
                上传 .pt / .onnx 权重后将自动识别检测类别
              </span>
              <Input.TextArea
                v-if="isCompiledChipModel"
                v-model:value="state.rknnClassNamesText"
                :rows="3"
                :disabled="state.isView"
                :placeholder="`${state.modelFormat === 'bmodel' ? 'BModel' : state.modelFormat === 'om' ? 'OM' : 'RKNN'} 为编译后模型，控制面无法自动读取类别；请每行填写一个类别`"
                @blur="syncRknnClassNames"
              />
              <Upload
                v-if="isCompiledChipModel && !state.isView"
                accept=".txt,.names"
                :show-upload-list="false"
                :before-upload="handleClassFileImport"
              >
                <Button size="small">导入类别文件</Button>
              </Upload>
            </div>
          </FormItem>
        </Form>

        <Divider orientation="left">
          TensorRT engine 制品{{ state.engineArtifacts.length ? `（${state.engineArtifacts.length}）` : '' }}
        </Divider>
        <div class="engine-artifact-list">
          <div v-for="item in state.engineArtifacts" :key="item.id" class="engine-artifact-card">
            <div class="engine-artifact-head">
              <span class="engine-artifact-key" :title="item.object_key">{{ item.object_key }}</span>
              <Tag color="blue">{{ item.source || 'box-build' }}</Tag>
            </div>
            <div class="engine-artifact-meta">
              <span v-for="field in state.engineFields" :key="field.key" class="engine-meta-item">
                {{ field.label }}：<b>{{ item[field.key] || '未登记' }}</b>
              </span>
            </div>
            <div class="engine-artifact-extra">
              <span v-if="item.soc">芯片：{{ item.soc }}</span>
              <span v-if="item.jetpack">JetPack：{{ item.jetpack }}</span>
              <span v-if="item.file_size">大小：{{ formatFileSize(item.file_size) }}</span>
              <span v-if="item.built_at">构建时间：{{ formatTime(item.built_at) }}</span>
            </div>
          </div>
          <div v-if="state.engineArtifacts.length === 0" class="form-hint">
            尚未登记 engine 制品：远程部署会被预检拦下（不回退 CPU 推理）。
          </div>
          <div class="form-hint">
            engine 与 TensorRT 版本 / CUDA 版本 / GPU 架构 / 精度 / 输入形状 / ONNX 哈希强绑定，任一不匹配即视为未命中，需在目标盒子上重新构建。
          </div>
          <template v-if="!state.isView && modelRef.id">
            <Space wrap>
              <Button type="primary" :disabled="!state.hasOnnx" @click="openBuildModal">
                在节点构建 engine
              </Button>
              <Button @click="openRegisterModal">登记已有 engine</Button>
              <Button v-if="state.lastBuildTask" type="link" @click="openBuildModal(true)">
                查看最近构建任务
              </Button>
            </Space>
            <div v-if="!state.hasOnnx" class="form-hint">
              该模型没有 ONNX 权重，无法在节点上构建 engine；请先上传 .onnx 文件，或用「登记已有 engine」手工登记。
            </div>
            <div v-else class="form-hint">
              构建流程：平台把该模型的 ONNX 下载地址下发给节点 → 节点 build_engine.sh 构建并自动上报六项元数据 → 平台按 md5 秒传登记制品。
            </div>
            <div v-if="state.lastBuildTask" class="form-hint">
              最近构建：#{{ state.lastBuildTask.id }} · {{ state.lastBuildTask.status }}
              · 节点 {{ state.lastBuildTask.node_host }}
              <span v-if="state.scriptVersionWarning"> · {{ state.scriptVersionWarning }}</span>
            </div>
          </template>
        </div>

        <Modal v-model:open="build.visible" title="在节点构建 TensorRT engine" :footer="null" width="780px" destroy-on-close>
          <div class="build-panel">
            <div class="build-row">
              <div class="build-field">
                <span class="build-label">目标节点</span>
                <Select
                  v-model:value="build.nodeId"
                  style="width: 100%"
                  placeholder="选择部署节点（需已安装 assets-agent）"
                  :options="build.nodeOptions"
                  :disabled="buildRunning"
                  show-search
                  option-filter-prop="label"
                />
              </div>
              <div class="build-field">
                <span class="build-label">构建精度</span>
                <Select v-model:value="build.precision" :options="precisionOptions" :disabled="buildRunning" />
              </div>
            </div>
            <div class="build-row">
              <div class="build-field">
                <span class="build-label">产物别名</span>
                <Input v-model:value="build.alias" :disabled="buildRunning" placeholder="如 fire（产物为 fire-fp16.engine）" />
              </div>
              <div class="build-field build-field-check">
                <Checkbox v-model:checked="build.publish" :disabled="buildRunning">
                  同时发布到节点 GPU-PIPELINE/models
                </Checkbox>
                <Checkbox v-model:checked="build.forceRebuild" :disabled="buildRunning">
                  FORCE_REBUILD（忽略已存在 engine）
                </Checkbox>
              </div>
            </div>
            <Alert v-if="build.scriptWarning" type="warning" show-icon :message="build.scriptWarning" />
            <div class="build-actions">
              <Button type="primary" :loading="build.submitting" :disabled="buildRunning" @click="startBuild">
                开始构建
              </Button>
              <Button @click="build.visible = false">关闭</Button>
            </div>
            <div v-if="build.task" class="build-status">
              <Tag :color="buildTagColor">{{ buildStatusText }}</Tag>
              <span v-if="build.task.engine_path" class="form-extra">{{ build.task.engine_path }}</span>
              <span v-if="build.task.scripts_version" class="form-extra">
                build_engine.sh：{{ build.task.scripts_version }}
              </span>
            </div>
            <div v-if="build.artifact" class="form-extra">
              已登记制品 #{{ build.artifact.id }} · {{ build.artifact.precision }} · JetPack
              {{ build.artifact.jetpack || '未登记' }} · md5 {{ build.artifact.md5 || '未登记' }}
            </div>
            <div v-if="build.task && build.task.status === 'failed' && build.task.error" class="build-error">
              {{ build.task.error }}
            </div>
            <pre v-if="build.log" class="build-log">{{ build.log }}</pre>
          </div>
        </Modal>

        <Modal v-model:open="reg.visible" title="登记已有 TensorRT engine 制品" :footer="null" width="720px" destroy-on-close>
          <Form layout="vertical">
            <FormItem label="engine 文件（.engine / .plan）" required>
              <Upload
                :file-list="reg.fileList"
                :max-count="1"
                accept=".engine,.plan"
                :before-upload="handleEngineFilePick"
                @remove="handleEngineFileRemove"
              >
                <Button>选择文件</Button>
              </Upload>
            </FormItem>
            <FormItem v-for="field in ENGINE_METADATA_FIELDS" :key="field.key" :label="field.label" required>
              <Select
                v-if="field.key === 'precision'"
                v-model:value="reg.form.precision"
                :options="precisionOptions"
              />
              <Input v-else v-model:value="reg.form[field.key]" :placeholder="metadataPlaceholder(field.key)" />
            </FormItem>
            <div class="build-row">
              <div class="build-field">
                <span class="build-label">芯片（可选）</span>
                <Input v-model:value="reg.form.soc" placeholder="orin / xavier / nano" />
              </div>
              <div class="build-field">
                <span class="build-label">JetPack（可选）</span>
                <Input v-model:value="reg.form.jetpack" placeholder="5.1.1 / 5.1.4" />
              </div>
            </div>
            <div class="form-hint">
              手工登记不会构建文件，只把文件与六项元数据写入制品库；六项必须与目标盒子实测一致，否则部署预检仍会判未命中。
            </div>
            <div class="build-actions">
              <Button type="primary" :loading="reg.submitting" @click="submitRegister">登记</Button>
              <Button @click="reg.visible = false">取消</Button>
            </div>
          </Form>
        </Modal>
      </div>
    </Spin>
  </BasicDrawer>
</template>

<script lang="ts" setup>
import { computed, reactive, ref } from 'vue';
import { BasicDrawer, useDrawerInner } from '@/components/Drawer';
import { BasicForm, useForm } from '@/components/Form';
import { Form, FormItem, Input, Spin, Upload, Divider, Tag, Modal, Select, Checkbox, Alert, Space } from 'ant-design-vue';
import { useMessage } from '@/hooks/web/useMessage';
import { useUserStoreWithOut } from '@/store/modules/user';
import { useGlobSetting } from '@/hooks/setting';
import {
  createModel,
  updateModel,
  getModelClasses,
  getEngineArtifacts,
  getEngineBuildTask,
  getEngineBuildTasks,
  buildEngineOnNode,
  uploadEngineArtifact,
  parseModelClassPayload,
} from '@/api/device/model';
import { getNodePage } from '@/api/device/node';
import { normalizeModelVersion } from '../../utils/modelVersionUtils';
import { resolveModelImageDisplayUrl } from '@/utils/alertMinioImage';
import { Button } from '@/components/Button';

defineOptions({ name: 'ModelDrawer' });

const { createMessage } = useMessage();

const userStore = useUserStoreWithOut();
const token = userStore.getAccessToken;
const headers = ref({ 'X-Authorization': `Bearer ${token}` });
const { uploadUrl } = useGlobSetting();

// engine 六项元数据字段（标签优先取后端返回，兜底用本地定义）
const ENGINE_METADATA_FIELDS = [
  { key: 'trt_version', label: 'TensorRT 版本' },
  { key: 'cuda_version', label: 'CUDA 版本' },
  { key: 'gpu_arch', label: 'GPU 架构' },
  { key: 'precision', label: '精度' },
  { key: 'input_shape', label: '输入形状' },
  { key: 'onnx_hash', label: 'ONNX 哈希' },
];

const state = reactive({
  modelUploadUrl: `${uploadUrl}/model/upload`,
  imageUploadUrl: `${uploadUrl}/model/image_upload`,
  isEdit: false,
  isView: false,
  editLoading: false,
  modelFormat: '',
  classNames: [] as string[],
  rknnClassNamesText: '',
  engineArtifacts: [] as any[],
  engineFields: [...ENGINE_METADATA_FIELDS] as Array<{ key: string; label: string }>,
  hasOnnx: false,
  lastBuildTask: null as any,
  scriptVersionWarning: '',
});

const precisionOptions = [
  { label: 'FP16', value: 'fp16' },
  { label: 'INT8', value: 'int8' },
  { label: 'FP32', value: 'fp32' },
];

// ============ 节点构建 engine（onnx → build_engine.sh → 自动登记制品） ============
const build = reactive({
  visible: false,
  submitting: false,
  nodeId: undefined as number | undefined,
  precision: 'fp16',
  alias: '',
  publish: true,
  forceRebuild: false,
  scriptWarning: '',
  task: null as any,
  artifact: null as any,
  log: '',
  cursor: 0,
  timer: 0 as any,
  nodeOptions: [] as Array<{ label: string; value: number }>,
});

const buildRunning = computed(() =>
  ['queued', 'downloading', 'building'].includes(String(build.task?.status || '')),
);

const buildStatusText = computed(() => {
  const status = String(build.task?.status || '');
  const map: Record<string, string> = {
    queued: '排队中',
    downloading: '下载 ONNX',
    building: '构建中',
    success: '构建成功',
    failed: '构建失败',
  };
  return map[status] || (status || '待开始');
});

const buildTagColor = computed(() => {
  const status = String(build.task?.status || '');
  if (status === 'success') return 'green';
  if (status === 'failed') return 'red';
  if (status) return 'blue';
  return 'default';
});

// ============ 手工登记已有 engine（上传 + 六项元数据） ============
const reg = reactive({
  visible: false,
  submitting: false,
  fileList: [] as any[],
  file: null as any,
  form: {
    trt_version: '',
    cuda_version: '',
    gpu_arch: '',
    precision: 'fp16',
    input_shape: '',
    onnx_hash: '',
    soc: '',
    jetpack: '',
  } as Record<string, any>,
});

function metadataPlaceholder(key: string): string {
  const map: Record<string, string> = {
    trt_version: '如 8.5.2（trtexec --version）',
    cuda_version: '如 11.4（nvcc --version）',
    gpu_arch: '如 sm_87',
    input_shape: '如 1x3x640x640',
    onnx_hash: '构建所用 ONNX 的 sha256',
  };
  return map[key] || '';
}

const modelRef = reactive({
  id: null as number | null,
  filePath: '',
  imageUrl: '',
});

const getTitle = computed(() => (state.isEdit ? '编辑模型' : state.isView ? '查看模型' : '新增模型'));

const fileName = computed(() => {
  const path = String(modelRef.filePath || '').trim();
  if (!path) return '';
  // 对象存储下载 URL 的真实文件名在 prefix 参数里，直接截路径只会得到 download
  const prefix = /[?&]prefix=([^&]+)/.exec(path)?.[1];
  let target = path.split(/[?#]/)[0];
  if (prefix) {
    try {
      target = decodeURIComponent(prefix);
    } catch {
      target = prefix;
    }
  }
  return target.replace(/\/+$/, '').split('/').pop() || path;
});
const isCompiledChipModel = computed(() => ['rknn', 'bmodel', 'om', 'bin', 'engine', 'plan'].includes(state.modelFormat));

const emits = defineEmits(['success', 'register']);

const [registerForm, { setFieldsValue, validate, resetFields, setProps }] = useForm({
  labelWidth: 150,
  baseColProps: { span: 24 },
  showActionButtonGroup: false,
  schemas: [
    {
      field: 'name',
      label: '模型名称',
      component: 'Input',
      required: true,
      componentProps: { placeholder: '请输入模型名称' },
    },
    {
      field: 'version',
      label: '模型版本',
      component: 'Input',
      required: true,
      defaultValue: '1.0.0',
      componentProps: { placeholder: '例如：1.0.0' },
    },
    {
      field: 'description',
      label: '模型描述',
      component: 'InputTextArea',
      componentProps: { placeholder: '请输入模型描述', rows: 4 },
    },
    {
      field: 'status',
      label: '状态',
      component: 'Select',
      required: true,
      helpMessage: '人工标记，不代表运行状态',
      componentProps: {
        placeholder: '请选择状态',
        options: [
          { value: 0, label: '未部署' },
          { value: 1, label: '已部署' },
          { value: 3, label: '已下线' },
        ],
      },
    },
  ],
});

const [register, { closeDrawer }] = useDrawerInner((data) => {
  const { isEdit, isView, record } = data || {};
  state.isEdit = !!isEdit;
  state.isView = !!isView;

  setProps({ disabled: state.isView });

  if (state.isEdit || state.isView) {
    modelEdit(record);
  } else {
    resetFormState();
  }
});

function resetFormState() {
  resetFields();
  modelRef.id = null;
  modelRef.filePath = '';
  modelRef.imageUrl = '';
  state.modelFormat = '';
  state.classNames = [];
  state.rknnClassNamesText = '';
  state.engineArtifacts = [];
  state.engineFields = [...ENGINE_METADATA_FIELDS];
  state.hasOnnx = false;
  state.lastBuildTask = null;
  state.scriptVersionWarning = '';
  build.visible = false;
  build.submitting = false;
  build.task = null;
  build.artifact = null;
  build.log = '';
  build.cursor = 0;
  build.scriptWarning = '';
  stopBuildPolling();
}

function formatFileSize(size: number): string {
  const bytes = Number(size) || 0;
  if (bytes <= 0) return '-';
  if (bytes >= 1024 * 1024 * 1024) return `${(bytes / 1024 / 1024 / 1024).toFixed(2)} GB`;
  if (bytes >= 1024 * 1024) return `${(bytes / 1024 / 1024).toFixed(1)} MB`;
  if (bytes >= 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${bytes} B`;
}

function formatTime(value: string): string {
  if (!value) return '-';
  return String(value).replace('T', ' ').slice(0, 19);
}

/** 读取模型登记的 engine 制品元数据（查看页只读展示） */
async function loadEngineArtifacts(modelId: number | null) {
  state.engineArtifacts = [];
  state.engineFields = [...ENGINE_METADATA_FIELDS];
  if (!modelId) return;
  try {
    const resp: any = await getEngineArtifacts(modelId);
    const payload = resp?.data ?? resp ?? {};
    const items = Array.isArray(payload.items) ? payload.items : [];
    state.engineArtifacts = items;
    if (Array.isArray(payload.fields) && payload.fields.length > 0) {
      state.engineFields = payload.fields.map((key: string) => ({
        key,
        label: payload.labels?.[key] || key,
      }));
    }
  } catch (error) {
    console.warn('加载 engine 制品元数据失败', error);
  }
}

/** 该模型是否具备 ONNX 权重（节点构建 engine 的输入） */
function hasOnnxWeight(record: any): boolean {
  const candidates = [
    record?.onnx_model_path,
    record?.onnxModelPath,
    record?.model_path,
    record?.filePath,
  ];
  return candidates.some((path) => String(path || '').toLowerCase().includes('.onnx'));
}

/** 读取历史构建任务：刷新页面后仍能找回进度，并做脚本版本巡检提示 */
async function loadBuildTasks(modelId: number | null) {
  state.lastBuildTask = null;
  state.scriptVersionWarning = '';
  if (!modelId) return;
  try {
    const resp: any = await getEngineBuildTasks(modelId);
    const payload = resp?.data ?? resp ?? {};
    const items = Array.isArray(payload.items) ? payload.items : [];
    state.lastBuildTask = items[0] || null;
    const expected = String(payload.scripts_version_expected || '').trim();
    const actual = String(items[0]?.scripts_version || '').trim();
    if (expected && actual && expected !== actual) {
      state.scriptVersionWarning = `节点脚本版本 ${actual} 与平台期望 ${expected} 不一致`;
    }
  } catch (error) {
    console.warn('加载节点构建任务失败', error);
  }
}

async function loadNodeOptions() {
  try {
    const res: any = await getNodePage({ pageNo: 1, pageSize: 200, status: 'online' });
    const page = res?.data || res || {};
    const list = Array.isArray(page.list) ? page.list : [];
    build.nodeOptions = list
      .filter((node: any) => node?.id && node?.host)
      .map((node: any) => ({ label: `${node.name || node.host}（${node.host}）`, value: node.id }));
  } catch (error) {
    console.warn('获取节点列表失败', error);
    build.nodeOptions = [];
  }
}

function stopBuildPolling() {
  if (build.timer) {
    clearInterval(build.timer);
    build.timer = 0;
  }
}

function openBuildModal(reuseTask = false) {
  if (!modelRef.id) {
    createMessage.warning('请先保存模型，再在节点上构建 engine');
    return;
  }
  if (!reuseTask) {
    build.task = null;
    build.artifact = null;
    build.log = '';
    build.cursor = 0;
  }
  build.alias = build.alias || `model-${modelRef.id}`;
  build.scriptWarning = state.scriptVersionWarning;
  build.visible = true;
  if (!build.nodeOptions.length) {
    loadNodeOptions();
  }
  if (reuseTask && state.lastBuildTask) {
    // 追看历史任务：从 0 游标重新拉一遍日志
    build.log = '';
    build.cursor = 0;
    build.task = state.lastBuildTask;
    pollBuildTask();
  }
}

async function startBuild() {
  if (!modelRef.id) return;
  if (!build.nodeId) {
    createMessage.warning('请选择目标节点');
    return;
  }
  build.submitting = true;
  try {
    const resp: any = await buildEngineOnNode(modelRef.id, {
      node_id: build.nodeId,
      precision: build.precision,
      alias: build.alias.trim(),
      publish: build.publish,
      force_rebuild: build.forceRebuild,
    });
    const payload = resp?.data ?? resp ?? {};
    build.task = payload.task || null;
    build.scriptWarning = payload.script_warning || '';
    build.log = '';
    build.cursor = 0;
    createMessage.success('已提交构建任务，正在节点上执行');
    pollBuildTask();
    if (!build.timer) {
      build.timer = setInterval(pollBuildTask, 3000);
    }
  } catch (error: any) {
    createMessage.error(error?.message || '提交构建任务失败');
  } finally {
    build.submitting = false;
  }
}

async function pollBuildTask() {
  if (!modelRef.id || !build.task?.id) return;
  try {
    const resp: any = await getEngineBuildTask(modelRef.id, build.task.id, build.cursor || 0);
    const payload = resp?.data ?? resp ?? {};
    build.task = payload.task || build.task;
    build.cursor = payload.cursor ?? build.cursor;
    if (payload.log) {
      build.log += payload.log;
      if (build.log.length > 60000) {
        build.log = build.log.slice(-60000);
      }
    }
    if (payload.artifact) {
      build.artifact = payload.artifact;
    }
    if (build.task.status === 'success') {
      stopBuildPolling();
      state.lastBuildTask = build.task;
      await loadEngineArtifacts(modelRef.id);
      if (payload.artifact) {
        const missing = Array.isArray(payload.artifact_missing_fields) ? payload.artifact_missing_fields : [];
        createMessage.success(
          missing.length
            ? `构建成功并登记制品 #${payload.artifact.id}，但缺少元数据：${missing.join('、')}`
            : `构建成功，已登记制品 #${payload.artifact.id}`,
        );
      } else {
        createMessage.warning('构建成功，但未匹配到已登记制品，请检查节点的 EASYAIOT_API 上传是否成功');
      }
    } else if (build.task.status === 'failed') {
      stopBuildPolling();
      state.lastBuildTask = build.task;
      createMessage.error(build.task.error || '构建失败，请查看构建日志');
    }
  } catch (error: any) {
    console.warn('轮询构建任务失败', error);
  }
}

function openRegisterModal() {
  if (!modelRef.id) {
    createMessage.warning('请先保存模型，再登记 engine 制品');
    return;
  }
  reg.fileList = [];
  reg.file = null;
  reg.visible = true;
}

function handleEngineFilePick(file: any) {
  const name = String(file?.name || '').toLowerCase();
  if (!name.endsWith('.engine') && !name.endsWith('.plan')) {
    createMessage.warning('只接受 .engine / .plan 文件');
    return false;
  }
  reg.file = file;
  reg.fileList = [file];
  return false; // 阻止自动上传，登记时统一走制品入口
}

function handleEngineFileRemove() {
  reg.file = null;
  reg.fileList = [];
}

async function submitRegister() {
  if (!modelRef.id) return;
  if (!reg.file) {
    createMessage.warning('请选择 .engine / .plan 文件');
    return;
  }
  const missing = ENGINE_METADATA_FIELDS
    .filter((field) => !String(reg.form[field.key] || '').trim())
    .map((field) => field.label);
  if (missing.length) {
    createMessage.warning(`六项元数据必须全部填写：${missing.join('、')}`);
    return;
  }
  reg.submitting = true;
  try {
    const formData = new FormData();
    formData.append('file', reg.file);
    ENGINE_METADATA_FIELDS.forEach((field) => {
      formData.append(field.key, String(reg.form[field.key] || '').trim());
    });
    if (reg.form.soc) formData.append('soc', reg.form.soc.trim());
    if (reg.form.jetpack) formData.append('jetpack', reg.form.jetpack.trim());
    formData.append('source', 'manual');
    const resp: any = await uploadEngineArtifact(modelRef.id, formData);
    const payload = resp?.data ?? resp ?? {};
    if (resp?.code !== undefined && resp.code !== 0) {
      throw new Error(resp?.msg || '登记失败');
    }
    createMessage.success(resp?.msg || 'engine 制品登记成功');
    reg.visible = false;
    await loadEngineArtifacts(modelRef.id);
    await loadBuildTasks(modelRef.id);
  } catch (error: any) {
    createMessage.error(error?.message || '登记 engine 制品失败');
  } finally {
    reg.submitting = false;
  }
}

function parseClassNamesText(value: string): string[] {
  return String(value || '')
    .split(/[\n,，]+/)
    .map((name) => name.trim())
    .filter(Boolean);
}

function applyClassNames(classNames: string[]) {
  state.classNames = Array.isArray(classNames) ? [...classNames] : [];
  state.rknnClassNamesText = state.classNames.join('\n');
}

function syncRknnClassNames() {
  applyClassNames(parseClassNamesText(state.rknnClassNamesText));
}

function handleClassFileImport(file: File) {
  const reader = new FileReader();
  reader.onload = () => {
    applyClassNames(parseClassNamesText(String(reader.result || '')));
    createMessage.success('类别文件已导入');
  };
  reader.onerror = () => createMessage.error('读取类别文件失败');
  reader.readAsText(file);
  return false;
}

function detectModelFormat(record: any): string {
  const path = String(
    record?.filePath ??
      record?.model_path ??
      record?.onnx_model_path ??
      record?.rknn_model_path ??
      record?.bmodel_path ??
      record?.om_model_path ??
      record?.tensorrt_model_path ??
      record?.openvino_model_path ??
      '',
  ).toLowerCase();
  if (path.includes('.bmodel')) return 'bmodel';
  if (path.includes('.om')) return 'om';
  if (path.includes('.rknn')) return 'rknn';
  if (path.includes('.bin')) return 'bin';
  if (path.includes('.engine')) return 'engine';
  if (path.includes('.plan')) return 'plan';
  if (path.includes('.onnx')) return 'onnx';
  // TensorRT 序列化引擎 / OpenVINO IR 压缩包（内含 .xml + .bin）
  if (path.includes('.engine') || path.includes('.plan')) return 'engine';
  if (path.includes('.zip')) return 'openvino';
  if (path) return 'pt';
  return '';
}

async function loadClassNamesForRecord(record: any) {
  const fromRecord = parseModelClassPayload(record);
  if (fromRecord.classNames.length > 0) {
    applyClassNames(fromRecord.classNames);
    return;
  }
  // 芯片编译产物无法由控制面反解类别，避免无意义的后端 404 探测
  if (isCompiledChipModel.value || !record?.id) return;
  try {
    const resp = await getModelClasses(record.id);
    applyClassNames(parseModelClassPayload(resp).classNames);
  } catch (error) {
    console.warn('加载检测类别失败', error);
  }
}

async function modelEdit(record: any) {
  try {
    state.editLoading = true;
    modelRef.id = record.id ?? null;
    modelRef.filePath = record.filePath ?? record.model_path ?? record.rknn_model_path
      ?? record.bmodel_path ?? record.om_model_path ?? record.tensorrt_model_path
      ?? record.openvino_model_path ?? '';
    modelRef.imageUrl = record.imageUrl ?? record.image_url ?? '';
    state.modelFormat = detectModelFormat(record);
    const s = record.status;
    await setFieldsValue({
      name: record.name ?? '',
      version: normalizeModelVersion(record.version),
      description: record.description ?? '',
      status: s === '' || s === undefined || s === null ? 0 : Number(s),
    });
    await loadClassNamesForRecord(record);
    state.hasOnnx = hasOnnxWeight(record);
    await loadEngineArtifacts(modelRef.id);
    await loadBuildTasks(modelRef.id);
  } catch (error) {
    console.error(error);
    createMessage.error('加载模型信息失败');
  } finally {
    state.editLoading = false;
  }
}

function handleCancel() {
  stopBuildPolling();
  resetFormState();
  closeDrawer();
}

function handleFileUpload(info: any) {
  if (info.file.status === 'done') {
    const response = info.file.response;
    if (response && response.code === 0) {
      modelRef.filePath = response.data.url;
      state.modelFormat = response.data.model_format || 'pt';
      applyClassNames(parseModelClassPayload(response.data).classNames);
      // 后端按 md5 命中时返回「模型上传成功（秒传）」，直接透出，避免界面与真实行为不一致
      createMessage.success(response.msg || '模型文件上传成功');
    } else {
      createMessage.error(response?.msg || '文件上传失败');
    }
  } else if (info.file.status === 'error') {
    const response = info.file.response;
    createMessage.error(response?.msg || info.file.error?.message || '文件上传失败');
  }
}

function handleImageUpload(info: any) {
  if (info.file.status === 'done') {
    const response = info.file.response;
    if (response && response.code === 0) {
      modelRef.imageUrl = response.data.url;
      createMessage.success('模型图片上传成功');
    } else {
      createMessage.error(response?.msg || '图片上传失败');
    }
  } else if (info.file.status === 'error') {
    createMessage.error('图片上传失败');
  }
}

async function handleOk() {
  try {
    const values = await validate();
    if (!modelRef.imageUrl) {
      createMessage.warning('请上传模型图片');
      return;
    }
    state.editLoading = true;
    const api = modelRef.id ? updateModel : createModel;
    const classNames = isCompiledChipModel.value
      ? parseClassNamesText(state.rknnClassNamesText)
      : state.classNames;
    if (state.modelFormat === 'om' && !classNames.length) {
      createMessage.warning('请按模型输出索引顺序填写 OM 模型的检测类别');
      return;
    }
    if (state.modelFormat === 'bin' && !classNames.length) {
      createMessage.warning('请填写或导入 Sunrise 5 .bin 模型的类别文件');
      return;
    }
    const payload = {
      id: modelRef.id,
      name: values.name,
      version: normalizeModelVersion(values.version),
      description: values.description,
      status: values.status,
      filePath: modelRef.filePath,
      imageUrl: modelRef.imageUrl,
      classNames,
      selectedClassNames: classNames,
    };

    const resp: any = await api(payload);
    createMessage.success('操作成功');
    const savedId = resp?.data?.id ?? resp?.data?.modelId ?? resp?.id ?? modelRef.id;
    // 保存的是 ONNX 且还没有 engine 制品：留在抽屉里直接引导在节点上构建（方案 A 闭环）
    const isOnnxFile = String(modelRef.filePath || '').toLowerCase().includes('.onnx');
    if (savedId && isOnnxFile && state.engineArtifacts.length === 0) {
      modelRef.id = savedId;
      state.isEdit = true;
      state.hasOnnx = true;
      await loadEngineArtifacts(savedId);
      await loadBuildTasks(savedId);
      emits('success');
      createMessage.info('该模型是 ONNX 权重但还没有 engine 制品，可直接在下方选择节点构建');
      openBuildModal();
      return;
    }
    closeDrawer();
    resetFormState();
    emits('success');
  } catch (error) {
    console.error(error);
  } finally {
    state.editLoading = false;
  }
}
</script>

<style lang="less" scoped>
.model-drawer-content {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.resource-form {
  :deep(.ant-form-item) {
    margin-bottom: 16px;
  }
}

.preview-wrap {
  margin-top: 8px;
}

.preview-image {
  max-height: 120px;
  max-width: 100%;
  border-radius: 4px;
  border: 1px solid #f0f0f0;
  display: block;
}

.form-extra {
  margin-top: 8px;
  color: rgba(0, 0, 0, 0.65);
  font-size: 13px;
  word-break: break-all;
}

.class-tags-panel {
  width: 100%;
}

.class-tag-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  max-height: 160px;
  overflow-y: auto;
  padding: 10px 12px;
  border: 1px solid #f0f0f0;
  border-radius: 6px;
  background: #fafafa;

  :deep(.ant-tag) {
    margin: 0;
  }
}

.form-hint {
  margin-top: 4px;
  color: rgba(0, 0, 0, 0.45);
  font-size: 13px;
  line-height: 1.5;
}

.engine-artifact-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.engine-artifact-card {
  border: 1px solid #f0f0f0;
  border-radius: 6px;
  padding: 10px 12px;
  background: #fafafa;
}

.engine-artifact-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 8px;
}

.engine-artifact-key {
  font-size: 13px;
  color: rgba(0, 0, 0, 0.85);
  word-break: break-all;
}

.engine-artifact-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 6px 18px;
  font-size: 13px;
  color: rgba(0, 0, 0, 0.65);
}

.engine-artifact-extra {
  display: flex;
  flex-wrap: wrap;
  gap: 6px 18px;
  margin-top: 6px;
  font-size: 12px;
  color: rgba(0, 0, 0, 0.45);
}

.build-panel {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.build-row {
  display: flex;
  gap: 12px;
}

.build-field {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.build-field-check {
  justify-content: center;
  gap: 4px;
}

.build-label {
  font-size: 13px;
  color: rgba(0, 0, 0, 0.65);
}

.build-actions {
  display: flex;
  gap: 8px;
  justify-content: flex-end;
}

.build-status {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
  font-size: 12px;
}

.build-error {
  color: #cf1322;
  font-size: 13px;
  word-break: break-all;
}

.build-log {
  margin: 0;
  max-height: 320px;
  overflow: auto;
  padding: 10px 12px;
  background: #1e1e1e;
  color: #d4d4d4;
  border-radius: 6px;
  font-size: 12px;
  line-height: 1.5;
  white-space: pre-wrap;
  word-break: break-all;
}

.footer-buttons {
  display: flex;
  justify-content: flex-end;
  align-items: center;
  gap: 8px;
}
</style>
