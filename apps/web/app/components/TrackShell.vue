<script setup lang="ts">
import {
  getTrackApiV1TracksTrackIdGet,
  listJobsApiV1JobsGet,
  runHistoryApiV1TracksTrackIdRunsGet,
  type DiscoveryRunHistoryRead,
  type TrackDetail,
} from "@kame/api-client";
import {
  FnBadge,
  FnButton,
  FnIconTile,
  FnSkeleton,
  FnSkeletonGroup,
  FnStatCard,
  useToast,
} from "@kame/ui";
import { useQuery, useQueryClient } from "@tanstack/vue-query";
import { useDiscoveryRun } from "~/composables/useDiscoveryRun";
import { trackIconName, trackTileHue } from "~/composables/useTrackTileHue";
import { useWorkspaceStore } from "~/stores/workspace";

/** Header and section nav shared by the search tabs. */
const props = defineProps<{ trackId: string }>();

const route = useRoute();
const { t } = useI18n();
const toast = useToast();
const apiError = useApiError();
const ws = useWorkspaceStore();
const qc = useQueryClient();
const fmt = useFormat();

const detail = useQuery({
  queryKey: computed(() => ["track", ws.currentId, props.trackId]),
  queryFn: async () => {
    const { data } = await getTrackApiV1TracksTrackIdGet({
      path: { track_id: props.trackId },
      throwOnError: true,
    });
    return data as TrackDetail;
  },
  enabled: computed(() => Boolean(ws.currentId && props.trackId)),
});

const runs = useQuery({
  queryKey: computed(() => ["track-runs", ws.currentId, props.trackId]),
  queryFn: async () => {
    const { data } = await runHistoryApiV1TracksTrackIdRunsGet({
      path: { track_id: props.trackId },
      throwOnError: true,
    });
    return (data ?? []) as DiscoveryRunHistoryRead[];
  },
  enabled: computed(() => Boolean(ws.currentId && props.trackId)),
  refetchInterval: 15_000,
});

const matchPreview = useQuery({
  queryKey: computed(() => ["track-shell-matches", ws.currentId, props.trackId]),
  queryFn: async () => {
    const { data } = await listJobsApiV1JobsGet({
      query: {
        track_id: props.trackId,
        include_not_eligible: false,
        sort: "score",
        limit: 200,
      },
      throwOnError: true,
    });
    return data ?? [];
  },
  enabled: computed(() => Boolean(ws.currentId && props.trackId)),
});

const track = computed(() => detail.data.value ?? null);
const trackName = computed(() => track.value?.name ?? "");
const loading = computed(
  () => !ws.loaded || detail.isPending.value || (detail.isFetching.value && !track.value),
);
const tileHue = computed(() => trackTileHue(track.value?.color_hue));
const paused = computed(() => track.value?.status === "paused");
const iconName = computed(() => trackIconName(track.value?.icon));

const lastRun = computed(() => runs.data.value?.[0] ?? null);
const lastRunNew = computed(() => {
  const progress = lastRun.value?.progress as Record<string, unknown> | undefined;
  return Number(progress?.linked ?? 0);
});
const matchCount = computed(() => matchPreview.data.value?.length ?? 0);
const shortlisted = computed(
  () => matchPreview.data.value?.filter((j) => j.status === "shortlisted").length ?? 0,
);

const searchingProxy = ref(false);
const { phase, errorMessage, searching, start, openSheet } = useDiscoveryRun({
  trackId: computed(() => props.trackId),
  trackName,
  lastRun,
  onSettled: async () => {
    await qc.invalidateQueries({ queryKey: ["track-runs", ws.currentId, props.trackId] });
    await qc.invalidateQueries({ queryKey: ["track-match-preview", ws.currentId, props.trackId] });
    await qc.invalidateQueries({ queryKey: ["track-shell-matches", ws.currentId, props.trackId] });
    await qc.invalidateQueries({ queryKey: ["jobs-board", ws.currentId] });
  },
});

watch(
  searching,
  (value) => {
    searchingProxy.value = value;
  },
  { immediate: true },
);

async function runNow() {
  await start(apiError);
  if (phase.value === "error" && errorMessage.value) {
    toast.push({ title: errorMessage.value, tone: "danger" });
  }
}

const tabs = computed(() => [
  { to: `/tracks/${props.trackId}`, label: t("tracks.tabMatches") },
  { to: `/tracks/${props.trackId}/look-for`, label: t("tracks.tabCriteria") },
  { to: `/tracks/${props.trackId}/settings`, label: t("tracks.tabAutomation") },
  { to: `/tracks/${props.trackId}/runs`, label: t("tracks.tabHistory") },
  { to: `/tracks/${props.trackId}/improve`, label: t("tracks.tabImprove") },
]);
const path = computed(() => route.path.replace(/\/+$/, "") || "/");
</script>

<template>
  <div class="app-page flex w-full flex-col gap-5">
    <FnSkeletonGroup v-if="loading" :label="t('common.loading')" class="flex flex-col gap-4">
      <div class="flex flex-col gap-2 sm:flex-row sm:flex-wrap sm:items-center sm:gap-x-3">
        <div class="flex min-w-0 flex-1 items-center gap-3">
          <FnSkeleton class="size-12 shrink-0 rounded-[15px]" />
          <FnSkeleton class="h-8 w-2/3 max-w-72" />
        </div>
        <FnSkeleton class="h-7 w-20 rounded-full" />
      </div>
      <div class="grid grid-cols-3 gap-3">
        <FnSkeleton v-for="n in 3" :key="n" class="h-20 rounded-xl" />
      </div>
      <div class="flex gap-1 overflow-x-auto rounded-xl bg-surface-muted p-1">
        <FnSkeleton v-for="n in 5" :key="n" class="h-11 w-24 shrink-0 rounded-md bg-surface" />
      </div>
    </FnSkeletonGroup>
    <p v-else-if="detail.error.value" class="text-sm text-text-secondary">
      {{ apiError(detail.error.value) }}
    </p>
    <template v-else-if="track">
      <header class="flex flex-col gap-4">
        <div class="flex flex-col gap-3 lg:flex-row lg:flex-wrap lg:items-center lg:gap-x-4">
          <div class="flex min-w-0 items-center gap-3 lg:flex-1">
            <FnIconTile :hue="tileHue" size="md" :label="track.name">
              <NavIcon :name="iconName" :size="22" />
            </FnIconTile>
            <div class="min-w-0">
              <h1 class="font-display text-h1 font-semibold break-words text-text">
                {{ track.name }}
              </h1>
              <p v-if="lastRun" class="mt-1 text-sm text-text-secondary">
                {{
                  t("tracks.lastSearch", {
                    when: fmt.dateTime(lastRun.started_at || lastRun.created_at),
                  })
                }}
                · {{ t("tracks.newMatches", lastRunNew) }}
              </p>
              <p v-else class="mt-1 text-sm text-text-secondary">{{ t("tracks.neverRun") }}</p>
            </div>
          </div>
          <div class="flex flex-wrap items-center gap-2">
            <FnBadge :tone="paused ? 'warning' : 'success'">
              {{ paused ? t("tracks.paused") : t("tracks.active") }}
            </FnBadge>
            <FnButton v-if="searching" tone="quiet" size="sm" @click="openSheet()">
              {{ t("tracks.running") }}
            </FnButton>
            <FnButton tone="primary" size="sm" :disabled="searching" @click="runNow">
              {{ searching ? t("tracks.running") : t("jobs.findNow") }}
            </FnButton>
            <FnButton as-child tone="ghost" size="sm">
              <NuxtLink :to="`/jobs?track=${props.trackId}`">{{
                t("tracks.viewMatches")
              }}</NuxtLink>
            </FnButton>
          </div>
        </div>

        <ul
          v-if="!matchPreview.isPending.value"
          class="grid grid-cols-3 gap-3"
          :aria-label="t('tracks.shellStats')"
        >
          <li>
            <FnStatCard :label="t('tracks.statMatches')" :value="matchCount" hue="violet">
              <template #icon><NavIcon name="ph:target" :size="20" /></template>
            </FnStatCard>
          </li>
          <li>
            <FnStatCard :label="t('tracks.statShortlist')" :value="shortlisted" hue="sky">
              <template #icon><NavIcon name="ph:bookmark-simple" :size="20" /></template>
            </FnStatCard>
          </li>
          <li>
            <FnStatCard :label="t('tracks.statNewLast')" :value="lastRunNew" hue="mint">
              <template #icon><NavIcon name="ph:plus-circle" :size="20" /></template>
            </FnStatCard>
          </li>
        </ul>

        <nav :aria-label="t('tracks.sections')">
          <ul
            class="inline-flex w-fit max-w-full gap-1 overflow-x-auto rounded-lg bg-surface-muted p-1 [-ms-overflow-style:none] [scrollbar-width:none] [&::-webkit-scrollbar]:hidden"
            role="tablist"
          >
            <li v-for="tab in tabs" :key="tab.to" role="presentation">
              <NuxtLink
                :to="tab.to"
                role="tab"
                class="flex min-h-11 shrink-0 items-center rounded-md px-4 text-sm font-semibold whitespace-nowrap transition-colors"
                :class="
                  path === tab.to
                    ? 'bg-surface text-primary-700 shadow-[var(--shadow-control)]'
                    : 'text-text-secondary hover:text-text'
                "
                :aria-current="path === tab.to ? 'page' : undefined"
                >{{ tab.label }}</NuxtLink
              >
            </li>
          </ul>
        </nav>
      </header>
      <slot :track="track" />
    </template>
    <div v-else class="flex flex-col gap-5">
      <SkeletonSectionCard v-for="n in 2" :key="n">
        <div class="flex flex-col gap-2">
          <FnSkeleton class="h-4 w-1/3" />
          <FnSkeleton class="h-4 w-4/5" />
          <FnSkeleton class="h-4 w-3/5" />
        </div>
      </SkeletonSectionCard>
    </div>
  </div>
</template>
