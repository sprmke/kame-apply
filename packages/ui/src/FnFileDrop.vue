<script setup lang="ts">
import { computed, ref } from "vue";

const props = withDefaults(
  defineProps<{
    label: string;
    accept?: string;
    disabled?: boolean;
    hint?: string;
  }>(),
  { accept: ".pdf,.doc,.docx", disabled: false },
);

const emit = defineEmits<{ select: [file: File] }>();
const dragging = ref(false);
const inputRef = ref<HTMLInputElement | null>(null);

const zoneClass = computed(() =>
  [
    "flex min-h-32 cursor-pointer flex-col items-center justify-center gap-2 rounded-xl border border-dashed px-4 py-6 text-center transition-colors",
    dragging.value
      ? "border-primary-500 bg-primary-50"
      : "border-border bg-surface hover:border-border-strong hover:bg-surface-muted",
    props.disabled ? "pointer-events-none opacity-50" : "",
  ].join(" "),
);

function openPicker() {
  if (!props.disabled) inputRef.value?.click();
}

function onFiles(files: FileList | null) {
  const file = files?.[0];
  if (file) emit("select", file);
}

function onDrop(event: DragEvent) {
  event.preventDefault();
  dragging.value = false;
  onFiles(event.dataTransfer?.files ?? null);
}
</script>

<template>
  <div>
    <input
      ref="inputRef"
      type="file"
      class="sr-only"
      :accept="accept"
      :disabled="disabled"
      :aria-label="label"
      @change="onFiles(($event.target as HTMLInputElement).files)"
    />
    <div
      :class="zoneClass"
      role="button"
      tabindex="0"
      :aria-disabled="disabled || undefined"
      @click="openPicker"
      @keydown.enter.prevent="openPicker"
      @keydown.space.prevent="openPicker"
      @dragenter.prevent="dragging = true"
      @dragover.prevent="dragging = true"
      @dragleave.prevent="dragging = false"
      @drop="onDrop"
    >
      <slot>
        <p class="font-display text-h4 font-semibold text-text">{{ label }}</p>
        <p v-if="hint" class="text-sm text-text-muted">{{ hint }}</p>
      </slot>
    </div>
  </div>
</template>
