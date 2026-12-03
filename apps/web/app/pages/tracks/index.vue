<script setup lang="ts">
import {
  archiveApiV1TracksTrackIdArchivePost,
  createScheduleApiV1TracksTrackIdSchedulesPost,
  createTrackApiV1TracksPost,
  duplicateApiV1TracksTrackIdDuplicatePost,
  listTemplatesApiV1TracksTemplatesGet,
  listTracksApiV1TracksGet,
  planSearchApiV1TracksPlanPost,
  type CriteriaV1,
  type TrackRead,
  type TrackTemplateRead,
} from "@kame/api-client";
import {
  FnBadge,
  FnButton,
  FnCard,
  FnChip,
  FnDialog,
  FnEmptyState,
  FnField,
  FnIconTile,
  FnInput,
  FnMenu,
  FnSkeleton,
  FnSkeletonGroup,
  FnTextarea,
  useToast,
} from "@kame/ui";
import { trackIconName, trackTileHue } from "~/composables/useTrackTileHue";
import { useQuery, useQueryClient } from "@tanstack/vue-query";
import { useActiveProfile } from "~/composables/useActiveProfile";
import { useExperience } from "~/composables/useExperience";
import { useWorkspaceStore } from "~/stores/workspace";

const { t } = useI18n();
const toast = useToast();
const apiError = useApiError();
const ws = useWorkspaceStore();
const qc = useQueryClient();
const { ensureProfile, profileId } = useActiveProfile();
const exp = useExperience();

type Mode = "describe" | "template" | "copy";
const open = ref(false);
const mode = ref<Mode>("describe");
const creating = ref(false);
const nlDraft = ref("");
const nameDraft = ref("");
const planning = ref(false);
const plan = ref<CriteriaV1 | null>(null);
const planName = ref("");
const industryDraft = ref("");
const fieldTouched = ref(false);
const BASE_INDUSTRY = "general";

watch(
  () => exp.primary.value,
  (value) => {
    if (!fieldTouched.value) industryDraft.value = value;
  },
  { immediate: true },
);

watch(
  () => ws.currentId,
  () => {
    fieldTouched.value = false;
    industryDraft.value = "";
  },
);

const enabledKeys = computed(
  () => new Set([...exp.enabled.value.map((item) => item.key), BASE_INDUSTRY]),
);

function templateFits(templateIndustry: string): boolean {
  if (!industryDraft.value || industryDraft.value === BASE_INDUSTRY) return true;
  return enabledKeys.value.has(templateIndustry) || templateIndustry === BASE_INDUSTRY;
}

const tracks = useQuery({
  queryKey: computed(() => ["tracks", ws.currentId]),
  queryFn: async () => {
    const { data } = await listTracksApiV1TracksGet({ throwOnError: true });
    return (data ?? []) as TrackRead[];
  },
  enabled: computed(() => Boolean(ws.currentId)),
});

const templates = useQuery({
  queryKey: computed(() => ["track-templates", ws.currentId]),
  queryFn: async () => {
    const { data } = await listTemplatesApiV1TracksTemplatesGet({ throwOnError: true });
    return (data ?? []) as TrackTemplateRead[];
  },
  enabled: computed(() => Boolean(ws.currentId) && open.value),
});

async function refresh() {
  await qc.invalidateQueries({ queryKey: ["tracks", ws.currentId] });
}

/** A new search starts with recommended defaults so it works without another screen. */
async function addDefaultSchedule(trackId: string) {
  try {
    await createScheduleApiV1TracksTrackIdSchedulesPost({
      path: { track_id: trackId },
      body: {
        preset: "every_4_hours",
        timezone: Intl.DateTimeFormat().resolvedOptions().timeZone || "UTC",
        quiet_hours: { start: "22:00", end: "07:00" },
        daily_cap: 12,
      },
      throwOnError: true,
    });
  } catch {
    // The search works without a schedule; the automation tab offers another try.
  }
}

function reset() {
  nlDraft.value = "";
  nameDraft.value = "";
  plan.value = null;
  planName.value = "";
  mode.value = "describe";
}

function openNew() {
  reset();
  open.value = true;
}

async function createFromTemplate(slug: string) {
  creating.value = true;
  try {
    const pid = await ensureProfile();
    const { data } = await createTrackApiV1TracksPost({
      body: { profile_id: pid, template_slug: slug, industry: industryDraft.value || undefined },
      throwOnError: true,
    });
    open.value = false;
    await refresh();
    if (data?.id) {
      await addDefaultSchedule(String(data.id));
      await navigateTo(`/tracks/${data.id}`);
    }
  } catch (e) {
    toast.push({ title: apiError(e), tone: "danger" });
  } finally {
    creating.value = false;
  }
}

watch(nlDraft, () => {
  if (plan.value) plan.value = null;
});

async function checkSettings() {
  if (!nlDraft.value.trim()) return;
  planning.value = true;
  try {
    const { data } = await planSearchApiV1TracksPlanPost({
      body: { text: nlDraft.value.trim(), industry: industryDraft.value || undefined },
      throwOnError: true,
    });
    if (!data) return;
    plan.value = data.criteria as CriteriaV1;
    planName.value = data.name || "";
    if (!nameDraft.value.trim() && data.name) nameDraft.value = data.name;
  } catch (e) {
    toast.push({ title: apiError(e), tone: "danger" });
  } finally {
    planning.value = false;
  }
}

function removePlanSkill(skill: string) {
  if (!plan.value) return;
  plan.value = {
    ...plan.value,
    skills: {
      must: (plan.value.skills?.must ?? []).filter((s) => s !== skill),
      nice: (plan.value.skills?.nice ?? []).filter((s) => s !== skill),
      exclude: plan.value.skills?.exclude ?? [],
    },
  };
}

function togglePlanAgencies() {
  if (!plan.value) return;
  const companies = plan.value.companies;
  plan.value = {
    ...plan.value,
    companies: {
      include: companies?.include ?? [],
      exclude: companies?.exclude ?? [],
      sizes: companies?.sizes ?? [],
      industries: companies?.industries ?? [],
      stages: companies?.stages ?? [],
      exclude_agencies: !companies?.exclude_agencies,
    },
  };
}

async function createFromText() {
  if (!nameDraft.value.trim() && !nlDraft.value.trim()) return;
  creating.value = true;
  try {
    const pid = profileId.value ?? (await ensureProfile());
    const body = {
      profile_id: pid,
      name: nameDraft.value.trim() || planName.value || nlDraft.value.trim().slice(0, 80),
      nl_text: nlDraft.value.trim(),
      industry: industryDraft.value || undefined,
      ...(plan.value ? { criteria: plan.value } : { suggest: true }),
    };
    const { data } = await createTrackApiV1TracksPost({ body, throwOnError: true });
    open.value = false;
    reset();
    await refresh();
    if (data?.id) {
      await addDefaultSchedule(String(data.id));
      await navigateTo(`/tracks/${data.id}`);
    }
  } catch (e) {
    toast.push({ title: apiError(e), tone: "danger" });
  } finally {
    creating.value = false;
  }
}

async function duplicate(id: string) {
  try {
    const { data } = await duplicateApiV1TracksTrackIdDuplicatePost({
      path: { track_id: id },
      throwOnError: true,
    });
    await refresh();
    open.value = false;
    if (data?.id) await navigateTo(`/tracks/${data.id}`);
  } catch (e) {
    toast.push({ title: apiError(e), tone: "danger" });
  }
}

async function archive(id: string) {
  try {
    await archiveApiV1TracksTrackIdArchivePost({ path: { track_id: id }, throwOnError: true });
    await refresh();
  } catch (e) {
    toast.push({ title: apiError(e), tone: "danger" });
  }
}

const trackRows = computed(() => tracks.data.value ?? []);
const templateRows = computed(() =>
  (templates.data.value ?? []).filter((tmpl) => templateFits(tmpl.industry)),
);
const tracksLoading = computed(
  () => !ws.loaded || tracks.isPending.value || (tracks.isFetching.value && !tracks.data.value),
);
const templatesLoading = computed(() => templates.isPending.value);

const autonomyLabel = computed<Record<string, string>>(() => ({
  discover: t("tracks.autonomyDiscover"),
  prepare: t("tracks.autonomyPrepare"),
  assist: t("tracks.autonomyAssist"),
  auto_submit: t("tracks.autonomyAuto"),
}));
</script>

<template>
  <div class="app-page flex w-full flex-col gap-5">
    <PageHeader :title="t('tracks.title')" :lede="t('tracks.lede')">
      <template #actions>
        <FnButton tone="primary" @click="openNew">{{ t("tracks.new") }}</FnButton>
      </template>
    </PageHeader>

    <FnSkeletonGroup
      v-if="tracksLoading"
      :label="t('common.loading')"
      class="grid gap-4 sm:grid-cols-2 xl:grid-cols-3"
      aria-busy="true"
    >
      <div
        v-for="n in 2"
        :key="n"
        class="flex flex-col gap-3 rounded-xl border border-border bg-surface p-4 shadow-[var(--shadow-card)] sm:p-5"
      >
        <div class="flex items-start justify-between gap-3">
          <div class="flex min-w-0 flex-1 flex-col gap-2">
            <FnSkeleton class="h-11 w-44 max-w-full rounded-full" />
            <FnSkeleton class="mt-1 h-4 w-3/5" />
          </div>
          <FnSkeleton class="h-7 w-20 shrink-0 rounded-full" />
        </div>
        <FnSkeleton class="h-3.5 w-44" />
        <div class="flex flex-wrap items-center gap-2 border-t border-border pt-3">
          <FnSkeleton class="h-11 w-32 rounded-md" />
          <FnSkeleton class="h-11 w-28 rounded-md" />
          <div class="flex items-center gap-1 sm:ml-auto">
            <FnSkeleton class="h-11 w-24 rounded-md" />
            <FnSkeleton class="h-11 w-20 rounded-md" />
          </div>
        </div>
      </div>
    </FnSkeletonGroup>

    <FnEmptyState
      v-else-if="!trackRows.length"
      :title="t('tracks.emptyTitle')"
      :body="t('tracks.emptyBody')"
    />

    <ul v-else class="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
      <li v-for="tr in trackRows" :key="tr.id">
        <FnCard tone="interactive" padding="sm" as="article" class="h-full">
          <header class="mb-3 flex items-start gap-2">
            <NuxtLink :to="`/tracks/${tr.id}`" class="flex min-w-0 flex-1 items-start gap-3">
              <FnIconTile :hue="trackTileHue(tr.color_hue)" size="sm" class="shrink-0">
                <NavIcon :name="trackIconName(tr.icon)" :size="18" />
              </FnIconTile>
              <span class="min-w-0">
                <span class="block font-display text-h3 font-semibold text-text">{{
                  tr.name
                }}</span>
                <span class="mt-1 block line-clamp-2 text-sm leading-6 text-text-secondary">
                  {{
                    tr.summary && tr.summary !== tr.name ? tr.summary : t("tracks.summaryFallback")
                  }}
                </span>
              </span>
            </NuxtLink>
            <FnMenu
              :items="[
                { label: t('tracks.duplicate'), onSelect: () => duplicate(tr.id) },
                { label: t('tracks.archive'), tone: 'danger', onSelect: () => archive(tr.id) },
              ]"
            >
              <FnButton tone="ghost" size="sm" icon-only :aria-label="t('common.more')">
                <NavIcon name="ph:dots-three" :size="18" />
              </FnButton>
            </FnMenu>
          </header>
          <div class="flex flex-wrap items-center gap-x-2 gap-y-1.5 text-sm text-text-secondary">
            <FnBadge :tone="tr.status === 'paused' ? 'warning' : 'success'">
              {{ tr.status === "paused" ? t("tracks.paused") : t("tracks.active") }}
            </FnBadge>
            <FnBadge
              v-if="tr.industry && tr.industry !== BASE_INDUSTRY"
              tone="neutral"
              class="font-normal"
            >
              {{ exp.packLabel(tr.industry) }}
            </FnBadge>
            <span class="mt-1 basis-full">
              {{ t("tracks.howMuchLabel") }}:
              <span class="font-semibold text-text">{{
                autonomyLabel[tr.autonomy] ?? tr.autonomy
              }}</span>
            </span>
          </div>
          <template #footer>
            <FnButton as-child size="sm" tone="primary">
              <NuxtLink :to="`/jobs?track=${tr.id}`">{{ t("tracks.viewMatches") }}</NuxtLink>
            </FnButton>
            <FnButton as-child size="sm" tone="ghost">
              <NuxtLink :to="`/tracks/${tr.id}/settings`">{{ t("tracks.tabAutomation") }}</NuxtLink>
            </FnButton>
          </template>
        </FnCard>
      </li>
      <li>
        <button
          type="button"
          class="flex h-full min-h-[12rem] w-full flex-col items-center justify-center gap-2 rounded-xl border border-dashed border-border bg-canvas p-6 text-center transition-colors hover:border-primary-200 hover:bg-primary-50"
          @click="openNew"
        >
          <FnIconTile hue="violet" size="md">
            <NavIcon name="ph:plus" :size="22" />
          </FnIconTile>
          <span class="text-sm font-semibold text-primary-700">{{ t("tracks.new") }}</span>
        </button>
      </li>
    </ul>

    <FnDialog
      v-model:open="open"
      :title="t('searches.newTitle')"
      :description="t('searches.newIntro')"
      :close-label="t('common.close')"
    >
      <div class="flex flex-col gap-4">
        <div
          class="inline-flex w-fit max-w-full gap-1 rounded-xl bg-surface-muted p-1"
          role="tablist"
        >
          <button
            v-for="item in [
              ['describe', t('searches.tabDescribe')],
              ['template', t('searches.tabTemplate')],
              ['copy', t('searches.tabCopy')],
            ] as const"
            :key="item[0]"
            type="button"
            role="tab"
            class="min-h-11 shrink-0 rounded-md px-3 text-sm font-semibold"
            :class="
              mode === item[0]
                ? 'bg-surface text-primary-700 shadow-[var(--shadow-card)]'
                : 'text-text-secondary'
            "
            :aria-selected="mode === item[0]"
            @click="mode = item[0]"
          >
            {{ item[1] }}
          </button>
        </div>

        <template v-if="mode === 'describe'">
          <div class="flex flex-col gap-2">
            <span class="text-sm font-semibold text-text">{{ t("tracks.field") }}</span>
            <div class="flex flex-wrap items-center gap-2">
              <button
                v-for="item in exp.enabled.value"
                :key="item.key"
                type="button"
                class="min-h-11 rounded-full border px-3 text-sm font-medium transition-colors focus-visible:ring-4 focus-visible:ring-primary-100 focus-visible:outline-none"
                :class="
                  industryDraft === item.key
                    ? 'border-primary-500 bg-primary-50 text-primary-700'
                    : 'border-border bg-canvas text-text-secondary hover:border-primary-200'
                "
                :aria-pressed="industryDraft === item.key"
                @click="((industryDraft = item.key), (fieldTouched = true))"
              >
                {{ exp.packLabel(item.key) }}
              </button>
            </div>
            <p class="text-xs text-text-secondary">{{ t("tracks.fieldHint") }}</p>
          </div>

          <FnField v-slot="{ id }" :label="t('searches.describeLabel')">
            <FnTextarea
              :id="id"
              v-model="nlDraft"
              :rows="3"
              maxlength="8000"
              :placeholder="t('searches.describePlaceholder')"
              autofocus
            />
          </FnField>

          <div
            v-if="plan"
            class="flex flex-col gap-3 rounded-lg border border-dashed border-pencil bg-canvas p-3"
          >
            <p class="text-sm font-semibold text-text">{{ t("searches.preview") }}</p>
            <div class="flex flex-wrap gap-2">
              <FnChip
                v-for="title in plan.titles?.filter((x) => !x.exclude) ?? []"
                :key="title.title"
                tone="accent"
                >{{ title.title }}</FnChip
              >
              <FnChip
                v-for="s in plan.skills?.must ?? []"
                :key="`m-${s}`"
                tone="neutral"
                removable
                :remove-label="t('tracks.removeChip')"
                @remove="removePlanSkill(s)"
                >{{ s }}</FnChip
              >
              <FnChip
                v-for="s in plan.skills?.nice ?? []"
                :key="`n-${s}`"
                tone="pencil"
                removable
                :remove-label="t('tracks.removeChip')"
                @remove="removePlanSkill(s)"
                >{{ s }}</FnChip
              >
              <button
                type="button"
                class="inline-flex min-h-11 items-center gap-1.5 rounded-full border px-4 text-xs font-semibold transition-colors"
                :class="
                  plan.companies?.exclude_agencies
                    ? 'border-border bg-surface-muted text-text'
                    : 'border-dashed border-border-strong bg-surface text-text-secondary hover:bg-surface-muted'
                "
                :aria-pressed="Boolean(plan.companies?.exclude_agencies)"
                @click="togglePlanAgencies"
              >
                <span aria-hidden="true">{{ plan.companies?.exclude_agencies ? "✓" : "+" }}</span>
                {{ t("tracks.noAgencies") }}
              </button>
            </div>
          </div>

          <FnField v-slot="{ id }" :label="t('searches.nameLabel')" :hint="t('searches.nameHint')">
            <FnInput
              :id="id"
              v-model="nameDraft"
              maxlength="200"
              :placeholder="t('searches.namePlaceholder')"
            />
          </FnField>

          <div class="flex flex-wrap gap-2">
            <FnButton tone="primary" :disabled="creating" @click="createFromText">
              {{ creating ? t("searches.creating") : t("searches.create") }}
            </FnButton>
            <FnButton tone="quiet" :disabled="planning || !nlDraft.trim()" @click="checkSettings">
              {{ planning ? t("tracks.checkingSettings") : t("tracks.checkSettings") }}
            </FnButton>
          </div>
        </template>

        <template v-else-if="mode === 'template'">
          <FnSkeletonGroup
            v-if="templatesLoading"
            :label="t('common.loading')"
            class="grid gap-2 sm:grid-cols-2"
          >
            <div
              v-for="n in 6"
              :key="n"
              class="flex min-h-14 items-center rounded-lg border border-border bg-canvas px-3"
            >
              <FnSkeleton class="h-8 w-36 max-w-full rounded-full" />
            </div>
          </FnSkeletonGroup>
          <ul v-else class="grid gap-2 sm:grid-cols-2">
            <li v-for="tmpl in templateRows" :key="tmpl.slug">
              <button
                type="button"
                class="flex min-h-14 w-full items-center gap-2 rounded-lg border border-border bg-canvas px-3 text-left text-sm transition-colors hover:border-primary-200 hover:bg-primary-50"
                :disabled="creating"
                @click="createFromTemplate(tmpl.slug)"
              >
                <FnIconTile
                  :hue="trackTileHue(tmpl.color_hue)"
                  size="sm"
                  class="pointer-events-none"
                  :label="tmpl.name"
                >
                  <NavIcon name="ph:path" :size="16" />
                </FnIconTile>
                <span class="min-w-0 flex-1 truncate font-semibold text-text">{{ tmpl.name }}</span>
              </button>
            </li>
          </ul>
        </template>

        <template v-else>
          <FnEmptyState
            v-if="!trackRows.length"
            :title="t('searches.copyNone')"
            :body="t('searches.newIntro')"
          />
          <ul v-else class="flex flex-col divide-y divide-border">
            <li v-for="tr in trackRows" :key="tr.id" class="flex min-h-14 items-center gap-3 py-2">
              <span class="min-w-0 flex-1 truncate text-sm text-text">{{ tr.name }}</span>
              <FnButton size="sm" tone="quiet" :disabled="creating" @click="duplicate(tr.id)">
                {{ t("tracks.duplicate") }}
              </FnButton>
            </li>
          </ul>
        </template>
      </div>
    </FnDialog>
  </div>
</template>
