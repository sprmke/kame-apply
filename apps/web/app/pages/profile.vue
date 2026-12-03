<script setup lang="ts">
const { t } = useI18n();
const route = useRoute();

const tabs = computed(() => [
  { to: "/profile", key: "career", exact: true },
  { to: "/profile/answers", key: "answers" },
  { to: "/profile/voice", key: "voice" },
  { to: "/profile/documents", key: "documents" },
]);

function active(to: string, exact?: boolean) {
  return exact ? route.path === to : route.path.startsWith(to);
}
</script>

<template>
  <div class="app-page flex w-full flex-col gap-5">
    <PageHeader :title="t('career.title')" :lede="t('career.lede')" />
    <nav
      :aria-label="t('career.nav')"
      class="inline-flex w-fit max-w-full gap-1 self-start overflow-x-auto rounded-lg bg-surface-muted p-1 [-ms-overflow-style:none] [scrollbar-width:none] [&::-webkit-scrollbar]:hidden"
      role="tablist"
    >
      <NuxtLink
        v-for="tab in tabs"
        :key="tab.key"
        :to="tab.to"
        role="tab"
        class="flex min-h-11 shrink-0 items-center rounded-md px-4 text-sm font-semibold whitespace-nowrap transition-colors"
        :class="
          active(tab.to, tab.exact)
            ? 'bg-surface text-primary-700 shadow-[var(--shadow-control)]'
            : 'text-text-secondary hover:text-text'
        "
        :aria-current="active(tab.to, tab.exact) ? 'page' : undefined"
      >
        {{ t(`career.tabs.${tab.key}`) }}
      </NuxtLink>
    </nav>
    <div class="min-w-0">
      <NuxtPage />
    </div>
  </div>
</template>
