<script setup lang="ts">
import { computed } from "vue";
import { tv, type VariantProps } from "tailwind-variants";

const tile = tv({
  base: "inline-flex shrink-0 items-center justify-center shadow-[var(--shadow-tile)]",
  variants: {
    hue: {
      sky: "bg-[color-mix(in_srgb,var(--tile-sky)_20%,transparent)] text-tile-sky",
      violet: "bg-[color-mix(in_srgb,var(--tile-violet)_20%,transparent)] text-tile-violet",
      blue: "bg-[color-mix(in_srgb,var(--tile-blue)_20%,transparent)] text-tile-blue",
      yellow: "bg-[color-mix(in_srgb,var(--tile-yellow)_20%,transparent)] text-tile-yellow",
      mint: "bg-[color-mix(in_srgb,var(--tile-mint)_20%,transparent)] text-tile-mint",
    },
    size: {
      sm: "size-10 rounded-[12px] text-base",
      md: "size-12 rounded-[15px] text-xl",
      lg: "size-16 rounded-[20px] text-2xl",
    },
  },
  defaultVariants: { hue: "violet", size: "md" },
});

type Props = {
  hue?: VariantProps<typeof tile>["hue"];
  size?: VariantProps<typeof tile>["size"];
  label?: string;
};
const props = withDefaults(defineProps<Props>(), { hue: "violet", size: "md" });

const ariaHidden = computed(() => (props.label ? undefined : true));
</script>

<template>
  <span
    :class="tile({ hue: props.hue, size: props.size })"
    :aria-hidden="ariaHidden"
    :role="props.label ? 'img' : undefined"
    :aria-label="props.label"
  >
    <slot />
  </span>
</template>
