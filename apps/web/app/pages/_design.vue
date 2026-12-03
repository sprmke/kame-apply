<script setup lang="ts">
import {
  FnAlert,
  FnAvatar,
  FnBadge,
  FnButton,
  FnCard,
  FnCheckbox,
  FnChip,
  FnChoiceCards,
  FnCommandBar,
  FnDialog,
  FnDivider,
  FnEmptyState,
  FnField,
  FnGradeRing,
  FnIconTile,
  FnInput,
  FnMenu,
  FnMoreOptions,
  FnPencilText,
  FnPopover,
  FnProgress,
  FnProofMark,
  FnRadio,
  FnRiskSeal,
  FnRouteLine,
  FnSearchInput,
  FnSectionCard,
  FnSegmented,
  FnSelect,
  FnSkeleton,
  FnStatCard,
  FnStepper,
  FnSummaryLine,
  FnSwitch,
  FnTable,
  FnTabs,
  FnTerm,
  FnTextarea,
  FnToaster,
  FnTooltip,
  useToast,
} from "@kame/ui";

definePageMeta({ layout: false });
const { public: cfg } = useRuntimeConfig();
if (!import.meta.dev && !cfg.enableDesign)
  throw createError({ statusCode: 404, statusMessage: "Not Found" });

const { choice, set } = useTheme();
const toast = useToast();
const dialogOpen = ref(false);
const sheetOpen = ref(false);
const cmdOpen = ref(false);
const tab = ref("one");
const sel = ref("b");
const checked = ref(true);
const text = ref("Hello");
const draftAccepted = ref(false);
const autonomy = ref("prepare");
const step = ref("resume");
const choices = [
  {
    value: "find",
    title: "Find only",
    effect: "We find and score jobs. You do the rest.",
  },
  {
    value: "prepare",
    title: "Find and prepare",
    effect: "We also draft a resume and letter for jobs you shortlist.",
    badge: "Recommended",
  },
  {
    value: "fill",
    title: "Fill forms for me",
    effect: "We fill application forms. You review and click Submit.",
  },
  {
    value: "auto",
    title: "Apply for me",
    effect: "We submit jobs that pass every check. Starts with 3 practice runs.",
    badge: "Advanced",
  },
];
const steps = [
  { key: "resume", label: "Your resume" },
  { key: "basics", label: "Check the basics" },
  { key: "answers", label: "Quick answers" },
  { key: "search", label: "Your first search" },
];

const swatches = [
  ["canvas", "bg-canvas"],
  ["surface", "bg-surface"],
  ["surface-muted", "bg-surface-muted"],
  ["border", "bg-border"],
  ["border-strong", "bg-border-strong"],
  ["text", "bg-text"],
  ["text-secondary", "bg-text-secondary"],
  ["text-muted", "bg-text-muted"],
  ["primary-400", "bg-primary-400"],
  ["primary-500", "bg-primary-500"],
  ["primary-600", "bg-primary-600"],
  ["primary-700", "bg-primary-700"],
  ["accent-400", "bg-accent-400"],
  ["accent-700", "bg-accent-700"],
  ["pencil", "bg-pencil"],
  ["success-700", "bg-success-700"],
  ["warning-700", "bg-warning-700"],
  ["danger-700", "bg-danger-700"],
  ["info-700", "bg-info-700"],
  ["tile-sky", "bg-tile-sky"],
  ["tile-violet", "bg-tile-violet"],
  ["tile-blue", "bg-tile-blue"],
  ["tile-yellow", "bg-tile-yellow"],
  ["tile-mint", "bg-tile-mint"],
];
const cols = [
  { key: "role", label: "Role" },
  { key: "count", label: "Count", align: "right" as const },
  { key: "id", label: "Id", mono: true },
];
const rows = [
  { id: "a1", role: "Owner", count: 1 },
  { id: "b2", role: "Member", count: 12 },
];
const menu = [
  { label: "Rename", onSelect: () => {} },
  { type: "separator" as const },
  { label: "Delete", tone: "danger" as const, onSelect: () => {} },
];
const commands = [
  { id: "a", label: "Go to Today", group: "Go to" },
  { id: "b", label: "Go to Jobs", group: "Go to" },
  { id: "c", label: "Switch theme", group: "Actions" },
];
const tabs = [
  { value: "one", label: "Overview" },
  { value: "two", label: "Evidence" },
  { value: "three", label: "Notes" },
];
const opts = [
  { value: "a", label: "Alpha" },
  { value: "b", label: "Bravo" },
  { value: "c", label: "Charlie" },
];
</script>

<template>
  <div class="min-h-dvh bg-canvas px-4 py-8 text-text md:px-10" data-testid="design-root">
    <div class="mx-auto flex max-w-5xl flex-col gap-12">
      <header class="flex flex-wrap items-end justify-between gap-4">
        <div>
          <BrandMark wordmark />
          <h1
            class="mt-3 text-[length:var(--text-display)] leading-tight font-bold tracking-[-0.04em]"
          >
            Saasto
          </h1>
          <p class="max-w-prose text-lg text-text-secondary">
            Living style guide: Saasto Home 02. Every component and state, in the current theme.
          </p>
        </div>
        <div class="flex gap-2">
          <FnButton
            v-for="c in ['system', 'light', 'dark'] as const"
            :key="c"
            size="sm"
            :tone="choice === c ? 'primary' : 'quiet'"
            @click="set(c)"
            >{{ c }}</FnButton
          >
        </div>
      </header>

      <section aria-labelledby="d-color" class="flex flex-col gap-3">
        <h2 id="d-color" class="text-xl font-bold">Color</h2>
        <ul class="grid grid-cols-2 gap-3 sm:grid-cols-4 md:grid-cols-6">
          <li v-for="[name, cls] in swatches" :key="name" class="flex flex-col gap-1">
            <span class="h-12 rounded-sm border border-border" :class="cls" />
            <span class="font-mono text-[0.6875rem] text-text-secondary">{{ name }}</span>
          </li>
        </ul>
      </section>

      <section aria-labelledby="d-type" class="flex flex-col gap-2">
        <h2 id="d-type" class="font-display text-xl font-semibold">Type</h2>
        <p class="font-display text-display font-bold text-text">Poppins display</p>
        <p class="font-display text-h1 font-semibold">Headings use Poppins</p>
        <p class="text-body-lg">Documents and briefs set in Nunito Sans</p>
        <p class="text-base">Nunito Sans carries the interface at 16px.</p>
        <p class="text-sm tabular-nums">Tabular numerals 0123456789 for data and logs</p>
      </section>

      <section aria-labelledby="d-buttons" class="flex flex-col gap-3">
        <h2 id="d-buttons" class="font-display text-xl font-semibold">Buttons</h2>
        <div class="flex flex-wrap items-center gap-3">
          <FnButton tone="primary">Primary</FnButton>
          <FnButton tone="secondary">Secondary</FnButton>
          <FnButton tone="soft">Soft</FnButton>
          <FnButton>Quiet</FnButton>
          <FnButton tone="ghost">Ghost</FnButton>
          <FnButton tone="link">Link</FnButton>
          <FnButton tone="danger">Danger</FnButton>
          <FnButton size="sm">Small</FnButton>
          <FnButton size="lg" tone="primary">Large</FnButton>
          <FnButton tone="primary" loading>Loading</FnButton>
          <FnButton disabled>Disabled</FnButton>
        </div>
      </section>

      <section aria-labelledby="d-display" class="flex flex-col gap-4">
        <h2 id="d-display" class="font-display text-xl font-semibold">Display</h2>
        <div class="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
          <FnStatCard label="New matches" :value="24" hue="violet">
            <template #icon><NavIcon name="ph:target" :size="24" /></template>
          </FnStatCard>
          <FnStatCard label="Needs you" :value="3" hue="yellow" trend="2 vs last week" trend-up>
            <template #icon><NavIcon name="ph:hand-pointing" :size="24" /></template>
          </FnStatCard>
        </div>
        <div class="flex flex-wrap items-center gap-3">
          <FnIconTile hue="sky" size="md"><NavIcon name="ph:briefcase" :size="24" /></FnIconTile>
          <FnIconTile hue="violet" size="md"><NavIcon name="ph:path" :size="24" /></FnIconTile>
          <FnIconTile hue="mint" size="sm"><NavIcon name="ph:check" :size="18" /></FnIconTile>
          <FnBadge tone="primary">Primary</FnBadge>
          <FnBadge tone="success">Success</FnBadge>
          <FnBadge tone="danger">Danger</FnBadge>
          <FnAvatar name="Luke Sky" />
          <div class="w-48"><FnProgress :value="62" label="Profile" show-value /></div>
        </div>
        <FnAlert tone="info" title="Info">Inline banner for quiet status.</FnAlert>
        <FnCard>
          <template #header>
            <h3 class="font-display text-h4 font-semibold">Card</h3>
          </template>
          Plain card with header and footer slots.
          <template #footer>
            <FnButton size="sm" tone="primary">Action</FnButton>
          </template>
        </FnCard>
        <FnDivider />
        <FnSegmented
          v-model="tab"
          label="View"
          :items="[
            { value: 'one', label: 'List' },
            { value: 'two', label: 'Board' },
          ]"
        />
        <FnSearchInput placeholder="Search jobs" />
        <div class="flex flex-wrap items-center gap-6">
          <FnSwitch v-model="checked" label="Notify me" />
          <FnRadio v-model="sel" label="Pick one" :options="opts" />
        </div>
      </section>

      <section aria-labelledby="d-forms" class="flex flex-col gap-4">
        <h2 id="d-forms" class="font-display text-xl font-semibold">Forms</h2>
        <div class="grid gap-4 md:grid-cols-2">
          <FnField
            v-slot="{ id, describedby, invalid }"
            label="Minimum match"
            help="Only jobs scoring at least this high are considered."
            hint="A short hint"
          >
            <FnInput
              :id="id"
              v-model="text"
              :describedby="describedby"
              :invalid="invalid"
              placeholder="Placeholder"
            />
          </FnField>
          <FnField
            v-slot="{ id, describedby, invalid }"
            label="With error"
            error="Enter a valid email"
          >
            <FnInput :id="id" model-value="nope" :describedby="describedby" :invalid="invalid" />
          </FnField>
          <FnField v-slot="{ id }" label="Disabled"
            ><FnInput :id="id" model-value="Read only" disabled
          /></FnField>
          <FnField v-slot="{ id }" label="Select"
            ><FnSelect :id="id" v-model="sel" :options="opts"
          /></FnField>
          <FnField v-slot="{ id }" label="Textarea"
            ><FnTextarea :id="id" model-value="Notes go here" :rows="3"
          /></FnField>
          <div class="flex flex-col justify-center">
            <FnCheckbox v-model="checked" label="Remember this device" />
          </div>
        </div>
      </section>

      <section aria-labelledby="d-chips" class="flex flex-col gap-3">
        <h2 id="d-chips" class="text-xl font-bold">Chips and tabs</h2>
        <div class="flex flex-wrap gap-2">
          <FnChip>Neutral</FnChip><FnChip tone="accent">Accent</FnChip
          ><FnChip tone="pencil">Pencil</FnChip
          ><FnChip removable remove-label="Remove Manila">Manila</FnChip>
        </div>
        <FnTabs v-model="tab" :items="tabs" label="Example tabs">
          <template #one><p class="text-sm text-text-secondary">Overview content</p></template>
          <template #two><p class="text-sm text-text-secondary">Evidence content</p></template>
          <template #three><p class="text-sm text-text-secondary">Notes content</p></template>
        </FnTabs>
      </section>

      <section aria-labelledby="d-overlays" class="flex flex-col gap-3">
        <h2 id="d-overlays" class="text-xl font-bold">Overlays</h2>
        <div class="flex flex-wrap gap-3">
          <FnButton @click="dialogOpen = true">Dialog</FnButton>
          <FnButton @click="sheetOpen = true">Sheet</FnButton>
          <FnButton @click="cmdOpen = true">Command bar</FnButton>
          <FnButton
            @click="
              toast.push({ title: 'Saved', description: 'Your change is live', tone: 'success' })
            "
            >Toast</FnButton
          >
          <FnTooltip text="A short tooltip"><FnButton>Tooltip</FnButton></FnTooltip>
          <FnPopover
            ><template #trigger><FnButton>Popover</FnButton></template
            >Popover content with a sentence in it.</FnPopover
          >
          <FnMenu :items="menu"><FnButton>Menu</FnButton></FnMenu>
        </div>
        <FnDialog
          v-model:open="dialogOpen"
          title="Dialog title"
          description="A dialog explains one decision."
          close-label="Close"
        >
          <p class="text-sm">Body text.</p>
          <template #footer
            ><FnButton @click="dialogOpen = false">Cancel</FnButton
            ><FnButton tone="primary" @click="dialogOpen = false">Confirm</FnButton></template
          >
        </FnDialog>
        <FnDialog
          v-model:open="sheetOpen"
          title="Large dialog"
          description="Same modal pattern for longer content."
          size="lg"
          close-label="Close"
        >
          <p class="text-sm">Dialog body.</p>
        </FnDialog>
        <FnCommandBar
          v-model:open="cmdOpen"
          :items="commands"
          title="Command bar"
          placeholder="Go to or do something"
          empty="No matches"
        />
      </section>

      <section aria-labelledby="d-data" class="flex flex-col gap-3">
        <h2 id="d-data" class="text-xl font-bold">Table and loading</h2>
        <FnTable :columns="cols" :rows="rows" row-key="id" caption="Example table" />
        <FnTable
          :columns="cols"
          :rows="[]"
          row-key="id"
          caption="Empty table"
          empty="Nothing here yet"
        />
        <FnSkeleton :lines="3" />
      </section>

      <section aria-labelledby="d-signature" class="flex flex-col gap-5">
        <h2 id="d-signature" class="text-xl font-bold">Signature components</h2>
        <p class="max-w-prose font-serif text-lg leading-relaxed">
          Led the migration of
          <FnProofMark
            :index="1"
            source="Career Profile, Acme 2022"
            quote="Moved 40 services to Kubernetes"
            >forty services</FnProofMark
          >
          and
          <FnPencilText :state="draftAccepted ? 'ink' : 'draft'"
            >cut deploy time by half</FnPencilText
          >.
          <FnButton size="sm" class="ml-2 align-middle" @click="draftAccepted = !draftAccepted">{{
            draftAccepted ? "Revert" : "Accept"
          }}</FnButton>
        </p>
        <FnRouteLine
          :steps="['Found', 'Shortlisted', 'Tailored', 'Applied', 'Responded']"
          :active="2"
          label="Application progress"
        />
        <div class="flex flex-wrap items-center gap-4">
          <FnRiskSeal level="clear" label="Clear" /><FnRiskSeal
            level="caution"
            label="Caution"
          /><FnRiskSeal level="danger" label="Danger" />
          <FnGradeRing grade="A-" from="C" simulation-label="Simulation" />
        </div>
        <FnSegmented
          v-model="tab"
          label="Search identity"
          :items="[
            { value: 'one', label: 'Platform engineer' },
            { value: 'two', label: 'Data roles' },
            { value: 'three', label: 'Remote only' },
          ]"
        />
      </section>
      <section aria-labelledby="d-clarity" class="flex flex-col gap-5">
        <h2 id="d-clarity" class="text-xl font-bold">Clarity blocks</h2>
        <FnStepper v-model="step" :steps="steps" label="Setup steps" clickable class="min-w-0" />
        <FnSectionCard
          title="How much we do"
          intro="How far we go on each match before we stop for you."
          :summary="'We find and score jobs, then draft a resume for the ones you shortlist. Nothing is sent.'"
        >
          <FnChoiceCards v-model="autonomy" :options="choices" label="How much we do" />
          <template #more>
            <FnSummaryLine text="Practice runs: 2 of 3 left. Nothing is sent during practice." />
          </template>
        </FnSectionCard>
        <FnSectionCard
          title="When we search"
          intro="We check every four hours, then rest overnight."
        >
          <p class="text-sm text-text-secondary">
            Read
            <FnTerm term="minimum match" definition="Only jobs scoring at least this high." />
            before you change it.
          </p>
          <FnSummaryLine text="Checks 14 sources every 4 hours, 7 am to 10 pm Manila time." />
          <template #more>
            <FnMoreOptions label="Advanced schedule">
              <p class="text-sm text-text-secondary">Quiet hours, daily limit, and timezone.</p>
            </FnMoreOptions>
          </template>
        </FnSectionCard>
        <div class="grid gap-3 md:grid-cols-2">
          <FnEmptyState title="No searches yet" body="Start with the role you want.">
            <FnButton tone="primary" size="sm">New search</FnButton>
          </FnEmptyState>
          <FnEmptyState
            title="Source paused by us"
            body="We stopped checking after errors."
            tone="danger"
          >
            <FnButton size="sm">Check again</FnButton>
          </FnEmptyState>
        </div>
      </section>

      <section aria-labelledby="d-setup" class="flex flex-col gap-4">
        <h2 id="d-setup" class="text-xl font-bold">Setup review</h2>

        <div
          class="flex flex-wrap items-center gap-2 rounded-lg border border-primary-100 bg-primary-50 px-3 py-2 text-sm text-text-secondary"
        >
          <span class="min-w-0 flex-1">
            Filled from your resume. Check it, then use Strengthen your profile to improve it.
          </span>
          <FnButton tone="ghost" size="sm">Got it</FnButton>
        </div>

        <div class="flex flex-col gap-3 rounded-xl border border-border bg-surface p-4">
          <div class="flex flex-wrap items-center gap-2">
            <label class="flex min-h-11 items-center gap-2">
              <input
                type="checkbox"
                checked
                class="size-5 rounded border-border-strong text-primary-600"
              />
              <span class="text-sm font-semibold text-text">Skill</span>
            </label>
            <FnChip>From your resume</FnChip>
            <FnChip tone="neutral">Already there</FnChip>
          </div>
          <FnPencilText class="text-sm" draft-label="">Zendesk · 6 yrs</FnPencilText>
          <details class="text-xs text-text-secondary">
            <summary class="cursor-pointer">Where this came from</summary>
            <p class="mt-1 border-l-2 border-border pl-2 italic">
              "2020 - 2025 Support Lead at Acme"
            </p>
          </details>

          <div class="flex flex-wrap items-center gap-2 border-t border-border pt-3">
            <label class="flex min-h-11 items-center gap-2">
              <input
                type="checkbox"
                checked
                class="size-5 rounded border-border-strong text-primary-600"
              />
              <span class="text-sm font-semibold text-text">Work authorization (PH)</span>
            </label>
            <FnChip tone="accent">Only you can answer this</FnChip>
          </div>
          <FnInput
            placeholder="Job forms ask this. We never guess it."
            aria-label="Work authorization"
          />

          <div class="flex flex-wrap gap-2 border-t border-border pt-3">
            <FnChip>From your resume</FnChip>
            <FnChip>You said</FnChip>
            <FnChip>Suggested</FnChip>
            <FnChip>Recommended</FnChip>
          </div>
        </div>

        <div class="flex flex-col gap-2 rounded-xl border border-border bg-surface p-4">
          <div class="flex flex-wrap items-center gap-2">
            <label class="flex min-h-11 items-center gap-2">
              <input
                type="checkbox"
                checked
                class="size-5 rounded border-border-strong text-primary-600"
              />
              <span class="text-sm font-semibold text-text">
                Frontend engineer, Manila or remote
              </span>
            </label>
            <FnChip tone="accent">Edited</FnChip>
            <FnButton tone="ghost" size="sm" class="ml-auto">Edit</FnButton>
          </div>
          <p class="text-sm text-text-secondary">
            Frontend engineer, UI engineer · React, TypeScript · Manila · remote
          </p>
        </div>
      </section>
    </div>
    <FnToaster />
  </div>
</template>
