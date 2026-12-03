<script setup lang="ts">
import { FnToaster } from "@kame/ui";
import LandingDoodle from "~/components/LandingDoodle.vue";
import LandingIllustration from "~/components/LandingIllustration.vue";

const { t } = useI18n();
useTheme();

const proofKeys = ["auth.panelPoint1", "auth.panelPoint2", "auth.panelPoint3"] as const;
const proofIcons = ["ph:magnifying-glass", "ph:hand", "ph:shield-check"] as const;
</script>

<template>
  <div class="min-h-dvh bg-canvas text-text">
    <div class="grid min-h-dvh lg:grid-cols-2">
      <div
        class="relative flex items-start justify-center overflow-hidden px-4 py-8 pb-[max(2rem,env(safe-area-inset-bottom))] sm:px-8 lg:items-center lg:px-12"
      >
        <div
          class="pointer-events-none absolute -top-24 -right-24 size-72 rounded-full bg-primary-100/70"
          aria-hidden="true"
        />
        <LandingDoodle
          name="twinkle"
          class="pointer-events-none absolute bottom-10 left-8 hidden size-6 text-primary-200 sm:block"
        />

        <div class="relative flex w-full max-w-md flex-col">
          <NuxtLink to="/" class="mb-8 inline-flex lg:hidden" :aria-label="t('app.name')">
            <BrandMark wordmark />
          </NuxtLink>
          <main id="main" tabindex="-1" class="focus:outline-none">
            <slot />
          </main>
        </div>
      </div>

      <aside
        class="wash-hero relative hidden overflow-hidden border-l border-border bg-surface lg:flex lg:items-center"
      >
        <div class="pointer-events-none absolute inset-0" aria-hidden="true">
          <LandingDoodle name="star" class="absolute top-10 right-10 size-8 text-accent-400/80" />
          <LandingDoodle name="arrow" class="absolute bottom-14 left-8 size-20 text-primary-200" />
          <LandingIllustration name="trophy" class="absolute top-8 left-6 w-16 -rotate-6" />
          <LandingIllustration name="target" class="absolute -right-2 bottom-8 w-28 rotate-6" />
        </div>

        <div class="relative mx-auto w-full max-w-md px-8 py-14 xl:px-12">
          <NuxtLink to="/" class="inline-flex" :aria-label="t('app.name')">
            <BrandMark :size="36" wordmark />
          </NuxtLink>

          <h2 class="mt-8 font-display text-h2 font-semibold text-text">
            {{ t("auth.panelTitle") }}
          </h2>
          <p class="mt-2 text-sm leading-6 text-text-secondary">{{ t("auth.panelLede") }}</p>

          <ul class="mt-6 flex flex-col gap-4">
            <li
              v-for="(key, i) in proofKeys"
              :key="key"
              class="flex items-start gap-3 text-sm leading-relaxed text-text-secondary"
            >
              <span
                class="grid size-10 shrink-0 place-items-center rounded-xl bg-primary-50 text-primary-700"
                aria-hidden="true"
              >
                <NavIcon :name="proofIcons[i]!" :size="20" />
              </span>
              <span>{{ t(key) }}</span>
            </li>
          </ul>

          <div class="mt-10 flex items-stretch gap-3" aria-hidden="true">
            <div
              class="w-1/2 -rotate-2 rounded-2xl border border-border bg-surface p-4 shadow-[var(--shadow-float)]"
            >
              <p class="text-caption font-semibold text-text-muted">{{ t("auth.exampleMatch") }}</p>
              <p class="mt-1 font-display text-h4 font-semibold text-text">
                {{ t("auth.exampleRole") }}
              </p>
              <div class="mt-3 flex items-center justify-between">
                <span
                  class="rounded-full bg-success-700/10 px-2 py-0.5 text-caption font-semibold text-success-700"
                  >{{ t("auth.strongFit") }}</span
                >
                <span class="font-display text-h3 font-semibold text-text">92</span>
              </div>
            </div>

            <div
              class="w-1/2 rotate-3 rounded-xl border border-border bg-surface p-3 shadow-[var(--shadow-float)]"
            >
              <p class="text-caption font-semibold text-text-muted">{{ t("auth.exampleDraft") }}</p>
              <p
                class="mt-1 text-xs leading-5 text-pencil underline decoration-pencil decoration-dashed underline-offset-4"
              >
                {{ t("auth.sampleDraftLine") }}
              </p>
              <span
                class="mt-2 inline-flex rounded-full bg-[color-mix(in_srgb,var(--pencil)_12%,transparent)] px-2 py-0.5 text-caption font-semibold text-pencil"
                >{{ t("auth.draftBadge") }}</span
              >
            </div>
          </div>
        </div>
      </aside>
    </div>
    <FnToaster :dismiss-label="t('common.dismiss')" />
  </div>
</template>
