<script setup lang="ts">
definePageMeta({ layout: false });

const sections = [
  { id: "export", label: "Export" },
  { id: "delete-team", label: "Delete a team workspace" },
  { id: "personal", label: "Personal workspace" },
  { id: "backups", label: "Backups" },
];
</script>

<template>
  <LegalReading title="Data deletion" updated="2026-11-01" :sections="sections">
    <h2 id="export">Export</h2>
    <p>
      Workspace owners can download a JSON export under Settings → Danger zone. Secrets, tokens, and
      encrypted keys are omitted. File bytes stay in object storage until you delete.
    </p>
    <h2 id="delete-team">Delete a team workspace</h2>
    <p>
      The owner types the workspace name to confirm. Object storage under that workspace is removed
      immediately. The workspace is hidden from members and hard-removed after 30 days.
    </p>
    <h2 id="personal">Personal workspace</h2>
    <p>
      Your personal workspace cannot be deleted on its own while the account exists. Contact
      privacy@kame.apply to close the account and remove personal workspace data.
    </p>
    <h2 id="backups">Backups</h2>
    <p>
      Nightly database backups may retain deleted rows until the backup retention window ends (14
      daily and 8 weekly copies).
    </p>
  </LegalReading>
</template>
