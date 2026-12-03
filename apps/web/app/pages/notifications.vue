<script setup lang="ts">
import {
  listNotificationsApiV1NotificationsGet,
  markAllReadApiV1NotificationsReadAllPost,
  markReadApiV1NotificationsNotificationIdReadPost,
  needsYouApiV1NeedsYouGet,
  type NeedsYouItem,
  type NotificationRead,
} from "@kame/api-client";
import {
  FnButton,
  FnCard,
  FnEmptyState,
  FnIconTile,
  FnSegmented,
  FnSkeleton,
  FnSkeletonGroup,
  useToast,
} from "@kame/ui";
import { useQuery, useQueryClient } from "@tanstack/vue-query";
import { useNeedsYouPresentation } from "~/composables/useNeedsYouPresentation";
import { useWorkspaceStore } from "~/stores/workspace";

type FeedFilter = "all" | "decisions" | "inbox";

const { t } = useI18n();
const toast = useToast();
const apiError = useApiError();
const ws = useWorkspaceStore();
const qc = useQueryClient();
const fmt = useFormat();
const { detailText, iconName, tileHue, kindLabel, sortItems } = useNeedsYouPresentation();

const feed = ref<FeedFilter>("all");

const feedItems = computed(() => [
  { value: "all", label: t("notifications.feedAll") },
  { value: "decisions", label: t("shell.needsYou") },
  { value: "inbox", label: t("notifications.inbox") },
]);

const notes = useQuery({
  queryKey: computed(() => ["notifications", ws.currentId]),
  queryFn: async () => {
    const { data } = await listNotificationsApiV1NotificationsGet({ throwOnError: true });
    return (data ?? []) as NotificationRead[];
  },
  enabled: computed(() => Boolean(ws.currentId)),
  refetchInterval: 15_000,
});

const needs = useQuery({
  queryKey: computed(() => ["needs-you", ws.currentId]),
  queryFn: async () => {
    const { data } = await needsYouApiV1NeedsYouGet({ throwOnError: true });
    return data;
  },
  enabled: computed(() => Boolean(ws.currentId)),
  refetchInterval: 15_000,
});

const rows = computed(() => notes.data.value ?? []);
const needItems = computed(() => {
  const seen = new Set<string>();
  const deduped = ((needs.data.value?.items ?? []) as NeedsYouItem[]).filter((item) => {
    const key = `${item.kind}:${item.href}`;
    if (seen.has(key)) return false;
    seen.add(key);
    return true;
  });
  return sortItems(deduped);
});

const loading = computed(
  () =>
    (feed.value !== "inbox" && needs.isPending.value) ||
    (feed.value !== "decisions" && notes.isPending.value),
);

async function markOne(id: string) {
  try {
    await markReadApiV1NotificationsNotificationIdReadPost({
      path: { notification_id: id },
      throwOnError: true,
    });
    await qc.invalidateQueries({ queryKey: ["notifications", ws.currentId] });
    await qc.invalidateQueries({ queryKey: ["needs-you-count", ws.currentId] });
  } catch (e) {
    toast.push({ title: apiError(e), tone: "danger" });
  }
}

async function markAll() {
  try {
    await markAllReadApiV1NotificationsReadAllPost({ throwOnError: true });
    await qc.invalidateQueries({ queryKey: ["notifications", ws.currentId] });
    await qc.invalidateQueries({ queryKey: ["needs-you-count", ws.currentId] });
  } catch (e) {
    toast.push({ title: apiError(e), tone: "danger" });
  }
}
</script>

<template>
  <div class="app-page flex w-full flex-col gap-5">
    <PageHeader :title="t('notifications.pageTitle')">
      <template #primary>
        <FnButton tone="secondary" size="sm" @click="markAll">{{
          t("notifications.markAll")
        }}</FnButton>
      </template>
    </PageHeader>

    <FnSegmented v-model="feed" :items="feedItems" :label="t('notifications.title')" />

    <FnSkeletonGroup v-if="loading" :label="t('common.loading')" class="flex flex-col gap-2">
      <FnSkeleton v-for="n in 5" :key="n" class="h-20 rounded-xl" />
    </FnSkeletonGroup>

    <template v-else>
      <section
        v-if="feed !== 'inbox' && needItems.length"
        class="flex flex-col gap-2"
        aria-labelledby="needs-feed"
      >
        <div class="flex items-center justify-between gap-2">
          <h2 id="needs-feed" class="font-display text-h3 font-semibold text-text">
            {{ t("shell.needsYou") }}
          </h2>
          <FnButton as-child tone="secondary" size="sm">
            <NuxtLink to="/needs-you">{{ t("today.viewAll") }}</NuxtLink>
          </FnButton>
        </div>
        <ul class="flex flex-col gap-2">
          <li v-for="(item, i) in needItems" :key="`${item.kind}-${i}`">
            <FnCard as="article" tone="interactive" padding="sm">
              <NuxtLink :to="item.href" class="flex items-start gap-3">
                <FnIconTile :hue="tileHue(item.detail, item.kind)" size="sm">
                  <NavIcon :name="iconName(item.detail, item.kind)" :size="20" />
                </FnIconTile>
                <span class="min-w-0 flex-1">
                  <span class="block text-caption font-semibold text-text-muted">{{
                    kindLabel(item.kind)
                  }}</span>
                  <span class="mt-1 block font-sans text-body-strong text-text">{{
                    item.title
                  }}</span>
                  <span class="block text-sm text-text-secondary">{{
                    detailText(item.detail)
                  }}</span>
                </span>
              </NuxtLink>
            </FnCard>
          </li>
        </ul>
      </section>

      <section v-if="feed !== 'decisions'" class="flex flex-col gap-2" aria-labelledby="inbox-feed">
        <h2 id="inbox-feed" class="font-display text-h3 font-semibold text-text">
          {{ t("notifications.inbox") }}
        </h2>
        <FnEmptyState v-if="!rows.length" :title="t('notifications.empty')" />
        <ul v-else class="flex flex-col gap-2">
          <li v-for="n in rows" :key="n.id">
            <FnCard as="article" padding="sm" :class="n.read_at ? 'opacity-70' : ''">
              <div class="flex min-h-11 items-start justify-between gap-3 text-sm">
                <div class="flex min-w-0 flex-col gap-0.5">
                  <span class="font-sans text-body-strong text-text">{{ n.title }}</span>
                  <span v-if="n.body" class="text-text-secondary">{{ n.body }}</span>
                  <span class="text-xs text-text-muted">{{ fmt.dateTime(n.created_at) }}</span>
                </div>
                <FnButton v-if="!n.read_at" tone="quiet" size="sm" @click="markOne(String(n.id))">{{
                  t("notifications.markRead")
                }}</FnButton>
              </div>
            </FnCard>
          </li>
        </ul>
      </section>

      <FnEmptyState
        v-if="feed === 'all' && !needItems.length && !rows.length"
        :title="t('notifications.empty')"
      />
    </template>
  </div>
</template>
