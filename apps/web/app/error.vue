<script setup lang="ts">
import { FnButton, FnIconTile } from "@kame/ui";
import type { NuxtError } from "#app";

const props = defineProps<{ error: NuxtError }>();
const { t } = useI18n();
const notFound = computed(() => props.error.statusCode === 404);
useTheme();
</script>

<template>
  <div class="grid min-h-dvh place-items-center bg-canvas px-4 text-text">
    <div class="flex max-w-md flex-col items-start gap-5">
      <BrandMark />
      <FnIconTile
        :hue="notFound ? 'blue' : 'yellow'"
        size="lg"
        :label="notFound ? t('error.notFoundTitle') : t('error.title')"
      >
        <NavIcon :name="notFound ? 'ph:compass' : 'ph:warning-circle'" :size="28" />
      </FnIconTile>
      <h1 class="font-display text-h1 font-semibold text-text">
        {{ notFound ? t("error.notFoundTitle") : t("error.title") }}
      </h1>
      <p class="text-sm leading-6 text-text-secondary">
        {{ notFound ? t("error.notFoundBody") : t("error.body") }}
      </p>
      <FnButton tone="primary" @click="clearError({ redirect: '/' })">{{
        t("error.home")
      }}</FnButton>
    </div>
  </div>
</template>
