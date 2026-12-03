<script setup lang="ts">
import { TabsContent, TabsList, TabsRoot, TabsTrigger } from "reka-ui";

export type TabItem = { value: string; label: string };
const model = defineModel<string>();
defineProps<{ items: TabItem[]; label: string; variant?: "pill" | "underline" }>();
</script>

<template>
  <TabsRoot v-model="model">
    <TabsList
      :aria-label="label"
      class="flex w-fit max-w-full self-start gap-1 overflow-x-auto rounded-lg bg-surface-muted p-1"
      :class="
        variant === 'underline' ? 'rounded-none border-b border-border bg-transparent p-0' : ''
      "
    >
      <TabsTrigger
        v-for="t in items"
        :key="t.value"
        :value="t.value"
        class="min-h-11 rounded-md px-4 text-sm font-semibold text-text-secondary transition-colors hover:text-text focus-visible:outline-2 focus-visible:outline-primary-500 data-[state=active]:bg-surface data-[state=active]:text-primary-700 data-[state=active]:shadow-[var(--shadow-control)]"
        :class="
          variant === 'underline'
            ? 'rounded-none border-b-2 border-transparent px-3 data-[state=active]:border-primary-500 data-[state=active]:bg-transparent data-[state=active]:shadow-none'
            : ''
        "
      >
        {{ t.label }}
      </TabsTrigger>
    </TabsList>
    <TabsContent v-for="t in items" :key="t.value" :value="t.value" class="pt-5">
      <slot :name="t.value" />
    </TabsContent>
  </TabsRoot>
</template>
