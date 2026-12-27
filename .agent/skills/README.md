# Agent skills

Canonical skills live here and are symlinked into `.claude/skills/` and `.cursor/skills/` by `pnpm run setup:ai-tooling`. OpenCode reads this directory directly (`opencode.json`).

## Core (ported and adapted)

`fastapi-stack` · `fastapi-jwt-auth` · `rbac-and-audit` · `audit-logging` · `alembic-migrations` · `fix-migration-issues` · `pgvector-search` · `pdf-generation` · `workspace-scoping` · `documentation-maintenance` · `route-guides` · `docs-first` · `self-review` · `git-commits` · `human-copy` · `minimal-ui-copy` · `accessibility` · `karpathy-guidelines` · `workflow` · `design-review` · `ux-clarity-review` · `ux-preview`

## Domain (initial versions; each refined in the phase that uses it)

`source-adapter` (P5) · `ats-adapter` (P13/15) · `dbos-workflows` · `pydantic-ai-features` · `ai-evals` · `industry-pack` (IND) · `wxt-extension` (P13) · `live-view` (P16)

## Verification

`verify-kame-apply`: run this worktree's app on its own local database and drive it like a user (`control.mjs`), with a feature map of how to prove each feature.

## Frontend (Vue / Nuxt / Saasto, written fresh)

`vue-query-data` · `vee-validate-forms` · `tanstack-table-vue` · `field-notes-components`

## Deferred to their phase

`gmail-listener`/inbound email (Phase 17), `production-readiness-review` (Phase 14), the Claude Agent Bridge skills (Phase 12b).

## External skills

Installed with `npx skills add` or a vendor CLI, read in full before committing, with the reason recorded below. Do not install React-specific skills. Superpowers stays opt-in.

| Skill | Source | Why | Pinned |
| --- | --- | --- | --- |
| `impeccable` | `impeccable install --project` (v0.1.34 engine) | Design critique/audit/layout/typeset/adapt/polish for the Saasto redesign (`docs/workflow/in-progress/saasto-redesign.md` R0.1). Config: `.impeccable/config.json`. | engine 0.1.34 |
