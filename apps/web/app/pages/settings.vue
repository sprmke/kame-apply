<script setup lang="ts">
import { FnDialog } from "@kame/ui";
import { useWorkspaceStore } from "~/stores/workspace";

const { t } = useI18n();
const route = useRoute();
const ws = useWorkspaceStore();
const mobileOpen = ref(false);

type NavLink = { to: string; label: string };

const groups = computed<{ key: string; label: string; links: NavLink[] }[]>(() => {
  const account: NavLink[] = [
    { to: "/settings/profile", label: t("settings.profile") },
    { to: "/settings/sessions", label: t("settings.sessions") },
    { to: "/settings/notifications", label: t("settings.notifications") },
  ];
  const workspace: NavLink[] = [
    { to: "/settings/general", label: t("settings.general") },
    { to: "/settings/members", label: t("settings.members") },
    { to: "/settings/alerts", label: t("settings.alerts") },
    { to: "/settings/ai", label: t("settings.ai") },
    { to: "/settings/integrations", label: t("settings.integrations") },
  ];
  const admin: NavLink[] = ws.canManage
    ? [
        { to: "/settings/sources", label: t("settings.sources") },
        { to: "/settings/ops", label: t("settings.ops") },
        { to: "/settings/activity", label: t("settings.activity") },
      ]
    : [];
  const out = [
    { key: "workspace", label: t("settings.groupWorkspace"), links: workspace },
    { key: "account", label: t("settings.groupAccount"), links: account },
  ];
  if (admin.length) out.push({ key: "admin", label: t("settings.groupAdmin"), links: admin });
  return out;
});

const danger = computed<NavLink>(() => ({
  to: "/settings/danger",
  label: t("settings.danger"),
}));

/** Longest matching section, so nested routes such as /settings/integrations/consent keep their parent active. */
const activeTo = computed(() => {
  const links = [...(groups.value.flatMap((g) => g.links) ?? []), danger.value];
  return links
    .filter((l) => route.path === l.to || route.path.startsWith(`${l.to}/`))
    .sort((a, b) => b.to.length - a.to.length)[0]?.to;
});
watch(
  () => route.path,
  () => {
    mobileOpen.value = false;
  },
);

function isActive(to: string) {
  return activeTo.value === to;
}
function linkClass(to: string) {
  return isActive(to)
    ? "bg-surface font-semibold text-primary-700 shadow-[var(--shadow-card)]"
    : "text-text-secondary hover:bg-surface-muted hover:text-text";
}
</script>

<template>
  <div
    class="app-page flex w-full flex-col gap-5 xl:grid xl:grid-cols-[13.5rem_minmax(0,1fr)] xl:items-start xl:gap-10"
  >
    <nav class="hidden xl:block" :aria-label="t('settings.nav')">
      <div
        class="sticky top-24 flex max-h-[calc(100dvh-8rem)] flex-col gap-5 overflow-y-auto rounded-xl border border-border bg-surface p-3 shadow-[var(--shadow-card)]"
      >
        <div v-for="group in groups" :key="group.key" class="flex flex-col gap-0.5">
          <p class="px-3 pb-1 text-caption font-semibold text-text-muted">
            {{ group.label }}
          </p>
          <NuxtLink
            v-for="link in group.links"
            :key="link.to"
            :to="link.to"
            class="flex min-h-11 items-center rounded-lg px-3 text-sm transition-colors duration-150"
            :class="linkClass(link.to)"
            :aria-current="isActive(link.to) ? 'page' : undefined"
            >{{ link.label }}</NuxtLink
          >
        </div>
        <div class="border-t border-border pt-3">
          <NuxtLink
            :to="danger.to"
            class="flex min-h-11 items-center rounded-lg px-3 text-sm text-danger-700 transition-colors"
            :class="
              isActive(danger.to) ? 'bg-surface-muted font-semibold' : 'hover:bg-surface-muted'
            "
            :aria-current="isActive(danger.to) ? 'page' : undefined"
            >{{ danger.label }}</NuxtLink
          >
        </div>
      </div>
    </nav>

    <div class="xl:hidden">
      <button
        type="button"
        class="flex min-h-12 w-full items-center gap-2 rounded-xl border border-border bg-surface px-4 text-left shadow-[var(--shadow-card)]"
        :aria-expanded="mobileOpen"
        @click="mobileOpen = true"
      >
        <span class="text-sm font-semibold text-text">{{ t("settings.nav") }}</span>
        <span class="flex-1" />
        <NavIcon name="ph:caret-down" :size="16" class="shrink-0 text-text-secondary" />
      </button>
      <FnDialog
        v-model:open="mobileOpen"
        :title="t('settings.nav')"
        :close-label="t('common.close')"
      >
        <nav class="flex flex-col gap-0.5" :aria-label="t('settings.nav')">
          <div v-for="group in groups" :key="group.key" class="flex flex-col gap-0.5 pb-2">
            <p class="px-3 pt-2 pb-1 text-caption font-semibold text-text-muted uppercase">
              {{ group.label }}
            </p>
            <NuxtLink
              v-for="link in group.links"
              :key="link.to"
              :to="link.to"
              class="flex min-h-12 items-center rounded-lg px-3 text-sm"
              :class="linkClass(link.to)"
              :aria-current="isActive(link.to) ? 'page' : undefined"
              >{{ link.label }}</NuxtLink
            >
          </div>
          <div class="border-t border-border pt-2">
            <NuxtLink
              :to="danger.to"
              class="flex min-h-12 items-center rounded-lg px-3 text-sm text-danger-700"
              :class="
                isActive(danger.to) ? 'bg-surface-muted font-semibold' : 'hover:bg-surface-muted'
              "
              :aria-current="isActive(danger.to) ? 'page' : undefined"
              >{{ danger.label }}</NuxtLink
            >
          </div>
        </nav>
      </FnDialog>
    </div>

    <div class="min-w-0">
      <NuxtPage />
    </div>
  </div>
</template>
