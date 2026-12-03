<script setup lang="ts">
/** The gap plan lives in the Improve tab; keep old links working. */
const route = useRoute();
await navigateTo(`/tracks/${route.params.id}/improve`, { replace: true });
</script>

<template>
  <div />
</template>
