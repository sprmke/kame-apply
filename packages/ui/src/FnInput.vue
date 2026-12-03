<script setup lang="ts">
const model = defineModel<string | number | null | undefined>({ default: "" });
defineProps<{
  type?: string;
  invalid?: boolean;
  id?: string;
  placeholder?: string;
  autocomplete?: string;
  disabled?: boolean;
  required?: boolean;
  describedby?: string;
  name?: string;
  inputmode?: "text" | "email" | "numeric" | "decimal" | "search" | "url";
}>();
</script>

<template>
  <input
    :id="id"
    v-model="model"
    :name="name"
    :type="type ?? 'text'"
    :placeholder="placeholder"
    :autocomplete="autocomplete"
    :disabled="disabled"
    :required="required"
    :inputmode="inputmode"
    :aria-invalid="invalid || undefined"
    :aria-describedby="describedby"
    class="min-h-11 w-full rounded-md border bg-surface px-4 text-base text-text shadow-[var(--shadow-control)] transition-colors duration-[var(--dur-steady)] placeholder:text-text-muted hover:border-border-strong focus-visible:border-primary-500 focus-visible:ring-4 focus-visible:ring-primary-100 focus-visible:outline-none disabled:opacity-50"
    :class="invalid ? 'border-danger-700' : 'border-border'"
  />
</template>
