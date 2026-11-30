<template>
  <div class="video-placeholder inference-status">
    <SearchOutlined class="icon" />
    <span class="inference-status__title">{{ title }}</span>
    <div class="inference-status__track">
      <div
        class="inference-status__bar"
        :class="{ indeterminate: percent == null }"
        :style="percent == null ? undefined : { width: `${percent}%` }"
      ></div>
    </div>
    <span v-if="meta" class="inference-status__meta">{{ meta }}</span>
    <span v-if="hint" class="inference-status__hint">{{ hint }}</span>
  </div>
</template>

<script setup lang="ts">
import { SearchOutlined } from '@ant-design/icons-vue';

defineProps<{
  title: string;
  percent: number | null;
  meta?: string;
  hint?: string;
}>();
</script>

<style scoped lang="less">
.inference-status {
  gap: 14px;

  &__title {
    font-size: 16px;
    font-weight: 600;
    color: #212529;
  }

  &__track {
    width: min(420px, 86%);
    height: 8px;
    overflow: hidden;
    border-radius: 999px;
    background: #e9ecef;
  }

  &__bar {
    height: 100%;
    border-radius: 999px;
    background: #2c3e50;
    transition: width 0.35s ease;

    &.indeterminate {
      width: 38%;
      animation: inference-status-slide 1.2s ease-in-out infinite;
    }
  }

  &__meta {
    font-size: 13px;
    color: #495057;
  }

  &__hint {
    max-width: 460px;
    font-size: 12px;
    line-height: 1.5;
    text-align: center;
    color: #868e96;
  }
}

@keyframes inference-status-slide {
  0% {
    transform: translateX(-120%);
  }
  100% {
    transform: translateX(280%);
  }
}
</style>
