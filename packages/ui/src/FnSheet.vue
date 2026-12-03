<script setup lang="ts">
import {
  DialogClose,
  DialogContent,
  DialogDescription,
  DialogOverlay,
  DialogPortal,
  DialogRoot,
  DialogTitle,
} from "reka-ui";
import { computed } from "vue";
import { tv, type VariantProps } from "tailwind-variants";

const sheet = tv({
  base: "fixed z-50 flex flex-col gap-4 border border-border bg-surface p-5 shadow-[var(--shadow-float)] focus:outline-none",
  variants: {
    side: {
      bottom:
        "inset-x-0 bottom-0 max-h-[90dvh] rounded-t-2xl data-[state=open]:animate-in md:inset-x-auto md:right-4 md:bottom-4 md:max-w-lg md:rounded-2xl",
      right:
        "inset-y-0 right-0 h-full w-full max-w-md rounded-none border-l data-[state=open]:animate-in sm:max-w-lg",
    },
  },
  defaultVariants: { side: "bottom" },
});

const open = defineModel<boolean>("open", { default: false });
const props = withDefaults(
  defineProps<{
    title: string;
    description?: string;
    closeLabel?: string;
    side?: VariantProps<typeof sheet>["side"];
  }>(),
  { closeLabel: "Close", side: "bottom" },
);

const contentClass = computed(() => sheet({ side: props.side }));
</script>

<template>
  <DialogRoot v-model:open="open">
    <DialogPortal>
      <DialogOverlay class="fixed inset-0 z-40 bg-black/40" />
      <DialogContent :class="contentClass">
        <div class="flex items-start justify-between gap-3">
          <div class="min-w-0">
            <DialogTitle class="font-display text-h3 font-semibold text-text">{{
              title
            }}</DialogTitle>
            <DialogDescription v-if="description" class="mt-1 text-sm text-text-secondary">
              {{ description }}
            </DialogDescription>
          </div>
          <DialogClose
            class="grid size-11 place-items-center rounded-md text-text-secondary hover:bg-surface-muted hover:text-text"
            :aria-label="closeLabel"
          >
            ✕
          </DialogClose>
        </div>
        <div class="min-h-0 flex-1 overflow-y-auto">
          <slot />
        </div>
        <footer v-if="$slots.footer" class="flex flex-wrap gap-2 border-t border-border pt-4">
          <slot name="footer" />
        </footer>
      </DialogContent>
    </DialogPortal>
  </DialogRoot>
</template>
