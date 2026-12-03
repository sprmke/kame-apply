<script setup lang="ts">
defineProps<{ title: string; lede?: string; eyebrow?: string }>();
</script>

<template>
  <header class="flex flex-col gap-2">
    <div class="flex flex-wrap items-center justify-between gap-x-4 gap-y-3">
      <div class="flex min-w-0 flex-col gap-1.5">
        <p v-if="eyebrow" class="text-caption font-semibold text-text-muted">
          {{ eyebrow }}
        </p>
        <h1 class="font-display text-h1 font-semibold leading-[1.2] tracking-[-0.02em] text-text">
          {{ title }}
        </h1>
      </div>
      <div
        v-if="$slots.actions || $slots.primary || $slots.secondary"
        class="flex w-full shrink-0 flex-wrap items-center gap-2 sm:w-auto sm:justify-end"
      >
        <slot name="primary" />
        <slot v-if="!$slots.primary" name="actions" />
        <div v-if="$slots.secondary" class="hidden flex-wrap items-center gap-2 md:flex">
          <slot name="secondary" />
        </div>
      </div>
    </div>
    <p v-if="lede" class="max-w-2xl text-base leading-relaxed text-text-secondary">
      {{ lede }}
    </p>
    <slot />
  </header>
</template>
