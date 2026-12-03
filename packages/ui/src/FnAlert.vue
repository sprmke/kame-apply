<script setup lang="ts">
import { tv, type VariantProps } from "tailwind-variants";

const alert = tv({
  base: "flex gap-3 rounded-xl border px-4 py-3 text-sm leading-6",
  variants: {
    tone: {
      info: "border-info-500/30 bg-info-500/10 text-text",
      success: "border-success-500/30 bg-success-500/10 text-text",
      warning: "border-warning-500/30 bg-warning-500/10 text-text",
      danger: "border-danger-500/30 bg-danger-500/10 text-text",
    },
  },
  defaultVariants: { tone: "info" },
});

defineProps<{
  tone?: VariantProps<typeof alert>["tone"];
  title?: string;
}>();
</script>

<template>
  <div role="alert" :class="alert({ tone })">
    <div class="flex min-w-0 flex-1 flex-col gap-1">
      <p v-if="title" class="font-bold text-text">{{ title }}</p>
      <div class="text-text-secondary">
        <slot />
      </div>
    </div>
  </div>
</template>
