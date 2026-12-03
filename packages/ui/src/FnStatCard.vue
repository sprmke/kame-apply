<script setup lang="ts">
import FnIconTile from "./FnIconTile.vue";

withDefaults(
  defineProps<{
    label: string;
    value: string | number;
    hue?: "sky" | "violet" | "blue" | "yellow" | "mint";
    trend?: string;
    trendUp?: boolean;
  }>(),
  { hue: "violet" },
);
</script>

<template>
  <article
    class="flex flex-col gap-2 rounded-xl border border-border bg-surface p-3 shadow-[var(--shadow-card)] sm:flex-row sm:items-center sm:gap-4 sm:p-4"
  >
    <FnIconTile :hue="hue" size="sm">
      <slot name="icon" />
    </FnIconTile>
    <div class="min-w-0 flex-1">
      <p class="font-display text-stat font-semibold tabular-nums leading-none text-text">
        {{ value }}
      </p>
      <p class="mt-1 text-xs text-text-muted sm:mt-1.5 sm:text-sm">{{ label }}</p>
      <p
        v-if="trend"
        class="mt-1 text-xs font-semibold"
        :class="trendUp === false ? 'text-danger-700' : 'text-success-700'"
      >
        {{ trend }}
      </p>
    </div>
  </article>
</template>
