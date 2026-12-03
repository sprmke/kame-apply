<script setup lang="ts">
import { FnButton } from "@kame/ui";
import { useWindowScroll } from "@vueuse/core";

const { t } = useI18n();
useTheme();

const { y } = useWindowScroll();
const scrolled = computed(() => y.value > 8);

const nav = [
  ["#how", "How it works"],
  ["#features", "Features"],
  ["#sources", "Sources"],
  ["#faq", "FAQ"],
] as const;
</script>

<template>
  <div class="min-h-dvh bg-canvas text-text">
    <a
      href="#main"
      class="sr-only z-[70] rounded-sm bg-surface px-3 py-2 focus:not-sr-only focus:fixed focus:top-2 focus:left-2"
      >{{ t("shell.skip") }}</a
    >
    <header
      class="sticky top-0 z-30 border-b transition-colors duration-200"
      :class="
        scrolled
          ? 'border-border bg-surface shadow-[var(--shadow-control)]'
          : 'border-transparent bg-transparent'
      "
    >
      <div
        class="mx-auto flex h-20 w-full max-w-6xl items-center justify-between gap-4 px-4 sm:px-6 lg:h-[88px]"
      >
        <NuxtLink to="/" class="shrink-0" :aria-label="t('app.name')">
          <span class="sm:hidden"><BrandMark :size="32" /></span>
          <span class="hidden sm:inline-flex"><BrandMark :size="34" wordmark /></span>
        </NuxtLink>

        <nav class="hidden items-center gap-9 text-[15px] font-medium text-text-secondary lg:flex">
          <a v-for="[href, label] in nav" :key="href" :href="href" class="hover:text-text">
            {{ label }}
          </a>
        </nav>

        <div class="flex items-center gap-2">
          <span class="inline-flex">
            <FnButton tone="ghost" size="md" shape="pill" as-child>
              <NuxtLink to="/login">Log in</NuxtLink>
            </FnButton>
          </span>
          <FnButton tone="primary" size="md" shape="pill" as-child>
            <NuxtLink to="/register">Sign up</NuxtLink>
          </FnButton>
        </div>
      </div>
    </header>

    <main id="main" tabindex="-1" class="focus:outline-none">
      <slot />
    </main>
  </div>
</template>
