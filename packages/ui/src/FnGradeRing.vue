<script setup lang="ts">
import { computed } from "vue";

/** Grade as a Poppins number inside a primary donut ring. */
const props = withDefaults(
  defineProps<{
    grade: string;
    from?: string;
    simulationLabel: string;
    size?: "sm" | "md" | "lg";
  }>(),
  { size: "md" },
);

const dim = computed(() => ({ sm: 40, md: 64, lg: 96 })[props.size]);
const stroke = computed(() => ({ sm: 3, md: 4, lg: 5 })[props.size]);
const font = computed(() => ({ sm: "text-sm", md: "text-lg", lg: "text-2xl" })[props.size]);
const radius = 42;
const circumference = 2 * Math.PI * radius;
</script>

<template>
  <span class="inline-flex items-center gap-2">
    <span v-if="from" class="font-display text-text-muted line-through decoration-1">{{
      from
    }}</span>
    <span v-if="from" aria-hidden="true" class="text-text-muted">→</span>
    <span
      class="relative grid place-items-center"
      :style="{ width: `${dim}px`, height: `${dim}px` }"
    >
      <svg class="absolute inset-0 size-full" viewBox="0 0 100 100" aria-hidden="true">
        <circle
          cx="50"
          cy="50"
          :r="radius"
          fill="none"
          class="stroke-primary-100"
          :stroke-width="stroke"
        />
        <circle
          cx="50"
          cy="50"
          :r="radius"
          fill="none"
          class="stroke-primary-500"
          :stroke-width="stroke"
          stroke-linecap="round"
          :stroke-dasharray="`${circumference * 0.72} ${circumference}`"
          transform="rotate(-90 50 50)"
        />
      </svg>
      <span class="font-display font-semibold tabular-nums text-text" :class="font">{{
        grade
      }}</span>
    </span>
    <span class="text-xs text-text-muted">{{ simulationLabel }}</span>
  </span>
</template>
