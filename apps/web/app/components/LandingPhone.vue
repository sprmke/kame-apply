<script setup lang="ts">
/** Phone shell for the landing illustrations. Content is decorative; mark the wrapper aria-hidden. */
withDefaults(defineProps<{ tilt?: string; screenClass?: string }>(), { tilt: "", screenClass: "" });
</script>

<template>
  <div
    class="relative w-[210px] rounded-[2.2rem] bg-bezel p-2 shadow-[0_40px_80px_rgba(58,26,16,0.2)] sm:w-[230px]"
    :class="tilt"
  >
    <span class="absolute top-24 -left-1 h-12 w-1 rounded-l bg-bezel" aria-hidden="true" />
    <span class="absolute top-40 -left-1 h-12 w-1 rounded-l bg-bezel" aria-hidden="true" />
    <div class="overflow-hidden rounded-[1.75rem] bg-surface" :class="screenClass">
      <div class="flex items-center justify-between px-4 pt-2 text-[10px] text-text-muted">
        <span class="font-semibold">9:41</span>
        <span class="flex items-center gap-1">
          <span class="h-1.5 w-3 rounded-sm bg-bezel/25" />
          <span class="size-1.5 rounded-full bg-bezel/25" />
          <span class="h-2 w-3 rounded-[2px] border border-text/25" />
        </span>
      </div>
      <slot />
    </div>
  </div>
</template>
