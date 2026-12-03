<script setup lang="ts">
export type BreadcrumbItem = { label: string; href?: string };

defineProps<{ items: BreadcrumbItem[]; label?: string }>();
</script>

<template>
  <nav :aria-label="label ?? 'Breadcrumb'" class="flex flex-wrap items-center gap-2 text-sm">
    <template v-for="(item, index) in items" :key="`${item.label}-${index}`">
      <span v-if="index > 0" class="text-text-muted" aria-hidden="true">/</span>
      <a
        v-if="item.href && index < items.length - 1"
        :href="item.href"
        class="font-semibold text-primary-700 hover:underline"
      >
        {{ item.label }}
      </a>
      <span
        v-else
        class="font-semibold text-text"
        :aria-current="index === items.length - 1 ? 'page' : undefined"
      >
        {{ item.label }}
      </span>
    </template>
  </nav>
</template>
