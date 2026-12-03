<script setup lang="ts">
import { tv, type VariantProps } from "tailwind-variants";

const item = tv({
  base: "flex min-h-11 w-full items-start gap-3 rounded-xl px-3 py-3 text-left transition-colors",
  variants: {
    tone: {
      plain: "bg-transparent",
      interactive:
        "hover:bg-surface-muted focus-visible:outline-2 focus-visible:outline-primary-500",
      selected: "bg-primary-50 text-primary-700",
    },
  },
  defaultVariants: { tone: "interactive" },
});

withDefaults(
  defineProps<{
    tone?: VariantProps<typeof item>["tone"];
    as?: "li" | "button" | "a";
    href?: string;
  }>(),
  { tone: "interactive", as: "li" },
);
</script>

<template>
  <component
    :is="as === 'a' ? 'a' : as"
    :href="as === 'a' ? href : undefined"
    :type="as === 'button' ? 'button' : undefined"
    :class="item({ tone })"
  >
    <div v-if="$slots.leading" class="mt-0.5 shrink-0">
      <slot name="leading" />
    </div>
    <div class="min-w-0 flex-1">
      <slot />
    </div>
    <div v-if="$slots.trailing" class="shrink-0 self-center">
      <slot name="trailing" />
    </div>
  </component>
</template>
