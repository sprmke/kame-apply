<script setup lang="ts">
definePageMeta({ layout: false });

const sections = [
  { id: "what-we-collect", label: "What we collect" },
  { id: "what-we-do-not-do", label: "What we do not do" },
  { id: "tokens", label: "Tokens" },
  { id: "contact", label: "Contact" },
];
</script>

<template>
  <LegalReading title="kame apply extension privacy" updated="2026-11-01" :sections="sections">
    <p>
      The kame apply browser extension helps you save job postings and fill application forms using
      your Career Profile. It runs in your browser, on pages you open, after you connect it to your
      account.
    </p>
    <h2 id="what-we-collect">What we collect</h2>
    <p>
      On your explicit click (Save, Autofill, Answer insert, or I applied), the extension may send
      the page URL, job title/company hints, form field labels and types, and drafted answers to the
      kame apply API for your workspace. Field values classified as sensitive (government IDs,
      bank/card numbers, full date of birth, and similar) are not autofilled and are not stored.
    </p>
    <h2 id="what-we-do-not-do">What we do not do</h2>
    <ul>
      <li>Background scraping of logged-in feeds</li>
      <li>CAPTCHA solving, proxy rotation, or fingerprint spoofing</li>
      <li>Clicking Submit on your behalf</li>
      <li>Reading passwords or payment card fields for storage</li>
    </ul>
    <h2 id="tokens">Tokens</h2>
    <p>
      Connect issues a revocable extension token stored in the extension's local storage. You can
      revoke it under Settings → Integrations. Tokens are hashed on the server.
    </p>
    <h2 id="contact">Contact</h2>
    <p>Questions: privacy@kame.apply</p>
  </LegalReading>
</template>
