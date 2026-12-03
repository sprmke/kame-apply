<script setup lang="ts">
import { FnButton, FnIconTile } from "@kame/ui";
import Landing3DTile from "~/components/Landing3DTile.vue";
import LandingDoodle from "~/components/LandingDoodle.vue";
import LandingIllustration from "~/components/LandingIllustration.vue";
import LandingPhone from "~/components/LandingPhone.vue";
import LandingSectionHeading from "~/components/LandingSectionHeading.vue";

const { t } = useI18n();

const facts = [
  { title: "Free to run", body: "Core flows use free tiers or self-hosted tools." },
  { title: "You click Submit", body: "Every irreversible step stays with you." },
  { title: "Risk labeled", body: "Clear, Caution, and High risk come with reasons." },
];

const copy = {
  features: {
    title: "Some excellent features",
    highlight: "for you",
    lede: "Everything that turns a list of postings into an application you actually chose to send.",
  },
  reader: {
    title: "Every match,",
    highlight: "explained",
    lede: "No black box. You see the score, the reasons, the gaps, and the risk before you spend a minute on the application.",
  },
  flow: {
    title: "From search to",
    highlight: "submit",
    lede: "A search runs on your schedule. kame brings back the matches, drafts what you ask for, and stops before anything irreversible.",
  },
  sources: {
    title: "Where we",
    highlight: "look",
    lede: "Official company boards and public feeds come first. Every source is rate limited and linked back to the original posting.",
  },
  promises: {
    title: "Promises we",
    highlight: "keep",
    lede: "The product earns trust by what it refuses to do, not only by what it automates.",
  },
  faq: { title: "Questions,", highlight: "answered" },
};

const features = [
  {
    title: "Scored matches",
    body: "Every posting gets a fit score and the reasons behind it, so you know what to read first.",
    icon: "ph:target",
    tone: "bg-feature-teal",
    shadow: "shadow-[var(--shadow-teal)]",
  },
  {
    title: "Tailored drafts",
    body: "Resumes and answers are built from facts in your profile, with a proof link on every claim.",
    icon: "ph:file-text",
    tone: "bg-feature-violet",
    shadow: "shadow-[var(--shadow-violet)]",
  },
  {
    title: "Apply with help",
    body: "Forms fill from your profile. Logins, CAPTCHAs, and sensitive fields pause for you.",
    icon: "ph:browser",
    tone: "bg-primary-500",
    shadow: "shadow-[var(--shadow-coral)]",
  },
];

const showcase = [
  {
    title: "Why this match",
    body: "Reasons come from the posting, not a black box.",
    icon: "ph:target",
    hue: "violet" as const,
  },
  {
    title: "A fit check",
    body: "Every requirement is met, missing, or unproven.",
    icon: "ph:list-checks",
    hue: "sky" as const,
  },
  {
    title: "Risk with reasons",
    body: "Clear, Caution, or High risk, with the lines that triggered it.",
    icon: "ph:shield-check",
    hue: "yellow" as const,
  },
  {
    title: "One next action",
    body: "Tailor, shortlist, or skip. The decision stays small.",
    icon: "ph:arrow-right",
    hue: "mint" as const,
  },
];

const flow = [
  {
    title: "Scheduled discovery",
    body: "Official feeds and polite adapters first. A block turns the source off.",
    icon: "ph:clock",
    hue: "sky" as const,
  },
  {
    title: "Tailored drafts",
    body: "The resume and letter change for the posting, not the facts.",
    icon: "ph:file-text",
    hue: "violet" as const,
  },
  {
    title: "Apply assist",
    body: "The runner and extension fill forms in a browser you can watch.",
    icon: "ph:browser",
    hue: "amber" as const,
  },
  {
    title: "You submit",
    body: "Nothing is sent without your click. LinkedIn, Indeed, and JobStreet never auto-submit.",
    icon: "ph:cursor-click",
    hue: "mint" as const,
  },
];

const sources = [
  "Greenhouse",
  "Lever",
  "Ashby",
  "Workable",
  "SmartRecruiters",
  "Recruitee",
  "Personio",
  "RemoteOK",
  "Himalayas",
  "Jobicy",
  "Arbeitnow",
  "Adzuna",
];

const promises = [
  {
    title: "Truthful drafts",
    body: "Generated lines use only facts from your career profile, with proof links. Gaps stay visible.",
    icon: "ph:seal-check",
    hue: "mint" as const,
  },
  {
    title: "No evasion",
    body: "We do not bypass CAPTCHAs, logins, or site blocks. A challenge waits for you.",
    icon: "ph:shield-check",
    hue: "sky" as const,
  },
  {
    title: "You submit",
    body: "Autofill stops before Send unless your track policy allows it. LinkedIn, Indeed, and JobStreet never auto-submit.",
    icon: "ph:cursor-click",
    hue: "yellow" as const,
  },
  {
    title: "Risk labeled",
    body: "Clear, Caution, and High risk show reasons. Only sensitive data hard-stops.",
    icon: "ph:warning-circle",
    hue: "violet" as const,
  },
];

const faq = [
  {
    q: "Is kame apply free to run?",
    a: "Core flows run on free tiers or self-hosted software where we can.",
  },
  {
    q: "Do you store my site passwords?",
    a: "No. Logins happen in your browser when a run hits a login wall.",
  },
  {
    q: "Can AI submit applications for me?",
    a: "No by default. You review drafts and click Submit on the employer site.",
  },
  {
    q: "What data do you need to start?",
    a: "An account, a resume or profile, and at least one search (track).",
  },
];
</script>

<template>
  <div class="flex flex-col bg-surface">
    <!-- Hero -->
    <section
      class="wash-hero relative -mt-20 overflow-hidden bg-canvas pt-36 pb-44 sm:pt-40 lg:-mt-[88px] lg:pt-44"
    >
      <div class="dots absolute inset-0 opacity-25" aria-hidden="true" />

      <div class="pointer-events-none absolute inset-0 hidden md:block" aria-hidden="true">
        <LandingDoodle name="star" class="absolute top-8 left-[6%] size-8 text-accent-400/90" />
        <LandingDoodle name="arrow" class="absolute top-20 right-[7%] size-24 text-primary-300" />
        <LandingDoodle
          name="triangle"
          class="absolute bottom-28 left-[12%] size-6 text-tile-mint"
        />
        <LandingDoodle
          name="twinkle"
          class="absolute right-[13%] bottom-24 size-7 text-primary-200"
        />
      </div>

      <div class="relative mx-auto w-full max-w-7xl px-4 sm:px-6">
        <div class="relative mx-auto max-w-3xl text-center">
          <h1 class="font-display text-hero font-bold text-text">
            Job search that stays
            <span class="relative inline-block text-primary-500">
              honest
              <LandingDoodle
                name="squiggle"
                class="absolute -bottom-1 left-0 w-full text-primary-400"
              />
            </span>
          </h1>
          <p class="mx-auto mt-6 max-w-xl text-base leading-relaxed text-text-secondary sm:text-lg">
            kame finds roles on your schedule, scores fit, flags risk, and helps you apply faster.
            You keep control of submit, logins, and sensitive answers.
          </p>
          <div class="mt-10 flex justify-center">
            <FnButton tone="primary" size="lg" shape="pill" as-child class="w-full sm:w-auto">
              <NuxtLink to="/register">Get started</NuxtLink>
            </FnButton>
          </div>
          <p class="mt-5 text-xs font-semibold text-text-muted">
            No card. Free to run. You click Submit.
          </p>
        </div>

        <!-- Left phone -->
        <div
          class="pointer-events-none absolute top-20 left-0 hidden -rotate-6 min-[1360px]:block"
          aria-hidden="true"
        >
          <LandingPhone screen-class="min-h-[520px]">
            <div class="flex min-h-[520px] flex-col p-4">
              <p class="text-[10px] font-semibold text-text-muted">Today</p>
              <p class="font-display text-base font-semibold text-text">Good morning, Mika</p>
              <div class="mt-3 grid grid-cols-2 gap-2">
                <div class="rounded-lg bg-primary-50 p-2">
                  <p class="text-[9px] text-text-muted">New matches</p>
                  <p class="font-display text-lg font-semibold text-text">24</p>
                </div>
                <div
                  class="rounded-lg bg-[color-mix(in_srgb,var(--tile-mint)_18%,var(--surface))] p-2"
                >
                  <p class="text-[9px] text-text-muted">Interviews</p>
                  <p class="font-display text-lg font-semibold text-text">3</p>
                </div>
              </div>
              <div class="mt-3 rounded-lg border border-border p-2.5">
                <p class="text-[9px] font-semibold text-primary-700">Next step</p>
                <p class="mt-0.5 text-[11px] font-semibold text-text">Review 6 new matches</p>
                <p class="mt-0.5 text-[9px] text-text-secondary">Customer support lead, remote</p>
                <div
                  class="mt-2 rounded-full bg-primary-500 py-1 text-center text-[9px] font-semibold text-on-brand"
                >
                  Open matches
                </div>
              </div>
              <div class="mt-2 flex items-center gap-2 rounded-lg border border-border p-2">
                <span class="grid size-6 place-items-center rounded-md bg-tile-sky/20 text-tile-sky"
                  ><NavIcon name="ph:briefcase" :size="12"
                /></span>
                <span class="text-[9px] text-text-secondary">Senior support specialist</span>
              </div>
              <div class="mt-2 flex items-center gap-2 rounded-lg border border-border p-2">
                <span class="font-display text-xs font-semibold text-text">87</span>
                <span class="text-[9px] text-text-secondary">Customer success lead</span>
              </div>
              <div class="mt-auto rounded-lg bg-canvas p-2.5">
                <p class="text-[9px] font-semibold text-text-muted">This week</p>
                <div class="mt-2 flex h-10 items-end gap-1">
                  <span class="h-3 flex-1 rounded-sm bg-primary-200" />
                  <span class="h-6 flex-1 rounded-sm bg-primary-300" />
                  <span class="h-4 flex-1 rounded-sm bg-primary-200" />
                  <span class="h-9 flex-1 rounded-sm bg-primary-500" />
                  <span class="h-5 flex-1 rounded-sm bg-primary-300" />
                  <span class="h-7 flex-1 rounded-sm bg-primary-400" />
                </div>
              </div>
            </div>
          </LandingPhone>
        </div>

        <!-- Right phone -->
        <div
          class="pointer-events-none absolute top-12 right-0 hidden rotate-6 min-[1360px]:block"
          aria-hidden="true"
        >
          <div class="relative">
            <div
              class="absolute top-28 -left-16 z-10 w-36 -rotate-3 rounded-xl border border-border bg-surface p-3 shadow-[var(--shadow-float)]"
            >
              <p class="text-[9px] font-semibold text-text-muted">Draft ready</p>
              <p class="mt-0.5 text-[11px] font-semibold text-text">Resume tailored</p>
              <p class="mt-1 text-[9px] text-pencil underline decoration-pencil decoration-dashed">
                Led the support redesign
              </p>
              <span
                class="mt-1 inline-flex rounded-full bg-[color-mix(in_srgb,var(--pencil)_12%,transparent)] px-1.5 py-0.5 text-[8px] font-semibold text-pencil"
                >Draft</span
              >
            </div>
            <LandingPhone screen-class="min-h-[540px]">
              <div class="flex min-h-[540px] flex-col p-4">
                <p class="text-[10px] font-semibold text-text-muted">Searches</p>
                <p class="font-display text-base font-semibold text-text">Customer support</p>
                <div class="mt-3 rounded-xl bg-feature-violet p-3 text-white">
                  <p class="text-[9px] opacity-80">This week</p>
                  <p class="mt-0.5 text-[11px] font-semibold">Remote · Full time</p>
                  <p class="mt-2 text-[9px] opacity-80">18 matches · 4 shortlisted</p>
                </div>
                <div class="mt-2 rounded-xl bg-feature-teal p-3 text-white">
                  <p class="text-[9px] opacity-80">Tomorrow</p>
                  <p class="mt-0.5 text-[11px] font-semibold">Run on schedule</p>
                </div>
                <div class="mt-3 space-y-2">
                  <div class="flex items-center gap-2 rounded-lg border border-border p-2">
                    <span class="font-display text-xs font-semibold text-text">92</span>
                    <span class="text-[9px] text-text-secondary">Product designer</span>
                  </div>
                  <div class="flex items-center gap-2 rounded-lg border border-border p-2">
                    <span class="font-display text-xs font-semibold text-text">87</span>
                    <span class="text-[9px] text-text-secondary">Support lead</span>
                  </div>
                  <div class="flex items-center gap-2 rounded-lg border border-border p-2">
                    <span class="font-display text-xs font-semibold text-text">81</span>
                    <span class="text-[9px] text-text-secondary">Operations manager</span>
                  </div>
                </div>
                <div class="mt-auto rounded-lg bg-canvas p-2.5">
                  <p class="text-[9px] font-semibold text-text-muted">Next run</p>
                  <p class="mt-0.5 text-[10px] text-text-secondary">Tomorrow, 08:00</p>
                </div>
              </div>
            </LandingPhone>
            <span
              class="absolute right-2 bottom-8 grid size-9 place-items-center rounded-full bg-accent-400 text-text shadow-[var(--shadow-card)]"
            >
              <NavIcon name="ph:bell-ringing" :size="16" />
            </span>
          </div>
        </div>
      </div>
    </section>

    <!-- Facts band, curved over the hero -->
    <section
      class="relative z-10 -mt-20 rounded-t-[2.5rem] bg-surface pt-20 pb-16"
      :aria-label="'What you can expect'"
    >
      <div class="relative mx-auto max-w-6xl px-4 sm:px-6">
        <LandingIllustration
          name="trophy"
          class="absolute top-0 left-0 hidden w-24 -rotate-6 md:block"
          aria-hidden="true"
        />
        <LandingIllustration
          name="heart"
          class="absolute right-0 bottom-0 hidden w-20 rotate-6 md:block"
          aria-hidden="true"
        />
        <dl class="mx-auto grid max-w-4xl gap-10 text-center sm:grid-cols-3">
          <div v-for="fact in facts" :key="fact.title">
            <dt class="font-display text-2xl font-semibold text-text sm:text-3xl">
              {{ fact.title }}
            </dt>
            <dd class="mx-auto mt-2 max-w-xs text-sm leading-6 text-text-secondary">
              {{ fact.body }}
            </dd>
          </div>
        </dl>
      </div>
    </section>

    <!-- Features -->
    <section
      id="features"
      class="relative overflow-hidden bg-surface px-4 py-28 sm:px-6 lg:py-40"
      aria-labelledby="features-title"
    >
      <div
        class="pointer-events-none absolute -top-20 right-0 size-72 rounded-full bg-primary-50"
        aria-hidden="true"
      />
      <div
        class="pointer-events-none absolute -bottom-10 -left-24 size-64 rounded-full bg-tile-mint/10"
        aria-hidden="true"
      />
      <div class="mx-auto max-w-6xl">
        <div class="relative">
          <LandingSectionHeading
            id="features-title"
            :title="copy.features.title"
            :highlight="copy.features.highlight"
            :lede="copy.features.lede"
          />
          <span
            class="absolute top-0 right-2 hidden size-14 place-items-center rounded-2xl bg-primary-100 text-primary-700 sm:grid"
            aria-hidden="true"
          >
            <NavIcon name="ph:rocket-launch" :size="26" />
          </span>
        </div>

        <ul class="mt-16 grid gap-6 md:grid-cols-3">
          <li
            v-for="feat in features"
            :key="feat.title"
            class="relative overflow-hidden rounded-[1.75rem] p-8 text-white"
            :class="[feat.tone, feat.shadow]"
          >
            <span
              class="pointer-events-none absolute -right-8 -bottom-10 size-32 rounded-full bg-white/10"
            />
            <span class="grid size-12 place-items-center rounded-2xl bg-white/15">
              <NavIcon :name="feat.icon" :size="24" />
            </span>
            <h3 class="mt-6 font-display text-xl font-semibold text-white">{{ feat.title }}</h3>
            <p class="mt-2 text-sm leading-6 text-white">{{ feat.body }}</p>
          </li>
        </ul>
      </div>
    </section>

    <!-- Showcase: reader -->
    <section
      id="how"
      class="relative overflow-hidden bg-surface px-4 py-28 sm:px-6 lg:py-40"
      aria-labelledby="reader-title"
    >
      <div class="mx-auto grid max-w-6xl gap-16 lg:grid-cols-[1.05fr_1fr] lg:items-center">
        <div class="relative flex justify-center lg:justify-start">
          <LandingDoodle name="twinkle" class="absolute top-4 left-0 size-8 text-accent-400" />
          <LandingIllustration
            name="target"
            class="absolute -right-8 top-6 hidden w-36 rotate-6 lg:block"
            aria-hidden="true"
          />
          <LandingPhone tilt="-rotate-3">
            <div class="p-4">
              <p class="text-[9px] font-semibold text-text-muted">Match</p>
              <p class="mt-1 font-display text-base font-semibold text-text">
                Senior Product Designer
              </p>
              <p class="mt-0.5 text-[10px] text-text-secondary">Northwind · Remote</p>
              <div class="mt-3 flex items-center gap-2">
                <span
                  class="grid size-10 place-items-center rounded-full bg-primary-50 font-display text-sm font-semibold text-primary-700"
                  >92</span
                >
                <span
                  class="rounded-full bg-[color-mix(in_srgb,var(--success-700)_12%,transparent)] px-2 py-1 text-[9px] font-semibold text-success-700"
                  >Strong fit</span
                >
              </div>
              <p class="mt-3 text-[9px] font-semibold text-text-muted">Why this match</p>
              <ul class="mt-1 space-y-1 text-[9px] text-text-secondary">
                <li class="flex gap-1">
                  <span class="text-success-700">✓</span> 6 years in B2B SaaS
                </li>
                <li class="flex gap-1">
                  <span class="text-success-700">✓</span> Design systems evidence
                </li>
                <li class="flex gap-1">
                  <span class="text-success-700">✓</span> Remote in your timezone
                </li>
              </ul>
              <div class="mt-3 rounded-lg border border-border p-2">
                <p class="text-[9px] font-semibold text-text-muted">Fit check</p>
                <div class="mt-1 flex gap-1 text-[8px]">
                  <span class="rounded bg-success-700/10 px-1.5 py-0.5 text-success-700"
                    >4 met</span
                  >
                  <span class="rounded bg-warning-500/20 px-1.5 py-0.5 text-warning-700"
                    >1 gap</span
                  >
                </div>
              </div>
              <div
                class="mt-3 rounded-full bg-primary-500 py-1.5 text-center text-[9px] font-semibold text-on-brand"
              >
                Tailor resume
              </div>
            </div>
          </LandingPhone>
          <div
            class="absolute top-24 -right-2 w-36 rotate-3 rounded-xl border border-border bg-surface p-3 shadow-[var(--shadow-float)]"
            aria-hidden="true"
          >
            <p class="text-[9px] font-semibold text-text-muted">Risk check</p>
            <span
              class="mt-1 inline-flex items-center gap-1 rounded-full bg-[color-mix(in_srgb,var(--warning-700)_12%,transparent)] px-2 py-1 text-[9px] font-semibold text-warning-700"
            >
              Caution
            </span>
            <p class="mt-2 text-[9px] leading-4 text-text-secondary">
              Salary not stated in the posting.
            </p>
          </div>
        </div>

        <div>
          <LandingSectionHeading
            id="reader-title"
            align="start"
            :title="copy.reader.title"
            :highlight="copy.reader.highlight"
            :lede="copy.reader.lede"
          />
          <ul class="mt-8 flex flex-col gap-5">
            <li v-for="row in showcase" :key="row.title" class="flex gap-3">
              <FnIconTile :hue="row.hue" size="sm" class="mt-0.5 shrink-0">
                <NavIcon :name="row.icon" :size="18" />
              </FnIconTile>
              <div>
                <h3 class="font-display text-h3 font-semibold text-text">{{ row.title }}</h3>
                <p class="mt-0.5 text-sm leading-6 text-text-secondary">{{ row.body }}</p>
              </div>
            </li>
          </ul>
        </div>
      </div>
    </section>

    <!-- Showcase: flow and dashboard -->
    <section
      class="relative overflow-hidden bg-surface px-4 py-28 sm:px-6 lg:py-40"
      aria-labelledby="flow-title"
    >
      <div
        class="pointer-events-none absolute top-1/4 -right-24 size-80 rounded-full bg-tile-violet/10"
        aria-hidden="true"
      />
      <div class="mx-auto grid max-w-6xl gap-20 lg:grid-cols-2 lg:items-center">
        <div class="order-1 lg:order-1">
          <LandingSectionHeading
            id="flow-title"
            align="start"
            :title="copy.flow.title"
            :highlight="copy.flow.highlight"
            :lede="copy.flow.lede"
          />
          <ul class="mt-8 flex flex-col gap-5">
            <li v-for="row in flow" :key="row.title" class="flex gap-4">
              <Landing3DTile :icon="row.icon" :hue="row.hue" size="md" class="mt-0.5" />
              <div>
                <h3 class="font-display text-h3 font-semibold text-text">{{ row.title }}</h3>
                <p class="mt-0.5 text-sm leading-6 text-text-secondary">{{ row.body }}</p>
              </div>
            </li>
          </ul>
        </div>

        <div class="relative order-2 lg:order-2">
          <div
            class="rounded-[1.75rem] border border-border bg-surface p-5 shadow-[var(--shadow-warm)]"
          >
            <div class="flex items-center justify-between">
              <p class="font-display text-h3 font-semibold text-text">This week</p>
              <span class="text-xs text-text-muted">3 searches</span>
            </div>
            <div class="mt-5 flex h-32 items-end gap-2">
              <span class="h-10 flex-1 rounded-t-md bg-primary-100" />
              <span class="h-16 flex-1 rounded-t-md bg-primary-200" />
              <span class="h-12 flex-1 rounded-t-md bg-primary-100" />
              <span class="h-24 flex-1 rounded-t-md bg-primary-500" />
              <span class="h-20 flex-1 rounded-t-md bg-primary-200" />
              <span class="h-28 flex-1 rounded-t-md bg-primary-400" />
              <span class="h-14 flex-1 rounded-t-md bg-primary-100" />
            </div>
            <div class="mt-1 flex justify-between text-[10px] text-text-muted">
              <span>Mon</span><span>Tue</span><span>Wed</span><span>Thu</span><span>Fri</span
              ><span>Sat</span><span>Sun</span>
            </div>
            <div class="mt-5 grid grid-cols-2 gap-3">
              <div class="rounded-xl bg-canvas p-3">
                <p class="text-[10px] text-text-muted">Matches reviewed</p>
                <p class="font-display text-xl font-semibold text-text">18</p>
              </div>
              <div class="rounded-xl bg-canvas p-3">
                <p class="text-[10px] text-text-muted">Shortlisted</p>
                <p class="font-display text-xl font-semibold text-text">4</p>
              </div>
            </div>
          </div>

          <div
            class="absolute right-6 -bottom-16 hidden w-40 items-center gap-3 rounded-xl border border-border bg-surface p-3 shadow-[var(--shadow-float)] sm:flex"
            aria-hidden="true"
          >
            <svg viewBox="0 0 40 40" class="size-12 -rotate-90" aria-hidden="true">
              <circle
                cx="20"
                cy="20"
                r="16"
                fill="none"
                class="stroke-primary-100"
                stroke-width="5"
              />
              <circle
                cx="20"
                cy="20"
                r="16"
                fill="none"
                class="stroke-primary-500"
                stroke-width="5"
                stroke-linecap="round"
                stroke-dasharray="64 100"
                pathLength="100"
              />
            </svg>
            <div>
              <p class="font-display text-h3 font-semibold text-text">64%</p>
              <p class="text-[10px] leading-3 text-text-muted">requirements met</p>
            </div>
          </div>

          <LandingDoodle name="arrow" class="absolute -top-8 right-0 size-16 text-primary-200" />
        </div>
      </div>
    </section>

    <!-- Sources -->
    <section
      id="sources"
      class="relative overflow-hidden bg-surface px-4 py-28 sm:px-6 lg:py-40"
      aria-labelledby="sources-title"
    >
      <div
        class="pointer-events-none absolute -bottom-6 -left-20 size-72 rounded-full bg-accent-400/10"
        aria-hidden="true"
      />
      <div class="mx-auto grid max-w-6xl gap-20 lg:grid-cols-[1.05fr_1fr] lg:items-center">
        <ul class="order-2 grid grid-cols-2 gap-3 sm:grid-cols-3 lg:order-1">
          <li
            v-for="source in sources"
            :key="source"
            class="flex min-h-14 items-center justify-center rounded-xl border border-border bg-canvas px-3 text-center font-display text-sm font-semibold text-text-secondary shadow-[var(--shadow-control)]"
          >
            {{ source }}
          </li>
        </ul>
        <div class="order-1 lg:order-2">
          <LandingSectionHeading
            id="sources-title"
            align="start"
            :title="copy.sources.title"
            :highlight="copy.sources.highlight"
            :lede="copy.sources.lede"
          />
          <p class="mt-4 text-sm leading-6 text-text-secondary">
            A block signal turns the source off instead of working around it. You can see which
            sources are ready in each search.
          </p>
          <NuxtLink
            to="/register"
            class="mt-6 inline-flex items-center gap-1.5 text-sm font-semibold text-primary-700"
          >
            Start a search
            <NavIcon name="ph:arrow-right" :size="16" aria-hidden="true" />
          </NuxtLink>
        </div>
      </div>
    </section>

    <!-- Principle quote -->
    <section class="px-4 py-20 sm:px-6 lg:py-28">
      <div
        class="relative mx-auto max-w-6xl overflow-hidden rounded-[2rem] bg-primary-50 px-6 py-16 sm:px-12 sm:py-20"
      >
        <LandingDoodle
          name="twinkle"
          class="absolute top-10 left-[8%] size-8 text-primary-300"
          aria-hidden="true"
        />
        <LandingDoodle
          name="star"
          class="absolute right-[8%] bottom-10 size-10 text-accent-400/80"
          aria-hidden="true"
        />
        <blockquote class="relative mx-auto max-w-3xl text-center">
          <p class="font-display text-h1 font-bold tracking-[-0.01em] text-text">
            “The human is the human.”
          </p>
          <footer class="mx-auto mt-5 max-w-xl text-sm leading-6 text-text-secondary">
            When a site wants a person, kame pauses and hands over control. No stealth, no solvers,
            no workarounds.
          </footer>
        </blockquote>
      </div>
    </section>

    <!-- Promises -->
    <section
      id="safety"
      class="relative overflow-hidden bg-surface px-4 py-28 sm:px-6 lg:py-40"
      aria-labelledby="promises-title"
    >
      <div
        class="pointer-events-none absolute top-1/4 -right-20 size-72 rounded-full bg-primary-50/70"
        aria-hidden="true"
      />
      <div class="mx-auto max-w-6xl">
        <LandingSectionHeading
          id="promises-title"
          :title="copy.promises.title"
          :highlight="copy.promises.highlight"
          :lede="copy.promises.lede"
        />
        <ul class="mt-16 grid gap-6 sm:grid-cols-2">
          <li
            v-for="item in promises"
            :key="item.title"
            class="flex gap-4 rounded-[1.5rem] border border-border bg-surface p-6 shadow-[var(--shadow-card)]"
          >
            <FnIconTile :hue="item.hue" size="md" class="shrink-0">
              <NavIcon :name="item.icon" :size="22" />
            </FnIconTile>
            <div>
              <h3 class="font-display text-h3 font-semibold text-text">{{ item.title }}</h3>
              <p class="mt-1 text-sm leading-6 text-text-secondary">{{ item.body }}</p>
            </div>
          </li>
        </ul>
      </div>
    </section>

    <!-- FAQ -->
    <section id="faq" class="bg-surface px-4 py-28 sm:px-6 lg:py-40" aria-labelledby="faq-title">
      <div class="mx-auto w-full max-w-3xl">
        <LandingSectionHeading
          id="faq-title"
          :title="copy.faq.title"
          :highlight="copy.faq.highlight"
        />
        <dl class="mt-12 flex flex-col gap-4">
          <div
            v-for="item in faq"
            :key="item.q"
            class="rounded-xl border border-border bg-canvas px-5 py-4"
          >
            <dt class="font-display text-h4 font-semibold text-text">{{ item.q }}</dt>
            <dd class="mt-2 text-sm leading-6 text-text-secondary">{{ item.a }}</dd>
          </div>
        </dl>
      </div>
    </section>

    <!-- CTA: floating card, Home 02 newsletter treatment -->
    <section class="bg-surface px-4 py-24 sm:px-6 lg:py-32" aria-labelledby="cta-title">
      <div class="relative mx-auto max-w-4xl">
        <div class="absolute -top-6 left-1/2 z-10 hidden -translate-x-1/2 md:block">
          <LandingIllustration name="heart" class="w-14" aria-hidden="true" />
        </div>
        <div class="absolute top-1/2 -left-6 z-10 hidden -translate-y-1/2 rotate-12 lg:block">
          <Landing3DTile icon="ph-hand-pointing" hue="amber" size="lg" />
        </div>
        <div class="absolute top-1/2 -right-6 z-10 hidden -translate-y-1/2 -rotate-12 lg:block">
          <Landing3DTile icon="ph-hand-pointing" hue="mint" size="lg" />
        </div>

        <div
          class="relative overflow-hidden rounded-[2rem] bg-primary-500 px-6 py-14 text-center text-white shadow-[var(--shadow-coral)] sm:px-12 sm:py-16"
        >
          <div class="pointer-events-none absolute inset-0" aria-hidden="true">
            <LandingDoodle name="star" class="absolute top-8 left-[8%] size-10 text-white/15" />
            <LandingDoodle
              name="twinkle"
              class="absolute right-[9%] bottom-10 size-8 text-white/15"
            />
            <LandingDoodle
              name="triangle"
              class="absolute bottom-8 left-[15%] size-6 text-white/15"
            />
          </div>

          <div class="relative mx-auto max-w-2xl">
            <h2 id="cta-title" class="font-display text-h1 font-semibold text-white">
              Ready to search honestly?
            </h2>
            <p class="mx-auto mt-4 max-w-xl text-sm leading-relaxed text-white sm:text-base">
              Name the role you want. kame checks sources on your schedule and brings the list back
              for your call.
            </p>

            <div class="mt-10 flex flex-col items-center gap-4">
              <FnButton tone="quiet" size="lg" shape="pill" as-child class="!text-primary-700">
                <NuxtLink to="/register" class="inline-flex items-center gap-2">
                  Get started
                  <NavIcon name="ph:arrow-right" :size="18" aria-hidden="true" />
                </NuxtLink>
              </FnButton>
              <p class="inline-flex items-center gap-1.5 text-sm text-white">
                <NavIcon name="ph:check-circle" :size="16" aria-hidden="true" />
                Free to run. No card.
              </p>
            </div>
          </div>
        </div>
      </div>
    </section>

    <footer class="border-t border-border bg-surface px-4 py-10 sm:px-6">
      <div
        class="mx-auto flex w-full max-w-6xl flex-col items-center justify-between gap-4 sm:flex-row"
      >
        <BrandMark :size="28" wordmark />
        <nav
          class="flex flex-wrap items-center justify-center gap-x-4 gap-y-2 text-sm"
          :aria-label="t('legal.footerNav')"
        >
          <NuxtLink
            class="font-semibold text-primary-700 underline-offset-2 hover:underline"
            to="/legal/terms"
          >
            Terms
          </NuxtLink>
          <NuxtLink
            class="font-semibold text-primary-700 underline-offset-2 hover:underline"
            to="/legal/privacy"
          >
            Privacy
          </NuxtLink>
          <NuxtLink
            class="font-semibold text-primary-700 underline-offset-2 hover:underline"
            to="/legal/data-deletion"
          >
            Data deletion
          </NuxtLink>
          <NuxtLink
            class="font-semibold text-primary-700 underline-offset-2 hover:underline"
            to="/legal/extension-privacy"
          >
            Extension privacy
          </NuxtLink>
        </nav>
      </div>
    </footer>
  </div>
</template>
