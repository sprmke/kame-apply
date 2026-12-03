<script setup lang="ts">
import { client } from "@kame/api-client";
import { FnButton, FnCheckbox, FnSelect, FnSkeleton, FnSkeletonGroup, useToast } from "@kame/ui";
import { useMutation, useQuery, useQueryClient } from "@tanstack/vue-query";
import { useWorkspaceStore } from "~/stores/workspace";

definePageMeta({ layout: "default" });

const { t } = useI18n();
const toast = useToast();
const apiError = useApiError();
const ws = useWorkspaceStore();
const qc = useQueryClient();
const { public: cfg } = useRuntimeConfig();

const mcpUrl = computed(() => `${String(cfg.apiBase).replace(/\/$/, "")}/mcp`);
const setupCmd = computed(() => `claude mcp add --transport http kame ${mcpUrl.value}`);
const pluginCmd =
  "/plugin marketplace add kame-apply/claude-plugins && /plugin install kame-apply@kame-apply";
const workCmd = 'claude -p "/kame:work"';
const connecting = ref(false);
const ack = ref<Record<string, boolean>>({});
const newRunnerToken = ref<string | null>(null);
const runnerMode = ref<"cloud" | "local">("local");
const runnerOptions = computed(() => [
  { value: "local", label: t("integrations.runnerLocal") },
  { value: "cloud", label: t("integrations.runnerCloud") },
]);
const runnerModeValue = computed({
  get: () => runnerMode.value,
  set: (value: string) => {
    runnerMode.value = value as typeof runnerMode.value;
  },
});

type TokenRow = {
  id: string;
  client_id: string;
  client_name: string;
  token_kind: string;
  scopes: string[];
  last_used_at: string | null;
};
type RoutingRow = { feature: string; route: string; fallback: boolean };
type Inbox = {
  waiting: number;
  leased: number;
  last_picked_up_at: string | null;
  command: string;
};
type PlatformPolicy = {
  platform: string;
  autofill_enabled: boolean;
  terms_acknowledged_at: string | null;
};
type RunnerTokenRow = {
  id: string;
  label: string;
  mode: string;
  last_seen_at: string | null;
  created_at: string;
};

const tokens = useQuery({
  queryKey: computed(() => ["agent-bridge-tokens", ws.currentId]),
  queryFn: async () => {
    const { data } = await client.get({
      url: "/api/v1/agent-bridge/tokens",
      throwOnError: true,
    });
    return (data ?? []) as TokenRow[];
  },
  enabled: computed(() => Boolean(ws.currentId) && ws.canManage),
});

const routing = useQuery({
  queryKey: computed(() => ["agent-bridge-routing", ws.currentId]),
  queryFn: async () => {
    const { data } = await client.get({
      url: "/api/v1/agent-bridge/routing",
      throwOnError: true,
    });
    return (data ?? []) as RoutingRow[];
  },
  enabled: computed(() => Boolean(ws.currentId)),
});

const inbox = useQuery({
  queryKey: computed(() => ["agent-bridge-inbox", ws.currentId]),
  queryFn: async () => {
    const { data } = await client.get({
      url: "/api/v1/agent-bridge/inbox",
      throwOnError: true,
    });
    return data as Inbox;
  },
  enabled: computed(() => Boolean(ws.currentId)),
});

const revoke = useMutation({
  mutationFn: async (id: string) => {
    await client.post({
      url: `/api/v1/agent-bridge/tokens/${id}/revoke`,
      throwOnError: true,
    });
  },
  onSuccess: async () => {
    await qc.invalidateQueries({ queryKey: ["agent-bridge-tokens", ws.currentId] });
    toast.push({ title: t("common.saved"), tone: "neutral" });
  },
  onError: (e) => toast.push({ title: apiError(e), tone: "danger" }),
});

const runnerTokens = useQuery({
  queryKey: computed(() => ["runner-tokens", ws.currentId]),
  queryFn: async () => {
    const { data } = await client.get({
      url: "/api/v1/runs/tokens",
      throwOnError: true,
    });
    return (data ?? []) as RunnerTokenRow[];
  },
  enabled: computed(() => Boolean(ws.currentId) && ws.canManage),
});

const createRunner = useMutation({
  mutationFn: async () => {
    const { data } = await client.post({
      url: "/api/v1/runs/tokens",
      body: { label: runnerMode.value, mode: runnerMode.value },
      throwOnError: true,
    });
    return data as { token: string };
  },
  onSuccess: async (data) => {
    newRunnerToken.value = data.token;
    await qc.invalidateQueries({ queryKey: ["runner-tokens", ws.currentId] });
  },
  onError: (e) => toast.push({ title: apiError(e), tone: "danger" }),
});

const revokeRunner = useMutation({
  mutationFn: async (id: string) => {
    await client.post({
      url: `/api/v1/runs/tokens/${id}/revoke`,
      throwOnError: true,
    });
  },
  onSuccess: async () => {
    await qc.invalidateQueries({ queryKey: ["runner-tokens", ws.currentId] });
    toast.push({ title: t("common.saved"), tone: "neutral" });
  },
  onError: (e) => toast.push({ title: apiError(e), tone: "danger" }),
});

const saveRoute = useMutation({
  mutationFn: async (row: RoutingRow) => {
    await client.put({
      url: "/api/v1/agent-bridge/routing",
      body: row,
      throwOnError: true,
    });
  },
  onSuccess: async () => {
    await qc.invalidateQueries({ queryKey: ["agent-bridge-routing", ws.currentId] });
  },
  onError: (e) => toast.push({ title: apiError(e), tone: "danger" }),
});

async function copy(text: string) {
  await navigator.clipboard.writeText(text);
  toast.push({ title: t("common.copied"), tone: "neutral" });
}

const routeOptions = [
  { value: "server", label: "Server model" },
  { value: "agent_inbox", label: "My Claude" },
];

const policies = useQuery({
  queryKey: computed(() => ["extension-policies", ws.currentId]),
  queryFn: async () => {
    const { data } = await client.get({
      url: "/api/v1/extension/platform-policies",
      throwOnError: true,
    });
    return (data ?? []) as PlatformPolicy[];
  },
  enabled: computed(() => Boolean(ws.currentId)),
});

const restricted = computed(() =>
  (policies.data.value ?? []).filter((p) =>
    ["linkedin", "indeed", "jobstreet", "seek"].includes(p.platform),
  ),
);

const savePolicy = useMutation({
  mutationFn: async (body: {
    platform: string;
    autofill_enabled: boolean;
    acknowledge_terms: boolean;
  }) => {
    await client.put({
      url: "/api/v1/extension/platform-policies",
      body,
      throwOnError: true,
    });
  },
  onSuccess: async () => {
    await qc.invalidateQueries({ queryKey: ["extension-policies", ws.currentId] });
    toast.push({ title: t("common.saved"), tone: "neutral" });
  },
  onError: (e) => toast.push({ title: apiError(e), tone: "danger" }),
});

type ChromeRuntime = {
  sendMessage: (
    extensionId: string,
    message: unknown,
    responseCallback?: (response: { ok?: boolean }) => void,
  ) => void;
  lastError?: { message?: string };
};

function chromeRuntime(): ChromeRuntime | null {
  const g = globalThis as { chrome?: { runtime?: ChromeRuntime } };
  return g.chrome?.runtime ?? null;
}

async function connectExtension() {
  const extId = String(cfg.extensionId || "").trim();
  const runtime = chromeRuntime();
  if (!extId || !runtime?.sendMessage) {
    toast.push({ title: t("integrations.extensionMissing"), tone: "danger" });
    return;
  }
  connecting.value = true;
  try {
    const { data } = await client.post({
      url: "/api/v1/extension/tokens",
      body: { label: "browser" },
      throwOnError: true,
    });
    const token = (data as { token: string }).token;
    await new Promise<void>((resolve, reject) => {
      runtime.sendMessage(
        extId,
        {
          type: "kame.connect",
          token,
          workspaceId: ws.currentId,
          apiBase: String(cfg.apiBase).replace(/\/$/, ""),
        },
        (resp) => {
          if (runtime.lastError?.message) {
            reject(new Error(runtime.lastError.message));
            return;
          }
          if (!resp?.ok) {
            reject(new Error("Extension did not connect"));
            return;
          }
          resolve();
        },
      );
    });
    toast.push({ title: t("integrations.extensionConnected"), tone: "neutral" });
  } catch (e) {
    toast.push({ title: apiError(e), tone: "danger" });
  } finally {
    connecting.value = false;
  }
}

const tab = ref<"browser" | "claude" | "helper" | "advanced">("browser");

const FEATURE_LABELS: Record<string, string> = {
  resume_tailoring: "Resume tailoring",
  resume_critique: "Resume check",
  cover_letter: "Cover letters",
  answer_draft: "Answer drafts",
  search_plan: "Search setup",
  reply_classify: "Reading replies",
  contacts_parse: "Reading contacts",
};

function featureLabel(feature: string): string {
  return FEATURE_LABELS[feature] ?? feature.replaceAll("_", " ");
}
</script>

<template>
  <div class="flex flex-col gap-5">
    <PageHeader :title="t('settings.integrations')" :lede="t('settings.integrationsLede')" />

    <p class="text-sm leading-6 text-text-secondary">{{ t(`integrations.tabIntro.${tab}`) }}</p>

    <div
      class="flex w-fit max-w-full self-start gap-1 overflow-x-auto rounded-lg bg-surface-muted p-1"
      role="tablist"
    >
      <button
        v-for="item in [
          ['browser', t('integrations.tabExtension')],
          ['claude', t('integrations.claude')],
          ['helper', t('integrations.runner')],
          ['advanced', t('integrations.advanced')],
        ] as const"
        :key="item[0]"
        type="button"
        role="tab"
        class="min-h-11 shrink-0 rounded-md px-2 text-xs font-semibold whitespace-nowrap sm:px-3 sm:text-sm"
        :class="
          tab === item[0]
            ? 'bg-surface text-primary-700 shadow-[var(--shadow-card)]'
            : 'text-text-secondary'
        "
        :aria-selected="tab === item[0]"
        @click="tab = item[0]"
      >
        {{ item[1] }}
      </button>
    </div>

    <section v-show="tab === 'claude'" class="flex flex-col gap-3">
      <h2 class="text-lg font-bold tracking-[-0.02em] text-text">
        {{ t("integrations.claude") }}
      </h2>
      <p class="text-sm leading-6 text-text-secondary">{{ t("integrations.claudeHint") }}</p>
      <div class="flex flex-col gap-2">
        <label class="text-sm text-text-secondary">{{ t("integrations.mcpUrl") }}</label>
        <div class="flex flex-wrap items-center gap-2">
          <code
            class="w-full break-all rounded-sm bg-surface-muted px-2 py-1 font-mono text-xs sm:w-auto"
            >{{ mcpUrl }}</code
          >
          <FnButton size="sm" tone="ghost" @click="copy(mcpUrl)">{{ t("common.copy") }}</FnButton>
        </div>
      </div>
      <div class="flex flex-col gap-2">
        <label class="text-sm text-text-secondary">{{ t("integrations.commandLine") }}</label>
        <div class="flex flex-wrap items-center gap-2">
          <code class="w-full break-all rounded-sm bg-surface-muted px-2 py-1 font-mono text-xs">{{
            setupCmd
          }}</code>
          <FnButton size="sm" tone="ghost" @click="copy(setupCmd)">{{ t("common.copy") }}</FnButton>
        </div>
      </div>
      <div class="flex flex-col gap-2">
        <label class="text-sm text-text-secondary">{{ t("integrations.plugin") }}</label>
        <div class="flex flex-wrap items-center gap-2">
          <code class="w-full break-all rounded-sm bg-surface-muted px-2 py-1 font-mono text-xs">{{
            pluginCmd
          }}</code>
          <FnButton size="sm" tone="ghost" @click="copy(pluginCmd)">{{
            t("common.copy")
          }}</FnButton>
        </div>
      </div>
    </section>

    <section v-show="tab === 'claude'" class="flex flex-col gap-3">
      <h2 class="text-lg font-bold tracking-[-0.02em] text-text">
        {{ t("integrations.inbox") }}
      </h2>
      <p class="text-sm leading-6 text-text-secondary">{{ t("integrations.inboxHint") }}</p>
      <FnSkeletonGroup v-if="inbox.isPending.value" :label="t('common.loading')">
        <FnSkeleton class="h-4 w-64 max-w-full" />
      </FnSkeletonGroup>
      <p v-else class="text-sm text-text-secondary">
        {{
          t("integrations.inboxStatus", {
            waiting: inbox.data.value?.waiting ?? 0,
            active: inbox.data.value?.leased ?? 0,
          })
        }}
      </p>
      <div class="flex flex-wrap items-center gap-2">
        <code class="rounded-sm bg-surface-muted px-2 py-1 font-mono text-xs">{{ workCmd }}</code>
        <FnButton size="sm" tone="ghost" @click="copy(workCmd)">{{ t("common.copy") }}</FnButton>
      </div>
    </section>

    <section v-show="tab === 'claude'" v-if="ws.canManage" class="flex flex-col gap-3">
      <h2 class="text-lg font-bold tracking-[-0.02em] text-text">
        {{ t("integrations.agents") }}
      </h2>
      <p class="text-sm leading-6 text-text-secondary">{{ t("integrations.agentsHint") }}</p>
      <FnSkeletonGroup v-if="tokens.isPending.value" :label="t('common.loading')">
        <ul class="divide-y divide-border border border-border">
          <li
            v-for="n in 3"
            :key="n"
            class="flex flex-wrap items-center justify-between gap-3 px-3 py-3"
          >
            <div class="flex min-w-0 flex-1 flex-col gap-2">
              <FnSkeleton class="h-4 w-40" />
              <FnSkeleton class="h-3 w-24" />
              <FnSkeleton class="h-3 w-3/5" />
            </div>
            <FnSkeleton class="h-11 w-20 shrink-0 rounded-md" />
          </li>
        </ul>
      </FnSkeletonGroup>
      <ul v-else class="divide-y divide-border border border-border">
        <li
          v-for="tok in tokens.data.value ?? []"
          :key="tok.id"
          class="flex flex-wrap items-center justify-between gap-3 px-3 py-3"
        >
          <div class="flex flex-col gap-1">
            <span class="text-sm font-medium text-text">{{ tok.client_name }}</span>
            <span class="font-mono text-xs text-text-secondary">{{ tok.token_kind }}</span>
            <p class="font-mono text-xs text-text-secondary">
              {{ tok.scopes.slice(0, 8).join(" ") }}
            </p>
          </div>
          <FnButton
            size="sm"
            tone="ghost"
            :disabled="revoke.isPending.value"
            @click="revoke.mutate(tok.id)"
            >{{ t("integrations.revoke") }}</FnButton
          >
        </li>
        <li v-if="!(tokens.data.value ?? []).length" class="px-3 py-4 text-sm text-text-secondary">
          {{ t("integrations.noAgents") }}
        </li>
      </ul>
    </section>

    <details
      v-show="tab === 'advanced'"
      class="flex flex-col gap-3 rounded-xl border border-border bg-surface p-4"
    >
      <summary
        class="flex min-h-11 cursor-pointer list-none items-center text-sm font-semibold text-text-secondary"
      >
        {{ t("integrations.routing") }}
      </summary>
      <h2 class="sr-only">{{ t("integrations.routing") }}</h2>
      <p class="text-sm leading-6 text-text-secondary">{{ t("integrations.routingHint") }}</p>
      <ul class="flex flex-col gap-3" :aria-busy="routing.isPending.value || undefined">
        <template v-if="routing.isPending.value">
          <li
            v-for="n in 4"
            :key="n"
            class="flex flex-wrap items-center gap-3"
            :role="n === 1 ? 'status' : undefined"
          >
            <span v-if="n === 1" class="sr-only">{{ t("common.loading") }}</span>
            <FnSkeleton class="h-4 w-40" />
            <FnSkeleton class="h-12 w-36 rounded-md" />
          </li>
        </template>
        <template v-else>
          <li
            v-for="row in routing.data.value ?? []"
            :key="row.feature"
            class="flex flex-wrap items-center gap-3"
          >
            <span class="min-w-40 text-sm text-text">{{ featureLabel(row.feature) }}</span>
            <FnSelect
              :model-value="row.route"
              :options="routeOptions"
              :disabled="!ws.canManage || saveRoute.isPending.value"
              @update:model-value="
                (v) => {
                  if (v) saveRoute.mutate({ ...row, route: v });
                }
              "
            />
          </li>
        </template>
      </ul>
    </details>

    <section v-show="tab === 'browser'" class="flex flex-col gap-3">
      <h2 class="text-lg font-bold tracking-[-0.02em] text-text">
        {{ t("integrations.extension") }}
      </h2>
      <FnButton
        size="sm"
        tone="primary"
        :disabled="connecting || !ws.currentId"
        @click="connectExtension"
        >{{ t("integrations.connectExtension") }}</FnButton
      >
    </section>

    <section v-show="tab === 'helper'" v-if="ws.canManage" class="flex flex-col gap-3">
      <h2 class="text-lg font-bold tracking-[-0.02em] text-text">
        {{ t("integrations.runner") }}
      </h2>
      <p class="text-sm leading-6 text-text-secondary">{{ t("integrations.runnerHint") }}</p>
      <div class="flex flex-wrap items-center gap-2">
        <div class="w-36">
          <FnSelect
            v-model="runnerModeValue"
            :options="runnerOptions"
            :aria-label="t('integrations.runner')"
          />
        </div>
        <FnButton
          size="sm"
          :disabled="createRunner.isPending.value"
          @click="createRunner.mutate()"
          >{{ t("integrations.runnerCreate") }}</FnButton
        >
      </div>
      <div v-if="newRunnerToken" class="flex flex-wrap items-center gap-2">
        <code class="w-full break-all rounded-sm bg-surface-muted px-2 py-1 font-mono text-xs">{{
          newRunnerToken
        }}</code>
        <FnButton size="sm" tone="ghost" @click="copy(newRunnerToken)">{{
          t("common.copy")
        }}</FnButton>
        <p class="w-full text-sm text-text-secondary">{{ t("integrations.runnerTokenOnce") }}</p>
      </div>
      <FnSkeletonGroup v-if="runnerTokens.isPending.value" :label="t('common.loading')">
        <ul class="divide-y divide-border border border-border">
          <li
            v-for="n in 2"
            :key="n"
            class="flex flex-wrap items-center justify-between gap-3 px-3 py-3"
          >
            <div class="flex min-w-0 flex-1 flex-col gap-2">
              <FnSkeleton class="h-4 w-28" />
              <FnSkeleton class="h-3 w-16" />
            </div>
            <FnSkeleton class="h-11 w-20 shrink-0 rounded-md" />
          </li>
        </ul>
      </FnSkeletonGroup>
      <ul v-else class="divide-y divide-border border border-border">
        <li
          v-for="tok in runnerTokens.data.value ?? []"
          :key="tok.id"
          class="flex flex-wrap items-center justify-between gap-3 px-3 py-3"
        >
          <div class="flex flex-col gap-1">
            <span class="text-sm font-medium text-text">{{ tok.label }}</span>
            <span class="font-mono text-xs text-text-secondary">{{ tok.mode }}</span>
          </div>
          <FnButton
            size="sm"
            tone="ghost"
            :disabled="revokeRunner.isPending.value"
            @click="revokeRunner.mutate(tok.id)"
            >{{ t("integrations.revoke") }}</FnButton
          >
        </li>
        <li
          v-if="!(runnerTokens.data.value ?? []).length"
          class="px-3 py-4 text-sm text-text-secondary"
        >
          {{ t("integrations.runnerEmpty") }}
        </li>
      </ul>
    </section>

    <section v-show="tab === 'advanced'" v-if="ws.canManage" class="flex flex-col gap-3">
      <h2 class="text-lg font-bold tracking-[-0.02em] text-text">
        {{ t("integrations.platforms") }}
      </h2>
      <p class="text-sm leading-6 text-text-secondary">{{ t("integrations.platformsHint") }}</p>
      <ul class="divide-y divide-border border border-border">
        <li
          v-for="p in restricted"
          :key="p.platform"
          class="flex flex-wrap items-center justify-between gap-3 px-3 py-3"
        >
          <span class="text-sm font-medium capitalize text-text">{{ p.platform }}</span>
          <div class="flex flex-wrap items-center gap-3">
            <FnCheckbox
              v-if="!p.autofill_enabled"
              v-model="ack[p.platform]"
              :label="t('integrations.ackTerms')"
            />
            <FnButton
              v-if="!p.autofill_enabled"
              size="sm"
              :disabled="savePolicy.isPending.value || !ack[p.platform]"
              @click="
                savePolicy.mutate({
                  platform: p.platform,
                  autofill_enabled: true,
                  acknowledge_terms: true,
                })
              "
              >{{ t("integrations.enableAutofill") }}</FnButton
            >
            <FnButton
              v-else
              size="sm"
              tone="ghost"
              :disabled="savePolicy.isPending.value"
              @click="
                savePolicy.mutate({
                  platform: p.platform,
                  autofill_enabled: false,
                  acknowledge_terms: false,
                })
              "
              >{{ t("integrations.disableAutofill") }}</FnButton
            >
          </div>
        </li>
      </ul>
    </section>
  </div>
</template>
