<script setup lang="ts">
/** Progress as a path: completed waypoints tinted, the active one in primary, future muted. */
const props = defineProps<{ steps: string[]; active: number; label: string }>();
const stateOf = (i: number) => (i < props.active ? "done" : i === props.active ? "active" : "todo");
</script>

<template>
  <ol class="flex flex-col gap-4 md:flex-row md:items-start md:gap-0" :aria-label="label">
    <li
      v-for="(s, i) in steps"
      :key="s"
      class="flex min-w-0 flex-1 items-start gap-3 md:flex-col md:items-center md:gap-2 md:last:flex-none"
      :aria-current="stateOf(i) === 'active' ? 'step' : undefined"
    >
      <span
        class="grid size-10 shrink-0 place-items-center rounded-[12px] text-sm font-bold shadow-[var(--shadow-tile)]"
        :class="{
          'bg-surface text-success-700 ring-1 ring-inset ring-success-500/35':
            stateOf(i) === 'done',
          'bg-primary-100 text-primary-700': stateOf(i) === 'active',
          'bg-surface-muted text-text-muted': stateOf(i) === 'todo',
        }"
        aria-hidden="true"
      >
        <span v-if="stateOf(i) === 'done'">✓</span>
        <span v-else class="tabular-nums">{{ i + 1 }}</span>
      </span>
      <div class="flex min-w-0 flex-1 flex-col gap-2 md:items-center md:text-center">
        <span
          class="text-sm"
          :class="stateOf(i) === 'todo' ? 'text-text-secondary' : 'font-semibold text-text'"
        >
          {{ s }}
          <span class="sr-only">{{ stateOf(i) }}</span>
        </span>
        <span
          v-if="i < steps.length - 1"
          class="h-6 w-0.5 shrink-0 rounded-full md:hidden"
          :class="i < active ? 'bg-success-700' : 'bg-border'"
          aria-hidden="true"
        />
      </div>
      <span
        v-if="i < steps.length - 1"
        class="mx-2 mb-5 hidden h-0.5 min-w-4 flex-1 border-t-2 md:inline"
        :class="i < active ? 'border-success-700' : 'border-dotted border-border'"
        aria-hidden="true"
      />
    </li>
  </ol>
</template>
