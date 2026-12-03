<script setup lang="ts">
const model = defineModel<string | null | undefined>({ default: "" });
defineProps<{
  invalid?: boolean;
  id?: string;
  rows?: number;
  placeholder?: string;
  describedby?: string;
  disabled?: boolean;
}>();
</script>

<template>
  <textarea
    :id="id"
    v-model="model"
    :rows="rows ?? 4"
    :placeholder="placeholder"
    :disabled="disabled"
    :aria-invalid="invalid || undefined"
    :aria-describedby="describedby"
    class="min-h-24 w-full rounded-md border bg-surface px-4 py-3 text-base text-text shadow-[var(--shadow-control)] transition-colors duration-[var(--dur-steady)] placeholder:text-text-muted hover:border-border-strong focus-visible:border-primary-500 focus-visible:ring-4 focus-visible:ring-primary-100 focus-visible:outline-none disabled:opacity-50"
    :class="invalid ? 'border-danger-700' : 'border-border'"
  />
</template>
