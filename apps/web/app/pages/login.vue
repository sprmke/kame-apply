<script setup lang="ts">
import { schemas } from "@kame/api-client";
import { FnButton, FnField, FnInput } from "@kame/ui";
import { z } from "zod";
import { safeNext } from "~/lib/next";
import { toApiError } from "~/lib/errors";
import { useAuthStore } from "~/stores/auth";
import { useWorkspaceStore } from "~/stores/workspace";

definePageMeta({ layout: "auth" });
const { t, te } = useI18n();
const route = useRoute();
const auth = useAuthStore();
const workspace = useWorkspaceStore();
const schema = schemas.zLoginIn.extend({ password: z.string().min(1).max(128) });
const { form, err } = useZodForm(schema);
const [email, emailAttrs] = form.defineField("email");
const [password, passwordAttrs] = form.defineField("password");
const formError = ref<string | null>(null);
const oauthError = computed(() => {
  const code = route.query.error;
  return typeof code === "string" && te(`errors.${code}`) ? t(`errors.${code}`) : null;
});

const submit = form.handleSubmit(async (v) => {
  formError.value = null;
  try {
    await auth.login(v.email, v.password);
    await workspace.load();
    await navigateTo(safeNext(route.query.next));
  } catch (e) {
    const { code } = toApiError(e);
    formError.value = te(`errors.${code}`) ? t(`errors.${code}`) : t("errors.generic");
  }
});
</script>

<template>
  <div class="flex flex-col gap-5">
    <h1 class="font-display text-h1 font-semibold text-text">{{ t("auth.loginTitle") }}</h1>
    <p class="-mt-2 text-sm leading-6 text-text-secondary">{{ t("auth.loginLede") }}</p>
    <p
      v-if="oauthError || formError"
      role="alert"
      class="flex items-start gap-2 text-sm text-danger-700"
    >
      <NavIcon name="ph:x-circle" :size="18" class="mt-0.5 shrink-0" aria-hidden="true" />
      <span>{{ oauthError || formError }}</span>
    </p>
    <form class="flex flex-col gap-4" novalidate @submit.prevent="submit">
      <FnField v-slot="{ id, describedby, invalid }" :label="t('auth.email')" :error="err('email')">
        <FnInput
          :id="id"
          v-model="email"
          v-bind="emailAttrs"
          type="email"
          autocomplete="email"
          inputmode="email"
          :describedby="describedby"
          :invalid="invalid"
        />
      </FnField>
      <FnField
        v-slot="{ id, describedby, invalid }"
        :label="t('auth.password')"
        :error="err('password')"
      >
        <FnInput
          :id="id"
          v-model="password"
          v-bind="passwordAttrs"
          type="password"
          autocomplete="current-password"
          :describedby="describedby"
          :invalid="invalid"
        />
      </FnField>
      <FnButton type="submit" tone="primary" :loading="form.isSubmitting.value">{{
        t("auth.signIn")
      }}</FnButton>
    </form>
    <GoogleButton />
    <div class="flex flex-col gap-2 text-sm text-text-secondary">
      <FnButton as-child tone="secondary" size="sm" class="self-start">
        <NuxtLink to="/forgot-password">{{ t("auth.forgot") }}</NuxtLink>
      </FnButton>
      <p>
        {{ t("auth.noAccount") }}
        <FnButton as-child tone="link" size="sm" class="inline">
          <NuxtLink
            :to="{ path: '/register', query: route.query.next ? { next: route.query.next } : {} }"
            >{{ t("auth.createAccount") }}</NuxtLink
          >
        </FnButton>
      </p>
    </div>
  </div>
</template>
