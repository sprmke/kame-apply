<script setup lang="ts">
import { needsYouApiV1NeedsYouGet } from "@kame/api-client";
import { FnButton, FnSwitch, FnToaster } from "@kame/ui";
import { useQuery } from "@tanstack/vue-query";
import { useDiscoveryStore } from "~/stores/discovery";
import { useWorkspaceStore } from "~/stores/workspace";

const { t } = useI18n();
const { choice, set } = useTheme();
const isDark = computed({
  get: () =>
    choice.value === "dark" ||
    (choice.value === "system" &&
      typeof window !== "undefined" &&
      window.matchMedia("(prefers-color-scheme: dark)").matches),
  set: (value: boolean) => set(value ? "dark" : "light"),
});
const apiError = useApiError();
const paletteOpen = ref(false);
const createOpen = ref(false);
const ws = useWorkspaceStore();
const discovery = useDiscoveryStore();

onMounted(() => {
  void discovery.restoreFromStorage();
});

function reviewDiscoveryNew() {
  discovery.closeModal();
  if (discovery.trackId) void navigateTo(`/jobs?track=${discovery.trackId}&status=new`);
}

function viewDiscoveryAll() {
  discovery.closeModal();
  if (discovery.trackId) void navigateTo(`/jobs?track=${discovery.trackId}`);
}

function findDiscoveryAgain() {
  void discovery.start(apiError);
}

const needsQuery = useQuery({
  queryKey: computed(() => ["needs-you-count", ws.currentId]),
  queryFn: async () => {
    const { data } = await needsYouApiV1NeedsYouGet({ throwOnError: true });
    return data?.count ?? 0;
  },
  enabled: computed(() => Boolean(ws.currentId)),
  refetchInterval: 20_000,
});
const needsYou = computed(() => needsQuery.data.value ?? 0);
</script>

<template>
  <div class="flex min-h-dvh bg-canvas text-text">
    <a
      href="#main"
      class="sr-only z-[70] rounded-sm bg-surface px-3 py-2 focus:not-sr-only focus:fixed focus:top-2 focus:left-2"
      >{{ t("shell.skip") }}</a
    >
    <AppRail :needs-you="needsYou" />
    <div class="flex min-w-0 flex-1 flex-col">
      <header
        class="sticky top-0 z-20 flex h-16 items-center gap-3 border-b border-border bg-surface px-4 shadow-[var(--shadow-control)] md:px-6"
      >
        <NuxtLink to="/" class="lg:hidden" :aria-label="t('app.name')"
          ><BrandMark :size="32"
        /></NuxtLink>
        <WorkspaceSwitcher @create="createOpen = true" />
        <div class="ml-auto flex items-center gap-1">
          <span class="hidden md:inline-flex">
            <FnButton
              tone="quiet"
              size="sm"
              class="w-72 justify-start"
              :aria-label="t('command.open')"
              @click="paletteOpen = true"
            >
              <NavIcon name="ph:magnifying-glass" :size="16" />
              <span class="text-text-muted">{{ t("command.search") }}</span>
              <kbd
                class="ml-auto rounded border border-border px-1.5 py-0.5 font-mono text-[0.6875rem] text-text-muted"
                >⌘K</kbd
              >
            </FnButton>
          </span>
          <span class="md:hidden">
            <FnButton
              tone="ghost"
              icon-only
              class="!w-11 !px-0"
              :aria-label="t('command.open')"
              @click="paletteOpen = true"
            >
              <NavIcon name="ph:magnifying-glass" />
            </FnButton>
          </span>
          <span class="mx-1 h-6 w-px shrink-0 bg-border" aria-hidden="true" />
          <span class="flex shrink-0 items-center gap-2" :title="t('theme.dark')">
            <NavIcon
              :name="isDark ? 'ph:moon' : 'ph:sun'"
              :size="18"
              class="text-text-secondary"
              aria-hidden="true"
            />
            <FnSwitch v-model="isDark" hide-label :label="t('theme.dark')" />
          </span>
          <ProfileMenu />
        </div>
      </header>
      <DiscoveryStatusBar />
      <main
        id="main"
        tabindex="-1"
        class="min-w-0 flex-1 px-4 pt-5 pb-28 focus:outline-none sm:px-6 sm:pt-6 md:px-8 lg:px-10 lg:pb-12"
      >
        <slot />
      </main>
    </div>
    <MobileBar :needs-you="needsYou" />
    <DiscoveryRunSheet
      v-if="discovery.trackId"
      v-model:open="discovery.modalOpen"
      :track-id="discovery.trackId"
      :phase="discovery.phase"
      :progress="discovery.progress"
      :seconds="discovery.seconds"
      :new-count="discovery.newCount"
      :error-message="discovery.errorMessage"
      @review-new="reviewDiscoveryNew"
      @view-all="viewDiscoveryAll"
      @find-again="findDiscoveryAgain"
      @stop="discovery.stop()"
    />
    <CommandPalette v-model:open="paletteOpen" @create-workspace="createOpen = true" />
    <CreateWorkspaceDialog v-model:open="createOpen" />
    <FnToaster :dismiss-label="t('common.dismiss')" />
  </div>
</template>
