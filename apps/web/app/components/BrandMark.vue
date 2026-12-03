<script setup lang="ts">
/** Approved reference-backed identity. Regenerate with pnpm run brand:assets. */
withDefaults(defineProps<{ size?: number; wordmark?: boolean }>(), { size: 32, wordmark: false });
</script>

<template>
  <span class="inline-flex items-center" :class="wordmark ? 'gap-1.5' : 'gap-2.5'">
    <img
      src="/logo-mark.png"
      :width="wordmark ? 32 : size"
      :height="wordmark ? 32 : size"
      alt=""
      class="shrink-0"
      draggable="false"
      aria-hidden="true"
    />
    <span
      v-if="wordmark"
      class="font-display text-[1.125rem] leading-none font-bold tracking-[-0.01em] text-text"
      >{{ $t("app.name") }}</span
    >
  </span>
</template>
