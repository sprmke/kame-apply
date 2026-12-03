<script setup lang="ts">
import { needsYouApiV1NeedsYouGet } from "@kame/api-client";
import {
  FnButton,
  FnEmptyState,
  FnIconTile,
  FnList,
  FnSegmented,
  FnSkeleton,
  FnSkeletonGroup,
} from "@kame/ui";
import { useQuery } from "@tanstack/vue-query";
import { useNeedsYouPresentation } from "~/composables/useNeedsYouPresentation";
import { useWorkspaceStore } from "~/stores/workspace";

type Item = {
  kind: string;
  title: string;
  detail: string;
  href: string;
  created_at?: string | null;
};

const { t } = useI18n();
const ws = useWorkspaceStore();
const fmt = useFormat();
const {
  kindLabel,
  detailText: detailLine,
  iconName,
  tileHue,
  sortItems,
} = useNeedsYouPresentation();
const filter = ref("all");

const query = useQuery({
  queryKey: computed(() => ["needs-you", ws.currentId]),
  queryFn: async () => {
    const { data } = await needsYouApiV1NeedsYouGet({ throwOnError: true });
    return (data?.items ?? []) as Item[];
  },
  enabled: computed(() => Boolean(ws.currentId)),
  refetchInterval: 20_000,
});

/** The API can return the same draft twice when two runs finish together. */
const items = computed(() => {
  const seen = new Set<string>();
  const deduped = (query.data.value ?? []).filter((item) => {
    const key = `${item.kind}:${item.href}`;
    if (seen.has(key)) return false;
    seen.add(key);
    return true;
  });
  return sortItems(deduped);
});

const KIND_KEYS = ["apply_checkpoint", "tailoring_review", "risk_review", "proposal"] as const;

const filters = computed(() => [
  { value: "all", label: t("common.all") },
  ...KIND_KEYS.map((value) => ({ value, label: kindLabel(value) })),
]);

const filtered = computed(() =>
  filter.value === "all" ? items.value : items.value.filter((item) => item.kind === filter.value),
);

const grouped = computed(() => {
  const map = new Map<string, Item[]>();
  for (const item of filtered.value) {
    const list = map.get(item.kind) ?? [];
    list.push(item);
    map.set(item.kind, list);
  }
  return [...map.entries()];
});
</script>

<template>
  <div class="app-page flex w-full flex-col gap-5">
    <PageHeader :title="t('needsYou.title')" :lede="t('needsYou.intro')" />

    <FnSegmented v-model="filter" :items="filters" :label="t('needsYou.title')" />

    <FnSkeletonGroup
      v-if="query.isPending.value"
      :label="t('common.loading')"
      class="flex flex-col gap-2"
    >
      <FnSkeleton v-for="n in 4" :key="n" class="h-20 rounded-xl" />
    </FnSkeletonGroup>

    <FnEmptyState
      v-else-if="!filtered.length"
      :title="t('needsYou.empty')"
      :body="t('notifications.empty')"
    >
      <template #icon>
        <FnIconTile hue="mint" size="md">
          <NavIcon name="ph:check-circle" :size="24" />
        </FnIconTile>
      </template>
      <FnButton as-child tone="quiet">
        <NuxtLink to="/jobs">{{ t("nav.jobs") }}</NuxtLink>
      </FnButton>
    </FnEmptyState>

    <div v-else class="flex flex-col gap-8">
      <section v-for="[kind, group] in grouped" :key="kind" class="flex flex-col gap-3">
        <h2 class="font-display text-h4 font-semibold text-text">{{ kindLabel(kind) }}</h2>
        <FnList>
          <li v-for="item in group" :key="`${item.kind}-${item.href}`">
            <NuxtLink
              :to="item.href"
              class="flex min-h-16 items-start gap-3 rounded-xl border border-border bg-surface p-4 shadow-[var(--shadow-card)] transition-colors hover:border-primary-200 hover:bg-primary-50"
            >
              <FnIconTile :hue="tileHue(item.detail, item.kind)" size="sm">
                <NavIcon :name="iconName(item.detail, item.kind)" :size="18" />
              </FnIconTile>
              <div class="min-w-0 flex-1">
                <p class="font-sans text-body-strong text-text">{{ item.title }}</p>
                <p class="mt-1 text-sm text-text-secondary">{{ detailLine(item.detail) }}</p>
                <p v-if="item.created_at" class="mt-1 text-xs text-text-muted">
                  {{ fmt.dateTime(item.created_at) }}
                </p>
              </div>
              <NavIcon name="ph:caret-right" :size="16" class="mt-1 text-text-muted" />
            </NuxtLink>
          </li>
        </FnList>
      </section>
    </div>
  </div>
</template>
