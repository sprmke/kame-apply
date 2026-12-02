<script setup lang="ts">
import {
  client,
  getTrackApiV1TracksTrackIdGet,
  listJobsApiV1JobsGet,
  runHistoryApiV1TracksTrackIdRunsGet,
  type BoardJobRead,
  type CriteriaV1,
  type DiscoveryRunHistoryRead,
  type TrackDetail,
} from "@kame/api-client";
import {
  FnButton,
  FnChip,
  FnEmptyState,
  FnRiskSeal,
  FnSkeleton,
  FnSkeletonGroup,
  useToast,
} from "@kame/ui";
import { useQuery, useQueryClient } from "@tanstack/vue-query";
import { useDiscoveryRun } from "~/composables/useDiscoveryRun";
import { useExperience } from "~/composables/useExperience";
import { groupByFoundDay, type FoundDayKey } from "~/lib/jobs-found";
import { useWorkspaceStore } from "~/stores/workspace";

const route = useRoute();
const { t } = useI18n();
const toast = useToast();
const apiError = useApiError();
const ws = useWorkspaceStore();
const qc = useQueryClient();
const fmt = useFormat();
const exp = useExperience();

const trackId = computed(() => String(route.params.id));
const searchingProxy = ref(false);

const runs = useQuery({
  queryKey: computed(() => ["track-runs", ws.currentId, trackId.value]),
  queryFn: async () => {
    const { data } = await runHistoryApiV1TracksTrackIdRunsGet({
      path: { track_id: trackId.value },
      throwOnError: true,
    });
    return (data ?? []) as DiscoveryRunHistoryRead[];
  },
  enabled: computed(() => Boolean(ws.currentId && trackId.value)),
  refetchInterval: computed(() => (searchingProxy.value ? 5000 : 30_000)),
});
const lastRun = computed(() => runs.data.value?.[0] ?? null);
const lastRunNew = computed(() => {
  const progress = lastRun.value?.progress as Record<string, unknown> | undefined;
  return Number(progress?.linked ?? 0);
});

const detail = useQuery({
  queryKey: computed(() => ["track", ws.currentId, trackId.value]),
  queryFn: async () => {
    const { data } = await getTrackApiV1TracksTrackIdGet({
      path: { track_id: trackId.value },
      throwOnError: true,
    });
    return data as TrackDetail;
  },
  enabled: computed(() => Boolean(ws.currentId && trackId.value)),
});
const trackName = computed(() => detail.data.value?.name ?? "");

const { phase, progress, errorMessage, seconds, searching, start, openSheet } = useDiscoveryRun({
  trackId,
  trackName,
  lastRun,
  onSettled: async () => {
    await qc.invalidateQueries({ queryKey: ["track-runs", ws.currentId, trackId.value] });
    await qc.invalidateQueries({ queryKey: ["track-match-preview", ws.currentId, trackId.value] });
    await qc.invalidateQueries({ queryKey: ["jobs-board", ws.currentId] });
    await qc.invalidateQueries({ queryKey: ["discovery-live-jobs", ws.currentId, trackId.value] });
  },
});

watch(
  searching,
  (value) => {
    searchingProxy.value = value;
  },
  { immediate: true },
);
const industry = computed(() => detail.data.value?.industry || exp.primary.value);
const criteria = computed(() => detail.data.value?.criteria.structured as CriteriaV1 | undefined);
const coverageCountry = computed(
  () => criteria.value?.locations?.[0]?.country?.toUpperCase() ?? "",
);
const coveragePlace = computed(
  () => criteria.value?.locations?.[0]?.place || coverageCountry.value,
);

type Coverage = { level: "strong" | "partial" | "thin" | "none" };
type WhereLook = {
  queries: { keywords: string; location: string; country: string; category: string | null }[];
  adapters: { key: string; name: string; configured: boolean; terms_note: string }[];
  alerts: string[];
  boards?: number;
};

const coverage = useQuery({
  queryKey: computed(() => ["coverage", industry.value, coverageCountry.value]),
  queryFn: async () => {
    const { data } = await client.get({
      url: "/api/v1/sources/coverage",
      query: { industry: industry.value, country: coverageCountry.value },
      throwOnError: true,
    });
    return data as Coverage;
  },
  enabled: computed(() => Boolean(ws.currentId && coverageCountry.value && industry.value)),
});

const whereLook = useQuery({
  queryKey: computed(() => ["track-where", ws.currentId, trackId.value]),
  queryFn: async () => {
    const { data } = await client.get({
      url: `/api/v1/tracks/${trackId.value}/where`,
      throwOnError: true,
    });
    return data as WhereLook;
  },
  enabled: computed(() => Boolean(ws.currentId && trackId.value)),
});

const jobs = useQuery({
  queryKey: computed(() => ["track-match-preview", ws.currentId, trackId.value]),
  queryFn: async () => {
    const { data } = await listJobsApiV1JobsGet({
      query: {
        track_id: trackId.value,
        include_not_eligible: false,
        sort: searching.value ? "newest" : "score",
        limit: 12,
      },
      throwOnError: true,
    });
    return (data ?? []) as BoardJobRead[];
  },
  enabled: computed(() => Boolean(ws.currentId && trackId.value)),
  refetchInterval: computed(() => (searching.value ? 2000 : false)),
});

async function runNow() {
  await start(apiError);
  if (phase.value === "error" && errorMessage.value) {
    toast.push({ title: errorMessage.value, tone: "danger" });
  }
}

const viewMatchesTo = computed(() =>
  lastRunNew.value > 0 ? `/jobs?track=${trackId.value}&status=new` : `/jobs?track=${trackId.value}`,
);

const rows = computed(() => jobs.data.value ?? []);
const foundGroups = computed(() => groupByFoundDay(rows.value));

function foundHeading(key: FoundDayKey): string {
  if (key === "today") return t("tracks.foundToday");
  if (key === "yesterday") return t("tracks.foundYesterday");
  if (key === "unknown") return t("tracks.foundUnknown");
  return t("tracks.foundOn", { date: key });
}

const thinCoverage = computed(() =>
  Boolean(coverage.data.value && coverage.data.value.level !== "strong" && rows.value.length < 5),
);
const noSourceReady = computed(() => {
  const where = whereLook.data.value;
  if (!where) return false;
  const anyReady = where.adapters.some((adapter) => adapter.configured);
  return !anyReady && (where.boards ?? 0) === 0 && where.queries.length > 0;
});

function workModeLabel(mode: string | null | undefined): string {
  return mode ? t(`tracks.mode_${mode}`) : "";
}

function sealLevel(level: string | null | undefined): "clear" | "caution" | "danger" {
  if (level === "red") return "danger";
  if (level === "yellow") return "caution";
  return "clear";
}

function sealLabel(level: string | null | undefined): string {
  if (level === "red") return t("jobs.highRisk");
  if (level === "yellow") return t("jobs.caution");
  return t("jobs.clear");
}

function salaryLine(s: unknown): string {
  if (!s || typeof s !== "object") return "";
  const row = s as { min?: number | null; max?: number | null; currency?: string; period?: string };
  if (row.min == null) return "";
  const range = row.max != null ? `${row.min}-${row.max}` : `${row.min}`;
  return [row.currency, range, row.period ? `/ ${row.period}` : ""].filter(Boolean).join(" ");
}
</script>

<template>
  <TrackShell :track-id="trackId">
    <div class="flex flex-col gap-5">
      <SetupDonePanel :track-id="trackId" />
      <div class="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div class="min-w-0 text-sm text-ink-600">
          <template v-if="searching">
            <button
              type="button"
              class="inline-flex min-h-11 items-center gap-2 text-left font-semibold text-ink-900 hover:text-brand-700"
              @click="openSheet()"
            >
              <span class="size-2 animate-pulse rounded-full bg-ink-600" aria-hidden="true" />
              {{ t("tracks.searchingBoards") }} · {{ seconds }}s
            </button>
            <span v-if="progress" class="mt-1 block">
              {{
                t("tracks.runProgress", {
                  boards: progress.boards_checked ?? 0,
                  found: progress.jobs_found ?? 0,
                  new: progress.jobs_new ?? 0,
                  linked: progress.linked ?? 0,
                })
              }}
            </span>
          </template>
          <span v-else-if="lastRun">
            {{
              t("tracks.lastSearch", {
                when: fmt.dateTime(lastRun.started_at || lastRun.created_at),
              })
            }}
            · {{ t("tracks.newMatches", lastRunNew) }}
          </span>
          <span v-else>{{ t("tracks.neverRun") }}</span>
        </div>
        <div class="flex flex-wrap items-center gap-2 sm:shrink-0">
          <FnChip v-if="industry && industry !== 'general'" tone="neutral">{{
            exp.packLabel(industry)
          }}</FnChip>
          <FnButton tone="primary" :disabled="searching" @click="runNow">
            {{ searching ? t("tracks.running") : t("jobs.findNow") }}
          </FnButton>
          <FnButton as-child tone="quiet">
            <NuxtLink :to="viewMatchesTo">{{ t("tracks.viewMatches") }}</NuxtLink>
          </FnButton>
        </div>
      </div>

      <FnSkeletonGroup
        v-if="jobs.isPending.value"
        :label="t('common.loading')"
        class="flex flex-col gap-2"
      >
        <div
          v-for="n in 4"
          :key="n"
          class="flex min-h-20 items-start gap-3 rounded-xl border border-rule bg-paper-1 p-4 shadow-[var(--shadow-card)]"
        >
          <FnSkeleton class="h-8 w-10 shrink-0 rounded-md" />
          <div class="flex min-w-0 flex-1 flex-col gap-2">
            <FnSkeleton class="h-4 w-3/5" />
            <FnSkeleton class="h-3.5 w-4/5" />
          </div>
          <FnSkeleton class="mt-1 h-7 w-20 shrink-0 rounded-full" />
          <FnSkeleton class="mt-1 size-4 shrink-0 rounded" />
        </div>
      </FnSkeletonGroup>

      <div
        v-if="thinCoverage"
        class="flex flex-col gap-2 rounded-xl border border-brand-200 bg-brand-50 p-4 text-sm"
      >
        <p class="font-semibold text-ink-900">
          {{
            t("tracks.coverageTitle", {
              field: exp.packLabel(industry),
              country: coveragePlace,
            })
          }}
        </p>
        <p class="text-ink-600">{{ t("tracks.coverageBody") }}</p>
        <NuxtLink
          to="/settings/alerts"
          class="font-semibold text-brand-700 underline underline-offset-2"
          >{{ t("tracks.addAlert") }}</NuxtLink
        >
      </div>

      <FnEmptyState
        v-else-if="!rows.length"
        :title="noSourceReady ? t('tracks.noSourceTitle') : t('tracks.noMatchesYet')"
        :body="noSourceReady ? t('tracks.noSourceBody') : t('tracks.noMatchesBody')"
      >
        <FnButton tone="primary" :disabled="searching" @click="runNow">
          {{ t("jobs.findNow") }}
        </FnButton>
      </FnEmptyState>

      <div v-else class="flex flex-col gap-5">
        <section v-for="group in foundGroups" :key="group.key" class="flex flex-col gap-2">
          <h2 class="text-xs font-semibold tracking-wide text-ink-400 uppercase">
            {{ foundHeading(group.key) }}
          </h2>
          <ul class="flex flex-col gap-2">
            <li v-for="job in group.rows" :key="job.id">
              <NuxtLink
                :to="`/jobs?track=${trackId}&job=${job.id}`"
                class="flex items-start gap-3 rounded-xl border border-rule bg-paper-1 p-4 shadow-[var(--shadow-card)] transition-colors hover:border-brand-200 hover:bg-brand-50"
              >
                <span
                  class="grid min-w-10 place-items-center rounded-md bg-paper-2 px-1.5 py-1 text-sm font-bold tabular-nums text-brand-700"
                  >{{ job.score != null ? Math.round(job.score) : "-" }}</span
                >
                <span class="min-w-0 flex-1">
                  <span class="block font-semibold text-ink-900">{{ job.title }}</span>
                  <span class="block text-sm text-ink-600">
                    {{ job.company_name }}
                    <span v-if="job.work_mode"> · {{ workModeLabel(job.work_mode) }}</span>
                    <span v-if="salaryLine(job.salary)"> · {{ salaryLine(job.salary) }}</span>
                  </span>
                </span>
                <FnRiskSeal
                  v-if="job.risk_level === 'yellow' || job.risk_level === 'red'"
                  :level="sealLevel(job.risk_level)"
                  :label="sealLabel(job.risk_level)"
                />
                <NavIcon name="ph:caret-right" :size="16" class="mt-1 shrink-0 text-ink-400" />
              </NuxtLink>
            </li>
          </ul>
        </section>
      </div>

      <details
        class="rounded-xl border border-rule bg-paper-1 p-4 text-sm shadow-[var(--shadow-card)]"
      >
        <summary
          class="flex min-h-11 cursor-pointer list-none items-center font-semibold text-ink-900"
        >
          {{ t("tracks.whereWeLook") }}
        </summary>
        <div v-if="whereLook.data.value" class="mt-3 flex flex-col gap-4">
          <div>
            <p class="text-xs font-semibold tracking-wide text-ink-400 uppercase">
              {{ t("tracks.searchTerms") }}
            </p>
            <ul
              v-if="whereLook.data.value.queries.length"
              class="mt-1 flex flex-col gap-1 text-ink-600"
            >
              <li v-for="(query, i) in whereLook.data.value.queries" :key="i">
                {{ query.keywords }}
                <template v-if="query.location">in {{ query.location }}</template>
              </li>
            </ul>
            <p v-else class="mt-1 text-ink-600">{{ t("tracks.noSearchTerms") }}</p>
          </div>
          <div>
            <p class="text-xs font-semibold tracking-wide text-ink-400 uppercase">
              {{ t("tracks.sources") }}
            </p>
            <ul class="mt-1 flex flex-col gap-1">
              <li
                v-for="adapter in whereLook.data.value.adapters"
                :key="adapter.key"
                class="flex flex-wrap items-center gap-2 text-ink-600"
              >
                <span class="text-ink-900">{{ adapter.name }}</span>
                <span class="text-xs">{{
                  adapter.configured ? t("tracks.ready") : t("tracks.setupNeeded")
                }}</span>
              </li>
            </ul>
          </div>
        </div>
      </details>
    </div>
  </TrackShell>
</template>
