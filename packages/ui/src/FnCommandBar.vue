<script setup lang="ts">
import {
  DialogContent,
  DialogDescription,
  DialogOverlay,
  DialogPortal,
  DialogRoot,
  DialogTitle,
  ListboxContent,
  ListboxFilter,
  ListboxGroup,
  ListboxGroupLabel,
  ListboxItem,
  ListboxRoot,
} from "reka-ui";
import { computed, ref, watch } from "vue";

export type CommandItem = { id: string; label: string; group?: string; hint?: string };

const open = defineModel<boolean>("open", { default: false });
const props = defineProps<{
  items: CommandItem[];
  title: string;
  placeholder: string;
  empty: string;
}>();
const emit = defineEmits<{ select: [id: string] }>();

const query = ref("");
watch(open, (o) => o && (query.value = ""));

const groups = computed(() => {
  const q = query.value.trim().toLowerCase();
  const hits = props.items.filter((i) => !q || i.label.toLowerCase().includes(q));
  const map = new Map<string, CommandItem[]>();
  for (const h of hits) map.set(h.group ?? "", [...(map.get(h.group ?? "") ?? []), h]);
  return [...map.entries()];
});

function choose(id: string) {
  open.value = false;
  emit("select", id);
}
</script>

<template>
  <DialogRoot v-model:open="open">
    <DialogPortal>
      <DialogOverlay class="fixed inset-0 z-40 bg-black/50" />
      <DialogContent
        class="fixed inset-x-4 top-[12vh] z-50 max-h-[75dvh] overflow-hidden rounded-xl border border-border bg-surface shadow-[var(--shadow-float)] focus:outline-none md:inset-x-auto md:left-1/2 md:w-[calc(100vw-32px)] md:max-w-lg md:-translate-x-1/2"
      >
        <DialogTitle class="sr-only">{{ title }}</DialogTitle>
        <DialogDescription class="sr-only">{{ placeholder }}</DialogDescription>
        <ListboxRoot @update:model-value="(v) => v && choose(String((v as CommandItem).id))">
          <ListboxFilter
            v-model="query"
            :placeholder="placeholder"
            :aria-label="placeholder"
            class="min-h-12 w-full border-b border-border bg-transparent px-4 text-base text-text placeholder:text-text-muted focus:outline-none"
          />
          <ListboxContent class="max-h-[50vh] overflow-y-auto p-1">
            <p v-if="!groups.length" class="px-3 py-6 text-center text-sm text-text-secondary">
              {{ empty }}
            </p>
            <ListboxGroup v-for="[g, rows] in groups" :key="g">
              <ListboxGroupLabel
                v-if="g"
                class="px-3 pt-2 pb-1 text-xs font-semibold tracking-wide text-text-muted uppercase"
              >
                {{ g }}
              </ListboxGroupLabel>
              <ListboxItem
                v-for="r in rows"
                :key="r.id"
                :value="r"
                class="flex min-h-11 cursor-pointer items-center justify-between gap-3 rounded-md px-3 text-sm text-text data-[highlighted]:bg-surface-muted"
              >
                <span>{{ r.label }}</span>
                <span v-if="r.hint" class="font-mono text-xs text-text-secondary tabular-nums">{{
                  r.hint
                }}</span>
              </ListboxItem>
            </ListboxGroup>
          </ListboxContent>
        </ListboxRoot>
      </DialogContent>
    </DialogPortal>
  </DialogRoot>
</template>
