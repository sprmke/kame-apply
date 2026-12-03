<script setup lang="ts">
export type SegmentedItem = { value: string; label: string; disabled?: boolean };

const model = defineModel<string>();
defineProps<{ items: SegmentedItem[]; label: string }>();
</script>

<template>
  <div
    role="tablist"
    :aria-label="label"
    class="inline-flex w-fit max-w-full self-start gap-1 overflow-x-auto rounded-lg bg-surface-muted p-1"
  >
    <button
      v-for="item in items"
      :key="item.value"
      type="button"
      role="tab"
      class="min-h-11 shrink-0 rounded-md px-4 text-sm font-semibold whitespace-nowrap transition-colors focus-visible:outline-2 focus-visible:outline-primary-500 disabled:opacity-50"
      :class="
        model === item.value
          ? 'bg-surface text-primary-700 shadow-[var(--shadow-control)]'
          : 'text-text-secondary hover:text-text'
      "
      :aria-selected="model === item.value"
      :disabled="item.disabled"
      @click="model = item.value"
    >
      {{ item.label }}
    </button>
  </div>
</template>
