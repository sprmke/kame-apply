<script setup lang="ts">
/** Glossy 3D tile for the landing, in the Figma illustration style. */
withDefaults(
  defineProps<{
    icon: string;
    hue?: "mint" | "coral" | "violet" | "amber" | "sky";
    size?: "sm" | "md" | "lg";
  }>(),
  { hue: "coral", size: "md" },
);

const hueClass = {
  mint: "bg-tile-mint text-text",
  coral: "bg-primary-500 text-on-brand",
  violet: "bg-tile-violet text-white",
  amber: "bg-accent-400 text-text",
  sky: "bg-tile-sky text-text",
};

const sizeClass = {
  sm: "size-11 rounded-[14px]",
  md: "size-14 rounded-[18px]",
  lg: "size-20 rounded-[26px]",
};

const iconSize = { sm: 20, md: 26, lg: 36 };
</script>

<template>
  <span
    class="relative inline-grid shrink-0 place-items-center shadow-[0_16px_30px_rgba(58,26,16,0.18)]"
    :class="[hueClass[hue], sizeClass[size]]"
  >
    <span
      class="pointer-events-none absolute inset-x-[14%] top-[10%] h-[34%] rounded-full bg-white/30"
      aria-hidden="true"
    />
    <NavIcon :name="icon" :size="iconSize[size]" class="relative" />
    <span
      class="pointer-events-none absolute inset-x-[18%] bottom-[8%] h-[10%] rounded-full bg-black/15"
      aria-hidden="true"
    />
  </span>
</template>
