export const exportFormats: Record<string, { label: string; extension: string }> = {
  onnx: { label: 'ONNX', extension: '.onnx' },
  openvino: { label: 'Intel OpenVINO', extension: '.zip' },
  rk3568: { label: 'RK3568 · RKNN', extension: '.rknn' },
  rk3576: { label: 'RK3576 · RKNN', extension: '.rknn' },
  rk3588: { label: 'RK3588 · RKNN', extension: '.rknn' },
  bm1684: { label: 'BM1684 · BModel', extension: '.bmodel' },
  bm1688: { label: 'BM1688 · BModel', extension: '.bmodel' },
  ascend310b: { label: '昇腾 310B · OM', extension: '.om' },
  ascend310p: { label: '昇腾 310P · OM', extension: '.om' },
  ascend300v: { label: '昇腾 300V · OM', extension: '.om' },
  ascend300iduo: { label: '昇腾 300I DUO · OM', extension: '.om' },
  hi3519dv500: { label: 'Hi3519DV500 · SVP OM', extension: '.om' },
  hi3516dv500: { label: 'Hi3516DV500 · SVP OM', extension: '.om' },
  sunrise5: { label: '地瓜 RDK X5 · BPU', extension: '.bin' },
  nvidia: { label: 'NVIDIA · TensorRT', extension: '.engine' },
};

export function exportFormatLabel(target: string) {
  return exportFormats[target]?.label || target?.toUpperCase() || '--';
}

export const exportFormatOptions = Object.keys(exportFormats).map((value) => ({
  value,
  label: exportFormatLabel(value),
}));
