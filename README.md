<p align="center">
  <img src="./docs/brand/logo-mark.png" alt="kame apply" width="88" />
</p>

# Kame Apply

**Find real jobs worldwide, strengthen your resume with live market evidence, tailor each application, and apply faster, while you stay in control of every irreversible step.**

A multi-tenant job-search workbench: one search per role, scheduled discovery across ATS boards and public feeds, match scoring, scam safety checks, a truthful resume studio and per-job tailoring, answer help, assisted apply through a browser extension or cloud runner, and a command center for the whole pipeline. Built as a **pnpm + Turborepo** (TypeScript) and **uv** (Python) monorepo: **Vue 3 + Nuxt 4** SPA, **FastAPI** (all business logic), **PostgreSQL 17** with **pgvector** and **RLS**, **DBOS** durable workflows, **PydanticAI**, and a **WXT** browser extension.

<p align="center">
  <img src="./docs/screenshots/landing-hero.png" alt="kame apply landing page" width="900" />
</p>

<p align="center">
  <a href="#features">Features</a> ·
  <a href="#screenshots">Screenshots</a> ·
  <a href="#tech-stack">Tech Stack</a> ·
  <a href="#documentation">Documentation</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Vue-3-42b883?style=flat-square&logo=vue.js" alt="Vue" />
  <img src="https://img.shields.io/badge/Nuxt-4-00DC82?style=flat-square&logo=nuxt" alt="Nuxt" />
  <img src="https://img.shields.io/badge/TypeScript-5.9-3178c6?style=flat-square&logo=typescript" alt="TypeScript" />
  <img src="https://img.shields.io/badge/Tailwind-4-38bdf8?style=flat-square&logo=tailwindcss" alt="Tailwind" />
  <img src="https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi" alt="FastAPI" />
  <img src="https://img.shields.io/badge/Python-3.13-3776AB?style=flat-square&logo=python" alt="Python" />
  <img src="https://img.shields.io/badge/PostgreSQL-17-4169E1?style=flat-square&logo=postgresql" alt="PostgreSQL" />
  <img src="https://img.shields.io/badge/DBOS-Workflows-111?style=flat-square" alt="DBOS" />
  <img src="https://img.shields.io/badge/PydanticAI-7C3AED?style=flat-square" alt="PydanticAI" />
  <img src="https://img.shields.io/badge/Playwright-2EAD33?style=flat-square&logo=playwright" alt="Playwright" />
  <img src="https://img.shields.io/badge/WXT-Extension-F38020?style=flat-square" alt="WXT" />
</p>

---

## Features

### Today and searches

- One **Today** view with new matches, needs-you items, applications this week, and interviews
- One search per role: criteria, schedule, daily cap, and how far we go before you step in
- Scheduled discovery across ATS boards, careers pages, and public feeds
- Match scores with a fit ledger, proof quotes, and plain reasons
- Search history, gap plan, and recommended settings per search

### Jobs board and safety

- One board for every match, best fit first, with status chips and a compact filter dropdown
- Job reader with match score, fit checks, risk seal, full description, and one primary action
- Shortlist, skip, mark applied, and open the original posting
- Scam checks on every posting and message: Clear, Caution, High risk, with reasons
- A Safety queue for flagged jobs, with skip, report, not-a-scam, and continue

### Profile, resumes, and answers

- Career Profile built from facts you confirm, with proof marks and a completeness score
- Resume studio: resume check, suggested edits, employer view, 6-second view, and ATS read
- Per-job tailoring that reorders and rewrites only supported facts
- Answer help that drafts from your profile and flags questions that need you
- Writing style presets and samples, with your facts never changing

### Applications, replies, and people

- Applications table and board with stages, source, and next step
- Application detail with status, interview practice, referrals, and follow-up drafts
- Replies inbox: paste an employer reply, match it to an application, approve the status
- People I help for multi-profile workspaces
- Contacts from a signature, profile, or CSV

### Scheduling, AI, and integrations

- DBOS schedules and durable runs, with a pause for logins and CAPTCHAs
- Bring-your-own AI keys (Gemini, OpenAI, Anthropic, Groq, OpenRouter, Ollama) or a free provider, with budgets
- Notification prefs: in-app, email digest, push, and Telegram
- **Claude Agent Bridge**: MCP server and Claude Code plugin so your own Claude works on workspace data, with no credential relay
- Cloud runner or browser extension, always with the human on Submit

---

## Screenshots

### Public and first run

|                  Sign in                   |                      Create account                      |
| :----------------------------------------: | :------------------------------------------------------: |
| ![Sign in](./docs/screenshots/sign-in.png) | ![Create account](./docs/screenshots/create-account.png) |

### Today and searches

|                 Today                  |                  Searches                  |
| :------------------------------------: | :----------------------------------------: |
| ![Today](./docs/screenshots/today.png) | ![Searches](./docs/screenshots/tracks.png) |

|                      Search matches                      |                  What to look for                  |
| :------------------------------------------------------: | :------------------------------------------------: |
| ![Search matches](./docs/screenshots/search-matches.png) | ![Criteria](./docs/screenshots/track-criteria.png) |

|                         How we work                         |                   Needs you                    |
| :---------------------------------------------------------: | :--------------------------------------------: |
| ![Search automation](./docs/screenshots/track-settings.png) | ![Needs you](./docs/screenshots/needs-you.png) |

### Jobs and applications

|                 Jobs                 |                    Job reader                    |
| :----------------------------------: | :----------------------------------------------: |
| ![Jobs](./docs/screenshots/jobs.png) | ![Job reader](./docs/screenshots/job-detail.png) |

|                     Applications                     |                        Application detail                        |
| :--------------------------------------------------: | :--------------------------------------------------------------: |
| ![Applications](./docs/screenshots/applications.png) | ![Application detail](./docs/screenshots/application-detail.png) |

### Profile and documents

|                  Profile                   |                     Writing style                      |
| :----------------------------------------: | :----------------------------------------------------: |
| ![Profile](./docs/screenshots/profile.png) | ![Writing style](./docs/screenshots/writing-style.png) |

|                  Resume studio                  |                    Answer help                     |
| :---------------------------------------------: | :------------------------------------------------: |
| ![Resume studio](./docs/screenshots/studio.png) | ![Answer help](./docs/screenshots/answer-desk.png) |

|                          Answers                           |                           Documents                            |
| :--------------------------------------------------------: | :------------------------------------------------------------: |
| ![Profile answers](./docs/screenshots/profile-answers.png) | ![Profile documents](./docs/screenshots/profile-documents.png) |

### Replies, people, and safety

|                  Replies                   |                     People I help                      |
| :----------------------------------------: | :----------------------------------------------------: |
| ![Replies](./docs/screenshots/replies.png) | ![People I help](./docs/screenshots/people-i-help.png) |

|                   Contacts                   |                  Safety                  |
| :------------------------------------------: | :--------------------------------------: |
| ![Contacts](./docs/screenshots/contacts.png) | ![Safety](./docs/screenshots/safety.png) |

|                     Notifications                      |                 Help                 |
| :----------------------------------------------------: | :----------------------------------: |
| ![Notifications](./docs/screenshots/notifications.png) | ![Help](./docs/screenshots/help.png) |

### Settings

|                       General                       |                    Connect AI                     |
| :-------------------------------------------------: | :-----------------------------------------------: |
| ![General](./docs/screenshots/settings-general.png) | ![Connect AI](./docs/screenshots/settings-ai.png) |

|                         Connections                         |                       Members                       |
| :---------------------------------------------------------: | :-------------------------------------------------: |
| ![Connections](./docs/screenshots/settings-connections.png) | ![Members](./docs/screenshots/settings-members.png) |

|                       Sessions                        |                      Danger zone                       |
| :---------------------------------------------------: | :----------------------------------------------------: |
| ![Sessions](./docs/screenshots/settings-sessions.png) | ![Danger zone](./docs/screenshots/settings-danger.png) |

### Dialogs and menus

|                      Command palette                       |                    New search                    |
| :--------------------------------------------------------: | :----------------------------------------------: |
| ![Command palette](./docs/screenshots/command-palette.png) | ![New search](./docs/screenshots/new-search.png) |

|                      Log application                       |                     Invite member                      |
| :--------------------------------------------------------: | :----------------------------------------------------: |
| ![Log application](./docs/screenshots/log-application.png) | ![Invite member](./docs/screenshots/invite-member.png) |

|                    More filters                     |
| :-------------------------------------------------: |
| ![More filters](./docs/screenshots/job-filters.png) |

### Mobile and dark

|                     Mobile Today                     |                    Dark Today                    |
| :--------------------------------------------------: | :----------------------------------------------: |
| ![Mobile Today](./docs/screenshots/today-mobile.png) | ![Dark Today](./docs/screenshots/today-dark.png) |

Captured at 1440x950 in light theme from the demo workspace, with mobile at 390x844 and dark at 1440x950. Regeneration notes: [`docs/screenshots/README.md`](./docs/screenshots/README.md).

---

## Tech Stack

| Layer            | Technology                                                                                                                                                                                      |
| ---------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Monorepo         | [pnpm](https://pnpm.io/) workspaces + [Turborepo](https://turbo.build/) (TS) · [uv](https://docs.astral.sh/uv/) (Python)                                                                        |
| Frontend         | [Vue 3](https://vuejs.org/) + [Nuxt 4](https://nuxt.com/) SPA · [Tailwind CSS 4](https://tailwindcss.com/) · [Reka UI](https://reka-ui.com/) · Phosphor · Vue Query · Pinia · VeeValidate + Zod |
| **Backend**      | [FastAPI](https://fastapi.tiangolo.com/) + Pydantic v2. Owns all business logic                                                                                                                 |
| Workflows        | [DBOS](https://www.dbos.dev/) durable steps, queues, and schedules (Postgres-backed; no Redis)                                                                                                  |
| ORM / migrations | [SQLAlchemy 2](https://www.sqlalchemy.org/) async + [Alembic](https://alembic.sqlalchemy.org/)                                                                                                  |
| **Database**     | [PostgreSQL 17](https://www.postgresql.org/) + [pgvector](https://github.com/pgvector/pgvector) + pg_trgm + **RLS**                                                                             |
| **AI**           | [PydanticAI](https://ai.pydantic.dev/), fastembed (local), BYO keys                                                                                                                             |
| Apply runner     | [Playwright](https://playwright.dev/) (Python) in `apps/runner`                                                                                                                                 |
| Extension        | [WXT](https://wxt.dev/) + Vue, shared `@kame/ui`                                                                                                                                                |
| Files            | Cloudflare R2 (MinIO locally), short-lived signed URLs                                                                                                                                          |
| Auth             | FastAPI JWT + refresh, Google OAuth, argon2; roles `owner \| admin \| member \| viewer`                                                                                                         |

Full rationale: [`docs/tech-stack.md`](./docs/tech-stack.md). Product principles (truthful content, no evasion, human owns Submit): [`docs/prd.md`](./docs/prd.md).

---

## Documentation

| Doc                                                                | Purpose                                          |
| ------------------------------------------------------------------ | ------------------------------------------------ |
| [`docs/prd.md`](./docs/prd.md)                                     | Product scope, features F1–F21, principles P1–P7 |
| [`docs/tech-stack.md`](./docs/tech-stack.md)                       | Technology choices and hosting                   |
| [`docs/architecture/overview.md`](./docs/architecture/overview.md) | System diagram, invariants, modules              |
| [`docs/phases/README.md`](./docs/phases/README.md)                 | Build plan and phase status                      |
| [`docs/design/design-system.md`](./docs/design/design-system.md)   | Visual identity and tokens                       |
| [`docs/guides/routes/README.md`](./docs/guides/routes/README.md)   | Per-page behavior guides                         |
| [`docs/README.md`](./docs/README.md)                               | Full documentation index                         |
| [`CLAUDE.md`](./CLAUDE.md)                                         | Always-loaded agent context                      |

**Status:** Eng phases 0–20 complete. Operator leftovers (dogfood, prod uptime): [`docs/phases/REMAINING.md`](./docs/phases/REMAINING.md).

---

## License

Private for now. Record the decision here when made.
