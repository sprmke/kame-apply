<script setup lang="ts">
import {
  createManualApiV1ApplicationsManualPost,
  createViewApiV1ApplicationViewsPost,
  listApplicationsApiV1ApplicationsGet,
  listTracksApiV1TracksGet,
  listViewsApiV1ApplicationViewsGet,
  metricsApiV1MetricsGet,
  patchStatusApiV1ApplicationsAppIdStatusPatch,
  type ApplicationRead,
  type ApplicationStatusBody,
  type TrackRead,
} from "@kame/api-client";
import {
  FnButton,
  FnChip,
  FnEmptyState,
  FnInput,
  FnSelect,
  FnSkeleton,
  FnSkeletonGroup,
  FnSegmented,
  FnStatCard,
  useToast,
} from "@kame/ui";
import { useMediaQuery } from "@vueuse/core";
import { keepPreviousData, useQuery, useQueryClient } from "@tanstack/vue-query";
import { useAuthStore } from "~/stores/auth";
import { useWorkspaceStore } from "~/stores/workspace";

const STATUSES = [
  "ready",
  "in_progress",
  "needs_you",
  "submitted",
  "responded",
  "interview",
  "offer",
  "rejected",
  "ghosted",
  "withdrawn",
] as const;

const { t } = useI18n();
const toast = useToast();
const apiError = useApiError();
const ws = useWorkspaceStore();
const auth = useAuthStore();
const qc = useQueryClient();
const route = useRoute();
const router = useRouter();
const fmt = useFormat();
const config = useRuntimeConfig();

const view = ref<"table" | "board">((route.query.view as "table" | "board") || "table");
const viewItems = computed(() => [
  { value: "table", label: t("applications.table") },
  { value: "board", label: t("applications.board") },
]);
const trackId = ref((route.query.track as string) || "");
const status = ref((route.query.status as string) || "");
const method = ref((route.query.method as string) || "");
const q = ref((route.query.q as string) || "");
const period = ref<"today" | "week" | "total">("week");

const manualOpen = ref(false);
const manualTrack = ref("");
const manualCompany = ref("");
const manualTitle = ref("");
const manualUrl = ref("");
const savingView = ref(false);
const dragId = ref<string | null>(null);
const noteOpen = ref(false);
const noteText = ref("");
const pendingMove = ref<{ id: string; status: string } | null>(null);

function labelize(value: string): string {
  return value.replace(/_/g, " ").replace(/\b\w/g, (letter) => letter.toUpperCase());
}

const ALL = "__all__";
const trackOptions = computed(() => [
  { value: ALL, label: t("applications.allTracks") },
  ...(tracks.data.value ?? []).map((tr) => ({ value: String(tr.id), label: tr.name })),
]);
const statusOptions = computed(() => [
  { value: ALL, label: t("applications.any") },
  ...STATUSES.map((value) => ({ value, label: labelize(value) })),
]);
const statusChoices = computed(() => STATUSES.map((value) => ({ value, label: labelize(value) })));
const METHOD_LABELS: Record<string, string> = {
  manual: "Logged by hand",
  extension: "Browser extension",
  runner: "Apply helper",
  answer_desk: "Answer help",
};
const methodOptions = computed(() => [
  { value: ALL, label: t("applications.any") },
  ...["manual", "extension", "runner", "answer_desk"].map((value) => ({
    value,
    label: METHOD_LABELS[value] ?? labelize(value),
  })),
]);
const trackFilter = computed({
  get: () => trackId.value || ALL,
  set: (value: string) => {
    trackId.value = value === ALL ? "" : value;
  },
});
const statusFilter = computed({
  get: () => status.value || ALL,
  set: (value: string) => {
    status.value = value === ALL ? "" : value;
  },
});
const methodFilter = computed({
  get: () => method.value || ALL,
  set: (value: string) => {
    method.value = value === ALL ? "" : value;
  },
});
const periodOptions = computed(() => [
  { value: "today", label: t("today.periodToday") },
  { value: "week", label: t("today.periodWeek") },
  { value: "total", label: t("today.periodTotal") },
]);
const periodValue = computed({
  get: () => period.value,
  set: (value: string) => {
    period.value = value as typeof period.value;
  },
});

const tracks = useQuery({
  queryKey: computed(() => ["tracks", ws.currentId]),
  queryFn: async () => {
    const { data } = await listTracksApiV1TracksGet({ throwOnError: true });
    return (data ?? []) as TrackRead[];
  },
  enabled: computed(() => Boolean(ws.currentId)),
});

const list = useQuery({
  queryKey: computed(() => [
    "applications",
    ws.currentId,
    trackId.value,
    status.value,
    method.value,
    q.value,
  ]),
  queryFn: async () => {
    const { data } = await listApplicationsApiV1ApplicationsGet({
      query: {
        track_id: trackId.value || undefined,
        status: status.value || undefined,
        method: method.value || undefined,
        q: q.value || undefined,
        limit: 200,
        offset: 0,
      },
      throwOnError: true,
    });
    return data;
  },
  enabled: computed(() => Boolean(ws.currentId)),
});

type SavedView = { id: string; name: string; filters?: Record<string, unknown> };
type MetricsPayload = {
  funnel?: Record<string, number>;
  outcomes?: { by_method?: Record<string, Record<string, number>> };
};

const views = useQuery({
  queryKey: computed(() => ["application-views", ws.currentId]),
  queryFn: async () => {
    const { data } = await listViewsApiV1ApplicationViewsGet({ throwOnError: true });
    return (data ?? []) as SavedView[];
  },
  enabled: computed(() => Boolean(ws.currentId)),
});

const metrics = useQuery({
  queryKey: computed(() => ["metrics", ws.currentId, period.value, trackId.value]),
  queryFn: async () => {
    const { data } = await metricsApiV1MetricsGet({
      query: {
        period: period.value,
        track_id: trackId.value || undefined,
      },
      throwOnError: true,
    });
    return data as MetricsPayload;
  },
  enabled: computed(() => Boolean(ws.currentId)),
  placeholderData: keepPreviousData,
});

const items = computed(() => (list.data.value?.items ?? []) as ApplicationRead[]);
const loading = computed(
  () => !ws.loaded || list.isPending.value || (list.isFetching.value && !list.data.value),
);
const filtersOpen = ref(false);
const isDesktop = useMediaQuery("(min-width: 1024px)");
const hasFilters = computed(() =>
  Boolean(trackId.value || status.value || method.value || q.value),
);

const byStatus = computed(() => {
  const map: Record<string, ApplicationRead[]> = {};
  for (const s of STATUSES) map[s] = [];
  for (const a of items.value) {
    const st = a.status === "applied" ? "submitted" : a.status;
    (map[st] ??= []).push(a);
  }
  return map;
});

watch([view, trackId, status, method, q], () => {
  router.replace({
    query: {
      view: view.value === "table" ? undefined : view.value,
      track: trackId.value || undefined,
      status: status.value || undefined,
      method: method.value || undefined,
      q: q.value || undefined,
    },
  });
});

function applyView(filters: Record<string, unknown>) {
  trackId.value = String(filters.track_id || "");
  status.value = String(filters.status || "");
  method.value = String(filters.method || "");
  q.value = String(filters.q || "");
}

async function saveCurrentView() {
  const name = window.prompt(t("applications.viewName"));
  if (!name?.trim()) return;
  savingView.value = true;
  try {
    await createViewApiV1ApplicationViewsPost({
      body: {
        name: name.trim(),
        filters: {
          track_id: trackId.value || null,
          status: status.value || null,
          method: method.value || null,
          q: q.value || null,
        },
      },
      throwOnError: true,
    });
    await qc.invalidateQueries({ queryKey: ["application-views", ws.currentId] });
  } catch (e) {
    toast.push({ title: apiError(e), tone: "danger" });
  } finally {
    savingView.value = false;
  }
}

async function moveStatus(id: string, next: string | undefined, note = "") {
  if (!next) return;
  try {
    await patchStatusApiV1ApplicationsAppIdStatusPatch({
      path: { app_id: id },
      body: { status: next as ApplicationStatusBody["status"], note },
      throwOnError: true,
    });
    await qc.invalidateQueries({ queryKey: ["applications", ws.currentId] });
    await qc.invalidateQueries({ queryKey: ["metrics", ws.currentId] });
    await qc.invalidateQueries({ queryKey: ["home", ws.currentId] });
  } catch (e) {
    const msg = apiError(e);
    if (msg.toLowerCase().includes("note")) {
      pendingMove.value = { id, status: next };
      noteText.value = "";
      noteOpen.value = true;
      return;
    }
    toast.push({ title: msg, tone: "danger" });
  }
}

async function confirmNoteMove() {
  if (!pendingMove.value) return;
  await moveStatus(pendingMove.value.id, pendingMove.value.status, noteText.value.trim());
  noteOpen.value = false;
  pendingMove.value = null;
}

function onDragStart(id: string) {
  dragId.value = id;
}

function onDrop(col: string) {
  if (!dragId.value) return;
  void moveStatus(dragId.value, col);
  dragId.value = null;
}

async function createManual() {
  if (!manualTrack.value || !manualCompany.value.trim() || !manualTitle.value.trim()) {
    toast.push({ title: t("applications.manualRequired"), tone: "danger" });
    return;
  }
  try {
    const { data } = await createManualApiV1ApplicationsManualPost({
      body: {
        track_id: manualTrack.value,
        company: manualCompany.value.trim(),
        title: manualTitle.value.trim(),
        url: manualUrl.value.trim(),
        method: "manual",
      },
      throwOnError: true,
    });
    manualOpen.value = false;
    manualCompany.value = "";
    manualTitle.value = "";
    manualUrl.value = "";
    await qc.invalidateQueries({ queryKey: ["applications", ws.currentId] });
    if (data?.id) await navigateTo(`/applications/${data.id}`);
  } catch (e) {
    toast.push({ title: apiError(e), tone: "danger" });
  }
}

async function exportCsv() {
  try {
    const base = String(config.public.apiBase || "").replace(/\/$/, "");
    const token = await auth.ensureFresh();
    const res = await fetch(`${base}/api/v1/applications/export?fmt=csv`, {
      headers: {
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
        ...(ws.currentId ? { "X-Workspace-Id": ws.currentId } : {}),
      },
    });
    if (!res.ok) throw new Error(await res.text());
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "applications.csv";
    a.click();
    URL.revokeObjectURL(url);
  } catch (e) {
    toast.push({ title: apiError(e), tone: "danger" });
  }
}

watch(
  () => tracks.data.value,
  (list) => {
    if (!manualTrack.value && list?.length) manualTrack.value = list[0]!.id;
  },
  { immediate: true },
);

const funnel = computed(() => {
  const f = metrics.data.value?.funnel;
  if (!f) return [];
  return [
    ["discovered", f.discovered ?? 0],
    ["matched", f.matched ?? 0],
    ["shortlisted", f.shortlisted ?? 0],
    ["submitted", f.submitted ?? 0],
    ["responded", f.responded ?? 0],
    ["interview", f.interview ?? 0],
  ] as [string, number][];
});

const outcomes = computed(() => Object.entries(metrics.data.value?.outcomes?.by_method ?? {}));

const stageStatCards = computed(() => {
  const keys = ["in_progress", "submitted", "interview", "offer"] as const;
  return keys.map((key) => ({
    key,
    count: byStatus.value[key]?.length ?? 0,
    label: labelize(key),
    hue: (
      {
        in_progress: "sky",
        submitted: "violet",
        interview: "blue",
        offer: "mint",
      } as const
    )[key],
  }));
});
</script>

<template>
  <div class="app-page flex w-full flex-col gap-5">
    <PageHeader :title="t('nav.applications')" :lede="t('applications.lede')">
      <template v-if="items.length" #actions>
        <FnButton tone="quiet" size="sm" @click="exportCsv">{{
          t("applications.export")
        }}</FnButton>
        <FnButton size="sm" :tone="items.length ? 'primary' : 'quiet'" @click="manualOpen = true">{{
          t("applications.log")
        }}</FnButton>
      </template>
    </PageHeader>

    <ul v-if="!loading && items.length" class="grid grid-cols-2 gap-3 lg:grid-cols-4">
      <li v-for="card in stageStatCards" :key="card.key">
        <FnStatCard :hue="card.hue" :value="card.count" :label="card.label">
          <template #icon>
            <NavIcon name="ph:briefcase" :size="20" />
          </template>
        </FnStatCard>
      </li>
    </ul>

    <div v-if="!isDesktop" class="lg:hidden">
      <FnSkeletonGroup v-if="loading" :label="t('common.loading')">
        <FnSkeleton class="h-11 w-full rounded-xl" />
      </FnSkeletonGroup>
    </div>

    <button
      v-if="!isDesktop && !loading && (items.length || hasFilters)"
      type="button"
      class="flex min-h-11 items-center justify-between gap-2 rounded-xl border border-border bg-surface px-4 text-sm font-semibold text-text shadow-[var(--shadow-card)]"
      :aria-expanded="filtersOpen"
      @click="filtersOpen = !filtersOpen"
    >
      {{ t("applications.filters") }}
      <span aria-hidden="true" class="text-text-secondary">{{ filtersOpen ? "−" : "+" }}</span>
    </button>

    <FnSkeletonGroup
      v-if="loading && (isDesktop || filtersOpen)"
      :label="t('common.loading')"
      class="hidden gap-4 rounded-xl border border-border bg-surface p-5 shadow-[var(--shadow-card)] sm:grid sm:grid-cols-2 lg:grid-cols-[minmax(0,1.2fr)_minmax(0,1fr)_minmax(0,1fr)_minmax(0,1.3fr)_auto_auto] lg:items-end"
      aria-hidden="true"
    >
      <div v-for="n in 4" :key="n" class="flex flex-col gap-2">
        <FnSkeleton class="h-4 w-24" />
        <FnSkeleton class="h-12 w-full rounded-md" />
      </div>
      <FnSkeleton class="h-12 w-40 rounded-lg" />
      <FnSkeleton class="h-12 w-28 rounded-md" />
    </FnSkeletonGroup>

    <section
      v-if="(filtersOpen || isDesktop) && !loading && (items.length || hasFilters)"
      class="grid gap-4 rounded-xl border border-border bg-surface p-5 shadow-[var(--shadow-card)] sm:grid-cols-2 lg:grid-cols-[minmax(0,1.2fr)_minmax(0,1fr)_minmax(0,1fr)_minmax(0,1.3fr)_auto_auto] lg:items-end"
    >
      <div class="flex flex-col gap-2">
        <span class="text-sm font-semibold text-text">{{ t("applications.track") }}</span>
        <FnSelect
          v-model="trackFilter"
          :options="trackOptions"
          :aria-label="t('applications.track')"
        />
      </div>
      <div class="flex flex-col gap-2">
        <span class="text-sm font-semibold text-text">{{ t("applications.status") }}</span>
        <FnSelect
          v-model="statusFilter"
          :options="statusOptions"
          :aria-label="t('applications.status')"
        />
      </div>
      <div class="flex flex-col gap-2">
        <span class="text-sm font-semibold text-text">{{ t("applications.method") }}</span>
        <FnSelect
          v-model="methodFilter"
          :options="methodOptions"
          :aria-label="t('applications.method')"
        />
      </div>
      <div class="flex flex-col gap-2">
        <span class="text-sm font-semibold text-text">{{ t("applications.find") }}</span>
        <FnInput
          v-model="q"
          type="search"
          :placeholder="t('applications.findPlaceholder')"
          :aria-label="t('applications.find')"
        />
      </div>
      <FnSegmented v-model="view" :items="viewItems" :label="t('applications.viewMode')" />
      <FnButton
        class="min-h-12"
        tone="quiet"
        size="sm"
        :disabled="savingView"
        @click="saveCurrentView"
        >{{ t("applications.saveView") }}</FnButton
      >
    </section>

    <div v-if="(views.data.value ?? []).length" class="flex flex-wrap gap-2">
      <FnChip
        v-for="v in views.data.value ?? []"
        :key="v.id"
        class="cursor-pointer"
        @click="applyView(v.filters || {})"
        >{{ v.name }}</FnChip
      >
    </div>

    <section
      v-if="!loading && (items.length || hasFilters)"
      class="flex flex-col gap-3 rounded-xl border border-border bg-surface p-4 shadow-[var(--shadow-card)]"
    >
      <div class="flex flex-wrap items-center gap-2">
        <h2 class="font-display text-h4 font-semibold text-text">
          {{ t("applications.funnel") }}
        </h2>
        <div class="w-40">
          <FnSelect
            v-model="periodValue"
            :options="periodOptions"
            :aria-label="t('today.period')"
          />
        </div>
      </div>
      <p class="text-sm leading-6 text-text-secondary">{{ t("applications.funnelHint") }}</p>
      <p class="text-sm tabular-nums text-text">
        <span v-for="([label, n], i) in funnel" :key="label">
          <span v-if="i"> → </span>{{ n }} {{ label }}
        </span>
      </p>
      <ul
        v-if="outcomes.length"
        class="flex flex-wrap gap-3 text-xs tabular-nums text-text-secondary"
      >
        <li v-for="[m, stats] in outcomes" :key="m">
          {{ m }}: {{ stats.submitted ?? 0 }} / {{ stats.responded ?? 0 }} /
          {{ stats.interview ?? 0 }}
        </li>
      </ul>
    </section>

    <FnSkeletonGroup
      v-if="loading"
      :label="t('common.loading')"
      class="flex flex-col gap-3 rounded-xl border border-border bg-surface p-4 shadow-[var(--shadow-card)]"
      aria-hidden="true"
    >
      <div class="flex flex-wrap items-center gap-2">
        <FnSkeleton class="h-4 w-24" />
        <FnSkeleton class="h-10 w-40 rounded-md" />
      </div>
      <FnSkeleton class="h-4 w-full max-w-2xl" />
      <FnSkeleton class="h-4 w-3/4 max-w-lg" />
    </FnSkeletonGroup>

    <FnSkeletonGroup v-if="loading" :label="t('common.loading')">
      <SkeletonTable
        v-if="view === 'table'"
        :columns="4"
        :rows="6"
        min-width="640px"
        class="rounded-xl"
      />
      <div v-else class="flex gap-3 overflow-x-auto pb-4">
        <section
          v-for="n in 6"
          :key="n"
          class="flex w-56 shrink-0 flex-col gap-2 border border-border bg-canvas p-2"
        >
          <FnSkeleton class="h-3.5 w-24" />
          <div
            v-for="c in 3"
            :key="c"
            class="flex flex-col gap-2 border border-border bg-surface p-2"
          >
            <FnSkeleton class="h-4 w-4/5" />
            <FnSkeleton class="h-3.5 w-3/5" />
          </div>
        </section>
      </div>
    </FnSkeletonGroup>

    <template v-else-if="view === 'table'">
      <FnEmptyState
        v-if="!items.length"
        :title="hasFilters ? t('applications.emptyFiltered') : t('applications.emptyTitle')"
        :body="hasFilters ? t('applications.emptyFilteredBody') : t('applications.emptyBody')"
      >
        <FnButton
          v-if="hasFilters"
          tone="quiet"
          @click="
            trackId = '';
            status = '';
            method = '';
            q = '';
          "
        >
          {{ t("applications.clearFilters") }}
        </FnButton>
        <template v-else>
          <FnButton tone="primary" @click="manualOpen = true">{{ t("applications.log") }}</FnButton>
          <FnButton as-child tone="quiet">
            <NuxtLink to="/jobs">{{ t("applications.browseJobs") }}</NuxtLink>
          </FnButton>
        </template>
      </FnEmptyState>
      <div
        v-else
        class="overflow-x-auto rounded-xl border border-border bg-surface shadow-[var(--shadow-card)]"
      >
        <table class="w-full min-w-[640px] text-left text-sm">
          <thead class="bg-surface-muted text-xs font-semibold text-text-secondary">
            <tr>
              <th class="px-4 py-3 font-semibold">{{ t("applications.role") }}</th>
              <th class="px-4 py-3 font-semibold">{{ t("applications.status") }}</th>
              <th class="px-4 py-3 font-semibold">{{ t("applications.method") }}</th>
              <th class="px-4 py-3 font-semibold">{{ t("applications.submitted") }}</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-border">
            <tr
              v-for="a in items"
              :key="a.id"
              class="cursor-pointer transition-colors hover:bg-surface-muted/60"
              @click="navigateTo(`/applications/${a.id}`)"
            >
              <td class="px-4 py-4">
                <div class="font-medium text-text">{{ a.job_title || "—" }}</div>
                <div class="text-text-secondary">{{ a.company_name }}</div>
              </td>
              <td class="px-4 py-4">
                <div class="w-40" @click.stop>
                  <FnSelect
                    :model-value="a.status"
                    :options="statusChoices"
                    :aria-label="t('applications.status')"
                    @update:model-value="moveStatus(a.id, $event)"
                  />
                </div>
              </td>
              <td class="py-3 pr-3 font-mono text-[0.6875rem]">{{ a.method }}</td>
              <td class="py-3 pr-3 font-mono text-[0.6875rem]">
                {{ a.submitted_at ? fmt.dateTime(a.submitted_at) : "" }}
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </template>

    <div v-else class="flex gap-3 overflow-x-auto pb-4">
      <section
        v-for="col in STATUSES"
        :key="col"
        class="flex w-56 shrink-0 snap-start flex-col gap-2 rounded-xl border border-border bg-canvas p-3 shadow-[var(--shadow-card)]"
        @dragover.prevent
        @drop.prevent="onDrop(col)"
      >
        <h3 class="text-caption font-semibold text-text-secondary">
          {{ col }}
          <span class="tabular-nums">({{ byStatus[col]?.length ?? 0 }})</span>
        </h3>
        <article
          v-for="a in byStatus[col] ?? []"
          :key="a.id"
          draggable="true"
          class="cursor-grab rounded-lg border border-border bg-surface p-3 text-sm shadow-[var(--shadow-control)] active:cursor-grabbing"
          @dragstart="onDragStart(a.id)"
          @click="navigateTo(`/applications/${a.id}`)"
        >
          <p class="font-medium text-text">{{ a.job_title }}</p>
          <p class="text-text-secondary">{{ a.company_name }}</p>
        </article>
      </section>
    </div>

    <div
      v-if="manualOpen"
      class="fixed inset-0 z-40 flex items-end justify-center bg-black/50 p-4 sm:items-center"
      role="dialog"
      aria-modal="true"
      @click.self="manualOpen = false"
    >
      <div class="w-full max-w-md space-y-3 border border-border bg-canvas p-4">
        <h2 class="font-medium">{{ t("applications.log") }}</h2>
        <label class="flex flex-col gap-2 text-sm font-semibold text-text">
          {{ t("applications.track") }}
          <select
            v-model="manualTrack"
            class="min-h-11 border border-border bg-canvas px-2 text-sm text-text"
          >
            <option v-for="tr in tracks.data.value ?? []" :key="tr.id" :value="tr.id">
              {{ tr.name }}
            </option>
          </select>
        </label>
        <label class="flex flex-col gap-2 text-sm font-semibold text-text">
          {{ t("applications.company") }}
          <input
            v-model="manualCompany"
            class="min-h-11 border border-border bg-canvas px-2 text-sm text-text"
          />
        </label>
        <label class="flex flex-col gap-2 text-sm font-semibold text-text">
          {{ t("applications.title") }}
          <input
            v-model="manualTitle"
            class="min-h-11 border border-border bg-canvas px-2 text-sm text-text"
          />
        </label>
        <label class="flex flex-col gap-2 text-sm font-semibold text-text">
          {{ t("applications.url") }}
          <input
            v-model="manualUrl"
            class="min-h-11 border border-border bg-canvas px-2 text-sm text-text"
          />
        </label>
        <div class="flex justify-end gap-2">
          <FnButton tone="quiet" size="sm" @click="manualOpen = false">{{
            t("common.cancel")
          }}</FnButton>
          <FnButton size="sm" @click="createManual">{{ t("common.save") }}</FnButton>
        </div>
      </div>
    </div>

    <div
      v-if="noteOpen"
      class="fixed inset-0 z-40 flex items-end justify-center bg-black/50 p-4 sm:items-center"
      role="dialog"
      aria-modal="true"
      @click.self="noteOpen = false"
    >
      <div class="w-full max-w-md space-y-3 border border-border bg-canvas p-4">
        <h2 class="font-medium">{{ t("applications.noteRequired") }}</h2>
        <textarea
          v-model="noteText"
          rows="3"
          class="w-full border border-border bg-canvas p-2 text-sm"
        />
        <div class="flex justify-end gap-2">
          <FnButton tone="quiet" size="sm" @click="noteOpen = false">{{
            t("common.cancel")
          }}</FnButton>
          <FnButton size="sm" :disabled="!noteText.trim()" @click="confirmNoteMove">{{
            t("common.save")
          }}</FnButton>
        </div>
      </div>
    </div>
  </div>
</template>
