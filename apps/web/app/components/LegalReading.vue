<script setup lang="ts">
type Section = { id: string; label: string };

defineProps<{
  title: string;
  updated?: string;
  sections?: Section[];
}>();

const route = useRoute();
const { t } = useI18n();

const legalNav = [
  { to: "/legal/terms", label: "Terms" },
  { to: "/legal/privacy", label: "Privacy" },
  { to: "/legal/data-deletion", label: "Data deletion" },
  { to: "/legal/extension-privacy", label: "Extension" },
] as const;

function navActive(to: string) {
  return route.path === to || route.path === `${to}/`;
}
</script>

<template>
  <div class="min-h-dvh bg-canvas text-text">
    <header class="border-b border-border bg-surface">
      <div class="container-content flex flex-wrap items-center justify-between gap-4 py-4 sm:py-5">
        <NuxtLink
          to="/"
          class="shrink-0 rounded-md focus-visible:ring-2 focus-visible:ring-primary-500"
        >
          <BrandMark />
        </NuxtLink>
        <nav class="flex w-full max-w-full flex-wrap gap-1 sm:w-auto" :aria-label="t('legal.nav')">
          <NuxtLink
            v-for="link in legalNav"
            :key="link.to"
            :to="link.to"
            class="min-h-11 rounded-lg px-2.5 text-sm font-semibold whitespace-nowrap transition-colors duration-150 sm:px-3"
            :class="
              navActive(link.to)
                ? 'bg-primary-700 text-white shadow-[var(--shadow-control)]'
                : 'text-text-secondary hover:bg-surface-muted hover:text-text'
            "
            :aria-current="navActive(link.to) ? 'page' : undefined"
            >{{ link.label }}</NuxtLink
          >
        </nav>
      </div>
    </header>

    <div
      class="container-content grid gap-8 py-10 xl:grid-cols-[11.5rem_minmax(0,1fr)] xl:items-start xl:gap-14 xl:py-14"
    >
      <aside v-if="sections?.length" class="hidden xl:block" :aria-label="`${title} sections`">
        <nav class="sticky top-24 flex flex-col gap-1">
          <p class="px-3 pb-2 text-caption font-semibold text-text-muted uppercase">On this page</p>
          <a
            v-for="section in sections"
            :key="section.id"
            :href="`#${section.id}`"
            class="min-h-11 rounded-lg px-3 py-2 text-sm text-text-secondary transition-colors hover:bg-surface-muted hover:text-text"
            >{{ section.label }}</a
          >
        </nav>
      </aside>

      <article
        class="container-reading legal-prose w-full xl:max-w-[var(--container-reading)] xl:px-0"
      >
        <h1 class="font-display text-h1 font-semibold text-text">{{ title }}</h1>
        <p v-if="updated" class="mt-3 text-sm text-text-secondary">Last updated: {{ updated }}</p>
        <div class="mt-8 flex flex-col gap-3">
          <slot />
        </div>
      </article>
    </div>
  </div>
</template>

<style scoped>
.legal-prose :deep(h2) {
  margin-top: 1.5rem;
  scroll-margin-top: 6rem;
  font-family: var(--font-display);
  font-size: var(--text-h4);
  font-weight: 600;
  color: var(--color-text);
}
.legal-prose :deep(h2:first-child) {
  margin-top: 0;
}
.legal-prose :deep(p),
.legal-prose :deep(li) {
  font-size: 0.875rem;
  line-height: 1.625;
  color: var(--color-text);
}
.legal-prose :deep(ul) {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
  list-style-type: disc;
  padding-left: 1.25rem;
}
.legal-prose :deep(a) {
  color: var(--color-primary-700);
  text-underline-offset: 2px;
}
.legal-prose :deep(a:hover) {
  text-decoration: underline;
}
</style>
