<script lang="ts" setup>
import type { Ref } from 'vue';
import { computed, onMounted, onUnmounted, ref, watch } from 'vue';
import { Spin } from 'ant-design-vue';
import { useECharts } from '@/hooks/web/useECharts';
import { formatToDateTime } from '@/utils/dateUtil';
import { getNodeBandwidthTrend, type NodeBandwidthTrendVO } from '@/api/device/node';
import { NODE_BANDWIDTH } from '../../utils/constants';
import { formatStorageBytes } from '../../utils/clusterMetrics';

defineOptions({ name: 'NodeBandwidthPanel' });

const props = defineProps<{
  nodeId?: number | null;
}>();

const loading = ref(false);
const data = ref<NodeBandwidthTrendVO>({ points: [] });

const chartRef = ref<HTMLDivElement | null>(null);
const { setOptions } = useECharts(chartRef as Ref<HTMLDivElement>);

let refreshTimer: ReturnType<typeof setInterval> | null = null;
let requestSeq = 0;

const points = computed(() => data.value.points ?? []);
const hasData = computed(() => points.value.length > 0);

const capacityKbps = computed(() => data.value.uplinkTotalKbps ?? null);
const txKbps = computed(() => data.value.txKbps ?? null);
const txPercent = computed(() => {
  if (capacityKbps.value == null || capacityKbps.value <= 0 || txKbps.value == null) return null;
  return (txKbps.value / capacityKbps.value) * 100;
});
const hasAvailable = computed(() => points.value.some((p) => p.availableKbps != null));

function formatMbps(kbps?: number | null): string {
  if (kbps == null) return '—';
  if (kbps >= 1000) return `${(kbps / 1000).toFixed(1)} Mbps`;
  return `${Math.round(kbps)} kbps`;
}

function toMbps(kbps?: number | null): number | null {
  if (kbps == null) return null;
  return Number((kbps / 1000).toFixed(3));
}

const tiles = computed(() => [
  {
    key: 'capacity',
    label: NODE_BANDWIDTH.capacity,
    value: formatMbps(capacityKbps.value),
    hint: NODE_BANDWIDTH.capacityHint(data.value.uplinkDev),
  },
  {
    key: 'tx',
    label: NODE_BANDWIDTH.tx,
    value: formatMbps(txKbps.value),
    hint: NODE_BANDWIDTH.txHint(txPercent.value),
  },
  {
    key: 'tier',
    label: NODE_BANDWIDTH.tier,
    value: NODE_BANDWIDTH.tierValue(data.value.tier, data.value.tierName),
    hint: NODE_BANDWIDTH.tierHint(data.value.poolKbps),
  },
  {
    key: 'backfill',
    label: NODE_BANDWIDTH.backfill,
    value: data.value.backfillBytes == null ? '—' : formatStorageBytes(data.value.backfillBytes),
    hint: NODE_BANDWIDTH.backfillHint(data.value.p3RateKbps),
  },
]);

const lastSampleText = computed(() => {
  const at = data.value.collectedAt ?? points.value[points.value.length - 1]?.collectedAt;
  return at == null ? '—' : formatToDateTime(at, 'MM-DD HH:mm:ss');
});

function buildChartOptions() {
  const list = points.value;
  const times = list.map((p) =>
    p.collectedAt == null ? '' : formatToDateTime(p.collectedAt, 'HH:mm'),
  );
  const series: Record<string, unknown>[] = [
    {
      name: NODE_BANDWIDTH.seriesCapacity,
      type: 'line',
      step: 'end',
      showSymbol: false,
      lineStyle: { width: 2, color: '#722ed1', type: 'dashed' },
      itemStyle: { color: '#722ed1' },
      data: list.map((p) => toMbps(p.uplinkTotalKbps ?? capacityKbps.value)),
    },
    {
      name: NODE_BANDWIDTH.seriesTx,
      type: 'line',
      smooth: true,
      showSymbol: false,
      areaStyle: { opacity: 0.08 },
      lineStyle: { width: 2, color: '#52c41a' },
      itemStyle: { color: '#52c41a' },
      data: list.map((p) => toMbps(p.txKbps)),
    },
  ];
  if (hasAvailable.value) {
    series.push({
      name: NODE_BANDWIDTH.seriesAvailable,
      type: 'line',
      smooth: true,
      showSymbol: false,
      lineStyle: { width: 1, color: '#faad14', type: 'dotted' },
      itemStyle: { color: '#faad14' },
      data: list.map((p) => toMbps(p.availableKbps)),
    });
  }

  return {
    backgroundColor: 'transparent',
    tooltip: {
      trigger: 'axis',
      valueFormatter: (value: unknown) =>
        value == null || Number.isNaN(Number(value)) ? '—' : `${value} Mbps`,
    },
    legend: {
      top: 0,
      left: 'center',
      itemWidth: 14,
      itemHeight: 8,
      textStyle: { color: '#595959', fontSize: 12 },
    },
    grid: { left: 52, right: 16, top: 34, bottom: 26 },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: times,
      axisLine: { lineStyle: { color: '#e8e8e8' } },
      axisLabel: { color: '#8c8c8c', fontSize: 11 },
    },
    yAxis: {
      type: 'value',
      min: 0,
      name: 'Mbps',
      nameTextStyle: { color: '#8c8c8c', fontSize: 11 },
      axisLabel: { color: '#8c8c8c', fontSize: 11 },
      splitLine: { lineStyle: { color: '#f5f5f5', type: 'dashed' } },
    },
    series,
  };
}

async function load() {
  const nodeId = props.nodeId;
  if (nodeId == null) {
    data.value = { points: [] };
    return;
  }
  const seq = ++requestSeq;
  loading.value = true;
  try {
    const result = await getNodeBandwidthTrend({ nodeId, minutes: 60, maxPoints: 120 });
    if (seq !== requestSeq) return;
    data.value = result.points?.length ? result : { ...result, points: [] };
    setOptions(buildChartOptions(), true);
  } finally {
    if (seq === requestSeq) loading.value = false;
  }
}

watch(
  () => props.nodeId,
  () => {
    data.value = { points: [] };
    setOptions({ series: [] }, true);
    load();
  },
  { immediate: true },
);

onMounted(() => {
  refreshTimer = setInterval(() => {
    load();
  }, 60000);
});

onUnmounted(() => {
  if (refreshTimer) {
    clearInterval(refreshTimer);
    refreshTimer = null;
  }
});
</script>

<template>
  <Spin :spinning="loading">
    <div class="bandwidth-panel">
      <div class="bandwidth-panel__head">
        <h4>{{ NODE_BANDWIDTH.section }}</h4>
        <span class="bandwidth-panel__hint">{{ NODE_BANDWIDTH.refreshHint(lastSampleText) }}</span>
      </div>

      <div class="bandwidth-grid">
        <div v-for="item in tiles" :key="item.key" class="bandwidth-card">
          <span class="bandwidth-card__label">{{ item.label }}</span>
          <strong class="bandwidth-card__value">{{ item.value }}</strong>
          <span class="bandwidth-card__hint">{{ item.hint }}</span>
        </div>
      </div>

      <div v-show="hasData" ref="chartRef" class="bandwidth-chart" />
      <div v-if="!hasData" class="bandwidth-panel__empty">{{ NODE_BANDWIDTH.empty }}</div>
      <p v-else class="bandwidth-panel__note">{{ NODE_BANDWIDTH.hint }}</p>
    </div>
  </Spin>
</template>

<style lang="less" scoped>
.bandwidth-panel {
  margin-top: 8px;
}

.bandwidth-panel__head {
  display: flex;
  align-items: baseline;
  gap: 10px;
  margin-bottom: 12px;

  h4 {
    margin: 0;
    font-size: 14px;
    font-weight: 600;
    color: #262626;
  }
}

.bandwidth-panel__hint {
  font-size: 12px;
  color: #8c8c8c;
}

.bandwidth-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
  margin-bottom: 12px;
}

.bandwidth-card {
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding: 14px 16px;
  background: #fafafa;
  border: 1px solid #f0f0f0;
  border-radius: 8px;
}

.bandwidth-card__label {
  font-size: 12px;
  color: #8c8c8c;
}

.bandwidth-card__value {
  font-size: 16px;
  font-weight: 600;
  color: #262626;
  font-variant-numeric: tabular-nums;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.bandwidth-card__hint {
  font-size: 12px;
  color: #8c8c8c;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.bandwidth-chart {
  width: 100%;
  height: 240px;
}

.bandwidth-panel__empty {
  padding: 24px 16px;
  text-align: center;
  font-size: 13px;
  color: #8c8c8c;
  background: #fafafa;
  border: 1px dashed #e8e8e8;
  border-radius: 8px;
}

.bandwidth-panel__note {
  margin: 6px 0 0;
  font-size: 12px;
  line-height: 1.5;
  color: #8c8c8c;
}

@media (max-width: 900px) {
  .bandwidth-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>
