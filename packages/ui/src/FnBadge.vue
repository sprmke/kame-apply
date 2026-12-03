<script setup lang="ts">
import { tv, type VariantProps } from "tailwind-variants";

const badge = tv({
  base: "inline-flex items-center gap-1.5 rounded-[10px] px-2.5 py-1 text-caption font-semibold normal-case",
  variants: {
    tone: {
      neutral: "bg-surface-muted text-text-secondary",
      primary: "bg-primary-50 text-primary-700",
      accent: "bg-[color-mix(in_srgb,var(--accent-400)_18%,transparent)] text-accent-700",
      info: "bg-[color-mix(in_srgb,var(--info-500)_12%,transparent)] text-info-700",
      // Surface fill + thin ring keeps Saasto soft chips while text hits AA on white.
      success: "bg-surface text-success-700 ring-1 ring-inset ring-success-500/35",
      warning: "bg-surface text-warning-700 ring-1 ring-inset ring-warning-500/40",
      danger: "bg-surface text-danger-700 ring-1 ring-inset ring-danger-500/35",
    },
  },
  defaultVariants: { tone: "neutral" },
});

type Props = { tone?: VariantProps<typeof badge>["tone"] };
const props = withDefaults(defineProps<Props>(), { tone: "neutral" });
</script>

<template>
  <span :class="badge({ tone: props.tone })">
    <slot />
  </span>
</template>
