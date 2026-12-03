<script setup lang="ts">
import { useId } from "vue";

/** Rebuilt Home 02 illustrations (trophy, target, search, heart) as crisp SVG. */
withDefaults(defineProps<{ name?: "trophy" | "target" | "search" | "heart" }>(), {
  name: "trophy",
});

const uid = useId();
const gold = `gold-${uid}`;
</script>

<template>
  <svg v-if="name === 'trophy'" viewBox="0 0 120 160" fill="none" aria-hidden="true">
    <defs>
      <linearGradient :id="gold" x1="34" y1="22" x2="88" y2="112" gradientUnits="userSpaceOnUse">
        <stop style="stop-color: var(--accent-400)" />
        <stop offset="1" style="stop-color: var(--accent-700)" />
      </linearGradient>
    </defs>
    <path d="M34 22h52v32c0 22-11 36-26 36S34 76 34 54V22Z" :fill="`url(#${gold})`" />
    <path
      d="M34 30H25c-9 0-11 18 1 24l8 3"
      stroke="var(--accent-400)"
      stroke-width="7"
      stroke-linecap="round"
    />
    <path
      d="M86 30h9c9 0 11 18-1 24l-8 3"
      stroke="var(--accent-400)"
      stroke-width="7"
      stroke-linecap="round"
    />
    <rect x="53" y="88" width="14" height="24" rx="4" fill="var(--accent-700)" />
    <path d="M38 114h44l-4 13H42l-4-13Z" fill="var(--tile-violet)" />
    <rect x="48" y="119" width="24" height="5" rx="2.5" fill="var(--accent-400)" />
    <ellipse
      cx="48"
      cy="36"
      rx="6"
      ry="10"
      fill="rgb(255 255 255 / 0.35)"
      transform="rotate(-20 48 36)"
    />
  </svg>

  <svg v-else-if="name === 'target'" viewBox="0 0 160 160" fill="none" aria-hidden="true">
    <ellipse cx="84" cy="152" rx="46" ry="6" fill="var(--text)" opacity=".08" />
    <circle cx="84" cy="84" r="60" fill="var(--primary-500)" />
    <circle cx="84" cy="84" r="44" fill="var(--canvas)" />
    <circle cx="84" cy="84" r="28" fill="var(--primary-500)" />
    <circle cx="84" cy="84" r="12" fill="var(--primary-700)" />
    <path d="M30 22 78 76" stroke="var(--text-secondary)" stroke-width="4" stroke-linecap="round" />
    <path d="M30 22 16 10 24 34Z" fill="var(--tile-violet)" />
    <path d="M30 22 44 34 40 12Z" fill="var(--primary-700)" />
    <path d="M80 72 84 84 72 80Z" fill="var(--text)" />
    <path
      d="M33 26 74 71"
      stroke="var(--surface)"
      stroke-width="1.5"
      stroke-linecap="round"
      opacity=".55"
    />
  </svg>

  <svg v-else-if="name === 'search'" viewBox="0 0 180 160" fill="none" aria-hidden="true">
    <rect x="24" y="14" width="128" height="16" rx="8" fill="var(--surface-muted)" />
    <rect
      x="34"
      y="24"
      width="108"
      height="102"
      rx="8"
      fill="var(--surface)"
      stroke="var(--border)"
    />
    <rect x="44" y="42" width="74" height="8" rx="4" fill="var(--tile-violet)" />
    <rect x="44" y="58" width="52" height="8" rx="4" fill="var(--accent-400)" />
    <rect x="44" y="82" width="70" height="8" rx="4" fill="var(--tile-violet)" />
    <rect x="44" y="98" width="44" height="8" rx="4" fill="var(--accent-400)" />
    <circle
      cx="98"
      cy="86"
      r="28"
      fill="rgb(255 255 255 / 0.3)"
      stroke="var(--tile-mint)"
      stroke-width="7"
    />
    <rect
      x="118"
      y="106"
      width="9"
      height="34"
      rx="4.5"
      transform="rotate(-45 118 106)"
      fill="var(--text)"
    />
    <path d="M52 128v18" stroke="var(--tile-violet)" stroke-width="5" stroke-linecap="round" />
    <circle cx="52" cy="150" r="5" stroke="var(--tile-violet)" stroke-width="4" />
  </svg>

  <svg v-else viewBox="0 0 120 120" fill="none" aria-hidden="true">
    <circle cx="60" cy="60" r="56" fill="var(--primary-500)" />
    <ellipse
      cx="44"
      cy="36"
      rx="18"
      ry="12"
      fill="rgb(255 255 255 / 0.25)"
      transform="rotate(-30 44 36)"
    />
    <path
      d="M60 88c-18-12-28-22-28-34 0-9 7-16 16-16 5 0 9 2 12 6 3-4 7-6 12-6 9 0 16 7 16 16 0 12-10 22-28 34Z"
      fill="var(--surface)"
    />
  </svg>
</template>
