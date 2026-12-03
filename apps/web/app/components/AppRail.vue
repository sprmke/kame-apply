<script setup lang="ts">
import { FnDialog, FnPopover } from "@kame/ui";
import { useMediaQuery } from "@vueuse/core";
import { MORE_NAV, PRIMARY_NAV, SETTINGS_NAV } from "~/lib/nav";

const RAIL_COLLAPSED_KEY = "ka.rail.collapsed";

const { t } = useI18n();
const route = useRoute();
defineProps<{ needsYou: number }>();
const drawerOpen = defineModel<boolean>("drawerOpen", { default: false });

const moreRef = ref<HTMLDetailsElement | null>(null);
const toolsOpen = ref(false);
const collapsed = ref(false);
const isXl = useMediaQuery("(min-width: 1280px)");

const moreActive = computed(() => MORE_NAV.some((item) => active(item.to)));

const labelsVisible = computed(() => isXl.value && !collapsed.value);
const showRailToggle = computed(() => isXl.value);

onMounted(() => {
  try {
    const stored = localStorage.getItem(RAIL_COLLAPSED_KEY);
    collapsed.value = stored === "1" || stored === "true";
  } catch {
    /* ignore */
  }
  if (moreActive.value && moreRef.value) moreRef.value.open = true;
});

watch(collapsed, (value) => {
  try {
    localStorage.setItem(RAIL_COLLAPSED_KEY, value ? "1" : "0");
  } catch {
    /* ignore */
  }
});

watch(
  () => route.path,
  () => {
    drawerOpen.value = false;
    toolsOpen.value = false;
    if (moreActive.value && moreRef.value) moreRef.value.open = true;
  },
);

function active(to: string) {
  return to === "/" ? route.path === "/" : route.path.startsWith(to);
}

function toggleCollapsed() {
  collapsed.value = !collapsed.value;
}

function navLinkClass(isActive: boolean) {
  return isActive
    ? "bg-primary-500 font-semibold text-on-brand shadow-[var(--shadow-control)]"
    : "text-text-secondary hover:bg-surface-muted hover:text-text";
}

function navTitle(label: string) {
  return labelsVisible.value ? undefined : label;
}
</script>

<template>
  <!-- Desktop sidebar: icon rail at lg, full width at xl unless collapsed -->
  <div class="relative hidden shrink-0 lg:block">
    <nav
      :aria-label="t('shell.primaryNav')"
      class="flex h-dvh flex-col overflow-x-hidden overflow-y-auto border-r border-border bg-surface transition-[width] duration-300 ease-out"
      :class="collapsed ? 'w-20 xl:w-20' : 'w-20 xl:w-[264px]'"
    >
      <NuxtLink
        to="/"
        class="flex h-16 items-center gap-2 px-4 xl:px-5"
        :class="labelsVisible ? 'justify-start' : 'justify-center px-3'"
        :aria-label="t('app.name')"
      >
        <BrandMark :size="28" :wordmark="labelsVisible" />
      </NuxtLink>

      <div class="flex flex-col gap-0.5 px-2 xl:px-3">
        <NuxtLink
          v-for="item in PRIMARY_NAV"
          :key="item.key"
          :to="item.to"
          :title="navTitle(t(`nav.${item.key}`))"
          class="relative flex min-h-11 items-center gap-3 rounded-xl px-3 text-sm transition-colors duration-150"
          :class="[navLinkClass(active(item.to)), labelsVisible ? '' : 'justify-center px-0']"
          :aria-current="active(item.to) ? 'page' : undefined"
        >
          <span
            :class="active(item.to) ? 'text-on-brand' : 'text-text-secondary'"
            aria-hidden="true"
          >
            <NavIcon :name="item.icon" :size="20" />
          </span>
          <span v-show="labelsVisible" class="flex-1 truncate">{{ t(`nav.${item.key}`) }}</span>
          <span
            v-if="item.key === 'today' && needsYou > 0"
            class="grid min-w-5 place-items-center rounded-full bg-surface px-1.5 text-[0.625rem] leading-5 font-semibold text-primary-700 shadow-[var(--shadow-control)]"
            :class="labelsVisible ? '' : 'absolute -top-0.5 -right-0.5'"
            >{{ needsYou }}</span
          >
        </NuxtLink>
      </div>

      <!-- Icon rail: submenu opens beside the rail so labels never wrap inside 80px. -->
      <div v-if="!labelsVisible" class="mt-5 px-2">
        <FnPopover v-model:open="toolsOpen" side="right">
          <template #trigger>
            <button
              type="button"
              class="flex min-h-11 w-full items-center justify-center rounded-xl text-text-secondary transition-colors duration-150 hover:bg-surface-muted hover:text-text data-[state=open]:bg-surface-muted data-[state=open]:text-text"
              :class="
                moreActive ? 'bg-primary-500 text-on-brand shadow-[var(--shadow-control)]' : ''
              "
              :title="t('shell.tools')"
              :aria-label="t('shell.tools')"
            >
              <NavIcon name="ph:dots-three-outline" :size="20" />
            </button>
          </template>
          <div class="flex w-64 flex-col gap-0.5">
            <p class="px-2 pb-1.5 text-xs font-semibold tracking-wide text-text-muted uppercase">
              {{ t("shell.tools") }}
            </p>
            <NuxtLink
              v-for="item in MORE_NAV"
              :key="`flyout-${item.key}`"
              :to="item.to"
              class="flex min-h-11 items-center gap-3 rounded-lg px-2 hover:bg-surface-muted"
              :aria-current="active(item.to) ? 'page' : undefined"
              @click="toolsOpen = false"
            >
              <NavIcon
                :name="item.icon"
                :size="18"
                class="shrink-0"
                :class="active(item.to) ? 'text-primary-700' : 'text-text-secondary'"
              />
              <span
                class="min-w-0 truncate text-sm"
                :class="
                  active(item.to) ? 'font-semibold text-primary-700' : 'font-medium text-text'
                "
                >{{ t(`nav.${item.key}`) }}</span
              >
            </NuxtLink>
          </div>
        </FnPopover>
      </div>

      <details v-else ref="moreRef" class="mt-5 px-2 xl:px-3">
        <summary
          class="flex min-h-11 cursor-pointer list-none items-center gap-3 rounded-xl px-3 text-sm hover:bg-surface-muted hover:text-text"
          :class="moreActive ? 'font-semibold text-primary-700' : 'text-text-secondary'"
        >
          <NavIcon name="ph:dots-three-outline" :size="20" />
          <span class="flex-1">{{ t("shell.tools") }}</span>
          <NavIcon name="ph:caret-down" :size="14" />
        </summary>
        <div class="mt-1 flex flex-col gap-0.5">
          <NuxtLink
            v-for="item in MORE_NAV"
            :key="item.key"
            :to="item.to"
            class="flex min-h-11 items-center gap-3 rounded-xl px-3"
            :class="navLinkClass(active(item.to))"
            :aria-current="active(item.to) ? 'page' : undefined"
          >
            <NavIcon :name="item.icon" :size="18" />
            <span class="truncate text-sm">{{ t(`nav.${item.key}`) }}</span>
          </NuxtLink>
        </div>
      </details>

      <div class="mt-auto flex flex-col gap-0.5 border-t border-border px-2 py-3 xl:px-3">
        <NuxtLink
          to="/needs-you"
          :title="navTitle(t('shell.needsYou'))"
          class="relative flex min-h-11 items-center gap-3 rounded-xl px-3 text-sm"
          :class="[navLinkClass(active('/needs-you')), labelsVisible ? '' : 'justify-center px-0']"
          :aria-current="active('/needs-you') ? 'page' : undefined"
        >
          <NavIcon name="ph:bell" :size="20" />
          <span v-show="labelsVisible" class="flex-1">{{ t("shell.needsYou") }}</span>
          <span
            v-if="needsYou > 0"
            class="grid min-w-5 place-items-center rounded-full bg-surface px-1.5 text-[0.625rem] leading-5 font-semibold text-primary-700 shadow-[var(--shadow-control)]"
            :class="labelsVisible ? '' : 'absolute -top-0.5 -right-0.5'"
            >{{ needsYou }}</span
          >
        </NuxtLink>
        <NuxtLink
          to="/help"
          :title="navTitle(t('shell.help'))"
          class="flex min-h-11 items-center gap-3 rounded-xl px-3 text-sm"
          :class="[navLinkClass(active('/help')), labelsVisible ? '' : 'justify-center px-0']"
          :aria-current="active('/help') ? 'page' : undefined"
        >
          <NavIcon name="ph:question" :size="20" />
          <span v-show="labelsVisible">{{ t("shell.help") }}</span>
        </NuxtLink>
        <NuxtLink
          :to="SETTINGS_NAV.to"
          :title="navTitle(t(`nav.${SETTINGS_NAV.key}`))"
          class="flex min-h-11 items-center gap-3 rounded-xl px-3 text-sm"
          :class="[
            navLinkClass(active(SETTINGS_NAV.to)),
            labelsVisible ? '' : 'justify-center px-0',
          ]"
        >
          <NavIcon :name="SETTINGS_NAV.icon" :size="20" />
          <span v-show="labelsVisible">{{ t(`nav.${SETTINGS_NAV.key}`) }}</span>
        </NuxtLink>
      </div>
    </nav>

    <button
      v-if="showRailToggle"
      type="button"
      class="group absolute top-8 right-0 z-30 grid size-11 translate-x-1/2 -translate-y-1/2 place-items-center rounded-full focus-visible:ring-2 focus-visible:ring-primary-500 focus-visible:ring-offset-2 focus-visible:outline-none"
      :aria-label="collapsed ? t('shell.expandRail') : t('shell.collapseRail')"
      :title="collapsed ? t('shell.expandRail') : t('shell.collapseRail')"
      :aria-expanded="!collapsed"
      @click="toggleCollapsed"
    >
      <span
        class="grid size-7 place-items-center rounded-full border border-border bg-surface text-text-secondary shadow-[var(--shadow-control)] transition-colors duration-150 group-hover:bg-surface-muted group-hover:text-text"
      >
        <NavIcon :name="collapsed ? 'ph:caret-right' : 'ph:caret-left'" :size="14" />
      </span>
    </button>
  </div>

  <!-- Off-canvas drawer below lg (optional; default closed; MobileBar is primary nav) -->
  <FnDialog
    v-model:open="drawerOpen"
    :title="t('shell.primaryNav')"
    :close-label="t('common.close')"
  >
    <div class="flex flex-col gap-0.5 pb-[env(safe-area-inset-bottom)]">
      <NuxtLink
        v-for="item in PRIMARY_NAV"
        :key="`drawer-${item.key}`"
        :to="item.to"
        class="flex min-h-11 items-center gap-3 rounded-xl px-3 text-base"
        :class="navLinkClass(active(item.to))"
        @click="drawerOpen = false"
      >
        <NavIcon :name="item.icon" :size="20" />
        {{ t(`nav.${item.key}`) }}
      </NuxtLink>
    </div>
  </FnDialog>
</template>
