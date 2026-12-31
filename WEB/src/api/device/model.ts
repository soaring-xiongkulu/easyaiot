import {defHttp} from '@/utils/http/axios';

enum Api {
  Model = '/model',
  InferenceTask = '/model/inference_task',
  Export = '/model/export',
  DeployService = '/model/deploy_service',
}

const commonApi = (method: 'get' | 'post' | 'delete' | 'put', url, params = {}, headers = {}, isTransformResponse = true, requestOptions = {}) => {
  // 设置认证头
  const authHeader = {'X-Authorization': 'Bearer ' + localStorage.getItem('jwt_token')};

  return defHttp[method](
    {
      url,
      headers: {
        ...authHeader,
        ...headers,
      },
      ...params,
    },
    {
      isTransformResponse: isTransformResponse,
      ...requestOptions,
    },
  );
};

// ================= 模型管理接口 =================
export const getModelPage = (params) => {
  return commonApi('get', `${Api.Model}/list`, {params});
};

export const createModel = (params) => {
  return commonApi('post', `${Api.Model}/create`, {data: params});
};

export const updateModel = (params) => {
  return commonApi('put', `${Api.Model}/${params["id"]}/update`, {data: params});
};

export const deleteModel = (modelId) => {
  return commonApi('post', `${Api.Model}/${modelId}/delete`);
};

export const getModelDetail = (modelId, options?: { silent?: boolean }) => {
  // 虚拟默认模型（-1/-2/-3）与已被删除的历史模型 id 在后端不存在，返回 404；
  // 调用方若只是做回显补全，应传 silent，避免全局弹出“网络请求错误,未找到该资源”误导详情/编辑界面。
  const errorMessageMode = options?.silent ? 'none' : undefined;
  return commonApi('get', `${Api.Model}/${modelId}`, {}, {}, true, { errorMessageMode });
};

// ================= 模型家族（版本管理）接口 =================
/** 同族全部版本 + 训练指标（mAP50/样本数），供版本管理抽屉使用 */
export const getModelFamily = (modelId: number) => {
  return commonApi('get', `${Api.Model}/${modelId}/family`);
};

/** 激活家族内指定版本：对外（推理/算法任务/接力标注）默认使用该版本 */
export const activateModelFamilyVersion = (modelId: number) => {
  return commonApi('post', `${Api.Model}/${modelId}/family/activate`);
};

export const getModelClasses = (modelId) => {
  // 类别解析依赖模型文件：文件缺失时应静默降级（ModelModal 已有 catch 兜底），
  // 避免 404 触发全局“网络请求错误,未找到该资源”提示，误导详情/编辑界面
  return commonApi('get', `${Api.Model}/${modelId}/classes`, {}, {}, true, {errorMessageMode: 'none'});
};

/** 兼容 defHttp 解包前后多种响应结构 */
export function parseModelClassPayload(resp: any): { classNames: string[]; selectedClassNames: string[] } {
  if (!resp) {
    return { classNames: [], selectedClassNames: [] };
  }
  let payload = resp;
  if (resp.code === 0 && resp.data) {
    payload = resp.data;
  } else if (resp.data?.class_names || resp.data?.classNames) {
    payload = resp.data;
  }
  const classNames = payload.classNames ?? payload.class_names ?? [];
  const selected = payload.selectedClassNames ?? payload.selected_class_names ?? classNames;
  const normalized = Array.isArray(classNames) ? classNames.map(String) : [];
  const normalizedSelected = Array.isArray(selected) && selected.length > 0
    ? selected.map(String)
    : normalized;
  return { classNames: normalized, selectedClassNames: normalizedSelected };
}

export const getModelInferenceTasks = (modelId, params) => {
  return commonApi('get', `${Api.Model}/${modelId}/inference_tasks`, {params});
};

// 模型发布接口
export const publishModel = (modelId, params) => {
  return commonApi('post', `${Api.Model}/${modelId}/publish`, {data: params});
};

// 模型OTA检测接口
export const otaCheck = (params) => {
  return commonApi('get', `${Api.Model}/ota_check`, {params});
};

// 模型文件上传接口 (特殊处理)
export const uploadModelFile = (formData: FormData) => {
  return defHttp.post({
    url: `${Api.Model}/upload`,
    data: formData,
    headers: {
      // 勿手动写 multipart/form-data（缺 boundary）；由 axios 根据 FormData 自动设置
      'X-Authorization': 'Bearer ' + localStorage.getItem('jwt_token')
    }
  });
};

// ================= 模型推理任务接口 =================
export const getInferenceTasks = (params) => {
  return commonApi('get', `${Api.InferenceTask}/list`, {params});
};

export const createInferenceTask = (params) => {
  return commonApi('post', `${Api.InferenceTask}/create`, {data: params});
};

export const updateInferenceTask = (recordId, params) => {
  return commonApi('post', `${Api.InferenceTask}/update/${recordId}`, {data: params});
};

export const deleteInferenceTask = (recordId) => {
  return commonApi('delete', `${Api.InferenceTask}/delete/${recordId}`);
};

export const deleteAllInferenceTasks = () => {
  return commonApi('delete', `${Api.InferenceTask}/delete_all`);
};

export const getInferenceRecords = (params) => {
  return commonApi('get', Api.InferenceTask, {params});
};

export const getInferenceTaskDetail = (recordId) => {
  return commonApi('get', `${Api.InferenceTask}/detail/${recordId}`);
};

export const deleteInferenceRecord = (recordId) => {
  return commonApi('delete', `${Api.InferenceTask}/${recordId}`);
};

export const runInference = (modelId, formData) => {
  return defHttp.post({
    url: `${Api.InferenceTask}/${modelId}/inference/run`,
    data: formData,
    // 再次兜底：确保 FormData 不被按 JSON 处理
    transformRequest: [(data, headers) => {
      if (typeof FormData !== 'undefined' && data instanceof FormData) {
        if ((headers as any)?.delete) {
          (headers as any).delete('Content-Type');
          (headers as any).delete('content-type');
        } else if (headers) {
          delete (headers as Record<string, any>)['Content-Type'];
          delete (headers as Record<string, any>)['content-type'];
        }
      }
      return data;
    }],
    // 推理请求（尤其视频）可能需要较长时间，避免默认10秒超时
    timeout: 10 * 60 * 1000,
    headers: {
      'X-Authorization': 'Bearer ' + localStorage.getItem('jwt_token')
    }
  }, {
    isTransformResponse: false
  });
};

export const stopRtspInference = (payload: {
  device_id?: string;
  record_id?: number;
  stop_all?: boolean;
}) => {
  return defHttp.post({
    url: `${Api.InferenceTask}/inference/rtsp/stop`,
    data: payload,
    headers: {
      'X-Authorization': 'Bearer ' + localStorage.getItem('jwt_token')
    }
  }, {
    isTransformResponse: false
  });
};

// 集群推理接口（模型服务接口）
export const runClusterInference = (modelId, formData) => {
  return defHttp.post({
    url: `/model/cluster/${modelId}/inference/run`,
    data: formData,
    transformRequest: [(data, headers) => {
      if (typeof FormData !== 'undefined' && data instanceof FormData) {
        if ((headers as any)?.delete) {
          (headers as any).delete('Content-Type');
          (headers as any).delete('content-type');
        } else if (headers) {
          delete (headers as Record<string, any>)['Content-Type'];
          delete (headers as Record<string, any>)['content-type'];
        }
      }
      return data;
    }],
    headers: {
      'X-Authorization': 'Bearer ' + localStorage.getItem('jwt_token')
    }
  }, {
    isTransformResponse: false
  });
};

export const streamInferenceProgress = (recordId: number) => {
  return new EventSource(`${Api.InferenceTask}/${recordId}/stream?token=${localStorage.getItem('jwt_token')}`);
};

// ================= 导出接口优化 =================
export interface ModelExportTarget {
  target: string;
  label: string;
  extension: string;
  installed: boolean;
  ready?: boolean;
  requires_calibration: boolean;
  precision?: string;
  detail?: string;
  message?: string;
  /** convert=走芯片转换器，package=打包已登记制品，center-build=中心 GPU 构建，direct=源权重直出 */
  mode?: string;
}

export const getModelExportTargets = (): Promise<ModelExportTarget[]> =>
  commonApi('get', `${Api.Export}/targets`);

export const getModelExportTarget = (target: string): Promise<ModelExportTarget> =>
  commonApi('get', `${Api.Export}/targets`, { params: { target }, timeout: 20_000 });

export const exportModel = (modelId: number, format: string, params: FormData | Record<string, unknown>) => {
  // 后端路径: /model/export/<model_id>/export/<format>
  return commonApi('post', `${Api.Export}/${modelId}/export/${format}`, { data: params, timeout: 120_000 });
};

export const downloadExportedModel = (exportId) => {
  // 下载文件需要返回blob，不使用transformResponse
  return defHttp.get({
    url: `${Api.Export}/download/${exportId}`,
    responseType: 'blob',
    headers: {
      'X-Authorization': 'Bearer ' + localStorage.getItem('jwt_token')
    }
  }, {
    isTransformResponse: false
  });
};

export const deleteExportedModel = (exportId) => {
  return commonApi('delete', `${Api.Export}/delete/${exportId}`);
};

export const getExportModelList = (params) => {
  return commonApi('get', `${Api.Export}/list`, {params});
};

export const getExportStatus = (taskIdOrExportId: string | number) => {
  return commonApi('get', `${Api.Export}/status/${taskIdOrExportId}`);
};

export const uploadInputFile = (formData: FormData) => {
  return defHttp.post({
    url: `${Api.InferenceTask}/upload_input`,
    data: formData,
    // 上传较大视频文件时需要更长超时
    timeout: 10 * 60 * 1000,
    headers: {
      'X-Authorization': 'Bearer ' + localStorage.getItem('jwt_token')
    }
  });
};

// 下载模型文件
export const downloadModel = (modelId, modelPath) => {
  // 如果 modelPath 是完整的 URL，直接使用
  if (modelPath && (modelPath.startsWith('http://') || modelPath.startsWith('https://'))) {
    return modelPath;
  }
  // 如果是相对路径，构建完整的下载 URL
  if (modelPath && modelPath.startsWith('/')) {
    // 获取基础 URL
    const baseUrl = window.location.origin;
    return `${baseUrl}${modelPath}`;
  }
  // 如果没有路径，使用模型 ID 下载接口
  return `${Api.Model}/${modelId}/download`;
};

// ================= TensorRT engine 制品（元数据）接口 =================
// engine 与 TensorRT 版本/GPU 架构/精度/输入形状/ONNX 哈希强绑定，
// 六项元数据任一不匹配即视为未命中，须在目标设备本机重新构建。
export const getEngineArtifacts = (modelId: number) => {
  return commonApi('get', `${Api.Model}/${modelId}/engine_artifacts`);
};

export const registerEngineArtifact = (modelId: number, params) => {
  return commonApi('post', `${Api.Model}/${modelId}/engine_artifacts`, {data: params});
};

export const deleteEngineArtifact = (modelId: number, artifactId: number) => {
  return commonApi('delete', `${Api.Model}/${modelId}/engine_artifacts/${artifactId}`);
};

/** 用设备侧上报的元数据匹配制品，未命中返回字段级原因 */
export const matchEngineArtifact = (modelId: number, requirement) => {
  return commonApi('post', `${Api.Model}/${modelId}/engine_artifacts/match`, {data: requirement || {}});
};

// ================= 节点构建 engine（onnx → build_engine.sh → 自动登记制品） =================
/** 在指定节点上用 build_engine.sh 从该模型 onnx 构建 engine，返回平台任务 ID */
export const buildEngineOnNode = (modelId: number, params) => {
  return commonApi('post', `${Api.Model}/${modelId}/engine_artifacts/build`, {
    data: params,
    timeout: 60_000,
  });
};

/** 该模型的历史构建任务（刷新后找回进度，含节点脚本版本） */
export const getEngineBuildTasks = (modelId: number) => {
  return commonApi('get', `${Api.Model}/${modelId}/engine_artifacts/build_tasks`);
};

/** 轮询构建任务：回传增量日志，成功时返回回填的制品 */
export const getEngineBuildTask = (modelId: number, taskId: number, cursor = 0) => {
  return commonApi('get', `${Api.Model}/${modelId}/engine_artifacts/build_tasks/${taskId}`, {
    params: {cursor},
    timeout: 20_000,
  });
};

/** 手工登记已有 engine 文件（上传 + 六项元数据），走统一制品入口（md5 秒传） */
export const uploadEngineArtifact = (modelId: number, formData: FormData) => {
  return defHttp.post({
    url: `${Api.Model}/${modelId}/engine_artifacts/upload`,
    data: formData,
    transformRequest: [(data, headers) => {
      if (typeof FormData !== 'undefined' && data instanceof FormData) {
        if ((headers as any)?.delete) {
          (headers as any).delete('Content-Type');
          (headers as any).delete('content-type');
        } else if (headers) {
          delete (headers as Record<string, any>)['Content-Type'];
          delete (headers as Record<string, any>)['content-type'];
        }
      }
      return data;
    }],
    timeout: 10 * 60 * 1000,
    headers: {
      'X-Authorization': 'Bearer ' + localStorage.getItem('jwt_token'),
    },
  }, {
    isTransformResponse: false,
  });
};

// ================= 模型部署服务接口 =================
export const getDeployServicePage = (params) => {
  return commonApi('get', `${Api.DeployService}/list`, {params});
};

// 读取目标节点上的引擎/类别文件清单（节点资产自动发现，节点需安装 assets-agent）
// 后端始终返回 code=0：节点装不上/连不上时用 data.available=false 降级，不弹错误提示
export const getNodeAssets = (nodeId: number) => {
  return commonApi('get', `${Api.DeployService}/node_assets`, {params: {node_id: nodeId}});
};

// 盒子环境预检：trtexec 是否在 PATH、显存是否够、磁盘缓存目录是否可写
export const getBoxPreflight = (nodeId: number, params = {}) => {
  return commonApi('get', `${Api.DeployService}/box_preflight`, {params: {node_id: nodeId, ...params}});
};

// 读取管线模板（单路/双路），定义在 AI/config/pipeline_profiles.json
export const getPipelineProfiles = () => {
  return commonApi('get', `${Api.DeployService}/pipeline_profiles`);
};

export const deployModel = (params) => {
  // 部署操作可能需要较长时间（安装依赖、创建服务等），设置超时为5分钟
  return defHttp.post(
    {
      url: `${Api.DeployService}/deploy`,
      data: params,
      timeout: 5 * 60 * 1000, // 5分钟超时
      headers: {
        'X-Authorization': 'Bearer ' + localStorage.getItem('jwt_token'),
      },
    },
    {
      isTransformResponse: true,
    },
  );
};

export const startDeployService = (serviceId) => {
  return commonApi('post', `${Api.DeployService}/${serviceId}/start`);
};

export const stopDeployService = (serviceId) => {
  return commonApi('post', `${Api.DeployService}/${serviceId}/stop`);
};

export const restartDeployService = (serviceId) => {
  return commonApi('post', `${Api.DeployService}/${serviceId}/restart`);
};

export const getDeployServiceLogs = (serviceId, params) => {
  return commonApi('get', `${Api.DeployService}/${serviceId}/logs`, {params});
};

/**
 * 推理测试：管理端是 https 页面，不能直连盒子 http /inference（混合内容），
 * 由 AI 服务代转发一张图片到节点常驻推理服务，返回检测结果。
 */
export const testDeployServiceInference = (serviceId: number, formData: FormData) => {
  return defHttp.post({
    url: `${Api.DeployService}/${serviceId}/inference_test`,
    data: formData,
    transformRequest: [(data, headers) => {
      if (typeof FormData !== 'undefined' && data instanceof FormData) {
        if ((headers as any)?.delete) {
          (headers as any).delete('Content-Type');
          (headers as any).delete('content-type');
        } else if (headers) {
          delete (headers as Record<string, any>)['Content-Type'];
          delete (headers as Record<string, any>)['content-type'];
        }
      }
      return data;
    }],
    timeout: 2 * 60 * 1000,
    headers: {
      'X-Authorization': 'Bearer ' + localStorage.getItem('jwt_token'),
    },
  }, {
    isTransformResponse: false,
  });
};

export const deleteDeployService = (serviceId) => {
  return commonApi('post', `${Api.DeployService}/${serviceId}/delete`);
};

// 批量操作接口（按service_name）
export const batchStartDeployService = (serviceName) => {
  // 禁用 transformResponse 以获取完整响应对象（包含 code、msg、data）
  return commonApi('post', `${Api.DeployService}/batch/start`, {data: {service_name: serviceName}}, {}, false);
};

export const batchStopDeployService = (serviceName) => {
  // 禁用 transformResponse 以获取完整响应对象（包含 code、msg、data）
  return commonApi('post', `${Api.DeployService}/batch/stop`, {data: {service_name: serviceName}}, {}, false);
};

export const batchRestartDeployService = (serviceName) => {
  // 禁用 transformResponse 以获取完整响应对象（包含 code、msg、data）
  return commonApi('post', `${Api.DeployService}/batch/restart`, {data: {service_name: serviceName}}, {}, false);
};

// 获取service_name的所有副本详情
export const getDeployServiceReplicas = (serviceName, pageNo?: number, pageSize?: number) => {
  const params: any = { service_name: serviceName };
  if (pageNo !== undefined && pageNo !== null) {
    params.pageNo = pageNo;
  }
  if (pageSize !== undefined && pageSize !== null) {
    params.pageSize = pageSize;
  }
  return commonApi('get', `${Api.DeployService}/replicas`, {params}, {}, false);
};

// ================= 排序器管理接口 =================
export const getSorter = (serviceName) => {
  return commonApi('get', `${Api.DeployService}/sorter`, {params: {service_name: serviceName}});
};

export const startSorter = (serviceName) => {
  return commonApi('post', `${Api.DeployService}/sorter/${serviceName}/start`);
};

export const stopSorter = (serviceName) => {
  return commonApi('post', `${Api.DeployService}/sorter/${serviceName}/stop`);
};

export const restartSorter = (serviceName) => {
  return commonApi('post', `${Api.DeployService}/sorter/${serviceName}/restart`);
};

export const getSorterLogs = (serviceName, params) => {
  return commonApi('get', `${Api.DeployService}/sorter/${serviceName}/logs`, {params});
};

// ================= 抽帧器管理接口 =================
export const getExtractor = (cameraName) => {
  return commonApi('get', `${Api.DeployService}/extractor/${cameraName}`);
};

export const getExtractorList = (params) => {
  return commonApi('get', `${Api.DeployService}/extractor/list`, {params});
};

export const startExtractor = (cameraName) => {
  return commonApi('post', `${Api.DeployService}/extractor/${cameraName}/start`);
};

export const stopExtractor = (cameraName) => {
  return commonApi('post', `${Api.DeployService}/extractor/${cameraName}/stop`);
};

export const restartExtractor = (cameraName) => {
  return commonApi('post', `${Api.DeployService}/extractor/${cameraName}/restart`);
};

export const enableExtractor = (cameraName) => {
  return commonApi('post', `${Api.DeployService}/extractor/${cameraName}/enable`);
};

export const disableExtractor = (cameraName) => {
  return commonApi('post', `${Api.DeployService}/extractor/${cameraName}/disable`);
};

export const getExtractorLogs = (cameraName, params) => {
  return commonApi('get', `${Api.DeployService}/extractor/${cameraName}/logs`, {params});
};

// ================= 姿态分析接口 =================
const poseFormPost = (url: string, formData: FormData) => {
  return defHttp.post({
    url,
    data: formData,
    transformRequest: [(data, headers) => {
      if (typeof FormData !== 'undefined' && data instanceof FormData) {
        if ((headers as any)?.delete) {
          (headers as any).delete('Content-Type');
          (headers as any).delete('content-type');
        } else if (headers) {
          delete (headers as Record<string, any>)['Content-Type'];
          delete (headers as Record<string, any>)['content-type'];
        }
      }
      return data;
    }],
    timeout: 10 * 60 * 1000,
    headers: {
      'X-Authorization': 'Bearer ' + localStorage.getItem('jwt_token'),
    },
  }, {
    isTransformResponse: false,
  });
};

/** 图片姿态估计（同步） */
export const posePredict = (modelId: number, formData: FormData) => {
  return poseFormPost(`/model/pose/${modelId}/predict`, formData);
};

/** 视频姿态估计（异步），返回 jobId */
export const posePredictVideo = (modelId: number, formData: FormData) => {
  return poseFormPost(`/model/pose/${modelId}/predict-video`, formData);
};

/** 查询姿态视频任务进度 */
export const poseVideoProgress = (jobId: string) => {
  return defHttp.get({
    url: `/model/pose/progress/${jobId}`,
    timeout: 10 * 60 * 1000,
    headers: {
      'X-Authorization': 'Bearer ' + localStorage.getItem('jwt_token'),
    },
  }, {
    isTransformResponse: false,
  });
};

/** 下载姿态输出视频 */
export const poseOutputVideo = (filename: string) => {
  return defHttp.get({
    url: `/model/pose/output/${encodeURIComponent(filename)}`,
    responseType: 'blob',
    timeout: 10 * 60 * 1000,
    headers: {
      'X-Authorization': 'Bearer ' + localStorage.getItem('jwt_token'),
    },
  }, {
    isTransformResponse: false,
  });
};

/** 启动摄像头姿态 RTSP 推流 */
export const poseRtspStart = (modelId: number, formData: FormData) => {
  return poseFormPost(`/model/pose/${modelId}/rtsp/start`, formData);
};

/** 停止姿态 RTSP 推流 */
export const poseRtspStop = (payload: {
  device_id?: string;
  record_id?: number;
  stop_all?: boolean;
}) => {
  return defHttp.post({
    url: '/model/pose/rtsp/stop',
    data: payload,
    headers: {
      'X-Authorization': 'Bearer ' + localStorage.getItem('jwt_token'),
    },
  }, {
    isTransformResponse: false,
  });
};

/** 获取可用姿态模型列表 */
export const getPoseModels = () => {
  return commonApi('get', '/model/pose/models');
};
