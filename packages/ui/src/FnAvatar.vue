<script setup lang="ts">
import { computed } from "vue";
import { tv, type VariantProps } from "tailwind-variants";

const avatar = tv({
  base: "inline-grid shrink-0 place-items-center overflow-hidden rounded-full bg-primary-100 font-display font-semibold text-primary-700",
  variants: {
    size: {
      sm: "size-9 text-xs",
      md: "size-11 text-sm",
      lg: "size-14 text-base",
    },
  },
  defaultVariants: { size: "md" },
});

const props = withDefaults(
  defineProps<{
    name?: string;
    src?: string;
    alt?: string;
    size?: VariantProps<typeof avatar>["size"];
  }>(),
  { size: "md" },
);

const initials = computed(() => {
  const parts = (props.name ?? "").trim().split(/\s+/).filter(Boolean);
  if (!parts.length) return "?";
  if (parts.length === 1) return parts[0]!.slice(0, 2).toUpperCase();
  return `${parts[0]![0] ?? ""}${parts[1]![0] ?? ""}`.toUpperCase();
});
</script>

<template>
  <span :class="avatar({ size })" role="img" :aria-label="alt ?? name ?? 'Avatar'">
    <img v-if="src" :src="src" :alt="alt ?? ''" class="size-full object-cover" />
    <span v-else aria-hidden="true">{{ initials }}</span>
  </span>
</template>
