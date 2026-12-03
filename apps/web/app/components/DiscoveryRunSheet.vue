<script setup lang="ts">
import { listJobsApiV1JobsGet, type BoardJobRead } from "@kame/api-client";
import { FnButton, FnDialog } from "@kame/ui";
import { useQuery } from "@tanstack/vue-query";
import type { DiscoveryPhase, DiscoveryProgress } from "~/stores/discovery";
import { useWorkspaceStore } from "~/stores/workspace";

const open = defineModel<boolean>("open", { default: false });

const props = defineProps<{
  trackId: string;
  phase: DiscoveryPhase;
  progress: DiscoveryProgress | null;
  seconds: number;
  newCount: number;
  errorMessage: string | null;
}>();

const emit = defineEmits<{
  reviewNew: [];
  viewAll: [];
  findAgain: [];
  stop: [];
}>();

const { t } = useI18n();
const ws = useWorkspaceStore();

const title = computed(() => {
  if (props.phase === "searching") return t("tracks.sheetSearchingTitle");
  if (props.phase === "error") return t("tracks.sheetErrorTitle");
  if (props.newCount > 0) return t("tracks.sheetDoneNewTitle", props.newCount);
  return t("tracks.sheetDoneZeroTitle");
});

const searchUnconfigured = computed(() => {
  const list = (props.progress as { search_unconfigured?: string[] } | null)?.search_unconfigured;
  return Array.isArray(list) && list.length > 0;
});

const description = computed(() => {
  if (props.phase === "searching") return t("tracks.sheetSearchingBody");
  if (props.phase === "error") return props.errorMessage || t("tracks.sheetErrorBody");
  if (props.newCount > 0) return t("tracks.sheetDoneNewBody", props.newCount);
  if (searchUnconfigured.value) return t("tracks.sheetDoneNeedsSourcesBody");
  if ((props.progress?.jobs_found ?? 0) > 0) return t("tracks.sheetDoneFilteredBody");
  return t("tracks.sheetDoneZeroBody");
});

const qualitySummary = computed(() => {
  if (!props.progress || props.phase !== "done") return "";
  return t("tracks.sourceQuality", {
    employers: props.progress.unique_employers ?? 0,
    direct: Math.round((props.progress.direct_apply_share ?? 0) * 100),
  });
});

const liveJobs = useQuery({
  queryKey: computed(() => ["discovery-live-jobs", ws.currentId, props.trackId]),
  queryFn: async () => {
    const { data } = await listJobsApiV1JobsGet({
      query: {
        track_id: props.trackId,
        include_not_eligible: false,
        sort: "newest",
        limit: 8,
      },
      throwOnError: true,
    });
    return (data ?? []) as BoardJobRead[];
  },
  enabled: computed(() => Boolean(ws.currentId && props.trackId && open.value)),
  refetchInterval: computed(() => (props.phase === "searching" ? 2000 : false)),
});

const liveRows = computed(() => liveJobs.data.value ?? []);
</script>

<template>
  <FnDialog
    v-model:open="open"
    size="lg"
    :title="title"
    :description="description"
    :close-label="t('common.close')"
  >
    <div class="flex flex-col gap-4 text-sm text-text-secondary">
      <template v-if="phase === 'searching'">
        <p class="inline-flex items-center gap-2 font-semibold text-text">
          <span class="size-2 animate-pulse rounded-full bg-text-secondary" aria-hidden="true" />
          {{ t("tracks.searchingBoards") }} · {{ seconds }}s
        </p>
        <p v-if="progress">
          {{
            t("tracks.runProgress", {
              boards: progress.boards_checked ?? 0,
              found: progress.jobs_found ?? 0,
              new: progress.jobs_new ?? 0,
              linked: progress.linked ?? 0,
            })
          }}
        </p>
        <p class="text-text-muted">{{ t("tracks.sheetSearchingHint") }}</p>

        <div v-if="liveRows.length" class="rounded-xl border border-border bg-canvas">
          <p class="border-b border-border px-3 py-2 text-xs font-semibold text-text-muted">
            {{ t("tracks.sheetLiveFound") }}
          </p>
          <ul class="divide-y divide-border">
            <li v-for="job in liveRows" :key="job.id" class="px-3 py-2">
              <p class="font-semibold text-text">{{ job.title }}</p>
              <p class="text-xs text-text-secondary">
                {{ job.company_name }}
                <span v-if="job.found_at"> · {{ t("jobs.foundJustNow") }} </span>
              </p>
            </li>
          </ul>
        </div>
      </template>

      <template v-else-if="phase === 'done' && newCount > 0">
        <p class="text-base font-semibold text-text">
          {{ t("tracks.sheetDoneNewSummary", newCount) }}
        </p>
        <p v-if="progress">
          {{
            t("tracks.runProgress", {
              boards: progress.boards_checked ?? 0,
              found: progress.jobs_found ?? 0,
              new: progress.jobs_new ?? 0,
              linked: progress.linked ?? 0,
            })
          }}
        </p>
        <p v-if="qualitySummary">{{ qualitySummary }}</p>
        <p v-if="progress?.source_concentration_warning" class="text-primary-700">
          {{ t("tracks.sourceConcentration") }}
        </p>
        <ul v-if="liveRows.length" class="divide-y divide-border rounded-xl border border-border">
          <li v-for="job in liveRows.slice(0, 5)" :key="job.id" class="px-3 py-2">
            <p class="font-semibold text-text">{{ job.title }}</p>
            <p class="text-xs text-text-secondary">{{ job.company_name }}</p>
          </li>
        </ul>
      </template>

      <template v-else-if="phase === 'done'">
        <p v-if="qualitySummary">{{ qualitySummary }}</p>
        <p v-if="progress?.source_concentration_warning" class="text-primary-700">
          {{ t("tracks.sourceConcentration") }}
        </p>
        <p v-if="searchUnconfigured">{{ t("tracks.sheetDoneNeedsSourcesHint") }}</p>
        <p v-else-if="(progress?.jobs_found ?? 0) > 0">{{ t("tracks.sheetDoneFilteredHint") }}</p>
        <p v-else>{{ t("tracks.sheetDoneZeroHint") }}</p>
        <NuxtLink
          v-if="searchUnconfigured"
          to="/settings/sources"
          class="font-semibold text-primary-700 underline underline-offset-2"
          @click="open = false"
        >
          {{ t("tracks.openSources") }}
        </NuxtLink>
        <NuxtLink
          v-else
          :to="`/tracks/${trackId}/look-for`"
          class="font-semibold text-primary-700 underline underline-offset-2"
          @click="open = false"
        >
          {{ t("tracks.tabCriteria") }}
        </NuxtLink>
      </template>

      <template v-else-if="phase === 'error'">
        <p class="text-danger-700">{{ errorMessage || t("tracks.sheetErrorBody") }}</p>
      </template>
    </div>

    <template #footer>
      <template v-if="phase === 'searching'">
        <FnButton tone="quiet" @click="emit('stop')">{{ t("tracks.sheetStop") }}</FnButton>
        <FnButton tone="primary" @click="open = false">{{ t("tracks.sheetKeepGoing") }}</FnButton>
      </template>
      <template v-else-if="phase === 'done' && newCount > 0">
        <FnButton tone="quiet" @click="emit('viewAll')">{{ t("tracks.viewMatches") }}</FnButton>
        <FnButton tone="primary" @click="emit('reviewNew')">
          {{ t("tracks.reviewNewMatches", newCount) }}
        </FnButton>
      </template>
      <template v-else-if="phase === 'done'">
        <FnButton tone="quiet" @click="emit('viewAll')">{{ t("tracks.viewMatches") }}</FnButton>
        <FnButton tone="primary" @click="emit('findAgain')">{{ t("jobs.findNow") }}</FnButton>
      </template>
      <template v-else-if="phase === 'error'">
        <FnButton tone="quiet" @click="open = false">{{ t("common.close") }}</FnButton>
        <FnButton tone="primary" @click="emit('findAgain')">{{ t("jobs.findNow") }}</FnButton>
      </template>
    </template>
  </FnDialog>
</template>
