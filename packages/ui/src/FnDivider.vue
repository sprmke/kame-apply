<script setup lang="ts">
defineProps<{ label?: string }>();
</script>

<template>
  <div class="relative flex items-center py-2" role="separator" :aria-label="label">
    <span class="h-px flex-1 bg-border" />
    <span v-if="label" class="px-3 text-xs font-semibold text-text-muted uppercase">{{
      label
    }}</span>
    <span v-if="label" class="h-px flex-1 bg-border" />
  </div>
</template>
