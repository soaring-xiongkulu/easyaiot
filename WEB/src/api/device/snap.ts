import {defHttp} from '@/utils/http/axios';

const SNAP_PREFIX = '/video/snap';

// 通用请求封装
const commonApi = (method: 'get' | 'post' | 'delete' | 'put', url: string, params = {}, headers = {}, isTransformResponse = true) => {
  defHttp.setHeader({ 'X-Authorization': 'Bearer ' + localStorage.getItem('jwt_token') });

  return defHttp[method]({
    url,
    headers: { ...headers },
    ...(method === 'get' ? { params } : { data: params })
  }, { isTransformResponse: isTransformResponse });
};

// ====================== 抓拍空间管理接口 ======================
export interface SnapSpace {
  id: number;
  space_name: string;
  space_code: string;
  bucket_name: string;
  save_mode: number; // 0:标准存储, 1:归档存储
  save_time: number; // 0:永久保存, >=1(单位:小时)
  save_time_custom?: boolean;
  directory_save_time?: number;
  directory_id?: number;
  effective_save_time?: number;
  group_save_time?: number;
  group_type?: 'nvr' | 'gb28181';
  group_key?: string;
  device_id?: string;
  description?: string;
  task_count?: number;
  created_at?: string;
  updated_at?: string;
}

export interface SpaceBreadcrumbItem {
  key: string;
  name: string;
}

export interface SnapSpaceListResponse {
  code: number;
  msg: string;
  data: SnapSpace[];
  total: number;
  parent_key?: string;
  breadcrumbs?: SpaceBreadcrumbItem[];
  is_search?: boolean;
}

/**
 * 获取抓拍空间列表
 */
export const getSnapSpaceList = (params: {
  pageNo?: number;
  pageSize?: number;
  search?: string;
  parentKey?: string;
  /** leaves：返回全部叶子空间（下拉选择等场景） */
  scope?: 'leaves';
}) => {
  return commonApi('get', `${SNAP_PREFIX}/space/list`, params);
};

/**
 * 获取抓拍空间详情
 */
export const getSnapSpace = (space_id: number) => {
  return commonApi('get', `${SNAP_PREFIX}/space/${space_id}`);
};

/**
 * 根据设备ID获取抓拍空间
 */
export const getSnapSpaceByDeviceId = (device_id: string) => {
  return commonApi('get', `${SNAP_PREFIX}/space/device/${device_id}`);
};

/**
 * 创建抓拍空间
 */
export const createSnapSpace = (data: {
  space_name: string;
  save_mode?: number;
  save_time?: number;
  description?: string;
}) => {
  return commonApi('post', `${SNAP_PREFIX}/space`, data);
};

/**
 * 更新抓拍空间
 */
export const updateSnapSpace = (space_id: number, data: {
  space_name?: string;
  save_mode?: number;
  save_time?: number;
  save_time_custom?: boolean;
  description?: string;
}) => {
  return commonApi('put', `${SNAP_PREFIX}/space/${space_id}`, data);
};

/**
 * 更新 NVR / GB28181 分组默认抓拍保存时间
 */
export const updateSnapSpaceGroupPolicy = (data: {
  group_type: 'nvr' | 'gb28181';
  group_key: string;
  save_time: number;
}) => {
  return commonApi('put', `${SNAP_PREFIX}/space/group-policy`, data);
};

/**
 * 删除抓拍空间
 */
export const deleteSnapSpace = (space_id: number) => {
  return commonApi('delete', `${SNAP_PREFIX}/space/${space_id}`);
};

// ====================== 抓拍任务管理接口 ======================
export interface SnapTask {
  id: number;
  task_name: string;
  task_code: string;
  space_id: number;
  space_name?: string;
  device_id: string;
  device_name?: string;
  capture_type: number; // 0:抽帧, 1:抓拍
  cron_expression: string;
  frame_skip: number;
  algorithm_enabled: boolean;
  algorithm_type?: string;
  algorithm_model_id?: number;
  algorithm_threshold?: number;
  algorithm_night_mode: boolean;
  alarm_enabled: boolean;
  alarm_type: number; // 0:短信告警, 1:邮箱告警, 2:短信+邮箱
  phone_number?: string;
  email?: string;
  notify_users?: Array<{ id?: number; name?: string; phone?: string; email?: string }> | string; // 通知人列表
  notify_methods?: string; // 通知方式，多个用逗号分割
  alarm_suppress_time?: number; // 告警通知抑制时间（秒）
  last_notify_time?: string; // 最后通知时间
  auto_filename: boolean;
  custom_filename_prefix?: string;
  status: number; // 0:正常, 1:异常
  is_enabled: boolean;
  run_status?: string; // running:运行中, stopped:已停止, restarting:重启中
  exception_reason?: string;
  total_captures: number;
  last_capture_time?: string;
  last_success_time?: string;
  pusher_id?: number;
  pusher_name?: string;
  algorithm_services?: AlgorithmModelService[]; // 关联的算法模型服务列表
  created_at?: string;
  updated_at?: string;
}

export interface SnapTaskListResponse {
  code: number;
  msg: string;
  data: SnapTask[];
  total: number;
}

/**
 * 获取抓拍任务列表
 */
export const getSnapTaskList = (params: {
  pageNo?: number;
  pageSize?: number;
  space_id?: number;
  device_id?: string;
  search?: string;
  status?: number;
}) => {
  return commonApi('get', `${SNAP_PREFIX}/task/list`, params);
};

/**
 * 获取抓拍任务详情
 */
export const getSnapTask = (task_id: number) => {
  return commonApi('get', `${SNAP_PREFIX}/task/${task_id}`);
};

/**
 * 创建抓拍任务
 */
export const createSnapTask = (data: {
  task_name: string;
  space_id: number;
  device_id: string;
  capture_type?: number;
  cron_expression?: string;
  frame_skip?: number;
  algorithm_enabled?: boolean;
  algorithm_type?: string;
  algorithm_model_id?: number;
  algorithm_threshold?: number;
  algorithm_night_mode?: boolean;
  alarm_enabled?: boolean;
  alarm_type?: number;
  phone_number?: string;
  email?: string;
  notify_users?: Array<{ id?: number; name?: string; phone?: string; email?: string }> | string;
  notify_methods?: string;
  alarm_suppress_time?: number;
  auto_filename?: boolean;
  custom_filename_prefix?: string;
}) => {
  return commonApi('post', `${SNAP_PREFIX}/task`, data);
};

/**
 * 更新抓拍任务
 */
export const updateSnapTask = (task_id: number, data: {
  task_name?: string;
  space_id?: number;
  device_id?: string;
  capture_type?: number;
  cron_expression?: string;
  frame_skip?: number;
  algorithm_enabled?: boolean;
  algorithm_type?: string;
  algorithm_model_id?: number;
  algorithm_threshold?: number;
  algorithm_night_mode?: boolean;
  alarm_enabled?: boolean;
  alarm_type?: number;
  phone_number?: string;
  email?: string;
  notify_users?: Array<{ id?: number; name?: string; phone?: string; email?: string }> | string;
  notify_methods?: string;
  alarm_suppress_time?: number;
  auto_filename?: boolean;
  custom_filename_prefix?: string;
  is_enabled?: boolean;
}) => {
  return commonApi('put', `${SNAP_PREFIX}/task/${task_id}`, data);
};

/**
 * 删除抓拍任务
 */
export const deleteSnapTask = (task_id: number) => {
  return commonApi('delete', `${SNAP_PREFIX}/task/${task_id}`);
};

/**
 * 启动抓拍任务
 */
export const startSnapTask = (task_id: number) => {
  return commonApi('post', `${SNAP_PREFIX}/task/${task_id}/start`);
};

/**
 * 停止抓拍任务
 */
export const stopSnapTask = (task_id: number) => {
  return commonApi('post', `${SNAP_PREFIX}/task/${task_id}/stop`);
};

/**
 * 重启抓拍任务
 */
export const restartSnapTask = (task_id: number) => {
  return commonApi('post', `${SNAP_PREFIX}/task/${task_id}/restart`);
};

/**
 * 获取任务日志
 */
export const getSnapTaskLogs = (task_id: number, params: {
  pageNo?: number;
  pageSize?: number;
  level?: string;
}) => {
  return commonApi('get', `${SNAP_PREFIX}/task/${task_id}/logs`, params);
};

export interface SnapTaskLogsResponse {
  code: number;
  msg: string;
  data: SnapTaskLogItem[];
  total: number;
}

// ====================== 检测区域管理接口 ======================
export interface DetectionRegion {
  id: number;
  task_id: number;
  region_name: string;
  region_type: 'polygon' | 'rectangle';
  points: Array<{ x: number; y: number }>;
  image_id?: number;
  image_path?: string;
  algorithm_type?: string;
  algorithm_model_id?: number;
  algorithm_threshold?: number;
  algorithm_enabled: boolean;
  color: string;
  opacity: number;
  is_enabled: boolean;
  sort_order: number;
  services?: RegionModelService[]; // 关联的区域模型服务列表
  created_at?: string;
  updated_at?: string;
}

/**
 * 获取任务的检测区域列表
 */
export const getDetectionRegions = (task_id: number) => {
  return commonApi('get', `${SNAP_PREFIX}/task/${task_id}/regions`);
};

/**
 * 获取检测区域详情
 */
export const getDetectionRegion = (region_id: number) => {
  return commonApi('get', `${SNAP_PREFIX}/region/${region_id}`);
};

/**
 * 创建检测区域
 */
export const createDetectionRegion = (data: {
  task_id: number;
  region_name: string;
  region_type?: 'polygon' | 'rectangle';
  points: Array<{ x: number; y: number }>;
  image_id?: number;
  algorithm_type?: string;
  algorithm_model_id?: number;
  algorithm_threshold?: number;
  algorithm_enabled?: boolean;
  color?: string;
  opacity?: number;
  is_enabled?: boolean;
  sort_order?: number;
}) => {
  return commonApi('post', `${SNAP_PREFIX}/region`, data);
};

/**
 * 更新检测区域
 */
export const updateDetectionRegion = (region_id: number, data: {
  region_name?: string;
  region_type?: 'polygon' | 'rectangle';
  points?: Array<{ x: number; y: number }>;
  image_id?: number;
  algorithm_type?: string;
  algorithm_model_id?: number;
  algorithm_threshold?: number;
  algorithm_enabled?: boolean;
  color?: string;
  opacity?: number;
  is_enabled?: boolean;
  sort_order?: number;
}) => {
  return commonApi('put', `${SNAP_PREFIX}/region/${region_id}`, data);
};

/**
 * 删除检测区域
 */
export const deleteDetectionRegion = (region_id: number) => {
  return commonApi('delete', `${SNAP_PREFIX}/region/${region_id}`);
};

// ====================== 算法模型服务配置接口 ======================
export interface AlgorithmModelService {
  id: number;
  task_id?: number;
  region_id?: number;
  service_name: string;
  service_url: string;
  service_type?: string;
  model_id?: number;
  threshold?: number;
  request_method: string; // GET, POST
  request_headers?: Record<string, string>;
  request_body_template?: Record<string, any>;
  timeout: number;
  is_enabled: boolean;
  sort_order: number;
  created_at?: string;
  updated_at?: string;
}

export interface RegionModelService extends AlgorithmModelService {
  region_id: number;
}

/**
 * 获取任务的算法模型服务配置列表
 */
export const getTaskAlgorithmServices = (task_id: number) => {
  return commonApi('get', `${SNAP_PREFIX}/task/${task_id}/services`);
};

/**
 * 创建任务的算法模型服务配置
 */
export const createTaskAlgorithmService = (task_id: number, data: {
  service_name: string;
  service_url: string;
  service_type?: string;
  model_id?: number;
  threshold?: number;
  request_method?: string;
  request_headers?: Record<string, string>;
  request_body_template?: Record<string, any>;
  timeout?: number;
  is_enabled?: boolean;
  sort_order?: number;
}) => {
  return commonApi('post', `${SNAP_PREFIX}/task/${task_id}/service`, data);
};

/**
 * 更新任务的算法模型服务配置
 */
export const updateTaskAlgorithmService = (service_id: number, data: {
  service_name?: string;
  service_url?: string;
  service_type?: string;
  model_id?: number;
  threshold?: number;
  request_method?: string;
  request_headers?: Record<string, string>;
  request_body_template?: Record<string, any>;
  timeout?: number;
  is_enabled?: boolean;
  sort_order?: number;
}) => {
  return commonApi('put', `${SNAP_PREFIX}/service/${service_id}`, data);
};

/**
 * 删除任务的算法模型服务配置
 */
export const deleteTaskAlgorithmService = (service_id: number) => {
  return commonApi('delete', `${SNAP_PREFIX}/service/${service_id}`);
};

/**
 * 获取区域的算法模型服务配置列表
 */
export const getRegionAlgorithmServices = (region_id: number) => {
  return commonApi('get', `${SNAP_PREFIX}/region/${region_id}/services`);
};

/**
 * 创建区域的算法模型服务配置
 */
export const createRegionAlgorithmService = (region_id: number, data: {
  service_name: string;
  service_url: string;
  service_type?: string;
  model_id?: number;
  threshold?: number;
  request_method?: string;
  request_headers?: Record<string, string>;
  request_body_template?: Record<string, any>;
  timeout?: number;
  is_enabled?: boolean;
  sort_order?: number;
}) => {
  return commonApi('post', `${SNAP_PREFIX}/region/${region_id}/service`, data);
};

/**
 * 更新区域的算法模型服务配置
 */
export const updateRegionAlgorithmService = (service_id: number, data: {
  service_name?: string;
  service_url?: string;
  service_type?: string;
  model_id?: number;
  threshold?: number;
  request_method?: string;
  request_headers?: Record<string, string>;
  request_body_template?: Record<string, any>;
  timeout?: number;
  is_enabled?: boolean;
  sort_order?: number;
}) => {
  return commonApi('put', `${SNAP_PREFIX}/region-service/${service_id}`, data);
};

/**
 * 删除区域的算法模型服务配置
 */
export const deleteRegionAlgorithmService = (service_id: number) => {
  return commonApi('delete', `${SNAP_PREFIX}/region-service/${service_id}`);
};

// ====================== 设备存储配置接口 ======================
export interface DeviceStorageConfig {
  id: number;
  device_id: string;
  snap_storage_bucket?: string;
  snap_storage_max_size?: number;
  snap_storage_cleanup_enabled: boolean;
  snap_storage_cleanup_threshold: number;
  snap_storage_cleanup_ratio: number;
  video_storage_bucket?: string;
  video_storage_max_size?: number;
  video_storage_cleanup_enabled: boolean;
  video_storage_cleanup_threshold: number;
  video_storage_cleanup_ratio: number;
  last_snap_cleanup_time?: string;
  last_video_cleanup_time?: string;
  // 存储信息
  snap_size?: number;
  snap_count?: number;
  snap_usage_ratio?: number;
  video_size?: number;
  video_count?: number;
  video_usage_ratio?: number;
  created_at?: string;
  updated_at?: string;
}

/**
 * 获取设备存储配置和信息
 */
export const getDeviceStorageConfig = (device_id: string) => {
  return commonApi('get', `${SNAP_PREFIX}/device/${device_id}/storage`);
};

/**
 * 更新设备存储配置
 */
export const updateDeviceStorageConfig = (device_id: string, data: {
  snap_storage_bucket?: string;
  snap_storage_max_size?: number;
  snap_storage_cleanup_enabled?: boolean;
  snap_storage_cleanup_threshold?: number;
  snap_storage_cleanup_ratio?: number;
  video_storage_bucket?: string;
  video_storage_max_size?: number;
  video_storage_cleanup_enabled?: boolean;
  video_storage_cleanup_threshold?: number;
  video_storage_cleanup_ratio?: number;
}) => {
  return commonApi('put', `${SNAP_PREFIX}/device/${device_id}/storage`, data);
};

/**
 * 手动触发设备存储清理
 */
export const cleanupDeviceStorage = (device_id: string) => {
  return commonApi('post', `${SNAP_PREFIX}/device/${device_id}/storage/cleanup`);
};

// ====================== 抓拍图片管理接口 ======================
export type SnapImageSource = 'snap' | 'frame' | 'algorithm';

export interface SnapImage {
  id: number;
  object_name: string;
  filename: string;
  size: number;
  last_modified: string;
  captured_at?: string;
  source?: SnapImageSource;
  task_id?: number | null;
  etag: string;
  content_type: string;
  url: string;
}

export interface SnapTaskLogItem {
  time: string;
  level: string;
  message: string;
  file?: string;
}

export interface SnapImageListResponse {
  code: number;
  msg: string;
  data: SnapImage[];
  total: number;
}

/**
 * 获取抓拍空间图片列表
 */
export const getSnapImageList = (space_id: number, params: {
  device_id?: string;
  pageNo?: number;
  pageSize?: number;
  search?: string;
  source?: SnapImageSource | '';
  startTime?: string;
  endTime?: string;
}) => {
  const payload = { ...params };
  if (payload.source === '') delete payload.source;
  return commonApi('get', `${SNAP_PREFIX}/space/${space_id}/images`, payload);
};

/**
 * 批量删除抓拍图片
 */
export const deleteSnapImages = (space_id: number, image_ids: number[]) => {
  return commonApi('delete', `${SNAP_PREFIX}/space/${space_id}/images`, { image_ids });
};

/**
 * 清理过期的抓拍图片
 * @param save_time_hours 保留时长（小时）
 */
export const cleanupSnapImages = (space_id: number, save_time_hours: number) => {
  return commonApi('post', `${SNAP_PREFIX}/space/${space_id}/images/cleanup`, { save_time_hours });
};

// ====================== 抓拍包（全量帧）接口 ======================
export type SnapPackageKind = 'full' | 'event' | 'sample';
export type SnapPackageStatus = 'uploading' | 'ready' | 'expired' | 'failed';

export interface SnapPackageItem {
  id: number;
  kind: SnapPackageKind;
  node_id: number;
  device_id: string;
  space_code: string;
  bucket_name: string;
  object_key: string;
  manifest_key?: string | null;
  window_start?: string | null;
  window_end?: string | null;
  file_size: number;
  expected_count: number;
  actual_count: number;
  missing_count: number;
  status: SnapPackageStatus;
  content_type?: string | null;
  etag?: string;
  sha256?: string;
  expires_at?: string | null;
  created_at?: string | null;
}

export interface SnapPackageEntry {
  name: string;
  bytes: number;
  slot_ts?: string | null;
  actual_ts?: string | null;
  fetch_ms?: number | null;
  sha256?: string;
  missing: boolean;
}

export interface SnapPackageDetail {
  package: SnapPackageItem;
  manifest: Record<string, any> | null;
  entries: SnapPackageEntry[];
  source: 'manifest' | 'zip' | 'single' | null;
}

/**
 * 获取抓拍包列表（按节点/设备/类别/状态/时间窗分页）
 */
export const getSnapPackageList = (params: {
  kind?: SnapPackageKind;
  node_id?: number;
  device_id?: string;
  status?: SnapPackageStatus | '';
  startTime?: string;
  endTime?: string;
  pageNo?: number;
  pageSize?: number;
}) => {
  const payload: Record<string, any> = { ...params };
  if (!payload.status) delete payload.status;
  if (!payload.device_id) delete payload.device_id;
  if (!payload.node_id) delete payload.node_id;
  return commonApi('get', `${SNAP_PREFIX}/package/list`, payload);
};

/**
 * 获取抓拍包详情（含 manifest 条目，缺失时服务端回退解析 zip 中央目录）
 */
export const getSnapPackageDetail = (package_id: number) => {
  return commonApi('get', `${SNAP_PREFIX}/package/detail`, { package_id });
};

/**
 * 包内成员图片地址（thumb=1 走服务端 320px 缩略图）
 */
export const buildSnapPackageMemberUrl = (package_id: number, member: string, thumb = false) => {
  const query = `package_id=${package_id}&member=${encodeURIComponent(member)}${thumb ? '&thumb=1' : ''}`;
  return `${SNAP_PREFIX}/package/member?${query}`;
};

/**
 * 整包下载地址（预签名 GET，直连对象存储）
 */
export const getSnapPackageDownloadUrl = (package_id: number) => {
  return commonApi('get', `${SNAP_PREFIX}/package/download-url`, { package_id });
};

// ====================== 采集任务下发接口 ======================
export interface SnapCaptureTarget {
  node_id: string;
  name: string;
  host: string;
  agent_port: number;
  status: string;
  enabled: boolean;
  /** 是否已具备下发条件（host 且持有令牌） */
  ready: boolean;
  /** 是否已在 EdgeComputeNode 登记（未登记为仅设备接入） */
  registered: boolean;
}

export interface SnapCaptureTargets {
  items: SnapCaptureTarget[];
  api_base: string;
  agent_token_configured: boolean;
}

export interface SnapCaptureTaskAddress {
  node_id?: string | number;
  host?: string;
  agent_port?: number;
  /** 留空则平台按请求 Host 推导，盒子据此回连控制面 */
  api_base?: string;
}

export interface SnapCaptureTaskStatus {
  node_id: string;
  workload_id: string;
  running: boolean;
  pid?: number | null;
}

export interface SnapCaptureTaskDispatchResult {
  node_id: string;
  host: string;
  workload_id: string;
  ini_path: string;
  pid?: number | null;
  api_base: string;
}

/**
 * 可选下发节点（已登记 Agent 凭据的节点 + 有设备接入但未上报的节点）
 */
export const getSnapCaptureTargets = () => {
  return commonApi('get', `${SNAP_PREFIX}/capture-task/targets`);
};

/**
 * 预览下发到盒子的 [capture] 运行配置（不启动）
 */
export const getSnapCaptureTaskIni = (params: SnapCaptureTaskAddress) => {
  const payload: Record<string, any> = { ...params };
  Object.keys(payload).forEach((key) => {
    if (payload[key] === '' || payload[key] === null || payload[key] === undefined) delete payload[key];
  });
  return commonApi('get', `${SNAP_PREFIX}/capture-task/ini`, payload);
};

/**
 * 下发并启动节点上的抓拍采集任务
 */
export const dispatchSnapCaptureTask = (data: SnapCaptureTaskAddress) => {
  return commonApi('post', `${SNAP_PREFIX}/capture-task/dispatch`, data);
};

/**
 * 停止节点上的抓拍采集任务
 */
export const stopSnapCaptureTask = (data: SnapCaptureTaskAddress) => {
  return commonApi('post', `${SNAP_PREFIX}/capture-task/stop`, data);
};

/**
 * 查询节点上抓拍采集任务运行状态
 */
export const getSnapCaptureTaskStatus = (params: SnapCaptureTaskAddress) => {
  const payload: Record<string, any> = { ...params };
  Object.keys(payload).forEach((key) => {
    if (payload[key] === '' || payload[key] === null || payload[key] === undefined) delete payload[key];
  });
  return commonApi('get', `${SNAP_PREFIX}/capture-task/status`, payload);
};

// ====================== 采集策略配置接口 ======================
export interface SnapCapturePolicyConfig {
  global_payload: Record<string, any>;
  global_version: number;
  effective_global: Record<string, any>;
  defaults: Record<string, any>;
  tiers: Record<string, number>;
  budget_bytes_per_day: number;
  nodes: Array<{ id: number; name: string; status: string }>;
  node_id?: number;
  node?: { id: number; name: string; status: string };
  node_payload?: Record<string, any>;
  node_version?: number;
  effective?: Record<string, any>;
  cameras?: Array<Record<string, any>>;
  camera_count?: number;
  budget?: {
    daily_bytes: number;
    budget_ratio: number;
    package_bytes: number;
    package_upload_seconds: number;
  };
  saved?: { scope: 'global' | 'node'; node_id: number | null; policy_version: number };
}

/**
 * 读取采集策略配置（全局片段 + 节点覆盖片段 + 生效策略 + 预算）
 */
export const getSnapCapturePolicyConfig = (node_id?: number) => {
  return commonApi('get', `${SNAP_PREFIX}/capture-policy/config`, node_id ? { node_id } : {});
};

/**
 * 保存采集策略片段（服务端预算兜底：>90% 拒绝保存）
 */
export const saveSnapCapturePolicyConfig = (data: {
  scope: 'global' | 'node';
  node_id?: number | null;
  payload: Record<string, any>;
}) => {
  return commonApi('put', `${SNAP_PREFIX}/capture-policy/config`, data);
};

export interface SnapPolicyNodePreview {
  node_id: number;
  name: string;
  status?: string;
  exists: boolean;
  ok: boolean;
  msg?: string;
  camera_count?: number;
  policy_version?: number;
  budget?: Record<string, any>;
}

/**
 * 批量预览或应用节点采集策略
 */
export const applySnapCapturePolicyBatch = (data: {
  node_ids: number[];
  payload: Record<string, any>;
  dry_run?: boolean;
}) => {
  return commonApi('post', `${SNAP_PREFIX}/capture-policy/batch`, data);
};

// ====================== 包统计 / 批量策略 / 抽样分析 ======================

export interface SnapPackageStatsBucket {
  package_count: number;
  expected: number;
  actual: number;
  missing: number;
  bytes: number;
}

export interface SnapPackageStats {
  totals: SnapPackageStatsBucket;
  by_kind: Record<string, SnapPackageStatsBucket>;
  by_day: Array<SnapPackageStatsBucket & { date: string }>;
  by_node: Array<SnapPackageStatsBucket & { node_id: number; node_name: string }>;
  range: { startTime?: string | null; endTime?: string | null };
}

/**
 * 包统计/存储用量（按类别、按日、按节点汇总缺帧与占用字节）
 */
export const getSnapPackageStats = (params: {
  node_id?: number;
  device_id?: string;
  startTime?: string;
  endTime?: string;
}) => {
  const payload: Record<string, any> = { ...params };
  if (!payload.node_id) delete payload.node_id;
  if (!payload.device_id) delete payload.device_id;
  return commonApi('get', `${SNAP_PREFIX}/package/stats`, payload);
};

// ====================== 批量图片分析（二期）接口 ======================
export type ImageAnalysisBatchStatus =
  | 'pending'
  | 'running'
  | 'completed'
  | 'failed'
  | 'cancelled';

export type ImageAnalysisItemStatus = 'pending' | 'running' | 'done' | 'dead' | 'cancelled';

export interface ImageAnalysisBatchItem {
  id: number;
  status: ImageAnalysisBatchStatus;
  model_id: number;
  model_service_id?: number | null;
  service_name?: string | null;
  input_mode: 'objects' | 'device_range';
  filter_payload?: string | null;
  total: number;
  succeeded: number;
  failed: number;
  dead: number;
  concurrency: number;
  progress: number;
  created_by?: string | null;
  error_message?: string | null;
  started_at?: string | null;
  finished_at?: string | null;
  created_at?: string | null;
  status_counts?: Record<ImageAnalysisItemStatus, number>;
}

export interface ImageAnalysisItem {
  id: number;
  batch_id: number;
  bucket_name: string;
  object_name: string;
  filename?: string | null;
  device_id?: string | null;
  captured_at?: string | null;
  status: ImageAnalysisItemStatus;
  attempts: number;
  detection_count?: number | null;
  annotated_url?: string | null;
  result_json_url?: string | null;
  error?: string | null;
  started_at?: string | null;
  finished_at?: string | null;
}

export interface ImageAnalysisLimits {
  max_items: number;
  max_bytes: number;
  default_concurrency: number;
  max_concurrency: number;
  max_attempts: number;
  rate_per_minute: number;
}

export interface SnapAnalysisBatchCreatePayload {
  model_id: number;
  model_service_id?: number;
  service_name?: string;
  concurrency?: number;
  /** 图库多选入口：传对象列表 */
  objects?: Array<{
    object_name: string;
    bucket_name?: string;
    device_id?: string;
    captured_at?: string;
    size?: number;
  }>;
  /** 按设备 + 时间范围入口：服务端按 SnapImage 展开 */
  device_id?: string;
  start_time?: string;
  end_time?: string;
  source?: SnapImageSource | '';
  space_id?: number;
}

export const getSnapAnalysisLimits = () => {
  return commonApi('get', `${SNAP_PREFIX}/analysis/limits`);
};

export const createSnapAnalysisBatch = (data: SnapAnalysisBatchCreatePayload) => {
  return commonApi('post', `${SNAP_PREFIX}/analysis/batch`, data);
};

export const getSnapAnalysisBatchList = (params: {
  status?: ImageAnalysisBatchStatus | '';
  pageNo?: number;
  pageSize?: number;
}) => {
  const payload: Record<string, any> = { ...params };
  if (!payload.status) delete payload.status;
  return commonApi('get', `${SNAP_PREFIX}/analysis/batch/list`, payload);
};

export const getSnapAnalysisBatchDetail = (batch_id: number) => {
  return commonApi('get', `${SNAP_PREFIX}/analysis/batch/detail`, { batch_id });
};

export const cancelSnapAnalysisBatch = (batch_id: number) => {
  return commonApi('post', `${SNAP_PREFIX}/analysis/batch/cancel`, { batch_id });
};

export const getSnapAnalysisItemList = (params: {
  batch_id: number;
  status?: ImageAnalysisItemStatus | '';
  pageNo?: number;
  pageSize?: number;
}) => {
  const payload: Record<string, any> = { ...params };
  if (!payload.status) delete payload.status;
  return commonApi('get', `${SNAP_PREFIX}/analysis/item/list`, payload);
};

export const retrySnapAnalysisItems = (data: { item_ids?: number[]; batch_id?: number }) => {
  return commonApi('post', `${SNAP_PREFIX}/analysis/item/retry`, data);
};
