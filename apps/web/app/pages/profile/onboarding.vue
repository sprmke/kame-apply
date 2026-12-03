<script setup lang="ts">
import { useActiveProfile } from "~/composables/useActiveProfile";
import {
  listCredentialsApiV1AiCredentialsGet,
  uploadDocumentApiV1ProfilesProfileIdDocumentsPost,
} from "@kame/api-client";
import { FnButton, FnFileDrop, FnSectionCard, FnTextarea, useToast } from "@kame/ui";
import { useQuery } from "@tanstack/vue-query";
import { useWorkspaceStore } from "~/stores/workspace";

const { t } = useI18n();
const toast = useToast();
const apiError = useApiError();
const { ensureProfile } = useActiveProfile();
const ws = useWorkspaceStore();
const { data: creds, isPending: credsLoading } = useQuery({
  queryKey: computed(() => ["onboarding-credentials", ws.currentId]),
  queryFn: async () => (await listCredentialsApiV1AiCredentialsGet()).data ?? [],
  enabled: computed(() => Boolean(ws.currentId)),
});
const hasKey = computed(() => (creds.value?.length ?? 0) > 0);
const file = ref<File | null>(null);
const paste = ref("");
const busy = ref(false);
function onPick(picked: File) {
  file.value = picked;
}

async function upload() {
  busy.value = true;
  try {
    const profileId = await ensureProfile();
    let body: File;
    if (file.value) {
      body = file.value;
    } else if (paste.value.trim().length >= 40) {
      body = new File([paste.value], "paste.txt", { type: "text/plain" });
    } else {
      toast.push({ title: t("career.uploadNeeded"), tone: "danger" });
      return;
    }
    const { data } = await uploadDocumentApiV1ProfilesProfileIdDocumentsPost({
      path: { profile_id: profileId },
      body: { file: body, kind: file.value ? "resume_upload" : "paste" },
      throwOnError: true,
    });
    await navigateTo(`/profile/review/${data!.id}`);
  } catch (e) {
    toast.push({ title: apiError(e), tone: "danger" });
  } finally {
    busy.value = false;
  }
}
</script>

<template>
  <div class="mx-auto flex w-full flex-col gap-5">
    <PageHeader :title="t('career.onboardingTitle')" />
    <FnSectionCard :title="t('career.upload')" :intro="t('career.documentsLede')">
      <div
        v-if="!credsLoading && !hasKey"
        class="rounded-xl border border-warning-700 bg-surface-muted p-3 text-sm"
      >
        {{ t("career.aiKeyNeeded") }}
        <NuxtLink to="/settings/ai" class="text-primary-700 underline">{{
          t("settings.ai")
        }}</NuxtLink>
      </div>
      <FnFileDrop
        :label="t('career.chooseFile')"
        accept=".pdf,.docx,.txt,.md,.json,application/pdf,text/plain"
        @select="onPick"
      >
        <p class="font-display text-h4 font-semibold text-text">{{ t("career.chooseFile") }}</p>
        <p v-if="file" class="text-sm text-text-secondary">{{ file.name }}</p>
      </FnFileDrop>
      <label class="flex flex-col gap-1 text-sm">
        <span class="text-text-secondary">{{ t("career.pasteResume") }}</span>
        <FnTextarea v-model="paste" :rows="8" :aria-label="t('career.pasteResume')" />
      </label>
      <FnButton tone="primary" :loading="busy" @click="upload">{{
        t("career.continueParse")
      }}</FnButton>
    </FnSectionCard>
  </div>
</template>
