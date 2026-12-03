<script setup lang="ts">
import { RadioGroupIndicator, RadioGroupItem, RadioGroupRoot } from "reka-ui";
import { useId } from "vue";

export type RadioOption = { value: string; label: string; disabled?: boolean };

const model = defineModel<string>();
const props = defineProps<{
  options: RadioOption[];
  label: string;
  name?: string;
  disabled?: boolean;
}>();
const uid = useId();
const groupName = props.name ?? `radio-${uid}`;
</script>

<template>
  <fieldset class="flex flex-col gap-2" :disabled="disabled">
    <legend class="sr-only">{{ label }}</legend>
    <RadioGroupRoot v-model="model" :name="groupName" class="flex flex-col gap-1">
      <label
        v-for="opt in options"
        :key="opt.value"
        class="flex min-h-11 cursor-pointer items-center gap-3 text-sm font-semibold text-text"
        :class="opt.disabled ? 'opacity-50' : ''"
      >
        <RadioGroupItem
          :value="opt.value"
          :disabled="opt.disabled"
          class="grid size-5 shrink-0 place-items-center rounded-full border border-border-strong bg-surface shadow-[var(--shadow-control)] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary-500 data-[state=checked]:border-primary-600"
        >
          <RadioGroupIndicator class="size-2.5 rounded-full bg-primary-500" />
        </RadioGroupItem>
        <span>{{ opt.label }}</span>
      </label>
    </RadioGroupRoot>
  </fieldset>
</template>
