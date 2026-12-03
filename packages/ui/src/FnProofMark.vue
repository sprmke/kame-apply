<script setup lang="ts">
import { PopoverContent, PopoverPortal, PopoverRoot, PopoverTrigger } from "reka-ui";

/** Inline evidence mark: tinted pill with quote icon; opens the source fact or quote. */
defineProps<{ index: number; source: string; quote?: string; label?: string }>();
</script>

<template>
  <PopoverRoot>
    <PopoverTrigger
      class="inline-flex cursor-help items-center gap-1 rounded-[10px] bg-primary-50 px-1.5 py-0.5 text-primary-700 underline decoration-primary-300 decoration-dotted underline-offset-4 focus-visible:outline-2 focus-visible:outline-primary-700"
      :aria-label="label ?? `Evidence ${index}`"
    >
      <slot />
      <sup class="ml-0.5 font-sans text-caption tabular-nums text-primary-700">{{ index }}</sup>
    </PopoverTrigger>
    <PopoverPortal>
      <PopoverContent
        :side-offset="6"
        class="z-50 max-w-xs rounded-xl border border-border bg-surface p-3 text-sm shadow-[var(--shadow-float)] focus:outline-none"
      >
        <p v-if="quote" class="font-display text-text italic">“{{ quote }}”</p>
        <p class="mt-1 text-xs text-text-muted">{{ source }}</p>
      </PopoverContent>
    </PopoverPortal>
  </PopoverRoot>
</template>
