<script setup lang="ts">
import { tv, type VariantProps } from "tailwind-variants";

const chip = tv({
  base: "inline-flex min-h-[28px] items-center gap-1.5 rounded-full border px-3 py-1 text-xs font-semibold",
  variants: {
    tone: {
      neutral: "border-border bg-surface-muted text-text-secondary",
      accent: "border-primary-200 bg-primary-50 text-primary-700",
      pencil: "border-dashed border-pencil bg-canvas text-pencil",
    },
  },
  defaultVariants: { tone: "neutral" },
});

defineProps<{
  tone?: VariantProps<typeof chip>["tone"];
  removable?: boolean;
  removeLabel?: string;
}>();
const emit = defineEmits<{ remove: [] }>();
</script>

<template>
  <span :class="chip({ tone })">
    <slot />
    <button
      v-if="removable"
      type="button"
      class="-my-2 -mr-2 grid size-11 place-items-center rounded-full text-text-secondary hover:bg-surface-muted focus-visible:outline-2 focus-visible:outline-primary-500"
      :aria-label="removeLabel"
      @click="emit('remove')"
    >
      <span aria-hidden="true">×</span>
    </button>
  </span>
</template>
