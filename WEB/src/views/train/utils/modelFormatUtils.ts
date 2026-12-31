/**
 * 模型权重格式统一解析。
 * 显示角标、下载格式、导出格式都以此为准，避免「标签写 ONNX、下到手是 .pt」这类口径不一致。
 */

export type ModelFormatKey = 'pt' | 'onnx' | 'engine' | 'rknn' | 'bmodel' | 'om' | 'openvino' | 'torchscript' | 'tflite';

export interface ModelFormatMeta {
  label: string;
  ext: string;
}

export interface ModelFormatOption extends ModelFormatMeta {
  key: ModelFormatKey;
}

const FORMAT_META: Record<ModelFormatKey, ModelFormatMeta> = {
  pt: { label: 'PyTorch', ext: '.pt' },
  onnx: { label: 'ONNX', ext: '.onnx' },
  engine: { label: 'TensorRT', ext: '.engine' },
  rknn: { label: 'RKNN', ext: '.rknn' },
  bmodel: { label: 'BModel', ext: '.bmodel' },
  om: { label: 'Ascend OM', ext: '.om' },
  openvino: { label: 'OpenVINO', ext: '.zip' },
  torchscript: { label: 'TorchScript', ext: '.torchscript' },
  tflite: { label: 'TensorFlow Lite', ext: '.tflite' },
};

/** 取路径真实后缀：MinIO 路径的真实文件名在 prefix 参数里，不能直接对 URL path 取后缀 */
export function modelFileSuffix(path?: string | null): string {
  const raw = String(path || '').trim();
  if (!raw) return '';
  let candidate = raw;
  try {
    const url = new URL(raw, 'http://localhost');
    const prefix = url.searchParams.get('prefix');
    candidate = prefix || url.pathname || raw;
  } catch (e) {
    candidate = raw;
  }
  const lower = candidate.toLowerCase();
  const idx = lower.lastIndexOf('.');
  return idx >= 0 ? lower.slice(idx) : '';
}

/** 由权重路径判断格式 */
export function formatFromPath(path?: string | null): ModelFormatKey | null {
  if (!path) return null;
  const suffix = modelFileSuffix(path);
  if (suffix === '.pt' || suffix === '.pth') return 'pt';
  if (suffix === '.onnx') return 'onnx';
  if (suffix === '.engine' || suffix === '.plan' || suffix === '.trt') return 'engine';
  if (suffix === '.rknn') return 'rknn';
  if (suffix === '.bmodel') return 'bmodel';
  if (suffix === '.om') return 'om';
  if (suffix === '.torchscript') return 'torchscript';
  if (suffix === '.tflite') return 'tflite';
  if (String(path).toLowerCase().includes('openvino')) return 'openvino';
  return null;
}

/** 该模型实际可下载/可导出的全部格式；排序与下载默认口径一致（主权重优先） */
export function resolveModelFormats(record: any): ModelFormatOption[] {
  const seen = new Set<ModelFormatKey>();
  const result: ModelFormatOption[] = [];
  const push = (key: ModelFormatKey | null) => {
    if (!key || seen.has(key)) return;
    seen.add(key);
    result.push({ key, ...FORMAT_META[key] });
  };
  // 主权重优先，其次导出件（OpenVINO 是目录产物，不支持单文件下载，故不列入）
  push(formatFromPath(record?.model_path));
  push(formatFromPath(record?.onnx_model_path));
  push(formatFromPath(record?.tensorrt_model_path));
  push(formatFromPath(record?.rknn_model_path));
  push(formatFromPath(record?.bmodel_path));
  push(formatFromPath(record?.om_model_path));
  push(formatFromPath(record?.torchscript_model_path));
  return result;
}

/** 卡片角标展示的主格式；无权重文件时返回 null */
export function getPrimaryModelFormat(record: any): ModelFormatOption | null {
  return resolveModelFormats(record)[0] || null;
}

export function getModelFormatMeta(key?: ModelFormatKey | null): ModelFormatMeta | null {
  return key ? FORMAT_META[key] || null : null;
}