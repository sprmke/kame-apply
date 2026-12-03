<script setup lang="ts">
/** AI-drafted text is pencil until the user accepts it; accepted text is ink. */
withDefaults(defineProps<{ state?: "draft" | "ink"; draftLabel?: string }>(), { state: "draft" });
</script>

<template>
  <span
    class="transition-colors duration-[var(--dur-steady)] ease-[var(--ease-steady)]"
    :class="
      state === 'draft'
        ? 'text-pencil underline decoration-pencil decoration-dashed underline-offset-4'
        : 'text-text'
    "
  >
    <slot />
    <span
      v-if="state === 'draft'"
      class="ml-1.5 inline-flex align-middle rounded-[10px] bg-[color-mix(in_srgb,var(--pencil)_12%,transparent)] px-1.5 py-0.5 text-caption font-semibold text-pencil normal-case"
    >
      {{ draftLabel ?? "Draft" }}
    </span>
  </span>
</template>
