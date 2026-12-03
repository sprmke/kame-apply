<script setup lang="ts">
import { computed } from "vue";

const props = withDefaults(
  defineProps<{
    value: number;
    max?: number;
    label: string;
    showValue?: boolean;
  }>(),
  { max: 100, showValue: false },
);

const pct = computed(() => {
  const max = props.max > 0 ? props.max : 100;
  return Math.min(100, Math.max(0, (props.value / max) * 100));
});
</script>

<template>
  <div class="flex flex-col gap-2">
    <div class="flex items-center justify-between gap-2 text-sm">
      <span class="font-semibold text-text">{{ label }}</span>
      <span v-if="showValue" class="tabular-nums text-text-muted">{{ Math.round(pct) }}%</span>
    </div>
    <div
      role="progressbar"
      :aria-valuenow="value"
      :aria-valuemin="0"
      :aria-valuemax="max"
      :aria-label="label"
      class="h-2 overflow-hidden rounded-full bg-surface-muted"
    >
      <div
        class="h-full rounded-full bg-primary-500 transition-[width] duration-[var(--dur-steady)] ease-[var(--ease-steady)]"
        :style="{ width: `${pct}%` }"
      />
    </div>
  </div>
</template>
