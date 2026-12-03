<script setup lang="ts">
import { computed } from "vue";
import FnButton from "./FnButton.vue";

const props = withDefaults(
  defineProps<{
    page: number;
    pageCount: number;
    label?: string;
  }>(),
  { label: "Pagination" },
);

const emit = defineEmits<{ "update:page": [page: number] }>();

const canPrev = computed(() => props.page > 1);
const canNext = computed(() => props.page < props.pageCount);

function go(next: number) {
  if (next < 1 || next > props.pageCount) return;
  emit("update:page", next);
}
</script>

<template>
  <nav :aria-label="label" class="flex items-center justify-between gap-3">
    <FnButton size="sm" tone="quiet" :disabled="!canPrev" @click="go(page - 1)">Previous</FnButton>
    <p class="text-sm tabular-nums text-text-secondary">{{ page }} / {{ pageCount }}</p>
    <FnButton size="sm" tone="quiet" :disabled="!canNext" @click="go(page + 1)">Next</FnButton>
  </nav>
</template>
