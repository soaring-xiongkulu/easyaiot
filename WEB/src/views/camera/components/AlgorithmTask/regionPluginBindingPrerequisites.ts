export interface RegionBindingTaskState {
  alert_event_enabled?: unknown;
  task_type?: unknown;
  executor?: unknown;
  tracking_enabled?: unknown;
  post_process_enabled?: unknown;
  pose_analysis_enabled?: unknown;
  pose_intent_enabled?: unknown;
}

const CONTINUOUS_TRACKING_PLUGINS = new Set([
  'line_cross',
  'region_enter_exit',
  'dwell_timer',
]);

function isCppExecutor(executor: unknown): boolean {
  return ['cpp', 'c++', 'cxx', 'runtime'].includes(String(executor || '').toLowerCase());
}

/**
 * Return the first runtime capability gap for an enabled binding.  This is an
 * informational status only: configuration remains saveable and the ordinary
 * detection/alert path continues independently.
 */
export function getRegionBindingRuntimeWarning(
  task: RegionBindingTaskState | null | undefined,
  plugin: string,
): string {
  if (!task) return '';
  if (!task.alert_event_enabled) {
    return '当前任务未开启告警事件，规则暂不执行；配置仍可保存，不影响任务检测主流程。';
  }
  if (!CONTINUOUS_TRACKING_PLUGINS.has(plugin)) return '';
  if (task.task_type !== 'realtime') {
    return '当前任务不是实时视频分析，连续轨迹规则暂不产出统计；配置仍可保存，不影响主流程。';
  }
  if (isCppExecutor(task.executor)) {
    return '当前低时延 C++ 模式尚未输出目标轨迹 ID，此规则暂不产出统计；配置仍可保存，基础告警会继续。';
  }
  if (!task.tracking_enabled) {
    return '当前任务未开启目标追踪，此规则暂不产出统计；配置仍可保存，基础告警会继续。';
  }
  if (task.post_process_enabled || task.pose_analysis_enabled || task.pose_intent_enabled) {
    return '当前任务同时使用业务脚本或姿态分析，此连续轨迹规则可能暂不产出统计；配置仍可保存，不影响主流程。';
  }
  return '';
}
