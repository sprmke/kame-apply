<script setup lang="ts">
import {
  SelectContent,
  SelectItem,
  SelectItemIndicator,
  SelectItemText,
  SelectPortal,
  SelectRoot,
  SelectTrigger,
  SelectValue,
  SelectViewport,
} from "reka-ui";
import { computed } from "vue";
import { fromItemValue, toItemValue } from "./select-value";

export type SelectOption = { value: string; label: string; disabled?: boolean };

const model = defineModel<string>();
defineProps<{
  options: SelectOption[];
  placeholder?: string;
  id?: string;
  invalid?: boolean;
  disabled?: boolean;
  ariaLabel?: string;
}>();

// An empty value is a valid choice ("All", "Any"), but Reka UI rejects it as an item value.
const selected = computed({
  get: () => toItemValue(model.value ?? ""),
  set: (value: string) => {
    model.value = fromItemValue(value);
  },
});
</script>

<template>
  <SelectRoot v-model="selected" :disabled="disabled">
    <SelectTrigger
      :id="id"
      :aria-label="ariaLabel"
      :aria-invalid="invalid || undefined"
      class="group relative flex min-h-11 w-full items-center rounded-md border bg-surface pr-11 pl-4 text-left text-base text-text shadow-[var(--shadow-control)] transition-colors hover:border-border-strong focus-visible:border-primary-500 focus-visible:ring-4 focus-visible:ring-primary-100 focus-visible:outline-none disabled:opacity-50 data-[placeholder]:text-text-muted"
      :class="invalid ? 'border-danger-700' : 'border-border'"
    >
      <SelectValue :placeholder="placeholder" class="min-w-0 flex-1 truncate" />
      <span
        aria-hidden="true"
        class="pointer-events-none absolute top-1/2 right-4 -translate-y-1/2 text-text-muted transition-transform duration-150 group-data-[state=open]:rotate-180"
      >
        <svg width="14" height="14" viewBox="0 0 16 16" fill="none" aria-hidden="true">
          <path
            d="m4 6 4 4 4-4"
            stroke="currentColor"
            stroke-width="1.6"
            stroke-linecap="round"
            stroke-linejoin="round"
          />
        </svg>
      </span>
    </SelectTrigger>
    <SelectPortal>
      <SelectContent
        position="popper"
        :side-offset="6"
        class="z-50 min-w-[var(--reka-select-trigger-width)] rounded-xl border border-border bg-surface p-1.5 shadow-[var(--shadow-float)]"
      >
        <SelectViewport>
          <SelectItem
            v-for="o in options"
            :key="o.value"
            :value="toItemValue(o.value)"
            :disabled="o.disabled"
            class="flex min-h-11 cursor-pointer items-center justify-between gap-2 rounded-md px-3 text-sm text-text outline-none data-[disabled]:opacity-50 data-[highlighted]:bg-primary-50 data-[highlighted]:text-primary-700"
          >
            <SelectItemText>{{ o.label }}</SelectItemText>
            <SelectItemIndicator aria-hidden="true" class="text-primary-700">✓</SelectItemIndicator>
          </SelectItem>
        </SelectViewport>
      </SelectContent>
    </SelectPortal>
  </SelectRoot>
</template>
