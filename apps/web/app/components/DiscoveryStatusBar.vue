<script setup lang="ts">
import { FnButton } from "@kame/ui";
import { useDiscoveryStore } from "~/stores/discovery";

const { t } = useI18n();
const store = useDiscoveryStore();

function openProgress() {
  store.openModal();
}

async function stopSearch() {
  await store.stop();
}
</script>

<template>
  <div
    v-if="store.bannerVisible"
    class="sticky top-16 z-20 border-b border-primary-200 bg-primary-50 px-4 py-2 sm:px-6 md:px-8 lg:px-10"
    role="status"
  >
    <div class="mx-auto flex max-w-[1600px] flex-wrap items-center gap-3">
      <p class="inline-flex min-w-0 flex-1 items-center gap-2 text-sm font-semibold text-text">
        <span
          class="size-2 shrink-0 animate-pulse rounded-full bg-primary-700"
          aria-hidden="true"
        />
        <span class="truncate">
          {{
            store.trackName
              ? t("tracks.bannerSearchingNamed", { track: store.trackName })
              : t("tracks.bannerSearching")
          }}
          · {{ store.seconds }}s
        </span>
      </p>
      <div class="flex flex-wrap gap-2">
        <FnButton size="sm" tone="quiet" @click="stopSearch">{{ t("tracks.sheetStop") }}</FnButton>
        <FnButton size="sm" tone="primary" @click="openProgress">{{
          t("tracks.bannerOpen")
        }}</FnButton>
      </div>
    </div>
  </div>
</template>
