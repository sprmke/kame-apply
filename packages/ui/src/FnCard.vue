<script setup lang="ts">
import { tv, type VariantProps } from "tailwind-variants";

const card = tv({
  base: "flex flex-col rounded-xl border border-border bg-surface shadow-[var(--shadow-card)]",
  variants: {
    tone: {
      plain: "",
      interactive:
        "transition-shadow duration-[var(--dur-steady)] ease-[var(--ease-out-soft)] hover:shadow-[var(--shadow-float)] focus-within:ring-2 focus-within:ring-primary-100",
      selected: "border-primary-500 ring-2 ring-primary-100",
    },
    padding: {
      none: "p-0",
      sm: "p-4",
      md: "p-4 sm:p-5",
    },
  },
  defaultVariants: { tone: "plain", padding: "md" },
});

type Props = {
  tone?: VariantProps<typeof card>["tone"];
  padding?: VariantProps<typeof card>["padding"];
  as?: "article" | "div" | "section" | "li";
};
const props = withDefaults(defineProps<Props>(), {
  tone: "plain",
  padding: "md",
  as: "article",
});
</script>

<template>
  <component :is="props.as" :class="card({ tone: props.tone, padding: props.padding })">
    <header v-if="$slots.header" class="mb-3 flex items-start justify-between gap-3">
      <slot name="header" />
    </header>
    <div class="min-w-0 flex-1">
      <slot />
    </div>
    <footer v-if="$slots.footer" class="mt-4 flex flex-wrap items-center gap-2">
      <slot name="footer" />
    </footer>
  </component>
</template>
