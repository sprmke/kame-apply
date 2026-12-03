<script setup lang="ts">
import {
  applicationAnswersApiV1ApplicationsApplicationIdAnswersGet,
  client,
  getApplicationApiV1ApplicationsAppIdGet,
  patchNotesApiV1ApplicationsAppIdNotesPatch,
  patchStatusApiV1ApplicationsAppIdStatusPatch,
  type ApplicationRead,
  type ApplicationStatusBody,
  type ItemRead,
} from "@kame/api-client";
import {
  FnButton,
  FnChip,
  FnRouteLine,
  FnSelect,
  FnSkeleton,
  FnSkeletonGroup,
  useToast,
} from "@kame/ui";
import { useQuery, useQueryClient } from "@tanstack/vue-query";
import { useWorkspaceStore } from "~/stores/workspace";

type ApplyRun = {
  id: string;
  status: string;
  ats: string;
  page_url: string;
  submit_approved: boolean;
  last_step_seq: number;
  runner_id: string | null;
  failure_reason: string | null;
};
type Checkpoint = {
  id: string;
  run_id: string;
  kind: string;
  detail: Record<string, unknown>;
  status: string;
  decision: Record<string, unknown> | null;
};
type RunStep = {
  id: string;
  seq: number;
  action: string;
  field_label: string;
  value_redacted: string;
  outcome: string;
  screenshot_r2?: string | null;
};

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
  "job_closed",
] as const;

function labelize(value: string): string {
  return value.replace(/_/g, " ").replace(/\b\w/g, (letter) => letter.toUpperCase());
}

const statusOptions = STATUSES.map((value) => ({ value, label: labelize(value) }));

const { t } = useI18n();
const toast = useToast();
const apiError = useApiError();
const ws = useWorkspaceStore();
const qc = useQueryClient();
const route = useRoute();
const fmt = useFormat();

const appId = computed(() => String(route.params.id));
const notes = ref("");
const noteForStatus = ref("");
const savingNotes = ref(false);
const startingRunner = ref(false);
const runnerWarnings = ref<string[]>([]);
const resolving = ref<string | null>(null);
const typedValue = ref("");

const strategy = useQuery({
  queryKey: computed(() => ["app-strategy", ws.currentId, appId.value]),
  queryFn: async () => {
    const [cap, sal, fu] = await Promise.all([
      client.get({
        url: `/api/v1/applications/${appId.value}/company-cap`,
        throwOnError: true,
      }),
      client.get({
        url: `/api/v1/applications/${appId.value}/salary-advice`,
        throwOnError: true,
      }),
      client.get({
        url: `/api/v1/applications/${appId.value}/follow-up-drafts`,
        throwOnError: true,
      }),
    ]);
    return {
      cap: cap.data as { message: string; warn: boolean; exceeds: boolean },
      salary: sal.data as {
        suggested_min: number | null;
        suggested_max: number | null;
        currency: string;
        rationale: string;
      },
      followUps: fu.data as { day_7: string; day_14: string },
    };
  },
  enabled: computed(() => Boolean(ws.currentId && appId.value)),
});

type InterviewPrep = {
  company_brief: string;
  likely_questions: Array<{ q: string; hint: string }>;
  star_stories: Array<{ situation: string; action: string }>;
  checklist: Array<{ item: string }>;
};
type ReferralMatch = {
  contact: { id: string; name: string; company: string };
  score: number;
  reason: string;
};

const prepGenerating = ref(false);
const draftingReferral = ref<string | null>(null);
const referralDraft = ref("");

const interviewPrep = useQuery({
  queryKey: computed(() => ["interview-prep", ws.currentId, appId.value]),
  queryFn: async () => {
    try {
      const { data } = await client.get({
        url: `/api/v1/applications/${appId.value}/interview-prep`,
        throwOnError: true,
      });
      return data as InterviewPrep;
    } catch {
      return null;
    }
  },
  enabled: computed(() => Boolean(ws.currentId && appId.value)),
});

const referralMatches = useQuery({
  queryKey: computed(() => ["referral-matches", ws.currentId, appId.value]),
  queryFn: async () => {
    const { data } = await client.get({
      url: `/api/v1/applications/${appId.value}/referral-matches`,
      throwOnError: true,
    });
    return data as ReferralMatch[];
  },
  enabled: computed(() => Boolean(ws.currentId && appId.value)),
});

const detail = useQuery({
  queryKey: computed(() => ["application", ws.currentId, appId.value]),
  queryFn: async () => {
    const { data } = await getApplicationApiV1ApplicationsAppIdGet({
      path: { app_id: appId.value },
      throwOnError: true,
    });
    return data as ApplicationRead;
  },
  enabled: computed(() => Boolean(ws.currentId && appId.value)),
});

const runs = useQuery({
  queryKey: computed(() => ["apply-runs", ws.currentId, appId.value]),
  queryFn: async () => {
    const { data } = await client.get({
      url: "/api/v1/runs",
      query: { application_id: appId.value },
      throwOnError: true,
    });
    return (data ?? []) as ApplyRun[];
  },
  enabled: computed(() => Boolean(ws.currentId && appId.value)),
  refetchInterval: 4000,
});

const activeRun = computed(() => {
  const list = runs.data.value ?? [];
  return (
    list.find((r) => ["queued", "running", "needs_you", "paused"].includes(r.status)) ??
    list[0] ??
    null
  );
});

const checkpoints = useQuery({
  queryKey: computed(() => ["apply-checkpoints", ws.currentId, activeRun.value?.id]),
  queryFn: async () => {
    const id = activeRun.value?.id;
    if (!id) return [] as Checkpoint[];
    const { data } = await client.get({
      url: `/api/v1/runs/${id}/checkpoints`,
      throwOnError: true,
    });
    return (data ?? []) as Checkpoint[];
  },
  enabled: computed(() => Boolean(ws.currentId && activeRun.value?.id)),
  refetchInterval: 3000,
});

const steps = useQuery({
  queryKey: computed(() => ["apply-steps", ws.currentId, activeRun.value?.id]),
  queryFn: async () => {
    const id = activeRun.value?.id;
    if (!id) return [] as RunStep[];
    const { data } = await client.get({
      url: `/api/v1/runs/${id}/steps`,
      throwOnError: true,
    });
    return (data ?? []) as RunStep[];
  },
  enabled: computed(() => Boolean(ws.currentId && activeRun.value?.id)),
});

const openCheckpoint = computed(
  () => (checkpoints.data.value ?? []).find((c) => c.status === "open") ?? null,
);

async function startRunner() {
  if (!app.value) return;
  startingRunner.value = true;
  try {
    const { data } = await client.post({
      url: "/api/v1/runs/runner/start",
      body: { application_id: app.value.id, allow_submit: true },
      throwOnError: true,
    });
    runnerWarnings.value =
      (data as { policy?: { warnings?: string[] } } | undefined)?.policy?.warnings ?? [];
    await qc.invalidateQueries({ queryKey: ["apply-runs", ws.currentId, appId.value] });
    await qc.invalidateQueries({ queryKey: ["application", ws.currentId, appId.value] });
  } catch (e) {
    toast.push({ title: apiError(e), tone: "danger" });
  } finally {
    startingRunner.value = false;
  }
}

async function resolveCheckpoint(decision: string) {
  const cp = openCheckpoint.value;
  if (!cp) return;
  resolving.value = decision;
  try {
    await client.post({
      url: `/api/v1/runs/checkpoints/${cp.id}/resolve`,
      body: {
        decision,
        value: decision === "typed_value" ? typedValue.value : undefined,
      },
      throwOnError: true,
    });
    typedValue.value = "";
    await qc.invalidateQueries({
      queryKey: ["apply-checkpoints", ws.currentId, activeRun.value?.id],
    });
    await qc.invalidateQueries({ queryKey: ["apply-runs", ws.currentId, appId.value] });
    await qc.invalidateQueries({ queryKey: ["application", ws.currentId, appId.value] });
    await qc.invalidateQueries({ queryKey: ["needs-you", ws.currentId] });
  } catch (e) {
    toast.push({ title: apiError(e), tone: "danger" });
  } finally {
    resolving.value = null;
  }
}

async function handoff() {
  if (!activeRun.value) return;
  try {
    const { data } = await client.post({
      url: `/api/v1/runs/${activeRun.value.id}/handoff`,
      throwOnError: true,
    });
    const url = (data as { url?: string })?.url;
    if (url) window.open(url, "_blank", "noopener");
    await qc.invalidateQueries({ queryKey: ["apply-runs", ws.currentId, appId.value] });
  } catch (e) {
    toast.push({ title: apiError(e), tone: "danger" });
  }
}

const deskAnswers = useQuery({
  queryKey: computed(() => ["application-answers", ws.currentId, appId.value]),
  queryFn: async () => {
    const { data } = await applicationAnswersApiV1ApplicationsApplicationIdAnswersGet({
      path: { application_id: appId.value },
      throwOnError: true,
    });
    return (data ?? []) as ItemRead[];
  },
  enabled: computed(() => Boolean(ws.currentId && appId.value)),
});

watch(
  () => detail.data.value?.notes,
  (v) => {
    notes.value = v ?? "";
  },
  { immediate: true },
);

const app = computed(() => detail.data.value ?? null);
const loading = computed(
  () => !ws.loaded || detail.isPending.value || (detail.isFetching.value && !app.value),
);
const jobDescription = computed(() => {
  const job = app.value?.job as Record<string, unknown> | null | undefined;
  return String(job?.description_text || "");
});

async function changeStatus(next: string | undefined) {
  if (!app.value || !next) return;
  try {
    await patchStatusApiV1ApplicationsAppIdStatusPatch({
      path: { app_id: app.value.id },
      body: {
        status: next as ApplicationStatusBody["status"],
        note: noteForStatus.value,
      },
      throwOnError: true,
    });
    noteForStatus.value = "";
    await qc.invalidateQueries({ queryKey: ["application", ws.currentId, appId.value] });
    await qc.invalidateQueries({ queryKey: ["applications", ws.currentId] });
    await qc.invalidateQueries({ queryKey: ["home", ws.currentId] });
  } catch (e) {
    toast.push({ title: apiError(e), tone: "danger" });
  }
}

async function saveNotes() {
  if (!app.value) return;
  savingNotes.value = true;
  try {
    await patchNotesApiV1ApplicationsAppIdNotesPatch({
      path: { app_id: app.value.id },
      body: { notes: notes.value },
      throwOnError: true,
    });
    await qc.invalidateQueries({ queryKey: ["application", ws.currentId, appId.value] });
  } catch (e) {
    toast.push({ title: apiError(e), tone: "danger" });
  } finally {
    savingNotes.value = false;
  }
}

async function copyFollowUp() {
  const text = app.value?.follow_up_draft || "";
  if (!text) return;
  try {
    await navigator.clipboard.writeText(text);
    toast.push({ title: t("applications.copied") });
  } catch {
    toast.push({ title: t("applications.copyFailed"), tone: "danger" });
  }
}

async function generatePrep() {
  prepGenerating.value = true;
  try {
    await client.post({
      url: `/api/v1/applications/${appId.value}/interview-prep`,
      throwOnError: true,
    });
    await qc.invalidateQueries({ queryKey: ["interview-prep", ws.currentId, appId.value] });
  } catch (e) {
    toast.push({ title: apiError(e), tone: "danger" });
  } finally {
    prepGenerating.value = false;
  }
}

async function draftReferral(contactId: string) {
  draftingReferral.value = contactId;
  try {
    const { data } = await client.post({
      url: `/api/v1/applications/${appId.value}/referral-drafts`,
      body: { contact_id: contactId },
      throwOnError: true,
    });
    referralDraft.value = (data as { draft: string }).draft;
  } catch (e) {
    toast.push({ title: apiError(e), tone: "danger" });
  } finally {
    draftingReferral.value = null;
  }
}

function checkpointLabel(kind: string): string {
  const labels: Record<string, string> = {
    login: "Sign in to continue",
    captcha: "Complete the security check",
    ai_restricted: "This page asks for answers without AI",
    sensitive_field: "Enter this detail yourself",
    unknown_required: "A required field needs your answer",
    answer_approval: "Approve the answers",
    risk: "Review the risk",
    final_review: "Final check",
    blocked: "Stopped by the site",
  };
  return labels[kind] ?? "Needs your decision";
}

const ROUTE_STEPS = ["Ready", "In progress", "Submitted", "Interview", "Offer"] as const;

function routeStepIndex(status: string): number {
  if (status === "ready") return 0;
  if (["in_progress", "needs_you"].includes(status)) return 1;
  if (["submitted", "responded"].includes(status)) return 2;
  if (status === "interview") return 3;
  if (status === "offer") return 4;
  if (["rejected", "ghosted", "withdrawn", "job_closed"].includes(status)) return 2;
  return 1;
}

function statusLabel(status: string): string {
  const labels: Record<string, string> = {
    queued: "Queued",
    running: "Filling forms",
    needs_you: "Needs you",
    paused: "Paused",
    done: "Done",
    failed: "Stopped",
    cancelled: "Cancelled",
  };
  return labels[status] ?? status.replaceAll("_", " ");
}
</script>

<template>
  <div class="app-page flex w-full flex-col gap-5">
    <NuxtLink to="/applications" class="text-sm font-semibold text-primary-700">{{
      t("nav.applications")
    }}</NuxtLink>

    <FnSkeletonGroup v-if="loading" :label="t('common.loading')" class="flex flex-col gap-6">
      <header class="flex flex-col gap-2 border-b border-border pb-4">
        <div class="flex flex-wrap items-start justify-between gap-3">
          <div class="flex min-w-0 flex-1 flex-col gap-2">
            <FnSkeleton class="h-8 w-3/5" />
            <FnSkeleton class="h-4 w-2/5" />
          </div>
          <FnSkeleton class="h-7 w-24 shrink-0 rounded-full" />
        </div>
        <div class="flex flex-wrap gap-2">
          <FnSkeleton class="h-4 w-28" />
          <FnSkeleton class="h-4 w-20" />
        </div>
      </header>

      <section class="flex flex-col gap-2">
        <FnSkeleton class="h-4 w-24" />
        <div class="flex flex-wrap gap-2">
          <FnSkeleton class="h-12 w-48 rounded-md" />
          <FnSkeleton class="h-11 min-w-48 flex-1 rounded-sm" />
        </div>
      </section>

      <section class="flex flex-col gap-3">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <FnSkeleton class="h-4 w-20" />
          <FnSkeleton class="h-11 w-28 rounded-md" />
        </div>
        <FnSkeleton class="h-4 w-3/5" />
      </section>

      <section class="flex flex-col gap-3">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <FnSkeleton class="h-4 w-32" />
          <FnSkeleton class="h-11 w-32 rounded-md" />
        </div>
        <FnSkeleton class="h-4 w-full" />
        <FnSkeleton class="h-4 w-4/5" />
      </section>

      <section class="flex flex-col gap-3">
        <FnSkeleton class="h-4 w-24" />
        <div class="divide-y divide-border border-y border-border">
          <div
            v-for="n in 2"
            :key="n"
            class="flex flex-wrap items-center justify-between gap-2 py-2"
          >
            <FnSkeleton class="h-4 w-40" />
            <FnSkeleton class="h-11 w-28 rounded-md" />
          </div>
        </div>
      </section>

      <section class="flex flex-col gap-2">
        <FnSkeleton class="h-4 w-24" />
        <div class="divide-y divide-border border-y border-border">
          <div v-for="n in 3" :key="n" class="flex justify-between gap-3 py-2">
            <FnSkeleton class="h-4 w-32" />
            <FnSkeleton class="h-3.5 w-24" />
          </div>
        </div>
      </section>

      <section class="flex flex-col gap-2">
        <div class="flex items-center justify-between gap-2">
          <FnSkeleton class="h-4 w-24" />
          <FnSkeleton class="h-4 w-20" />
        </div>
        <FnSkeleton class="h-14 w-full rounded-lg" />
        <FnSkeleton class="h-14 w-full rounded-lg" />
      </section>

      <section class="flex flex-col gap-2">
        <FnSkeleton class="h-4 w-16" />
        <FnSkeleton class="h-28 w-full rounded-sm" />
        <div class="flex justify-end">
          <FnSkeleton class="h-11 w-24 rounded-md" />
        </div>
      </section>
    </FnSkeletonGroup>
    <template v-else-if="app">
      <PageHeader
        :title="app.job_title || t('applications.title')"
        :lede="app.company_name || undefined"
      >
        <template #actions>
          <FnChip>{{ labelize(app.status) }}</FnChip>
        </template>
      </PageHeader>

      <FnRouteLine
        :steps="[...ROUTE_STEPS]"
        :active="routeStepIndex(app.status)"
        :label="t('applications.status')"
      />

      <header class="flex flex-col gap-2 border-b border-border pb-4">
        <p v-if="app.duplicate_warning" class="text-sm text-danger-700">
          {{ t("applications.duplicate") }}
        </p>
        <div class="flex flex-wrap gap-2 text-sm">
          <a
            v-if="app.apply_url"
            :href="app.apply_url"
            target="_blank"
            rel="noopener"
            class="text-primary-700 underline"
            >{{ t("applications.openPosting") }}</a
          >
          <span class="font-mono text-[0.6875rem] text-text-secondary">{{ app.method }}</span>
          <span v-if="app.lens_grade" class="font-mono text-[0.6875rem] text-text-secondary">{{
            app.lens_grade
          }}</span>
        </div>
      </header>

      <section class="flex flex-col gap-2">
        <h2 class="font-display text-h4 font-semibold text-text">
          {{ t("applications.status") }}
        </h2>
        <div class="flex flex-wrap gap-2">
          <div class="w-48">
            <FnSelect
              :model-value="app.status"
              :options="statusOptions"
              :aria-label="t('applications.status')"
              @update:model-value="changeStatus"
            />
          </div>
          <input
            v-model="noteForStatus"
            type="text"
            class="min-h-11 min-w-[12rem] flex-1 border border-border bg-canvas px-2 text-sm"
            :placeholder="t('applications.statusNote')"
          />
        </div>
      </section>

      <section class="flex flex-col gap-3">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <h2 class="font-display text-h4 font-semibold text-text">
            {{ t("applications.runner") }}
          </h2>
          <div class="flex flex-wrap gap-2">
            <FnButton
              v-if="['ready', 'in_progress', 'needs_you'].includes(app.status)"
              size="sm"
              :disabled="startingRunner"
              @click="startRunner"
              >{{ t("applications.applyRunner") }}</FnButton
            >
            <FnButton
              v-if="activeRun && ['running', 'needs_you', 'paused'].includes(activeRun.status)"
              size="sm"
              tone="quiet"
              @click="handoff"
              >{{ t("applications.handoff") }}</FnButton
            >
          </div>
        </div>
        <p v-if="runnerWarnings.length" class="text-sm text-warning-700">
          {{ runnerWarnings.join(" ") }}
        </p>
        <div v-if="activeRun" class="flex flex-wrap items-center gap-2 text-sm">
          <FnChip>{{ statusLabel(activeRun.status) }}</FnChip>
          <span class="text-text-secondary">{{
            t("applications.stepCount", { n: activeRun.last_step_seq })
          }}</span>
        </div>
        <div v-if="openCheckpoint" class="flex flex-col gap-2 border border-border bg-surface p-3">
          <p class="text-sm font-medium text-text">{{ checkpointLabel(openCheckpoint.kind) }}</p>
          <p class="text-sm text-text-secondary">
            {{
              String(
                openCheckpoint.detail.label || openCheckpoint.detail.message || openCheckpoint.kind,
              )
            }}
          </p>
          <input
            v-if="openCheckpoint.kind === 'sensitive_field'"
            v-model="typedValue"
            type="password"
            autocomplete="off"
            class="min-h-11 border border-border bg-canvas px-2 text-sm"
            :aria-label="t('applications.typedValue')"
          />
          <div class="flex flex-wrap gap-2">
            <p
              v-if="openCheckpoint.kind === 'final_review'"
              class="w-full text-sm leading-6 text-text-secondary"
            >
              {{ t("applications.consequenceSubmit") }}
            </p>
            <FnButton
              v-if="openCheckpoint.kind === 'final_review'"
              size="sm"
              :disabled="!!resolving"
              @click="resolveCheckpoint('approve_submit')"
              >{{ t("applications.approveSubmit") }}</FnButton
            >
            <FnButton
              v-if="openCheckpoint.kind === 'final_review'"
              size="sm"
              tone="quiet"
              :disabled="!!resolving"
              @click="resolveCheckpoint('deny_submit')"
              >{{ t("applications.denySubmit") }}</FnButton
            >
            <FnButton
              v-if="openCheckpoint.kind === 'sensitive_field'"
              size="sm"
              :disabled="!!resolving || !typedValue"
              @click="resolveCheckpoint('typed_value')"
              >{{ t("common.save") }}</FnButton
            >
            <FnButton
              v-if="openCheckpoint.kind !== 'final_review'"
              size="sm"
              :disabled="!!resolving"
              @click="resolveCheckpoint('continue')"
              >{{ t("common.continue") }}</FnButton
            >
            <FnButton
              size="sm"
              tone="quiet"
              :disabled="!!resolving"
              @click="resolveCheckpoint('skip')"
              >{{ t("applications.skip") }}</FnButton
            >
            <FnButton
              size="sm"
              tone="quiet"
              :disabled="!!resolving"
              @click="resolveCheckpoint('cancel')"
              >{{ t("common.cancel") }}</FnButton
            >
          </div>
        </div>
        <LiveViewCanvas
          v-if="
            activeRun && ['queued', 'running', 'needs_you', 'paused'].includes(activeRun.status)
          "
          :run-id="activeRun.id"
          :open-checkpoint-kind="openCheckpoint?.kind ?? null"
        />
        <ol
          v-if="(steps.data.value ?? []).length"
          class="divide-y divide-border border-y border-border text-sm"
        >
          <li v-for="st in steps.data.value ?? []" :key="st.id" class="py-2">
            <span class="font-mono text-[0.6875rem] text-text-secondary">{{ st.seq }}</span>
            <span class="ml-2 font-medium">{{ st.action }}</span>
            <span class="ml-2 text-text-secondary">{{ st.field_label }}</span>
            <span
              v-if="st.value_redacted"
              class="ml-2 font-mono text-[0.6875rem] text-text-secondary"
              >{{ st.value_redacted }}</span
            >
            <span
              v-if="st.screenshot_r2"
              class="ml-2 font-mono text-[0.6875rem] text-primary-700"
              >{{ t("applications.replay") }}</span
            >
          </li>
        </ol>
      </section>

      <section v-if="strategy.data.value" class="flex flex-col gap-2 text-sm">
        <p
          v-if="strategy.data.value.cap.warn || strategy.data.value.cap.exceeds"
          class="text-primary-800"
        >
          {{ strategy.data.value.cap.message }}
        </p>
        <p v-if="strategy.data.value.salary.suggested_min != null" class="text-text-secondary">
          {{ strategy.data.value.salary.suggested_min }}–{{
            strategy.data.value.salary.suggested_max
          }}
          {{ strategy.data.value.salary.currency }}
        </p>
      </section>

      <section class="flex flex-col gap-3">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <h2 class="font-display text-h4 font-semibold text-text">
            {{ t("applications.interviewPrep") }}
          </h2>
          <FnButton size="sm" :disabled="prepGenerating" @click="generatePrep">{{
            t("applications.generatePrep")
          }}</FnButton>
        </div>
        <FnSkeletonGroup
          v-if="interviewPrep.isPending.value"
          :label="t('common.loading')"
          class="flex flex-col gap-2"
        >
          <FnSkeleton class="h-4 w-full" />
          <FnSkeleton class="h-4 w-4/5" />
          <FnSkeleton class="h-4 w-3/5" />
          <FnSkeleton class="h-4 w-2/3" />
        </FnSkeletonGroup>
        <template v-else-if="interviewPrep.data.value">
          <p class="text-sm text-text-secondary">{{ interviewPrep.data.value.company_brief }}</p>
          <ul class="flex flex-col gap-2 text-sm">
            <li v-for="(q, i) in interviewPrep.data.value.likely_questions.slice(0, 5)" :key="i">
              <span class="font-medium text-text">{{ q.q }}</span>
            </li>
          </ul>
        </template>
      </section>

      <section class="flex flex-col gap-3">
        <h2 class="font-display text-h4 font-semibold text-text">
          {{ t("applications.referrals") }}
        </h2>
        <FnSkeletonGroup v-if="referralMatches.isPending.value" :label="t('common.loading')">
          <ul class="divide-y divide-border border-y border-border text-sm">
            <li
              v-for="n in 2"
              :key="n"
              class="flex flex-wrap items-center justify-between gap-2 py-2"
            >
              <FnSkeleton class="h-4 w-2/5" />
              <FnSkeleton class="h-11 w-28 rounded-md" />
            </li>
          </ul>
        </FnSkeletonGroup>
        <ul v-else class="divide-y divide-border border-y border-border text-sm">
          <li
            v-for="m in referralMatches.data.value ?? []"
            :key="m.contact.id"
            class="flex flex-wrap items-center justify-between gap-2 py-2"
          >
            <span
              >{{ m.contact.name }}
              <span class="text-text-secondary">· {{ m.contact.company }}</span></span
            >
            <FnButton
              size="sm"
              tone="quiet"
              :disabled="draftingReferral === m.contact.id"
              @click="draftReferral(m.contact.id)"
              >{{ t("applications.draftReferral") }}</FnButton
            >
          </li>
        </ul>
        <pre
          v-if="referralDraft"
          class="whitespace-pre-wrap border border-border bg-surface p-3 text-sm text-text"
          >{{ referralDraft }}</pre>
      </section>

      <section
        v-if="app.follow_up_draft || strategy.data.value?.followUps"
        class="flex flex-col gap-2"
      >
        <div class="flex items-center justify-between gap-2">
          <h2 class="font-display text-h4 font-semibold text-text">
            {{ t("applications.followUp") }}
          </h2>
          <FnButton size="sm" tone="quiet" @click="copyFollowUp">{{
            t("applications.copy")
          }}</FnButton>
        </div>
        <p v-if="app.reminder_at" class="font-mono text-[0.6875rem] text-text-secondary">
          {{ fmt.dateTime(app.reminder_at) }}
        </p>
        <pre
          class="whitespace-pre-wrap rounded-xl border border-border bg-surface p-3 text-body-lg text-text"
          >{{ app.follow_up_draft || strategy.data.value?.followUps?.day_7 }}</pre>
        <pre
          v-if="strategy.data.value?.followUps?.day_14"
          class="whitespace-pre-wrap rounded-xl border border-border bg-surface p-3 text-body-lg text-text"
          >{{ strategy.data.value.followUps.day_14 }}</pre>
      </section>

      <section class="flex flex-col gap-2">
        <h2 class="font-display text-h4 font-semibold text-text">
          {{ t("applications.timeline") }}
        </h2>
        <ol class="divide-y divide-border border-y border-border text-sm">
          <li v-for="e in app.events ?? []" :key="String(e.id)" class="py-2">
            <div class="flex justify-between gap-3">
              <span class="font-medium text-text">{{ e.type }}</span>
              <span class="shrink-0 font-mono text-[0.6875rem] text-text-secondary">{{
                e.at ? fmt.dateTime(String(e.at)) : ""
              }}</span>
            </div>
            <p v-if="e.note" class="text-text-secondary">{{ e.note }}</p>
          </li>
        </ol>
      </section>

      <section v-if="(app.reminders ?? []).length" class="flex flex-col gap-2">
        <h2 class="font-display text-h4 font-semibold text-text">
          {{ t("applications.reminders") }}
        </h2>
        <ul class="divide-y divide-border border-y border-border text-sm">
          <li v-for="r in app.reminders ?? []" :key="String(r.id)" class="py-2">
            <span class="font-medium">{{ r.kind }}</span>
            <span class="ml-2 font-mono text-[0.6875rem] text-text-secondary">{{
              r.due_at ? fmt.dateTime(String(r.due_at)) : ""
            }}</span>
          </li>
        </ul>
      </section>

      <section v-if="app.job" class="flex flex-col gap-2">
        <h2 class="font-display text-h4 font-semibold text-text">
          {{ t("applications.snapshot") }}
        </h2>
        <p class="text-sm text-text-secondary">
          {{
            app.job_snapshot_r2 ? t("applications.snapshotSaved") : t("applications.snapshotLive")
          }}
        </p>
        <div
          class="max-h-64 overflow-y-auto border border-border bg-surface p-3 text-sm whitespace-pre-wrap"
        >
          {{ jobDescription }}
        </div>
      </section>

      <section class="flex flex-col gap-2">
        <div class="flex items-center justify-between gap-2">
          <h2 class="font-display text-h4 font-semibold text-text">
            {{ t("nav.answers") }}
          </h2>
          <NuxtLink
            :to="`/answers?application=${app.id}`"
            class="text-sm text-primary-700 underline"
            >{{ t("answers.draft") }}</NuxtLink
          >
        </div>
        <FnSkeletonGroup v-if="deskAnswers.isPending.value" :label="t('common.loading')">
          <ul class="divide-y divide-border border-y border-border text-sm">
            <li v-for="n in 2" :key="n" class="flex flex-col gap-2 py-2">
              <FnSkeleton class="h-4 w-3/5" />
              <FnSkeleton class="h-3.5 w-4/5" />
            </li>
          </ul>
        </FnSkeletonGroup>
        <ul
          v-else-if="(deskAnswers.data.value ?? []).length"
          class="divide-y divide-border border-y border-border text-sm"
        >
          <li v-for="a in deskAnswers.data.value ?? []" :key="a.id" class="py-2">
            <p class="font-medium text-text">{{ a.question }}</p>
            <p class="text-text-secondary">{{ a.draft || t("answers.writeYourself") }}</p>
          </li>
        </ul>
      </section>

      <section class="flex flex-col gap-2">
        <h2 class="font-display text-h4 font-semibold text-text">
          {{ t("applications.notes") }}
        </h2>
        <textarea v-model="notes" rows="5" class="border border-border bg-canvas p-2 text-sm" />
        <div class="flex justify-end">
          <FnButton size="sm" :disabled="savingNotes" @click="saveNotes">{{
            t("common.save")
          }}</FnButton>
        </div>
      </section>
    </template>
  </div>
</template>
