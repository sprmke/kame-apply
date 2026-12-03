<script setup lang="ts">
import { FnDialog } from "@kame/ui";
import { MORE_NAV, PRIMARY_NAV, SETTINGS_NAV } from "~/lib/nav";

const { t } = useI18n();
const route = useRoute();
defineProps<{ needsYou: number }>();
const moreOpen = ref(false);
watch(
  () => route.path,
  () => (moreOpen.value = false),
);

const profileNav = PRIMARY_NAV.find((item) => item.key === "profile")!;

/** Today, Searches, Jobs, Applications — profile lives under More. */
const primaryTabs = PRIMARY_NAV.filter((item) => item.key !== "profile");

function active(to: string) {
  return to === "/" ? route.path === "/" : route.path.startsWith(to);
}
</script>

<template>
  <nav
    :aria-label="t('shell.primaryNav')"
    class="fixed inset-x-0 bottom-0 z-30 grid min-h-16 grid-cols-5 items-stretch border-t border-border bg-surface pb-[env(safe-area-inset-bottom)] shadow-[var(--shadow-control)] lg:hidden"
  >
    <NuxtLink
      v-for="item in primaryTabs"
      :key="item.key"
      :to="item.to"
      class="relative flex min-h-11 flex-col items-center justify-center gap-1 px-1 text-caption"
      :class="active(item.to) ? 'font-semibold text-primary-700' : 'text-text-secondary'"
      :aria-current="active(item.to) ? 'page' : undefined"
    >
      <span
        class="flex flex-col items-center gap-1 rounded-full px-3 py-1.5"
        :class="active(item.to) ? 'bg-primary-50' : ''"
      >
        <NavIcon :name="item.icon" :size="22" />
        <span class="truncate">{{ t(`nav.${item.shortKey ?? item.key}`) }}</span>
      </span>
      <span
        v-if="item.key === 'today' && needsYou > 0"
        class="absolute top-1 right-[calc(50%-1.75rem)] grid min-h-4 min-w-4 place-items-center rounded-full bg-primary-500 px-1 text-[0.5625rem] leading-4 font-semibold text-on-brand"
        >{{ needsYou }}</span
      >
    </NuxtLink>
    <button
      type="button"
      class="relative flex min-h-11 flex-col items-center justify-center gap-1 px-1 text-caption"
      :class="moreOpen || needsYou > 0 ? 'font-semibold text-primary-700' : 'text-text-secondary'"
      :aria-expanded="moreOpen"
      :aria-label="t('shell.more')"
      @click="moreOpen = true"
    >
      <span
        class="flex flex-col items-center gap-1 rounded-full px-3 py-1.5"
        :class="moreOpen ? 'bg-primary-50' : ''"
      >
        <NavIcon name="ph:dots-three-outline" :size="22" />
        <span class="truncate">{{ t("shell.more") }}</span>
      </span>
      <span
        v-if="needsYou > 0"
        class="absolute top-1 right-[calc(50%-1.75rem)] grid min-h-4 min-w-4 place-items-center rounded-full bg-primary-500 px-1 text-[0.5625rem] leading-4 font-semibold text-on-brand"
        >{{ needsYou }}</span
      >
    </button>
  </nav>

  <FnDialog v-model:open="moreOpen" :title="t('shell.more')" :close-label="t('common.close')">
    <div class="flex flex-col gap-5 pb-[env(safe-area-inset-bottom)]">
      <NuxtLink
        to="/needs-you"
        class="flex min-h-11 items-center gap-3 rounded-xl bg-primary-50 px-3 text-base font-semibold text-primary-700"
        @click="moreOpen = false"
      >
        <NavIcon name="ph:bell" :size="20" />
        <span class="flex-1">{{ t("shell.needsYou") }}</span>
        <span
          v-if="needsYou > 0"
          class="grid min-w-5 place-items-center rounded-full bg-primary-500 px-1.5 text-[0.6875rem] leading-5 font-semibold text-on-brand"
          >{{ needsYou }}</span
        >
      </NuxtLink>

      <section class="flex flex-col">
        <p class="px-3 pb-1 text-caption font-semibold text-text-muted">
          {{ t("shell.tools") }}
        </p>
        <NuxtLink
          v-for="item in MORE_NAV"
          :key="item.key"
          :to="item.to"
          class="flex min-h-11 items-center gap-3 rounded-xl px-3 text-base text-text hover:bg-surface-muted"
          @click="moreOpen = false"
        >
          <NavIcon :name="item.icon" :size="20" />
          {{ t(`nav.${item.key}`) }}
        </NuxtLink>
      </section>

      <section class="flex flex-col border-t border-border pt-2">
        <NuxtLink
          :to="profileNav.to"
          class="flex min-h-11 items-center gap-3 rounded-xl px-3 text-base text-text hover:bg-surface-muted"
          @click="moreOpen = false"
        >
          <NavIcon :name="profileNav.icon" :size="20" />{{ t("nav.profile") }}
        </NuxtLink>
        <NuxtLink
          to="/help"
          class="flex min-h-11 items-center gap-3 rounded-xl px-3 text-base text-text hover:bg-surface-muted"
          @click="moreOpen = false"
        >
          <NavIcon name="ph:question" :size="20" />{{ t("shell.help") }}
        </NuxtLink>
        <NuxtLink
          :to="SETTINGS_NAV.to"
          class="flex min-h-11 items-center gap-3 rounded-xl px-3 text-base text-text hover:bg-surface-muted"
          @click="moreOpen = false"
        >
          <NavIcon :name="SETTINGS_NAV.icon" :size="20" />{{ t("nav.settings") }}
        </NuxtLink>
      </section>
    </div>
  </FnDialog>
</template>
