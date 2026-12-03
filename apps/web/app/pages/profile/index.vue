<script setup lang="ts">
import { useActiveProfile } from "~/composables/useActiveProfile";
import { useAuthStore } from "~/stores/auth";
import type { ExperienceRead } from "@kame/api-client";
import {
  FnButton,
  FnCard,
  FnChip,
  FnProgress,
  FnSkeleton,
  FnSkeletonGroup,
  useToast,
} from "@kame/ui";

const { t } = useI18n();
const auth = useAuthStore();
const toast = useToast();
const apiError = useApiError();
const { profile, profileId, loading, ensureProfile } = useActiveProfile();
const interviewOpen = ref(false);

/** The API seeds "My profile" as a placeholder; show the person's name instead. */
const heading = computed(() => {
  const name = profile.value?.display_name?.trim();
  if (!name || name === "My profile") return auth.user?.name?.trim() ?? "";
  return name;
});

onMounted(async () => {
  try {
    await ensureProfile();
  } catch (e) {
    toast.push({ title: apiError(e), tone: "danger" });
  }
});

function chipTone(s: string): "neutral" | "accent" | "pencil" {
  if (s === "strong") return "accent";
  if (s === "weak") return "pencil";
  return "neutral";
}

function expLabel(e: ExperienceRead) {
  const end = e.is_current ? t("career.present") : e.end_date || "";
  return [e.start_date, end].filter(Boolean).join(" to ");
}

function proofLabel(strength: string | null | undefined): string {
  return strength === "strong" ? t("career.proofStrong") : t("career.proofWeak");
}

const completeness = computed(() => {
  const p = profile.value;
  if (!p) return 0;
  const checks = [
    Boolean(p.display_name),
    Boolean(p.headline),
    Boolean(p.location),
    Boolean(p.experiences?.length),
    Boolean(p.bullets?.length),
    Boolean(p.skills?.length),
  ];
  return Math.round((checks.filter(Boolean).length / checks.length) * 100);
});

const nextSteps = computed(() => {
  const p = profile.value;
  if (!p) return [];
  const out: { label: string; to: string }[] = [];
  if (!p.headline) out.push({ label: t("career.addHeadline"), to: "/start" });
  if (!p.location) out.push({ label: t("career.addLocation"), to: "/start" });
  if (!p.experiences?.length)
    out.push({ label: t("career.addExperience"), to: "/profile/onboarding" });
  if (!p.skills?.length) out.push({ label: t("career.addSkills"), to: "/profile/onboarding" });
  return out.slice(0, 3);
});
</script>

<template>
  <div class="flex flex-col gap-5">
    <FnSkeletonGroup v-if="loading" :label="t('common.loading')" class="flex flex-col gap-5">
      <section class="flex flex-col gap-4">
        <div class="flex flex-wrap items-start justify-between gap-3">
          <div class="flex min-w-0 flex-1 flex-col gap-2">
            <FnSkeleton class="h-8 w-2/5" />
            <FnSkeleton class="h-4 w-3/5" />
            <FnSkeleton class="h-3.5 w-1/3" />
          </div>
          <div class="flex w-full flex-wrap gap-2 sm:w-auto">
            <FnSkeleton class="h-12 w-36 shrink-0 rounded-md" />
            <FnSkeleton class="h-12 w-28 shrink-0 rounded-md" />
          </div>
        </div>
        <FnSkeleton class="h-4 w-full max-w-2xl" />
        <FnSkeleton class="h-4 w-4/5 max-w-xl" />
        <div class="flex flex-col gap-2 rounded-xl border border-border bg-surface p-4">
          <div class="flex items-center justify-between gap-2">
            <FnSkeleton class="h-4 w-32" />
            <FnSkeleton class="h-4 w-10" />
          </div>
          <FnSkeleton class="h-2 w-full rounded-full" />
          <FnSkeleton class="h-3.5 w-1/2" />
        </div>
      </section>

      <section class="flex flex-col gap-3">
        <div class="flex flex-col gap-1">
          <FnSkeleton class="h-4 w-32" />
          <FnSkeleton class="h-3.5 w-3/5" />
        </div>
        <div v-for="n in 2" :key="n" class="flex flex-col gap-3 border-t border-border py-4">
          <div class="flex flex-wrap items-baseline justify-between gap-2">
            <FnSkeleton class="h-4 w-2/5" />
            <FnSkeleton class="h-3.5 w-24" />
          </div>
          <div v-for="b in 2" :key="b" class="flex items-start gap-2">
            <FnSkeleton class="h-6 w-16 shrink-0 rounded-full" />
            <FnSkeleton class="h-4 flex-1" />
          </div>
        </div>
      </section>

      <section class="flex flex-col gap-2">
        <FnSkeleton class="h-4 w-20" />
        <div class="flex flex-wrap gap-2">
          <FnSkeleton v-for="n in 6" :key="n" class="h-7 w-24 rounded-full" />
        </div>
      </section>
    </FnSkeletonGroup>
    <template v-else-if="profile">
      <FilledFromResume page="profile" :control="t('setup.control.profile')" />
      <section class="flex flex-col gap-4">
        <div class="flex flex-wrap items-center justify-between gap-3">
          <div class="min-w-0 flex-1">
            <h2 v-if="heading" class="font-display text-h2 font-semibold text-text">
              {{ heading }}
            </h2>
            <p v-if="profile.headline" class="text-text-secondary">{{ profile.headline }}</p>
            <p v-if="profile.location" class="text-sm text-text-secondary">
              {{ profile.location }}
            </p>
          </div>
          <div class="flex flex-wrap gap-2">
            <FnButton tone="ghost" @click="interviewOpen = true">{{
              t("career.interview")
            }}</FnButton>
            <FnButton tone="primary" @click="navigateTo('/profile/onboarding')">{{
              t("career.upload")
            }}</FnButton>
          </div>
        </div>
        <p v-if="profile.summary" class="max-w-prose text-body-lg text-text">
          {{ profile.summary }}
        </p>

        <FnCard padding="sm">
          <FnProgress :value="completeness" :label="t('career.completeness')" show-value />
          <ul v-if="nextSteps.length" class="mt-3 flex flex-col gap-1 text-sm">
            <li v-for="step in nextSteps" :key="step.label">
              <NuxtLink :to="step.to" class="text-primary-700 underline">{{ step.label }}</NuxtLink>
            </li>
          </ul>
        </FnCard>
      </section>

      <FnCard as="section" padding="sm" class="gap-3">
        <div class="flex flex-col gap-1">
          <h3 class="font-display text-h3 font-semibold text-text">
            {{ t("career.experiences") }}
          </h3>
          <p class="text-sm leading-6 text-text-secondary">{{ t("career.evidenceHint") }}</p>
        </div>
        <p v-if="!profile.experiences?.length" class="text-sm text-text-secondary">
          {{ t("career.emptyExperiences") }}
        </p>
        <article
          v-for="exp in profile.experiences"
          :key="exp.id"
          class="border-t border-border py-4"
        >
          <div class="flex flex-wrap items-baseline justify-between gap-2">
            <h4 class="font-medium text-text">{{ exp.title }} · {{ exp.company }}</h4>
            <span class="text-xs tabular-nums text-text-secondary">{{ expLabel(exp) }}</span>
          </div>
          <ul class="mt-2 flex flex-col gap-2">
            <li
              v-for="b in profile.bullets.filter((x) => x.experience_id === exp.id)"
              :key="b.id"
              class="flex items-start gap-2 text-sm"
            >
              <FnChip :tone="chipTone(b.evidence_strength ?? 'weak')" class="mt-0.5 shrink-0">{{
                proofLabel(b.evidence_strength)
              }}</FnChip>
              <span :class="b.do_not_use ? 'text-text-secondary line-through' : 'text-text'">{{
                b.text
              }}</span>
            </li>
          </ul>
        </article>
      </FnCard>

      <ProfileFacets v-if="profileId" />

      <FnCard as="section" padding="sm" class="gap-2">
        <h3 class="font-display text-h3 font-semibold text-text">
          {{ t("career.skills") }}
        </h3>
        <div v-if="profile.skills?.length" class="flex flex-wrap gap-2">
          <FnChip v-for="sk in profile.skills" :key="sk.id">
            {{ sk.name }}<template v-if="sk.years != null"> · {{ sk.years }}y</template>
          </FnChip>
        </div>
        <p v-else class="text-sm text-text-secondary">{{ t("career.emptySkills") }}</p>
      </FnCard>

      <InterviewDrawer v-if="profileId" v-model:open="interviewOpen" :profile-id="profileId" />
    </template>
    <p v-else class="text-sm text-text-secondary">{{ t("career.missing") }}</p>
  </div>
</template>
