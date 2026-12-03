<script setup lang="ts">
/** One sentence that states the result of the current values. */
defineProps<{ text: string; tone?: "neutral" | "accent" }>();
</script>

<template>
  <p
    class="flex items-start gap-2 rounded-lg px-3 py-2 text-sm leading-6"
    :class="
      tone === 'accent' ? 'bg-primary-50 text-primary-700' : 'bg-surface-muted text-text-secondary'
    "
  >
    <span aria-hidden="true" class="mt-0.5 shrink-0 text-xs text-primary-500">●</span>
    <span>{{ text }}</span>
  </p>
</template>
