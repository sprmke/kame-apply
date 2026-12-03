<script setup lang="ts">
import { listCredentialsApiV1AiCredentialsGet, listTracksApiV1TracksGet } from "@kame/api-client";
import { FnBadge, FnButton, FnCard, FnIconTile, FnSkeleton, FnSkeletonGroup } from "@kame/ui";
import { useQuery } from "@tanstack/vue-query";
import { useActiveProfile } from "~/composables/useActiveProfile";
import { useWorkspaceStore } from "~/stores/workspace";

const { t } = useI18n();
const ws = useWorkspaceStore();
const { profileId } = useActiveProfile();
const canSeeKeys = computed(() => ws.canManage);
const { data: creds, isPending: credsPending } = useQuery({
  queryKey: computed(() => ["onboarding-credentials", ws.currentId]),
  queryFn: async () => (await listCredentialsApiV1AiCredentialsGet()).data,
  enabled: canSeeKeys,
});
const hasKey = computed(() => (creds.value?.length ?? 0) > 0);
const tracks = useQuery({
  queryKey: computed(() => ["tracks", ws.currentId]),
  queryFn: async () => (await listTracksApiV1TracksGet()).data ?? [],
  enabled: computed(() => Boolean(ws.currentId)),
});
const hasTrack = computed(() => (tracks.data.value?.length ?? 0) > 0);
const hasProfile = computed(() => Boolean(profileId.value));
const loading = computed(() => tracks.isPending.value || (canSeeKeys.value && credsPending.value));

const steps = computed(() =>
  [
    {
      key: "ai",
      done: hasKey.value,
      to: "/settings/ai",
      icon: "ph:key",
      hue: "violet" as const,
      show: canSeeKeys.value,
    },
    {
      key: "profile",
      done: hasProfile.value,
      to: "/start",
      icon: "ph:file-text",
      hue: "sky" as const,
      show: true,
    },
    {
      key: "track",
      done: hasTrack.value,
      to: "/tracks",
      icon: "ph:binoculars",
      hue: "mint" as const,
      show: true,
    },
  ].filter((s) => s.show),
);

/** The first unfinished step is the one filled action on this screen. */
const nextKey = computed(() => steps.value.find((s) => !s.done)?.key ?? null);
</script>

<template>
  <section :aria-label="t('onboarding.title')" class="flex flex-col gap-4">
    <h2 class="font-display text-h2 font-semibold text-text">{{ t("onboarding.title") }}</h2>
    <p class="text-sm text-text-secondary">{{ t("onboarding.lede") }}</p>

    <FnSkeletonGroup v-if="loading" :label="t('common.loading')" class="grid gap-3 sm:grid-cols-3">
      <FnSkeleton v-for="n in 3" :key="n" class="h-36 rounded-xl" />
    </FnSkeletonGroup>

    <ul v-else class="grid gap-3 sm:grid-cols-3">
      <li v-for="s in steps" :key="s.key">
        <FnCard as="article" :tone="s.done ? 'plain' : 'interactive'" padding="sm" class="h-full">
          <div class="flex flex-col gap-3">
            <FnIconTile :hue="s.hue" size="md">
              <NavIcon :name="s.icon" :size="24" />
            </FnIconTile>
            <div class="min-w-0 flex-1">
              <p class="font-display text-h4 font-semibold text-text">
                {{ t(`onboarding.${s.key}`) }}
              </p>
              <FnBadge v-if="s.done" class="mt-2" tone="success">{{
                t("onboarding.done")
              }}</FnBadge>
              <FnBadge v-else class="mt-2" tone="neutral">{{ t("onboarding.todo") }}</FnBadge>
            </div>
            <FnButton
              v-if="!s.done"
              :tone="s.key === nextKey ? 'primary' : 'secondary'"
              size="sm"
              as-child
              class="w-full self-start sm:w-auto"
            >
              <NuxtLink :to="s.to">{{ t("common.continue") }}</NuxtLink>
            </FnButton>
          </div>
        </FnCard>
      </li>
    </ul>
  </section>
</template>
