<script setup lang="ts">
import { FnIconTile } from "@kame/ui";

defineProps<{ name: string; phase: number }>();
const { t } = useI18n();
</script>

<template>
  <section class="container-content flex flex-col gap-4">
    <PageHeader :title="name" />
    <div
      class="flex flex-col items-start gap-4 rounded-xl border border-dashed border-border bg-surface p-8"
    >
      <FnIconTile hue="violet" size="md">
        <NavIcon name="ph:hammer" :size="22" />
      </FnIconTile>
      <p class="font-display text-h3 font-semibold text-text">{{ t("placeholder.title") }}</p>
      <p class="text-text-secondary">{{ t("placeholder.phase", { n: phase }) }}</p>
    </div>
  </section>
</template>
