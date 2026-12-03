<script setup lang="ts">
import {
  addCareersApiV1SourcesCareersPost,
  directoryStatsApiV1SourcesDirectoryStatsGet,
  sourceHealthApiV1SourcesHealthGet,
  type SourceHealthRead,
} from "@kame/api-client";
import { FnButton, FnField, FnInput, FnSkeleton, FnSkeletonGroup, useToast } from "@kame/ui";
import { useQuery, useQueryClient } from "@tanstack/vue-query";
import { useWorkspaceStore } from "~/stores/workspace";

definePageMeta({ layout: "default" });

const { t } = useI18n();
const toast = useToast();
const apiError = useApiError();
const ws = useWorkspaceStore();
const qc = useQueryClient();
const careersUrl = ref("");
const busy = ref(false);

const health = useQuery({
  queryKey: computed(() => ["source-health", ws.currentId]),
  queryFn: async () => {
    const { data } = await sourceHealthApiV1SourcesHealthGet({ throwOnError: true });
    return (data ?? []) as SourceHealthRead[];
  },
  enabled: computed(() => Boolean(ws.currentId) && ws.canManage),
});

const stats = useQuery({
  queryKey: computed(() => ["directory-stats", ws.currentId]),
  queryFn: async () => {
    const { data } = await directoryStatsApiV1SourcesDirectoryStatsGet({ throwOnError: true });
    return data;
  },
  enabled: computed(() => Boolean(ws.currentId)),
});

const rows = computed(() => health.data.value ?? []);
const loading = computed(() => health.isPending.value && !health.data.value);

function kindLabel(kind: string): string {
  if (kind === "search") return t("sources.kindApi");
  if (kind === "board") return t("sources.kindFeed");
  if (kind === "ats" || kind === "career_page") return t("sources.kindCareer");
  if (kind === "email") return t("sources.kindEmail");
  return t("sources.kindOther");
}

function accessLabel(source: SourceHealthRead): string {
  const commercial = String(source.meta?.commercial_use ?? "unknown");
  const access = String(source.meta?.candidate_access ?? "unknown");
  if (commercial === "restricted" || access === "paid") return t("sources.accessRestricted");
  if (commercial !== "approved" || access === "unknown") return t("sources.accessReview");
  if (access === "free_account") return t("sources.accessAccount");
  return t("sources.accessFree");
}

async function addCareers() {
  if (!careersUrl.value.trim()) return;
  busy.value = true;
  try {
    await addCareersApiV1SourcesCareersPost({
      body: { url: careersUrl.value.trim() },
      throwOnError: true,
    });
    careersUrl.value = "";
    await qc.invalidateQueries({ queryKey: ["directory-stats", ws.currentId] });
    toast.push({ title: t("common.saved"), tone: "neutral" });
  } catch (e) {
    toast.push({ title: apiError(e), tone: "danger" });
  } finally {
    busy.value = false;
  }
}
</script>

<template>
  <div class="flex flex-col gap-5">
    <PageHeader :title="t('sources.title')" :lede="t('settings.sourcesLede')" />
    <FnSkeleton v-if="stats.isPending.value" class="h-4 w-40" />
    <p v-else-if="stats.data.value" class="text-sm text-text-secondary">
      {{ t("sources.directoryLine", { n: stats.data.value.boards_active }) }}
    </p>
    <p class="text-sm leading-6 text-text-secondary">{{ t("sources.legend") }}</p>
    <form class="flex flex-wrap items-end gap-2" @submit.prevent="addCareers">
      <FnField v-slot="{ id }" :label="t('sources.careersLabel')" class="min-w-[16rem] flex-1">
        <FnInput :id="id" v-model="careersUrl" type="url" inputmode="url" required />
      </FnField>
      <FnButton type="submit" tone="primary" :disabled="busy">{{ t("sources.add") }}</FnButton>
    </form>
    <FnSkeletonGroup v-if="loading" :label="t('common.loading')">
      <ul class="divide-y divide-border border-y border-border">
        <li v-for="n in 4" :key="n" class="flex flex-wrap items-center gap-3 py-3 text-sm">
          <div class="flex min-w-0 flex-1 flex-col gap-2">
            <FnSkeleton class="h-4 w-2/5" />
            <FnSkeleton class="h-3 w-24" />
          </div>
          <FnSkeleton class="h-3.5 w-16" />
          <FnSkeleton class="h-3.5 w-14" />
          <FnSkeleton class="h-3.5 w-16" />
          <FnSkeleton class="h-3.5 w-16" />
        </li>
      </ul>
    </FnSkeletonGroup>
    <p v-else-if="health.isError.value" class="text-sm text-danger-700">
      {{ t("sources.loadError") }}
    </p>
    <p v-else-if="rows.length === 0" class="text-sm text-text-secondary">
      {{ t("sources.empty") }}
    </p>
    <ul v-else class="divide-y divide-border border-y border-border">
      <li
        v-for="s in rows"
        :key="s.id"
        class="flex flex-col gap-2 py-3 text-sm sm:flex-row sm:items-center sm:gap-3"
      >
        <div class="min-w-0 sm:flex-1">
          <p class="font-medium text-text">{{ s.name }}</p>
          <p class="text-xs text-text-secondary">{{ kindLabel(s.kind) }} · {{ accessLabel(s) }}</p>
        </div>
        <div class="grid grid-cols-2 gap-x-4 gap-y-1 sm:flex sm:flex-wrap sm:justify-end sm:gap-3">
          <span v-if="s.circuit_open" class="text-primary-700">{{ t("sources.circuit") }}</span>
          <span class="text-text-secondary">{{ t("sources.jobs") }} {{ s.jobs_ingested }}</span>
          <span class="text-text-secondary">{{ t("sources.errors") }} {{ s.error_count }}</span>
          <span class="text-text-secondary"
            >{{ t("sources.paywalls") }} {{ s.paywall_rejections }}</span
          >
          <span class="text-text-secondary"
            >{{ t("sources.latency") }}
            {{
              s.avg_latency_ms != null ? Math.round(s.avg_latency_ms) + " ms" : t("sources.noData")
            }}</span
          >
          <span class="text-text-secondary">{{ t("sources.blocks") }} {{ s.block_signals }}</span>
        </div>
      </li>
    </ul>
  </div>
</template>
