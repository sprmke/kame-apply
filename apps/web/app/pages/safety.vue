<script setup lang="ts">
import {
  checkThisApiV1SafetyCheckThisPost,
  flaggedJobsApiV1SafetyFlaggedGet,
  riskDecisionApiV1JobsJobIdRiskDecisionPost,
  type CheckThisRead,
  type FlaggedJobRead,
} from "@kame/api-client";
import {
  FnButton,
  FnEmptyState,
  FnRiskSeal,
  FnSectionCard,
  FnSegmented,
  FnSkeleton,
  FnSkeletonGroup,
  FnTextarea,
  useToast,
} from "@kame/ui";
import { useMutation, useQuery, useQueryClient } from "@tanstack/vue-query";
import { useWorkspaceStore } from "~/stores/workspace";

const { t } = useI18n();
const toast = useToast();
const apiError = useApiError();
const ws = useWorkspaceStore();
const qc = useQueryClient();

const tab = ref<"flagged" | "check">("flagged");
const tabItems = computed(() => [
  { value: "flagged", label: t("safety.flagged") },
  { value: "check", label: t("safety.checkTab") },
]);
const checkInput = ref("");
const checkResult = ref<CheckThisRead | null>(null);
const confirmJobId = ref<string | null>(null);

function sealLevel(level: string): "clear" | "caution" | "danger" {
  if (level === "red") return "danger";
  if (level === "yellow") return "caution";
  return "clear";
}

function sealLabel(level: string): string {
  if (level === "red") return "High risk";
  if (level === "yellow") return "Caution";
  return "Clear";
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

function reasonText(r: unknown): string {
  if (typeof r === "string") return r;
  if (r && typeof r === "object") {
    const o = r as { evidence?: string; signal?: string };
    return o.evidence || o.signal || "";
  }
  return "";
}

function visibleReasons(reasons: unknown[] | undefined): unknown[] {
  return (reasons || []).filter((r) => {
    const text = reasonText(r).toLowerCase();
    const parts = text
      .split(/[,·|]/)
      .map((part) => part.trim())
      .filter(Boolean);
    return parts.length > 0 && !parts.every((part) => STOP_REASONS.has(part));
  });
}

const flagged = useQuery({
  queryKey: computed(() => ["safety-flagged", ws.currentId]),
  queryFn: async () => {
    const { data } = await flaggedJobsApiV1SafetyFlaggedGet({ throwOnError: true });
    return (data ?? []) as FlaggedJobRead[];
  },
  enabled: computed(() => Boolean(ws.currentId)),
});

const checkMut = useMutation({
  mutationFn: async () => {
    const text = checkInput.value.trim();
    const looksUrl = /^https?:\/\//i.test(text);
    const { data } = await checkThisApiV1SafetyCheckThisPost({
      body: looksUrl ? { url: text } : { text },
      throwOnError: true,
    });
    return data as CheckThisRead;
  },
  onSuccess: (data) => {
    checkResult.value = data;
  },
  onError: (e) => toast.push({ title: apiError(e), tone: "danger" }),
});

async function decide(jobId: string, decision: "continue" | "skip" | "reported" | "not_scam") {
  try {
    await riskDecisionApiV1JobsJobIdRiskDecisionPost({
      path: { job_id: jobId },
      body: {
        decision,
        confirm_risk: decision === "continue",
      },
      throwOnError: true,
    });
    confirmJobId.value = null;
    await qc.invalidateQueries({ queryKey: ["safety-flagged", ws.currentId] });
  } catch (e) {
    toast.push({ title: apiError(e), tone: "danger" });
  }
}
</script>

<template>
  <div class="app-page flex w-full flex-col gap-5">
    <PageHeader :title="t('nav.safety')" :lede="t('safety.lede')" />
    <FnSegmented v-model="tab" :items="tabItems" :label="t('nav.safety')" />

    <section v-if="tab === 'flagged'">
      <FnSkeletonGroup
        v-if="flagged.isPending.value"
        :label="t('common.loading')"
        class="overflow-hidden rounded-xl border border-border bg-surface shadow-[var(--shadow-card)]"
      >
        <div
          v-for="n in 3"
          :key="n"
          class="flex flex-col gap-3 border-b border-border p-5 last:border-b-0"
        >
          <div class="flex min-w-0 flex-1 flex-col gap-2">
            <div class="flex flex-wrap items-center gap-2">
              <FnSkeleton class="h-7 w-20 rounded-full" />
              <FnSkeleton class="h-4 w-3/5" />
            </div>
            <FnSkeleton class="h-3.5 w-2/5" />
            <FnSkeleton class="h-3.5 w-4/5" />
            <FnSkeleton class="h-3.5 w-3/5" />
          </div>
          <div class="flex flex-wrap gap-1">
            <FnSkeleton class="h-11 w-16 rounded-md" />
            <FnSkeleton class="h-11 w-20 rounded-md" />
            <FnSkeleton class="h-11 w-24 rounded-md" />
            <FnSkeleton class="h-11 w-24 rounded-md" />
          </div>
        </div>
      </FnSkeletonGroup>
      <FnEmptyState
        v-else-if="!(flagged.data.value || []).length"
        :title="t('safety.emptyFlagged')"
        :body="t('safety.emptyFlaggedBody')"
      />
      <ul
        v-else
        class="divide-y divide-border overflow-hidden rounded-xl border border-border bg-surface shadow-[var(--shadow-card)]"
      >
        <li
          v-for="row in flagged.data.value"
          :key="String(row.job_id)"
          class="flex flex-col gap-3 p-5"
        >
          <div class="min-w-0 flex-1">
            <div class="flex flex-wrap items-center gap-2">
              <FnRiskSeal :level="sealLevel(row.level)" :label="sealLabel(row.level)" />
              <span class="line-clamp-2 font-medium text-text">{{ row.title }}</span>
            </div>
            <p class="mt-0.5 text-sm text-text-muted">{{ row.company_name }}</p>
            <ul class="mt-2 space-y-1 text-sm text-text-secondary">
              <li v-for="(r, i) in visibleReasons(row.reasons).slice(0, 4)" :key="i">
                {{ reasonText(r) }}
              </li>
            </ul>
            <p v-if="row.override" class="mt-1 text-xs text-text-muted">
              Decision: {{ row.override }}
            </p>
          </div>
          <div class="flex flex-wrap items-center justify-end gap-2">
            <FnButton size="sm" tone="quiet" @click="decide(String(row.job_id), 'skip')"
              >Skip</FnButton
            >
            <FnButton size="sm" tone="quiet" @click="decide(String(row.job_id), 'reported')"
              >Report</FnButton
            >
            <FnButton size="sm" tone="quiet" @click="decide(String(row.job_id), 'not_scam')"
              >Not a scam</FnButton
            >
            <FnButton
              v-if="row.level === 'red'"
              size="sm"
              tone="primary"
              @click="confirmJobId = String(row.job_id)"
              >Continue</FnButton
            >
            <FnButton
              v-else
              size="sm"
              tone="primary"
              @click="decide(String(row.job_id), 'continue')"
              >Continue</FnButton
            >
          </div>
          <div
            v-if="confirmJobId === String(row.job_id)"
            class="w-full rounded-xl border border-danger-700 bg-surface-muted p-4 text-sm text-text"
          >
            <p>This job is marked high risk. Continue anyway?</p>
            <div class="mt-2 flex gap-2">
              <FnButton size="sm" tone="danger" @click="decide(String(row.job_id), 'continue')"
                >Confirm</FnButton
              >
              <FnButton size="sm" tone="ghost" @click="confirmJobId = null">Cancel</FnButton>
            </div>
          </div>
        </li>
      </ul>
    </section>

    <FnSectionCard v-else :title="t('safety.checkThis')" :intro="t('safety.checkIntro')">
      <FnTextarea
        v-model="checkInput"
        :rows="6"
        class="w-full"
        :aria-label="t('safety.checkLabel')"
      />
      <FnButton
        size="sm"
        tone="primary"
        :disabled="!checkInput.trim() || checkMut.isPending.value"
        @click="checkMut.mutate()"
        >Check</FnButton
      >
      <div v-if="checkResult" class="space-y-3 rounded-xl border border-border bg-canvas p-5">
        <FnRiskSeal :level="sealLevel(checkResult.level)" :label="sealLabel(checkResult.level)" />
        <ul class="space-y-1 text-sm text-text">
          <li v-for="(r, i) in visibleReasons(checkResult.reasons).slice(0, 6)" :key="i">
            {{ reasonText(r) }}
          </li>
        </ul>
        <p class="text-sm text-text-secondary">{{ checkResult.advice }}</p>
      </div>
    </FnSectionCard>
  </div>
</template>
