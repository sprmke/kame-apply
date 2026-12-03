<script setup lang="ts">
import { homeApiV1HomeGet, listJobsApiV1JobsGet, type BoardJobRead } from "@kame/api-client";
import {
  FnButton,
  FnCard,
  FnGradeRing,
  FnIconTile,
  FnRiskSeal,
  FnSkeleton,
  FnSkeletonGroup,
  FnStatCard,
} from "@kame/ui";
import { useQuery } from "@tanstack/vue-query";
import { useActiveProfile } from "~/composables/useActiveProfile";
import { useAuthStore } from "~/stores/auth";
import { useWorkspaceStore } from "~/stores/workspace";

type HomeBrief = {
  headline?: string;
  empty?: boolean;
  needs_you?: { count?: number; items: { href: string; title: string; detail: string }[] };
  kpis?: {
    kpis?: {
      submitted?: number;
      response_rate?: number;
      interviews?: number;
      matched?: number;
    };
  };
  tracks?: {
    id: string;
    name: string;
    color_hue?: number;
    autonomy?: string;
    pipeline?: Record<string, number>;
  }[];
};

const { t } = useI18n();
const auth = useAuthStore();
await auth.bootstrap();
setPageLayout(auth.isAuthed ? "default" : "landing");

const ws = useWorkspaceStore();
const { profileId } = useActiveProfile();

const home = useQuery({
  queryKey: computed(() => ["home", ws.currentId]),
  queryFn: async () => {
    const { data } = await homeApiV1HomeGet({
      query: { period: "week" },
      throwOnError: true,
    });
    return data as HomeBrief;
  },
  enabled: computed(() => auth.isAuthed && Boolean(ws.currentId)),
  refetchInterval: 30_000,
});

const data = computed(() => home.data.value ?? null);
const greeting = computed(() => {
  const name = auth.user?.name?.split(" ")[0];
  return name ? t("today.hello", { name }) : t("today.helloNoName");
});
const firstTrack = computed(() => data.value?.tracks?.[0] ?? null);
const hasProfile = computed(() => Boolean(profileId.value));
const hasTracks = computed(() => Boolean(data.value?.tracks?.length));

const topJobs = useQuery({
  queryKey: computed(() => ["home-top-jobs", ws.currentId, firstTrack.value?.id]),
  queryFn: async () => {
    const { data: jobs } = await listJobsApiV1JobsGet({
      query: {
        track_id: firstTrack.value!.id,
        include_not_eligible: false,
        sort: "score",
        limit: 3,
      },
      throwOnError: true,
    });
    return (jobs ?? []) as BoardJobRead[];
  },
  enabled: computed(() => auth.isAuthed && Boolean(ws.currentId && firstTrack.value?.id)),
});
const top = computed(() => topJobs.data.value ?? []);

const primary = computed(() => {
  if (!hasProfile.value) {
    return {
      title: t("today.addResumeTitle"),
      body: t("today.addResumeBody"),
      label: t("today.addResume"),
      to: "/start",
    };
  }
  if (!hasTracks.value) {
    return {
      title: t("today.startSearchTitle"),
      body: t("today.startSearchBody"),
      label: t("today.startSearch"),
      to: "/tracks",
    };
  }
  const track = firstTrack.value!;
  const matched = track.pipeline?.found ?? data.value?.kpis?.kpis?.matched ?? 0;
  if (matched === 0) {
    return {
      title: t("today.runFirstSearchTitle"),
      body: t("today.runFirstSearchBody", { track: track.name }),
      label: t("today.runSearch"),
      to: `/tracks/${track.id}`,
    };
  }
  return {
    title: t("today.reviewMatchesTitle"),
    body: t("today.reviewMatchesBody", { n: matched, track: track.name }),
    label: t("today.reviewMatches"),
    to: `/jobs?track=${track.id}&status=new`,
  };
});

/** The API can return the same draft twice when two runs finish together. */
const needs = computed(() => {
  const raw = data.value?.needs_you;
  if (!raw) return { count: 0, items: [] };
  const seen = new Set<string>();
  const items = (raw.items ?? []).filter((item) => {
    const key = `${item.href}:${item.title}`;
    if (seen.has(key)) return false;
    seen.add(key);
    return true;
  });
  return { count: Math.max(raw.count ?? 0, items.length), items };
});
const week = computed(() => data.value?.kpis?.kpis ?? {});

function detailText(detail: string): string {
  const risk = detail.match(/^risk\s+(red|yellow)$/i);
  if (risk) return risk[1]!.toLowerCase() === "red" ? t("jobs.highRisk") : t("jobs.caution");
  if (/^checkpoint:/i.test(detail)) return t("needsYou.checkpointDetail");
  return detail;
}

function needsIcon(detail: string): string {
  if (/^risk\s+red/i.test(detail)) return "ph:warning-circle";
  if (/^risk\s+yellow/i.test(detail)) return "ph:shield-warning";
  if (/^checkpoint:/i.test(detail)) return "ph:hand-pointing";
  return "ph:clipboard-text";
}

function needsTileHue(detail: string): "sky" | "violet" | "blue" | "yellow" | "mint" {
  if (/^risk\s+red/i.test(detail)) return "yellow";
  if (/^risk\s+yellow/i.test(detail)) return "blue";
  return "violet";
}

const TILE_HUES = ["violet", "sky", "blue", "mint", "yellow"] as const;

function trackTileHue(n: number | undefined): (typeof TILE_HUES)[number] {
  return TILE_HUES[(Math.max(1, n || 1) - 1) % TILE_HUES.length]!;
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

const STOP_REASONS = new Set([
  "a",
  "an",
  "and",
  "are",
  "as",
  "at",
  "be",
  "but",
  "by",
  "can",
  "for",
  "from",
  "has",
  "have",
  "in",
  "is",
  "it",
  "not",
  "of",
  "on",
  "or",
  "our",
  "that",
  "the",
  "their",
  "they",
  "this",
  "to",
  "we",
  "will",
  "with",
  "you",
  "your",
]);
const REASON_COPY: Record<string, string> = {
  "Posted < 72h": "Posted recently",
  "Posted < 7d": "Posted this week",
};

function reasonText(reason: unknown): string {
  const text =
    typeof reason === "string"
      ? reason
      : reason && typeof reason === "object"
        ? String(
            (reason as { evidence?: string; signal?: string }).evidence ||
              (reason as { signal?: string }).signal ||
              "",
          )
        : "";
  const clean = text.trim();
  return STOP_REASONS.has(clean.toLowerCase()) ? "" : (REASON_COPY[clean] ?? clean);
}

function workModeLabel(mode: string | null | undefined): string {
  if (!mode) return "";
  return t(`tracks.mode_${mode}`);
}

function topReason(job: BoardJobRead): string {
  return (job.reasons || []).map(reasonText).find(Boolean) ?? "";
}

function trackLine(track: NonNullable<HomeBrief["tracks"]>[number]): string {
  const found = track.pipeline?.found ?? 0;
  const shortlisted = track.pipeline?.shortlisted ?? 0;
  return t("today.trackLine", { found, shortlisted }, found);
}

function jobGrade(job: BoardJobRead): string {
  return job.score != null ? String(Math.round(job.score)) : "-";
}
</script>

<template>
  <PublicLanding v-if="!auth.isAuthed" />
  <section v-else class="app-page flex w-full flex-col gap-5">
    <VerifyEmailBanner />

    <header
      class="wash-hero relative overflow-hidden rounded-2xl border border-border bg-surface px-5 py-6 sm:px-7 sm:py-7"
    >
      <p class="text-caption font-semibold text-text-muted">{{ ws.current?.name }}</p>
      <h1 class="mt-1.5 font-display text-h1 font-semibold text-text">
        {{ greeting }}
      </h1>
      <p class="mt-2 max-w-2xl text-body text-text-secondary">
        <template v-if="home.isPending.value">
          <span class="flex max-w-xl flex-col gap-2">
            <FnSkeleton class="h-5 w-full" />
            <FnSkeleton class="h-5 w-3/5" />
          </span>
        </template>
        <template v-else>{{ data?.headline || t("today.lede") }}</template>
      </p>
    </header>

    <SetupTodayCard />

    <FnSkeletonGroup
      v-if="home.isPending.value"
      :label="t('common.loading')"
      class="flex flex-col gap-6 md:gap-8"
    >
      <div class="grid grid-cols-2 gap-3 lg:grid-cols-4">
        <FnSkeleton v-for="n in 4" :key="n" class="h-24 rounded-xl" />
      </div>
      <FnSkeleton class="h-40 rounded-xl" />
      <div class="grid gap-5 xl:grid-cols-2">
        <FnSkeleton class="h-48 rounded-xl" />
        <FnSkeleton class="h-48 rounded-xl" />
      </div>
    </FnSkeletonGroup>

    <template v-else-if="data">
      <section
        v-if="!data.empty"
        class="grid grid-cols-2 gap-3 lg:grid-cols-4"
        :aria-label="t('today.numbers')"
      >
        <FnStatCard :label="t('today.newMatchesLabel')" :value="week.matched ?? 0" hue="violet">
          <template #icon><NavIcon name="ph:target" :size="24" /></template>
        </FnStatCard>
        <FnStatCard :label="t('today.needsYouLabel')" :value="needs.count" hue="yellow">
          <template #icon><NavIcon name="ph:hand-pointing" :size="24" /></template>
        </FnStatCard>
        <FnStatCard :label="t('today.appliedThisWeek')" :value="week.submitted ?? 0" hue="sky">
          <template #icon><NavIcon name="ph:paper-plane-tilt" :size="24" /></template>
        </FnStatCard>
        <FnStatCard :label="t('today.interviewsLabel')" :value="week.interviews ?? 0" hue="mint">
          <template #icon><NavIcon name="ph:calendar-check" :size="24" /></template>
        </FnStatCard>
      </section>

      <FnCard
        as="section"
        padding="sm"
        class="border-primary-200 bg-primary-50"
        aria-labelledby="next-step-title"
      >
        <div class="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
          <div class="min-w-0 max-w-xl">
            <p class="text-caption font-semibold text-primary-700">{{ t("today.nextStep") }}</p>
            <h2 id="next-step-title" class="mt-1.5 font-display text-h2 font-semibold text-text">
              {{ primary.title }}
            </h2>
            <p class="mt-1 text-sm leading-6 text-text-secondary">{{ primary.body }}</p>
          </div>
          <FnButton tone="primary" class="shrink-0 max-md:w-full" @click="navigateTo(primary.to)">
            {{ primary.label }}
          </FnButton>
        </div>
      </FnCard>

      <div class="grid gap-5 xl:grid-cols-2">
        <section
          v-if="needs.count"
          class="order-1 flex flex-col gap-3 xl:order-2"
          aria-labelledby="needs-you-title"
        >
          <div class="flex items-center justify-between gap-2">
            <h2 id="needs-you-title" class="font-display text-h3 font-semibold text-text">
              {{ t("shell.needsYou") }}
            </h2>
            <FnButton as-child tone="secondary" size="sm">
              <NuxtLink to="/needs-you">{{ t("today.viewAll") }}</NuxtLink>
            </FnButton>
          </div>
          <ul class="flex flex-col gap-2">
            <li v-for="(item, i) in needs.items.slice(0, 4)" :key="i">
              <FnCard as="article" tone="interactive" padding="sm">
                <NuxtLink :to="item.href" class="flex items-start gap-3">
                  <FnIconTile :hue="needsTileHue(item.detail)" size="sm">
                    <NavIcon :name="needsIcon(item.detail)" :size="20" />
                  </FnIconTile>
                  <span class="min-w-0 flex-1">
                    <span class="block font-sans text-body-strong text-text">{{ item.title }}</span>
                    <span class="block text-sm text-text-secondary">{{
                      detailText(item.detail)
                    }}</span>
                  </span>
                  <NavIcon
                    name="ph:caret-right"
                    :size="16"
                    class="mt-1 shrink-0 text-text-muted"
                    aria-hidden="true"
                  />
                </NuxtLink>
              </FnCard>
            </li>
          </ul>
        </section>

        <FnSkeletonGroup
          v-if="firstTrack && topJobs.isPending.value"
          :label="t('common.loading')"
          class="order-2 flex flex-col gap-3 xl:order-1"
        >
          <FnSkeleton class="h-6 w-40" />
          <FnSkeleton v-for="n in 3" :key="n" class="h-24 rounded-xl" />
        </FnSkeletonGroup>

        <section
          v-else-if="top.length"
          class="order-2 flex flex-col gap-3 xl:order-1"
          aria-labelledby="top-matches-title"
        >
          <div class="flex items-center justify-between gap-2">
            <h2 id="top-matches-title" class="font-display text-h3 font-semibold text-text">
              {{ t("today.topMatches") }}
            </h2>
            <FnButton as-child tone="secondary" size="sm">
              <NuxtLink :to="`/jobs?track=${firstTrack?.id}&status=new`">
                {{ t("today.viewAll") }}
              </NuxtLink>
            </FnButton>
          </div>
          <ul class="flex flex-col gap-2">
            <li v-for="job in top" :key="job.id">
              <FnCard as="article" tone="interactive" padding="sm">
                <NuxtLink
                  :to="`/jobs?track=${firstTrack?.id}&job=${job.id}`"
                  class="flex items-start gap-3"
                >
                  <FnGradeRing
                    :grade="jobGrade(job)"
                    size="sm"
                    simulation-label=""
                    class="shrink-0 [&>span:last-child]:sr-only"
                  />
                  <span class="min-w-0 flex-1">
                    <span class="block font-sans text-body-strong text-text">{{ job.title }}</span>
                    <span class="block text-sm text-text-secondary">
                      {{ job.company_name }}
                      <template v-if="job.work_mode">
                        · {{ workModeLabel(job.work_mode) }}</template
                      >
                    </span>
                    <span v-if="topReason(job)" class="mt-1 block text-sm text-text-muted">
                      {{ topReason(job) }}
                    </span>
                  </span>
                  <FnRiskSeal
                    v-if="job.risk_level === 'yellow' || job.risk_level === 'red'"
                    :level="sealLevel(job.risk_level)"
                    :label="sealLabel(job.risk_level)"
                    class="shrink-0"
                  />
                </NuxtLink>
              </FnCard>
            </li>
          </ul>
        </section>
      </div>

      <section
        v-if="data.tracks?.length"
        class="flex flex-col gap-3"
        aria-labelledby="searches-title"
      >
        <div class="flex items-center justify-between gap-2">
          <h2 id="searches-title" class="font-display text-h3 font-semibold text-text">
            {{ t("today.yourSearches") }}
          </h2>
          <FnButton as-child tone="secondary" size="sm">
            <NuxtLink to="/tracks">{{ t("today.viewAllSearches") }}</NuxtLink>
          </FnButton>
        </div>
        <ul class="grid gap-3 sm:grid-cols-2">
          <li v-for="track in data.tracks" :key="track.id">
            <FnCard as="article" tone="interactive" padding="sm" class="h-full">
              <NuxtLink :to="`/jobs?track=${track.id}`" class="flex h-full flex-col gap-3">
                <FnIconTile :hue="trackTileHue(track.color_hue)" size="sm">
                  <NavIcon name="ph:binoculars" :size="20" />
                </FnIconTile>
                <div>
                  <p class="font-display text-h4 font-semibold text-text">{{ track.name }}</p>
                  <p class="mt-1 text-sm text-text-secondary">{{ trackLine(track) }}</p>
                </div>
                <span class="mt-auto text-sm font-bold text-primary-700">{{
                  t("tracks.viewMatches")
                }}</span>
              </NuxtLink>
            </FnCard>
          </li>
        </ul>
      </section>

      <OnboardingChecklist v-if="data.empty" />
    </template>
  </section>
</template>
