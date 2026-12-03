<script setup lang="ts">
/** Risk is a level with a glyph and a word, never color alone. */
const props = defineProps<{ level: "clear" | "caution" | "danger"; label: string }>();
const glyph = { clear: "✓", caution: "!", danger: "✕" } as const;
const tone = {
  clear: "bg-surface text-success-700 ring-1 ring-inset ring-success-500/35",
  caution: "bg-surface text-warning-700 ring-1 ring-inset ring-warning-500/40",
  danger: "bg-surface text-danger-700 ring-1 ring-inset ring-danger-500/35",
} as const;
</script>

<template>
  <span
    class="inline-flex items-center gap-1.5 rounded-[10px] px-3 py-1 text-caption font-bold"
    :class="tone[props.level]"
    :data-level="props.level"
  >
    <span aria-hidden="true">{{ glyph[props.level] }}</span>
    <span>{{ label }}</span>
  </span>
</template>
