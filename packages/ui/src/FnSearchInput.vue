<script setup lang="ts">
const model = defineModel<string>({ default: "" });
const props = defineProps<{
  id?: string;
  placeholder?: string;
  invalid?: boolean;
  disabled?: boolean;
  describedby?: string;
  searchLabel?: string;
}>();
</script>

<template>
  <div class="relative w-full">
    <span
      class="pointer-events-none absolute top-1/2 left-4 -translate-y-1/2 text-text-muted"
      aria-hidden="true"
    >
      <svg width="18" height="18" viewBox="0 0 24 24" fill="none" aria-hidden="true">
        <circle cx="11" cy="11" r="7" stroke="currentColor" stroke-width="2" />
        <path d="M20 20l-3-3" stroke="currentColor" stroke-width="2" stroke-linecap="round" />
      </svg>
    </span>
    <input
      :id="props.id"
      v-model="model"
      type="search"
      inputmode="search"
      :placeholder="props.placeholder"
      :disabled="props.disabled"
      :aria-label="searchLabel ?? placeholder ?? 'Search'"
      :aria-invalid="invalid || undefined"
      :aria-describedby="describedby"
      class="min-h-12 w-full rounded-md border bg-surface py-0 pr-4 pl-11 text-base text-text shadow-[var(--shadow-control)] transition-colors duration-[var(--dur-steady)] placeholder:text-text-muted hover:border-border-strong focus-visible:border-primary-500 focus-visible:ring-4 focus-visible:ring-primary-100 focus-visible:outline-none disabled:opacity-50"
      :class="invalid ? 'border-danger-700' : 'border-border'"
    />
  </div>
</template>
