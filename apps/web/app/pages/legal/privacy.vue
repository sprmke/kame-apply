<script setup lang="ts">
definePageMeta({ layout: false });

const sections = [
  { id: "what-we-store", label: "What we store" },
  { id: "what-we-do-not-store", label: "What we do not store" },
  { id: "your-controls", label: "Your controls" },
  { id: "contact", label: "Contact" },
];
</script>

<template>
  <LegalReading title="Privacy" updated="2026-11-01" :sections="sections">
    <p>
      kame apply stores your Career Profile, tracks, job matches, applications, and settings in your
      workspace so you can search and apply for jobs.
    </p>
    <h2 id="what-we-store">What we store</h2>
    <ul>
      <li>Account email and name</li>
      <li>Career Profile facts you enter or accept from a resume upload</li>
      <li>Tracks, jobs, applications, and activity in your workspace</li>
      <li>Encrypted AI provider keys you add (never third-party chat login secrets)</li>
    </ul>
    <h2 id="what-we-do-not-store">What we do not store</h2>
    <ul>
      <li>Government IDs, bank/card numbers, or full street address before an offer</li>
      <li>Passwords for LinkedIn, Indeed, JobStreet, or other job sites</li>
    </ul>
    <h2 id="your-controls">Your controls</h2>
    <p>
      Export or delete a team workspace under Settings → Danger zone. Export downloads JSON without
      secrets. Delete removes files from object storage immediately.
    </p>
    <p>
      More detail for the browser extension:
      <NuxtLink to="/legal/extension-privacy">extension privacy</NuxtLink>. Data deletion:
      <NuxtLink to="/legal/data-deletion">data deletion</NuxtLink>.
    </p>
    <h2 id="contact">Contact</h2>
    <p>privacy@kame.apply</p>
  </LegalReading>
</template>
