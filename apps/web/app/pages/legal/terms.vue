<script setup lang="ts">
definePageMeta({ layout: false });

const sections = [
  { id: "your-account", label: "Your account" },
  { id: "ai-drafts", label: "AI drafts" },
  { id: "apply-assist", label: "Apply assist" },
  { id: "availability", label: "Availability" },
];
</script>

<template>
  <LegalReading title="Terms" updated="2026-11-01" :sections="sections">
    <p>
      kame apply is a job-search workbench. You stay responsible for applications you submit and for
      following the terms of each job site you use.
    </p>
    <h2 id="your-account">Your account</h2>
    <p>
      Keep your credentials private. You may invite others only to team workspaces you own or
      administer. Do not use the product to harass employers or scrape sites against their terms.
    </p>
    <h2 id="ai-drafts">AI drafts</h2>
    <p>
      Generated resumes, letters, and answers are drafts until you accept them. Claims must come
      from your Career Profile. Gaps stay gaps.
    </p>
    <h2 id="apply-assist">Apply assist</h2>
    <p>
      Autofill and apply assist never click Submit unless you have turned on that policy. On
      LinkedIn, Indeed, and JobStreet, Submit always stays with you.
    </p>
    <h2 id="availability">Availability</h2>
    <p>
      The free-tier host may pause for maintenance or provider outages. We aim for recoverability
      via backups, not perfect uptime.
    </p>
    <p>
      Privacy:
      <NuxtLink to="/legal/privacy">privacy</NuxtLink>.
    </p>
  </LegalReading>
</template>
