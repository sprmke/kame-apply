<script setup lang="ts">
import { listTracksApiV1TracksGet, type TrackRead } from "@kame/api-client";
import { FnButton, FnCard, FnEmptyState, FnIconTile, FnSkeleton, FnSkeletonGroup } from "@kame/ui";
import { useQuery } from "@tanstack/vue-query";
import { trackIconName, trackTileHue } from "~/composables/useTrackTileHue";
import { useWorkspaceStore } from "~/stores/workspace";

const { t } = useI18n();
const ws = useWorkspaceStore();

const tracks = useQuery({
  queryKey: computed(() => ["tracks", ws.currentId]),
  queryFn: async () => {
    const { data } = await listTracksApiV1TracksGet({ throwOnError: true });
    return (data ?? []) as TrackRead[];
  },
  enabled: computed(() => Boolean(ws.currentId)),
});

const rows = computed(() => (tracks.data.value ?? []).filter((tr) => tr.status !== "archived"));
</script>

<template>
  <div class="app-page flex w-full flex-col gap-5">
    <PageHeader :title="t('nav.runs')" :lede="t('runs.lede')">
      <template #actions>
        <FnButton as-child tone="quiet" size="sm">
          <NuxtLink to="/tracks">{{ t("nav.tracks") }}</NuxtLink>
        </FnButton>
      </template>
    </PageHeader>

    <FnSkeletonGroup
      v-if="tracks.isPending.value"
      :label="t('common.loading')"
      class="flex flex-col gap-2"
    >
      <FnSkeleton v-for="n in 3" :key="n" class="h-24 rounded-xl" />
    </FnSkeletonGroup>

    <FnEmptyState
      v-else-if="!rows.length"
      :title="t('tracks.emptyTitle')"
      :body="t('tracks.emptyBody')"
    >
      <FnButton as-child tone="primary">
        <NuxtLink to="/tracks">{{ t("tracks.start") }}</NuxtLink>
      </FnButton>
    </FnEmptyState>

    <ul v-else class="flex flex-col gap-2">
      <li v-for="tr in rows" :key="tr.id">
        <FnCard as="article" tone="interactive" padding="sm">
          <NuxtLink :to="`/tracks/${tr.id}/runs`" class="flex items-start gap-3">
            <FnIconTile :hue="trackTileHue(tr.color_hue)" size="sm">
              <NavIcon :name="trackIconName(tr.icon)" :size="18" />
            </FnIconTile>
            <span class="min-w-0 flex-1">
              <span class="block font-display text-h4 font-semibold text-text">{{ tr.name }}</span>
              <span class="mt-1 block text-sm text-text-secondary">{{
                t("tracks.openHistory")
              }}</span>
            </span>
            <NavIcon
              name="ph:caret-right"
              :size="16"
              class="mt-1 text-text-muted"
              aria-hidden="true"
            />
          </NuxtLink>
        </FnCard>
      </li>
    </ul>
  </div>
</template>
