<script setup lang="ts">
import { CheckboxIndicator, CheckboxRoot } from "reka-ui";

const model = defineModel<boolean>({ default: false });
withDefaults(
  defineProps<{
    label: string;
    id?: string;
    hideLabel?: boolean;
    disabled?: boolean;
    describedby?: string;
  }>(),
  { hideLabel: false, disabled: false },
);
</script>

<template>
  <label
    class="flex min-h-11 cursor-pointer items-center gap-3 text-sm font-semibold text-text"
    :class="hideLabel ? 'min-w-11 justify-center' : ''"
  >
    <CheckboxRoot
      :id="id"
      v-model="model"
      :disabled="disabled"
      :aria-describedby="describedby"
      class="grid size-5 shrink-0 place-items-center rounded-md border border-border-strong bg-surface shadow-[var(--shadow-control)] data-[state=checked]:border-primary-600 data-[state=checked]:bg-primary-500 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary-500 disabled:opacity-50"
    >
      <CheckboxIndicator class="text-xs leading-none text-on-brand">✓</CheckboxIndicator>
    </CheckboxRoot>
    <span :class="hideLabel ? 'sr-only' : ''">{{ label }}</span>
  </label>
</template>
