<script setup lang="ts">
/** Section heading with the Home 02 hand-drawn underline. */
withDefaults(
  defineProps<{
    title: string;
    highlight?: string;
    lede?: string;
    align?: "center" | "start";
    id?: string;
  }>(),
  { align: "center", highlight: "", lede: "", id: "" },
);
</script>

<template>
  <div :class="align === 'center' ? 'mx-auto max-w-2xl text-center' : 'max-w-xl'">
    <h2 :id="id || undefined" class="font-display text-h1 font-bold tracking-[-0.01em] text-text">
      {{ title }}
      <span v-if="highlight" class="relative inline-block text-primary-500">
        {{ highlight }}
        <LandingDoodle name="squiggle" class="absolute -bottom-1 left-0 w-full text-primary-400" />
      </span>
    </h2>
    <p v-if="lede" class="mt-4 text-sm leading-relaxed text-text-secondary sm:text-base">
      {{ lede }}
    </p>
  </div>
</template>
