<script setup lang="ts">
/** Decorative hand-drawn shapes for the public landing. Never carry meaning. */
withDefaults(defineProps<{ name?: "star" | "twinkle" | "triangle" | "arrow" | "squiggle" }>(), {
  name: "twinkle",
});
</script>

<template>
  <svg v-if="name === 'star'" viewBox="0 0 40 40" fill="currentColor" aria-hidden="true">
    <path
      d="M20 0c1.6 10.4 9.6 18.4 20 20-10.4 1.6-18.4 9.6-20 20-1.6-10.4-9.6-18.4-20-20C10.4 18.4 18.4 10.4 20 0Z"
    />
  </svg>
  <svg v-else-if="name === 'twinkle'" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
    <path d="M12 0c1 6.2 5.8 11 12 12-6.2 1-11 5.8-12 12-1-6.2-5.8-11-12-12C6.2 11 11 6.2 12 0Z" />
  </svg>
  <svg
    v-else-if="name === 'triangle'"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    stroke-width="2"
    stroke-linejoin="round"
    aria-hidden="true"
  >
    <path d="M12 3l9 16H3L12 3Z" />
  </svg>
  <svg
    v-else-if="name === 'arrow'"
    viewBox="0 0 96 96"
    fill="none"
    stroke="currentColor"
    stroke-width="2.5"
    stroke-linecap="round"
    stroke-linejoin="round"
    aria-hidden="true"
  >
    <path d="M8 22c18-16 40-6 42 10 2 15-15 23-26 11" />
    <path d="M24 43l-7 13 15 2" />
  </svg>
  <svg
    v-else
    viewBox="0 0 200 16"
    fill="none"
    stroke="currentColor"
    stroke-width="5"
    stroke-linecap="round"
    aria-hidden="true"
  >
    <path d="M2 11C40 3 70 14 102 8s64-6 96 3" />
  </svg>
</template>
