<script setup lang="ts">
withDefaults(defineProps<{ label?: string; dense?: boolean }>(), { dense: false });
</script>

<template>
  <ul
    :aria-label="label"
    class="flex flex-col"
    :class="dense ? 'gap-0 divide-y divide-border' : 'gap-2'"
  >
    <slot />
  </ul>
</template>
