<script setup lang="ts">
import { SwitchRoot, SwitchThumb } from "reka-ui";

const model = defineModel<boolean>({ default: false });
withDefaults(
  defineProps<{ label: string; id?: string; hideLabel?: boolean; disabled?: boolean }>(),
  { hideLabel: false, disabled: false },
);
</script>

<template>
  <label class="flex min-h-11 cursor-pointer items-center gap-3 text-sm font-semibold text-text">
    <SwitchRoot
      :id="id"
      v-model="model"
      :disabled="disabled"
      class="relative h-7 w-12 shrink-0 rounded-full border border-border bg-surface-muted shadow-[var(--shadow-control)] transition-colors focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary-500 data-[state=checked]:border-primary-600 data-[state=checked]:bg-primary-500 disabled:opacity-50"
    >
      <SwitchThumb
        class="block size-6 translate-x-0.5 rounded-full bg-surface shadow-[var(--shadow-control)] transition-transform will-change-transform data-[state=checked]:translate-x-[22px]"
      />
    </SwitchRoot>
    <span :class="hideLabel ? 'sr-only' : ''">{{ label }}</span>
  </label>
</template>
