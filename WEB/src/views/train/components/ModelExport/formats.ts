export const exportFormats: Record<string, { label: string; extension: string }> = {
  onnx: { label: 'ONNX', extension: '.onnx' },
  openvino: { label: 'Intel OpenVINO', extension: '.zip' },
  rk3588: { label: 'RK3588 · RKNN', extension: '.rknn' },
  bm1684: { label: 'BM1684 · BModel', extension: '.bmodel' },
  bm1688: { label: 'BM1688 · BModel', extension: '.bmodel' },
  ascend310b: { label: '昇腾 310B · OM', extension: '.om' },
  ascend310p: { label: '昇腾 310P · OM', extension: '.om' },
  ascend300v: { label: '昇腾 300V · OM', extension: '.om' },
  nvidia: { label: 'NVIDIA · TensorRT', extension: '.engine' },
};

export function exportFormatLabel(target: string) {
  return exportFormats[target]?.label || target?.toUpperCase() || '--';
}

export const exportFormatOptions = Object.keys(exportFormats).map((value) => ({
  value,
  label: exportFormatLabel(value),
}));
