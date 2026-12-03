<script setup lang="ts">
import { useActiveProfile } from "~/composables/useActiveProfile";
import {
  confirmDocumentApiV1ProfilesProfileIdDocumentsDocumentIdConfirmPost,
  getDocumentApiV1ProfilesProfileIdDocumentsDocumentIdGet,
  listProfilesApiV1ProfilesGet,
  mergePreviewApiV1ProfilesProfileIdDocumentsDocumentIdMergeGet,
  parseDocumentApiV1ProfilesProfileIdDocumentsDocumentIdParsePost,
  type DocumentRead,
} from "@kame/api-client";
import {
  FnButton,
  FnChip,
  FnPencilText,
  FnSectionCard,
  FnSkeleton,
  FnSkeletonGroup,
  useToast,
} from "@kame/ui";
import { errorCode } from "~/lib/errors";

const { t } = useI18n();
const route = useRoute();
const toast = useToast();
const apiError = useApiError();
const { profileId, ensureProfile, refresh } = useActiveProfile();
const doc = ref<DocumentRead | null>(null);
const docProfileId = ref<string | null>(null);
const loadError = ref<string | null>(null);
const busy = ref(false);
const mergeNeeded = ref(false);
const parseError = ref<{ code?: string; message: string } | null>(null);
const lowPaths = computed(
  () => (doc.value?.parse_quality?.low_confidence_paths as string[] | undefined) ?? [],
);
type ParsedDraft = {
  display_name?: { value?: string };
  headline?: { value?: string };
  experiences?: Array<{
    title?: string;
    company?: string;
    bullets?: Array<{ text?: string }>;
  }>;
};
const parsed = computed(() => (doc.value?.parsed ?? null) as ParsedDraft | null);

const documentId = computed(() => String(route.params.documentId));

async function load() {
  loadError.value = null;
  const active = await ensureProfile();
  const profiles = (await listProfilesApiV1ProfilesGet({ throwOnError: true })).data ?? [];
  const ids = [...new Set([active, ...profiles.map((p) => p.id)])].filter(Boolean) as string[];
  for (const pid of ids) {
    try {
      const { data } = await getDocumentApiV1ProfilesProfileIdDocumentsDocumentIdGet({
        path: { profile_id: pid, document_id: documentId.value },
        throwOnError: true,
      });
      doc.value = data!;
      docProfileId.value = pid;
      return;
    } catch (e) {
      if (errorCode(e) === "document_not_found" || errorCode(e) === "not_found") continue;
      throw e;
    }
  }
  loadError.value = t("career.documentNotFound");
}

onMounted(async () => {
  try {
    await load();
  } catch (e) {
    loadError.value = apiError(e);
  }
});

async function runParse() {
  const pid = docProfileId.value ?? profileId.value;
  if (!pid || !doc.value) return;
  busy.value = true;
  parseError.value = null;
  try {
    const { data } = await parseDocumentApiV1ProfilesProfileIdDocumentsDocumentIdParsePost({
      path: { profile_id: pid, document_id: doc.value.id },
      throwOnError: true,
    });
    doc.value = data!;
  } catch (e) {
    parseError.value = { code: errorCode(e), message: apiError(e) };
  } finally {
    busy.value = false;
  }
}

async function confirm() {
  const pid = docProfileId.value ?? profileId.value;
  if (!pid || !doc.value) return;
  busy.value = true;
  try {
    await confirmDocumentApiV1ProfilesProfileIdDocumentsDocumentIdConfirmPost({
      path: { profile_id: pid, document_id: doc.value.id },
      body: { apply_header: true },
      throwOnError: true,
    });
    await refresh();
    toast.push({ title: t("career.confirmed"), tone: "success" });
    await navigateTo("/profile");
  } catch (e: unknown) {
    const code = errorCode(e);
    if (code === "merge_required" || apiError(e).includes("merge")) {
      mergeNeeded.value = true;
      try {
        await mergePreviewApiV1ProfilesProfileIdDocumentsDocumentIdMergeGet({
          path: { profile_id: pid, document_id: doc.value.id },
          throwOnError: true,
        });
      } catch {
        /* preview optional */
      }
      toast.push({ title: t("career.mergeRequired"), tone: "danger" });
    } else {
      toast.push({ title: apiError(e), tone: "danger" });
    }
  } finally {
    busy.value = false;
  }
}

function isLow(path: string) {
  return lowPaths.value.some((p) => p === path || p.startsWith(path));
}
</script>

<template>
  <div class="mx-auto flex w-full flex-col gap-5">
    <PageHeader :title="t('career.reviewTitle')" />
    <div v-if="loadError" class="rounded-md border border-warning-700 bg-surface p-3 text-sm">
      {{ loadError }}
      <NuxtLink to="/profile/documents" class="ml-1 text-primary-700 underline">{{
        t("career.tabs.documents")
      }}</NuxtLink>
    </div>
    <FnSkeletonGroup v-else-if="!doc" :label="t('common.loading')" class="flex flex-col gap-5">
      <div class="flex flex-wrap gap-2">
        <FnSkeleton class="h-12 w-28 rounded-md" />
        <FnSkeleton class="h-12 w-32 rounded-md" />
      </div>
      <div class="grid gap-6 lg:grid-cols-2">
        <section v-for="n in 2" :key="n" class="flex flex-col gap-2">
          <FnSkeleton class="h-4 w-24" />
          <FnSkeleton class="h-[56vh] min-h-72 w-full rounded-sm" />
        </section>
      </div>
    </FnSkeletonGroup>
    <template v-else>
      <div class="flex flex-wrap gap-2">
        <FnButton v-if="!doc.parsed" tone="primary" :loading="busy" @click="runParse">{{
          t("career.parse")
        }}</FnButton>
        <FnButton
          v-if="doc.parsed && !mergeNeeded"
          tone="primary"
          :loading="busy"
          @click="confirm"
          >{{ t("career.confirm") }}</FnButton
        >
        <FnButton
          v-if="mergeNeeded"
          tone="primary"
          @click="navigateTo(`/profile/merge/${doc.id}`)"
          >{{ t("career.openMerge") }}</FnButton
        >
      </div>
      <div
        v-if="parseError"
        role="alert"
        class="flex flex-wrap items-center gap-2 border border-warning-700 bg-surface p-3 text-sm"
      >
        <span class="text-text">{{ parseError.message }}</span>
        <NuxtLink
          v-if="parseError.code === 'ai_not_configured'"
          to="/settings/ai"
          class="text-primary-700 underline"
          >{{ t("settings.ai") }}</NuxtLink
        >
      </div>
      <div class="grid gap-6 lg:grid-cols-2">
        <FnSectionCard :title="t('career.original')" tone="quiet">
          <pre
            class="max-h-[70vh] overflow-auto rounded-lg border border-border bg-canvas p-4 text-body-lg whitespace-pre-wrap text-text"
            >{{ doc.extracted_text }}</pre>
        </FnSectionCard>
        <FnSectionCard :title="t('career.parsed')" tone="quiet">
          <p v-if="!parsed" class="text-sm text-text-secondary">{{ t("career.parseFirst") }}</p>
          <template v-else>
            <div class="flex flex-col gap-1">
              <p class="font-serif text-xl font-semibold">
                <FnPencilText :state="isLow('display_name') ? 'draft' : 'ink'">{{
                  parsed.display_name?.value
                }}</FnPencilText>
              </p>
              <p class="text-text-secondary">
                <FnPencilText :state="isLow('headline') ? 'draft' : 'ink'">{{
                  parsed.headline?.value
                }}</FnPencilText>
              </p>
            </div>
            <div
              v-for="(exp, i) in parsed.experiences ?? []"
              :key="i"
              class="border-t border-border py-3"
            >
              <div class="flex flex-wrap items-center gap-2">
                <h3 class="font-medium">
                  <FnPencilText :state="isLow(`experiences.${i}`) ? 'draft' : 'ink'"
                    >{{ exp.title }} · {{ exp.company }}</FnPencilText
                  >
                </h3>
                <FnChip v-if="isLow(`experiences.${i}`)" tone="pencil">{{
                  t("career.lowConfidence")
                }}</FnChip>
              </div>
              <ul class="mt-2 list-disc space-y-1 pl-5 text-sm">
                <li v-for="(b, j) in exp.bullets ?? []" :key="j">
                  <FnPencilText :state="isLow(`experiences.${i}.bullets.${j}`) ? 'draft' : 'ink'">{{
                    b.text
                  }}</FnPencilText>
                </li>
              </ul>
            </div>
          </template>
        </FnSectionCard>
      </div>
    </template>
  </div>
</template>
