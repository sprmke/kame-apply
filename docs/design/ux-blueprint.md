# UX blueprint

**Status:** Current · **Last updated:** 2026-12-02 · Implemented across Phases 2–16; shell and visuals rolling forward on **Saasto** (see [`design-system.md`](./design-system.md)). Kame Apply has its own identity and doesn't reuse other Kame apps' layouts or components.

## 1. UX principles

1. **Time to first value under 5 minutes:** upload resume → confirm → first Track → first real matches and a resume critique, in one sitting.
2. **"Needs you" is the center of gravity.** Automation creates work only when a human is truly needed; that work is always one tap away and never lost.
3. **Explain every AI decision** with proof marks: why this job matched, why it's flagged, why a resume line changed, which fact a filled field came from.
4. **Pencil, then ink:** AI output is drafted in pencil and becomes ink only when the user accepts it. Nothing irreversible happens silently.
5. **Read first:** postings and resumes get the widest, best-typeset column; actions live in a consistent context panel.
6. **Mobile is first-class for decisions** (triage, approvals, checkpoints, live runs). Heavy editing works on mobile but is optimized for desktop.
7. **Accessible:** WCAG 2.2 AA, keyboard-complete, screen-reader labels, reduced motion, color never the only signal.
8. **Copy:** minimal and human (`ui-minimal-copy`, `human-copy` rules); explanations are short sentences, never marketing.

## 2. Information architecture and navigation

```
App sidebar (264px at xl+, 80px icon rail at lg)     Top bar (sticky)
────────────────────────────────────────────────     Workspace · Search · Notifications · Profile
◉ Today              (badge)
▤ Searches             (tile hue per search)
⌕ Jobs                 (Reader)
▣ Applications         (Reader + board)
◯ Profile
  More tools (collapsed)
    Resume studio · Answer help · Practice · Replies · Contacts · Safety
⚙ Settings
```

- **Desktop `xl` (≥1280px):** full **264px** sidebar with labels; active item may show a small **icon tile** in the search hue. Workspace switcher at top; Help and Settings at bottom.
- **Desktop `lg` (1024–1279px):** **80px icon rail** (tooltips; expand toggle remembers preference). Same destinations as full sidebar.
- **Below `lg`:** off-canvas drawer from the menu control; no persistent sidebar.
- **Today:** guided brief (see §3.1). Stat row up front, then one next step, then new matches and searches.
- **Searches (Tracks internally):** saved role searches with **tile color** identity. Inside a search: matches, history, and search settings. The top-level label is plain language; the API and database keep `Track`.
- **Jobs / Applications / Studio** use the **Reader** layout (list · document · context panel). See §7 for pane breakpoints.
- **Profile:** Career Profile · Answer bank · Voice · Documents · Links · Be Found [R2]. Resume Studio is linked here.
- **Settings:** workspace · members · AI providers & routing (incl. "My Claude") · notifications · integrations (extension, email alerts, Telegram, Claude) · data export/delete. Grouped sub-nav column at `xl`; sheet below.
- **More tools:** Replies, Resume studio, Answer help, Practice, Contacts, Safety. These are not primary navigation.
- **Mobile:** bottom **MobileBar** with **five tabs: Today · Searches · Jobs · Applications · More** (safe-area padding, active pill, badges). Reader panes become stacked screens with a sticky action bar above the tab bar; sheets replace centered dialogs; swipe right = shortlist, left = skip on job cards where supported.

## 3. Key screens

### 3.1 Today (guided brief, not a dashboard)

- **Header** optional soft **`wash-hero`** behind the greeting (Poppins display/h1). Disabled when the user prefers high contrast.
- **Stat row** first: **New matches**, **Needs you**, **Applied this week**, **Interviews** as **`FnStatCard`**s (icon tile + Poppins stat number + Nunito label). Numbers are never only in a headline sentence.
- **One next step** in a hero card: add a resume, start a search, run the first search, or review matches. One filled primary action inside the card.
- **Layout at `xl`:** two columns. Left: top matches with grade rings and risk seals. Right: Needs-you stack sorted by urgency (distinct icons per kind). Mobile: single column; **Needs you** first when non-empty.
- **New matches:** the top three with title, company, score, one reason, and risk seal. "View all" goes to the search's Jobs view.
- **Your searches:** card grid (1 / 2 / 3 columns by breakpoint) with **tile color**, match and shortlist counts, last run, **View matches** as primary per card.
- **Needs you** stack: checkpoints, answer approvals, tailoring drafts ready, risk decisions, failed runs, budget alerts. Shown only when something needs a decision.
- **This week:** submitted, response rate, interviews, and matched, collapsed under a disclosure. Not the first screen.
- **Empty state (new user):** three setup steps as cards with **icon tiles** (AI key → resume → search). The first action is the resume, not a dashboard tour.

### 3.2 Jobs (Reader)

- **Breakpoints:** **`xl` and up:** three panes (list · document · context) inside `container-wide`. **`lg` to `xl-1`:** **two panes** (list + document); context opens as a **side sheet**. **Below `lg`:** list screen, then full-screen document with sticky action bar; filters in a sheet on mobile.
- **List pane:** compact rows: grade ring or score, title, company, eligibility, salary, posted, risk seal; grouped "New since your last visit"; sort (best match / newest / salary); quick filters; saved views; bulk select.
- **Document pane:** posting typeset in **Nunito Sans `body-lg`**, qualifications highlighted inline with proof marks, sanitized; header with company, location/eligibility, salary, sources, original link.
- **Context panel:** flat structure (no nested bordered cards): score ring, fit ledger as a simple list with badges, risk seal + reasons, company (other open roles). **One primary action: Tailor resume.** Shortlist and Skip as secondary icon buttons with labels; Apply with extension, runner [R2], Answer Desk, Mark applied, and Hide company live in a **More** menu.
- Keyboard: `j/k` move, `s` shortlist, `x` skip, `t` tailor, `o` open original, `?` help.

### 3.3 Criteria builder (see §4)

### 3.4 Studio (Workbench)

- **Critique:** category scores + top 5 fixes; each fix jumps to the line.
- **Pencil diff editor:** proposed changes in pencil with reason + proof mark; accept/reject per change or all; inline "ask me for a metric" prompts write back to the profile.
- **Preview:** live PDF; toggles **Skim view** (7-second zone) and **Parse view** (what an ATS extracts).
- **Insights:** demand chart (have-shown / have-not-shown / adjacent / gap), trends, sample size + confidence, salary range, common titles; "Add to resume" on have-not-shown items.

### 3.5 Tailor for a job (MVP centerpiece, Workbench)

Fit ledger with before → after verdicts (left) · pencil diff of the resume (center) · preview with **grade ring** `C → A-` (right). On mobile: tabs Ledger / Changes / Preview. Footer: **Accept & attach to application** · Edit · Discard. Gaps listed honestly with options (address adjacent experience, add a true missing fact, consider skipping). Knockout panel. Cover letter tab.

### 3.6 Applications (Reader + board)

List with route line per row; optional board view by waypoint; filters by Track/status/date/method. **Dossier** (document pane): folder-tab header, full route line with dates, frozen posting, resume and cover letter sent, answers, run replay screenshots, emails, notes, reminders, outcome.

### 3.7 Answer Desk

Paste area (multi-question detection) or captured questions from the extension → drafts in pencil with copy, char counter vs limit, tone controls; AI-restricted items as "write this yourself" boxes with fact notes; "Save to answer bank".

### 3.8 Live window [R2]

Canvas + tabular-numerals step log + control pill **AGENT ⇄ YOU** + Pause / Cancel / Open in my browser; checkpoint banners over the canvas. Mobile: full-width canvas, step log in a bottom sheet.

### 3.9 Safety

Flagged jobs with risk seals and decisions; "Check this" tool (paste message/URL/repo).

## 4. Criteria builder decision

The brief asked: many UI controls, a text area, or AI-generated prompts? **A hybrid, with one structured model underneath.**

```
┌ Describe what you're looking for ───────────────────────────────────────────┐
│ "Senior React or full-stack roles, remote from PH or APAC hours, ≥$4k/mo,    │
│  no crypto, no agencies, product companies"                       [Update]  │
└─────────────────────────────────────────────────────────────────────────────┘
 ROLES     [Senior Frontend Engineer ×] [Full-Stack Engineer ×] ┊ suggested: UI Engineer
 SKILLS    must [React ×][TypeScript ×] · nice [Node.js ×][PostgreSQL ×] · exclude [Angular ×]
 WHERE     Remote ✓ · eligible from [Philippines ×][APAC ×] · timezone overlap ≥ 4h
 PAY       ≥ 4,000 USD / month · ☐ hide jobs without salary
 COMPANY   exclude industries [Crypto ×] · no agencies ✓ · size any
 ▸ More filters (seniority, type, language, visa, education, posting age, keywords…)
 ─────────────────────────────────────────────────────────────────────────────
 Preview  ~240 matches in the last 30 days · 18 new this week     [sample ▾]
 Suggestions  Add "Product Engineer" (+31) · Exclude "WordPress" (−40 noise)
```

- One structured `criteria` JSON is the source of truth. The text box compiles into it and shows the changes as a pencil diff ("added: no agencies"); editing chips regenerates the summary sentence. Either mode works.
- **Templates** per occupation (ESCO/O*NET + curated), e.g. "Registered Nurse – night shift – Dubai".
- Every control defaults to "Any"; only Roles is required.
- **Live preview count** (debounced); zero-result states suggest which filter to relax.
- Thin-coverage countries are stated plainly with "Add email alerts / use the extension" actions (research/02 §4).

## 5. Key flows

1. **Onboarding:** sign up → workspace created → upload resume (or paste / LinkedIn PDF) → parse review (side by side; low-confidence fields first) → quick answer-bank questions (work authorization, location, salary, notice) → first Track (template or describe) → first discovery runs live ("Checked 412 company boards… 37 matches") → land on Track Jobs with a "Critique my resume" prompt → offer the extension and Claude connection.
2. **Daily loop (phone-friendly):** notification "8 strong new matches" → Jobs list → shortlist 3 → tailor each (accept the pencil diff) → apply with the extension on desktop later, or the runner [R2] → approve answers → submit.
3. **Checkpoint:** push "Needs you: CAPTCHA on Acme application" → live window → solve → hand back → run continues → final review → submit.
4. **Scam warning:** Danger seal → reasons with proof marks → **Skip** (default focus) or **Continue anyway** (confirm restates the specific risk).
5. **Manual site:** Answer Desk + extension autofill for standard fields → user submits → extension logs the application.

## 6. States and edge cases every screen must handle

Empty (first use; filtered to zero), loading (skeleton rows and document placeholders, not spinners), partial data (no salary or location), error (plain words + retry), offline (PWA read-only cache of applications and Needs-you), long text (truncation with full text on hover/tap), RTL/CJK postings (document pane respects `dir` and fonts fall back cleanly), many Tracks (Track switcher scrolls + search), large lists (virtualized), permission-limited roles (viewer sees, can't act), stale data ("checked 3h ago").

## 7. Responsive rules

**Test widths (required):** 320, 375, 414, 768, 820, 1024, 1280, 1440, 1920, 2560 × light/dark, plus 200% zoom and landscape phone (844×390).

| Breakpoint | Shell | Reader | Notes |
| --- | --- | --- | --- |
| base – `md-1` | MobileBar (5 tabs) | Stacked list → document | Context in sheet; dialogs become bottom sheets |
| `md` – `lg-1` | Drawer nav | Stacked or list-first | Two-up cards where useful |
| **`lg` (1024+)** | **80px icon rail** | **Two panes** + context sheet | Reader decision point must work here |
| **`xl` (1280+)** | **264px sidebar** | **Three panes** | Context panel open by default on `2xl` where space allows |
| `3xl` (1920+) | Same | Same | Content capped (`container-content` / `wide`); no stretched lines |

Workbench (tailor, studio): three columns at `xl+`; tabs under 1024px. Touch targets ≥ 44px; sticky bottom action bar on mobile (above MobileBar); **no horizontal page scroll** at 320px. Job titles, company names, errors, and primary labels never truncate.

## 8. Visual direction

See [`design-system.md`](./design-system.md): **Saasto Home 02 for Kame Apply** — cream `canvas`, white `surface`, **primary-500** coral actions, **accent-400** golden highlights, **Poppins + Nunito Sans**, Phosphor icons, **icon tiles** and **stat cards**, optional **`wash-hero`** on Today/auth/landing headers only, proof marks, pencil→ink drafts, **route lines** (icon tiles per stage), **risk seals**, application dossiers. Source kit credited as **Saasto by Zubaear** (CC BY 4.0); product brand is Kame Apply only.
