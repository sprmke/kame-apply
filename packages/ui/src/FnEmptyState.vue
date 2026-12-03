<script setup lang="ts">
/** Empty, error, and no-results: icon tile, one line, one action. */
withDefaults(defineProps<{ title: string; body?: string; tone?: "neutral" | "danger" }>(), {
  tone: "neutral",
});
</script>

<template>
  <div
    class="flex flex-col items-start gap-4 rounded-xl border border-dashed border-border bg-surface px-5 py-8"
  >
    <div v-if="$slots.icon" class="text-primary-500">
      <slot name="icon" />
    </div>
    <div class="flex flex-col gap-1">
      <p
        class="font-display text-h3 font-semibold text-text"
        :class="tone === 'danger' ? 'text-danger-700' : ''"
      >
        {{ title }}
      </p>
      <p v-if="body" class="max-w-prose text-sm leading-6 text-text-secondary">{{ body }}</p>
    </div>
    <div v-if="$slots.default" class="flex flex-wrap items-center gap-2">
      <slot />
    </div>
  </div>
</template>
