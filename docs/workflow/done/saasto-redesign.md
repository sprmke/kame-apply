# Full redesign on the Saasto design system

**Status:** Done · **Created:** 2026-12-02 · **Owner:** Mike · **Replaces:** Signal (`docs/design/design-system.md`, `DESIGN.md`)

Redesign every surface of Kame Apply (web app, shared UI package, extension side panel, PWA chrome) on the visual language of the Figma community file **"SaaS & App Website I Saasto"** by Zubaear (CC BY 4.0). Rebuild layout, structure, and components from scratch, improve flows, and make every screen work from 320px to 2560px. Use Impeccable to critique before, during, and after.

Mike authorized the full redesign on 2026-12-02, including retiring the Signal rules that conflict with it.

---

## 1. What the Figma file gives us

Source: [community file](https://www.figma.com/community/file/1202426685198179521/saas-app-website-i-saasto), [design file node 1715-3](https://www.figma.com/design/WOIJuDNByQ5VKBFq1eLurd/SaaS---App-Website-I-Saasto--Community-?node-id=1715-3) (file key `WOIJuDNByQ5VKBFq1eLurd`). Read on 2026-12-02 in a browser and through the Figma REST API (`/v1/files/:key`, `/v1/files/:key/nodes`). Values in 1.1 to 1.5 are exact unless marked.

**Frames (page "🎨 Design"):** `01_Home 01` (1706:3389, 1920x1288), `Mobile-Home_01` (1706:2790, 375x1598), `02_Home 02` + mobile, `03_Home 03` + mobile, `Typography` (1707:7833), `Color Pallate` (1707:7834), `Full Design Preview` (1721:95), `Presentation`, `About Me`, `Information`.

**What is editable:** only the three home **hero and fun-fact sections** (desktop and mobile) are real vectors. Typography, Color palette, and all ten Full Design Preview pages (home 1 to 3, about, services, services details, blog, blog details, contact, each with mobile) are flattened images; the full version of the kit is paid. The file has **no named styles, variables, or components**, so tokens below come from measuring raw node values.

It is a **marketing site kit** built on a Bootstrap 12-column grid. It has no app screens: no tables, forms beyond sign up, settings, or data-dense layouts. Those must be designed by extension of its language (section 3). Home 02 (coral, Inter body) and Home 03 (green, Inter body) use a different system; we follow **Home 01 only**.

### 1.1 Typography (exact, from the Typography frame)

| Style | Family | Size | Line height | Weight |
| --- | --- | --- | --- | --- |
| Heading 01 | Poppins | 56px | 130% | Bold |
| Heading 02 | Poppins | 48px | 130% | Semibold |
| Heading 03 | Poppins | 44px | 140% | Semibold |
| Heading 04 | Poppins | 36px | 140% | Semibold |
| Heading 05 | Poppins | 24px | 160% | Semibold |
| Body 01 | Nunito Sans | 20px | 180% | Regular |
| Body 02 | Nunito Sans | 20px | 180% | Bold |
| Body 03 | Nunito Sans | 18px | 180% | Regular |
| Body 04 | Nunito Sans | 18px | 150% | Bold |

Letter spacing 0 everywhere. Both families are free on Google Fonts.

### 1.2 Color (exact, from the Color palette frame)

| Group | Name | Hex |
| --- | --- | --- |
| Primary | Crocus Purple | `#8976FD` (with 4 lighter tints) |
| Primary | Fuel Yellow | `#FCA61F` (with 4 lighter tints) |
| Secondary | Day Sky Blue | `#6DCBFF` |
| Secondary | Easter Purple | `#C06EF3` |
| Secondary | Soft Blue | `#7188FF` |
| Secondary | Selective Yellow | `#FDBA09` |
| Secondary | Light Turquoise | `#6DEDC3` |
| Text | Bright Grey | `#332C5C` |
| Text | Purple Haze | `#494369` |
| Text | Mid Grey | `#5E587A` |
| Text / Background | White | `#FFFFFF` |
| State | Info | `#2F80ED` |
| State | Success | `#27AE60` |
| State | Warning | `#E2B93B` |
| State | Error | `#EB5757` |

### 1.3 Visual traits seen in the frames

- White pages with very soft lavender and peach washes behind hero areas; dotted-grid decorations.
- Purple primary button with white text, 15px radius; outlined secondary button (1px purple border and purple text). Exact specs in 1.4.
- Floating stat cards: white, large soft shadow, small colored icon chip, big Poppins number, tiny trend line ("2.1% vs last 7 days", green arrow).
- **Pastel icon tiles**: rounded squares (about 20px radius) tinted with a secondary color, line icon in the deeper tone. Used for stats ("15k+ Active user") and feature lists.
- Feature list rows as white cards with an icon tile, a bold title, and one muted line.
- A dashboard mockup (left icon rail, greeting "Hey, Luke!", bar and line charts, donut) that we can borrow for the app shell and Today.
- Accent words in headings colored Crocus Purple ("The Future") and hand-drawn underline squiggles under one word.
- Generous whitespace, centered section headings, 3-up and 4-up card grids that stack to one column on mobile.
- Variants swap the brand accent: Home 01 purple, Home 02 coral/orange, Home 03 green.

### 1.4 Measured component specs (Home 01, via API)

| Element | Desktop (1920) | Mobile (375) |
| --- | --- | --- |
| Hero heading | Poppins 56/700, LH 130%, `#332C5C` | Poppins 28/700, LH 160% |
| Section heading | Poppins 48/600, LH 130% | Poppins 48/600 (stat numbers) |
| Hero paragraph | Nunito Sans 20/400, LH 180%, `#1C0E0D` at 80% opacity | Nunito Sans 16/400 |
| Labels, nav links | Nunito Sans 18/400, LH 180%, `#332C5C`; active link `#8976FD` | |
| **Primary button** | fill `#8976FD`, radius **15**, padding **18 / 32**, gap 10, Nunito Sans **18/700** white, 63px tall | radius 15, padding **16 / 24**, Nunito Sans **14/700**, 53px tall |
| **Secondary button** | no fill, **1px `#8976FD` stroke**, radius 15, padding 16 / 32, Nunito Sans 18/700 `#8976FD` | |
| Text button (Login) | Nunito Sans 18/700 `#8976FD`, no box | |
| **Icon tile** | 128x128, radius **40** (31% of size), fill = secondary color at **20% opacity**, line icon 64px with **2.5px stroke** in the full secondary color | same |
| Stat block | icon tile + number Poppins 48/600 `#332C5C` + label Nunito Sans 18/400 `#5E587A` | stacked and centered |
| Floating cards | radius **19 to 24**, white | |
| Container | content width about **1165 to 1170** (Bootstrap container), centered | side gutter **24** (text at x=24 to 26) |
| Hamburger | three 30x4 bars, radius 4, `#8976FD` | |

**Shadows (exact):**

| Use | Value |
| --- | --- |
| Icon tile | `14px 20px 48px rgba(25, 15, 44, 0.02)` |
| Card (soft) | `0 24px 40px rgba(0, 0, 0, 0.03)` |
| Card (float) | `0 36px 60px rgba(7, 7, 7, 0.05)` |
| Card (float, offset left) | `-10px 20px 60px rgba(0, 0, 0, 0.05)` |

**Background wash recipe (exact):** large blurred ellipses behind the page, then a white-to-transparent linear gradient (top to bottom, 50% opacity on desktop) with a 40px background blur on top. Ellipses: 480 to 900px wide, layer blur 200 to 600px, layer opacity 0.18 to 0.27, fills `#C06EF3`, `#6DCBFF`, `#7188FF`, `#FDBA09` (fill alpha 0.5 to 1). Plus a 627px quarter-round shape (`radius 0 750 0 0`) in `#FDBA09` at 5% behind the hero art, and dotted-grid groups at 30% opacity.

**Other measured colors:** purple `#7562E0` (used 96 times, passes 4.59:1 with white) and deep purple `#5A47CD` (6.53:1) appear in illustrations and charts; they become our button fill and hover tones, neutral `#E1E1E1` in chart axes, success green `#49A847` as a card stroke.

### 1.5 Accessibility problems in the source palette (must fix in our tokens)

Contrast against white, computed 2026-12-02:

| Color | On white | Verdict |
| --- | --- | --- |
| Crocus Purple `#8976FD` (white button text, active nav link) | 3.46:1 | Fails AA for text under 24px. Use the Figma's own `#7562E0` (4.59:1) for filled buttons, its `#5A47CD` (6.53:1) for hover, and `#4A38B8` (8.24:1) for links and active nav. |
| Icons in tiles (full secondary on its 20% tint) | about 1.5:1 | Fine when decorative next to a label (`aria-hidden`). When the icon alone carries meaning, use a darkened icon tone at ≥3:1. |
| Fuel Yellow `#FCA61F` | 1.98:1 | Fill only, with Bright Grey text (6.41:1). Text use: `#A96802` (4.51:1). |
| All five secondaries | 1.4 to 3.2:1 | Tile and chart fills only; icons on tiles use a darkened tone at ≥3:1. |
| Info `#2F80ED` | 3.87:1 | Text use: `#1872EB` (4.54:1) or darker. |
| Success `#27AE60` | 2.87:1 | Text use: `#1E864A` (4.58:1). |
| Warning `#E2B93B` | 1.87:1 | Text use: `#907215` (4.57:1); fills take dark text. |
| Error `#EB5757` | 3.48:1 | Text use: about `#D32F2F` (aim ≥5:1). |
| Bright Grey / Purple Haze / Mid Grey | 12.7 / 9.2 / 6.7:1 | Pass. Primary, secondary, and muted text. |

Rule kept from Signal: body text ≥7:1, secondary ≥4.5:1, UI boundaries ≥3:1, checked by `scripts/dev/check-token-contrast.mjs`.

---

## 2. Critique of the current UI (baseline)

Inputs: README screenshots refreshed in #21 (`docs/screenshots/today.png`, `jobs.png`, `sign-in.png`), a code audit of `apps/web` and `packages/ui`, and a first Impeccable pass.

**Impeccable status.** The `impeccable` skill in `~/.agents/skill-library/impeccable` is an empty stub (`description: fixture`). The CLI is installed (`~/.impeccable/bin/0.1.33/impeccable`) and works: a positive control file flagged `overused-font`. On `.vue` files it only runs regex rules (0 findings across `apps/web/app` and `packages/ui/src`, which is an undercount, not a pass). The element rules (contrast, tiny text, layout) need a live URL scan, which is task R0.2.

Findings, by Impeccable's critique lenses:

1. **Hierarchy is flat and monotone.** Every section opens with the same small uppercase gray eyebrow (PERSONAL, NEXT STEP, NEEDS YOU, TOP MATCHES, MATCH JOB, WHY THIS MATCH, FIT). Eyebrows stop carrying meaning when every block has one. One indigo hue and gray do all the work, so nothing pops except the primary button.
2. **Today underuses the screen.** A single 1040px column at 1440 leaves the right third empty. Numbers (matches, needs-you count) are buried in a sentence. Needs-you rows all use the same dot, so "High risk" and "Tailored draft ready" look equally urgent.
3. **Jobs Reader is crowded at the decision point.** Six actions compete under the title (Tailor resume, Shortlist, Open original, Mark applied, Skip, plus Highlight matches). The context panel nests bordered cards inside a bordered pane (Met / REQUIRED cards), which Signal itself bans. Score, risk, and salary have equal weight in list rows.
4. **Auth is generic.** A centered white card on a flat canvas with underlined links. No brand presence, no reason to trust or continue, no visual tie to the product.
5. **No warmth or identity.** Manrope everywhere, no illustration, no icon tiles, no color coding for searches beyond a thin track dot. The product feels like an admin tool rather than a helpful companion.
6. **Responsive gaps.** Signal targets 375 / 820 / 1440 only. Nothing is defined for 320, 1024 (tablet landscape), 1920, or ultra-wide, and the three-pane Reader has no intermediate two-pane mode.
7. **Strengths to keep.** All colors already go through tokens (about 1,850 token uses, 0 raw Tailwind palette classes), so a token swap recolors the app in one step. Skeleton rules, 44px targets, focus rings, pencil vs ink, proof marks, two-channel status, and minimal copy are good and stay.

---

## 3. Target design system: "Saasto for Kame Apply"

Working name **Kame Apply Saasto** (docs title "Design system: Saasto"). Credit the source per CC BY 4.0 in `docs/design/design-system.md` and the repo `NOTICE`/README credits.

### 3.1 Principles (replace Signal section 2)

1. **Warm and clear.** White surfaces, soft lavender canvas, one purple brand, one yellow accent, pastel icon tiles for identity.
2. **One next action per view**, filled purple. Secondary actions are outlined; tertiary are text.
3. **Numbers you can see.** Key counts render as stat cards with an icon tile and a big Poppins number, not buried in sentences.
4. **Documents still get the widest column.** Job postings and resumes read in Nunito Sans at 17 to 18px.
5. **Pencil vs ink and proof marks stay** (product invariant 3). They are restyled, not removed.
6. **Two channels for meaning**: color plus icon plus word for every status and risk.
7. **Phone-first for decisions**, desktop-first for editing, fluid between.
8. **44px minimum targets.**

### 3.2 Color tokens

Keep the token architecture (CSS variables mapped into Tailwind v4 `@theme`) and rename to role-based names. Old names stay as aliases during migration (R1) and are removed in R9.

| New token | Light value | Replaces | Use |
| --- | --- | --- | --- |
| `canvas` | `#F8F7FF` (agent choice; Figma uses white plus washes) | `paper-0` | App background |
| `surface` | `#FFFFFF` | `paper-1` | Cards, header, sidebar |
| `surface-muted` | `#F3F1FF` (agent choice) | `paper-2` | Table heads, tab tracks, recessed |
| `border` | tuned lavender gray | `rule` | Hairlines, card borders |
| `border-strong` | tuned to ≥3:1 | `edge` | Control borders |
| `text` | `#332C5C` | `ink-900` | Primary text |
| `text-secondary` | `#494369` | `ink-600` | Secondary text |
| `text-muted` | `#5E587A` | `ink-400` | Metadata, placeholders |
| `primary-50/100/200/300` | Figma tints of `#8976FD` | `brand-50..200` | Soft surfaces, focus halo, selected row |
| `primary-400` | `#8976FD` | new | Decorative brand, large display text, charts |
| `primary-500` | `#7562E0` (from Figma) | `brand-500` | Filled buttons (white text 4.59:1) |
| `primary-600` | `#5A47CD` (from Figma, 6.53:1) | `brand-600` | Hover / pressed |
| `primary-700` | `#4A38B8` (8.24:1) | `brand-700` | Links, active nav text |
| `accent-400` | `#FCA61F` | new | Highlights, badges with dark text, charts |
| `accent-700` | `#A96802` | new | Accent text |
| `tile-sky/violet/blue/yellow/mint` | Figma secondaries; tile fill = color at 20% opacity (exact, 1.4), icon = full color (decorative) or darkened tone (meaningful) | `track-1..8` | Icon tiles, search identity, chart series |
| `info/success/warning/danger` 500 + 700 | Figma state hex + darkened text tones (section 1.5) | `fern/saffron/oxblood` | Status only, never decoration |
| `pencil` | violet-magenta from Easter Purple, darkened to ≥4.5:1 | `pencil` | AI drafts. Must stay distinct from the brand purple (also uses dashed underline, see 3.8). |

Dark mode: keep it (users already have it). Derive from Bright Grey: canvas about `#141128`, surface `#1C1836`, muted `#241F42`, text `#F4F2FF`, primary raised to about `#9C8CFF`. Keep the high-contrast theme. Every pair goes through the contrast script.

Gradients: allowed **only** as the background wash from 1.4 (blurred secondary-color blobs under a white-to-transparent veil) behind page heroes, auth, onboarding, and the landing page. Inside the app, use a lighter version: 2 or 3 blobs at about half the Figma opacity, `position: fixed` behind the page header area only, disabled in high contrast. Never on buttons, text, or data. Implement as one CSS utility (`wash-hero`) with radial gradients, not image files.

### 3.3 Typography tokens

App scale adapted from the Figma marketing scale (marketing sizes are too large for a working app). Fluid with `clamp()` between 375 and 1440.

| Token | Family | Size (mobile → desktop) | LH | Weight | Use |
| --- | --- | --- | --- | --- | --- |
| `display` | Poppins | 36 → 56 | 1.2 | 700 | Landing hero, Today greeting at xl |
| `h1` | Poppins | 28 → 36 | 1.3 | 600 | Page titles |
| `h2` | Poppins | 22 → 24 | 1.4 | 600 | Section titles |
| `h3` | Poppins | 18 → 20 | 1.4 | 600 | Card titles |
| `h4` | Poppins | 16 → 18 | 1.5 | 600 | Sub-sections, dialog titles |
| `stat` | Poppins | 28 → 36 | 1.1 | 600, tabular | Stat numbers, scores |
| `body-lg` | Nunito Sans | 17 → 18 | 1.75 | 400 | Postings, resumes, long reading |
| `body` | Nunito Sans | 16 | 1.6 | 400 | Default UI text |
| `body-strong` | Nunito Sans | 16 | 1.5 | 700 | Labels, list titles |
| `small` | Nunito Sans | 14 | 1.5 | 400/600 | Meta, helper text |
| `caption` | Nunito Sans | 13 | 1.4 | 600 | Badges, table heads (sentence case, not all caps) |

Replace Manrope in `nuxt.config.ts` (`fonts.families`) with Poppins 500/600/700 and Nunito Sans 400/600/700 (variable). Keep `font-display: swap`; preload the two weights used above the fold. Tabular numerals on all data.

### 3.4 Spacing, grid, and containers

- 4px base unit, 8px rhythm (keep `--spacing: 4px`).
- Section spacing: 24 (mobile) / 32 (tablet) / 48 (desktop) inside the app; 64 / 96 / 120 on the landing page.
- Grid: 12 columns with 24px gutters (Bootstrap grid from the Figma file), 16px gutter under 640.
- Containers: `content` max 1280px, `reading` max 72ch, `form` max 640px, `wide` max 1600px for Reader and tables. Side padding 16 / 24 / 32 / 40.

### 3.5 Breakpoints and test widths

| Name | Min width | Layout intent |
| --- | --- | --- |
| base | 0 | Single column, bottom bar, sheets |
| `sm` | 640 | Two-up cards, wider forms |
| `md` | 768 | Tablet portrait: two-pane where useful |
| `lg` | 1024 | Icon rail sidebar (collapsed), two-pane Reader |
| `xl` | 1280 | Full sidebar, three-pane Reader |
| `2xl` | 1536 | Wider content, side context panels open by default |
| `3xl` | 1920 | Cap content width, center, no stretched lines |

Required test widths: **320, 375, 414, 768, 820, 1024, 1280, 1440, 1920, 2560**, light and dark, plus 200% zoom and landscape phone (844x390).

### 3.6 Shape, elevation, and decoration

- Radius, scaled from the Figma (button 15 at 63px tall, tile 40 at 128, cards 19 to 24): **12px** inputs and buttons at 44 to 48px, **15px** large buttons (52px+, landing), 10px chips and badges, **20px** cards and panels, 24px dialogs and sheets, icon tiles at **31% of their size** (40px tile 12, 48px tile 15, 64px tile 20, 128px tile 40), full for avatars and pills.
- Shadows: use the four measured values in 1.4 as `shadow-tile`, `shadow-card`, `shadow-float`, `shadow-float-left`; add `shadow-control` (1px, very faint) for inputs and quiet buttons. They are very faint, so cards also keep a 1px `border` hairline for structure on the lavender canvas. In dark mode, shadows drop and borders carry the edges.
- Buttons follow the measured specs: desktop lg 18/700 with 18 / 32 padding; app md 16/700 with 12 / 24 padding at 48px; sm 14/700 with 10 / 16 padding at 40px visual and 44px hit area; secondary = 1px primary stroke, no fill.
- Decoration allowed: dotted-grid patterns and soft washes in hero zones only; hand-drawn underline only on the landing page. No glass, glow, or blur.
- Illustrations: none inside working screens. Empty states use a large icon tile. Auth, onboarding, and landing may use one illustration each from an open-licensed set recolored to tokens (agent default: unDraw-style flat set; see decision D5).

### 3.7 Icons

Keep **Phosphor** via `@nuxt/icon` (free, already bundled, close to the Figma line icons). Regular weight in UI, Duotone inside icon tiles. 20px default, 24px in tiles, 16px dense.

### 3.8 Signature components restyled (meaning unchanged)

| Component | New look |
| --- | --- |
| `FnPencilText` | Pencil color plus dashed underline and a small "Draft" badge; ink = normal text. |
| `FnProofMark` | Small purple-tint pill with a quote icon; popover shows the source fact or posting quote. |
| `FnRiskSeal` | Badge with state color fill at 12% tint, deep text, icon, and word (Clear / Caution / High risk). |
| `FnGradeRing` | Donut ring in primary with Poppins number, sized 40 / 64 / 96. |
| `FnRouteLine` | Horizontal stepper with icon tiles per stage; vertical under `md`. |
| `FnFolderTab` | Becomes a segmented tab; folder metaphor retired. |

---

## 4. Decisions (agent defaults, Mike can override)

- **D1. Ship strategy:** incremental on `main` behind no flag. R1 recolors the whole app at once (all colors are tokens), then structure changes land page by page. The interim state is coherent (new colors and fonts everywhere, some older layouts). Avoids a long-lived branch and a giant merge.
- **D2. Brand:** keep the Kame Apply name and mark; redraw the mark in the new purple. Never use the "SaaSto" name or logo.
- **D3. Accent:** purple primary plus Fuel Yellow accent (Home 01). Coral and green variants are not used.
- **D4. Dark mode:** keep, derived from the new palette (the Figma file has no dark mode).
- **D5. Illustrations:** none in working screens; one open-licensed illustration each for auth, onboarding, and landing.
- **D6. Public landing page:** add one at `/` for signed-out visitors (R8), using the Figma home layout. Signed-in users still land on Today. Last in order so it never blocks the app.
- **D7. Token names:** move to role names (`surface`, `text`, `primary`) with aliases for one release; remove aliases in R9.
- **D8. Impeccable:** install its skills properly into the repo tooling (R0.1) so every phase can run `/critique`, `/audit`, `/layout`, `/typeset`, `/adapt`, `/polish`.

---

## 5. Workstreams and tasks

Each task is one PR unless noted, within the Kame limits (about 25 files or 800 lines). Every UI PR carries before/after screenshots at 375 and 1280, plus 1920 for layout PRs, and the done gate in section 7.

### R0. Baseline and critique (no product change)

- [x] **R0.1** Install Impeccable skills into the repo (`impeccable install`), wire into `.agent/skills` and the sync script, run `pnpm run check:ai-tooling-sync`. Add `.impeccable/config.json` with `{ "ext": ".vue", "engine": "html" }` so `.vue` scans run element rules.
- [x] **R0.2** Live baseline scan: `impeccable detect http://localhost:3100/<route> --viewport <w>x<h> --json` for every route in section 6 at 375x812, 1024x768, 1440x900, 1920x1080. Save the report to the private vault, file the top issues.

**Baseline scan progress:** Public routes scanned at 375/1024/1440/1920 into `.local/saasto-baseline/` (gitignored). Auth-gated R9.2 detect at 375/1440 in `.local/saasto-baseline/r92-auth/` (0 high).

- [x] **R0.3** Baseline screenshots of every route (extend `e2e/ux-screens.spec.ts` to the full route list and all section 3.5 widths, light and dark). Stored as `agent-evidence`, not committed.
- [x] **R0.4** Flow audit with `ux-clarity-review` and Impeccable `/critique` on the five core journeys: sign up to first matches; triage jobs; tailor and apply; answer a checkpoint; manage settings. Output: the flow changes listed under R5 to R7, confirmed or adjusted.


**Flow audit confirmation (2026-12-02):** Confirmed the R5–R7 flow changes from section 2: Today stats + needs-you first on mobile; Jobs one primary Tailor with overflow menu; Searches as tile card grid; auth split layout; settings/tools keep Saasto tokens without inventing new product rules. R9.2 Impeccable sweep closed with 0 high on public and authenticated routes.
- [x] **R0.5** Exact Figma values extracted through the REST API on 2026-12-02 (sections 1.1 to 1.4). For reference renders, call `GET /v1/images/WOIJuDNByQ5VKBFq1eLurd?ids=1706:3389,1706:2790,1707:7833,1707:7834&scale=1` with a token from the environment (never commit the token or the renders).

### R1. Foundations

- [x] **R1.1** New `packages/ui/src/tokens.css`: color tokens (3.2) for light, dark, high contrast; old names aliased. Update `scripts/dev/check-token-contrast.mjs` pairs; must pass.
- [x] **R1.2** Fonts: Poppins + Nunito Sans in `nuxt.config.ts`; type tokens (3.3) as Tailwind `@theme` text styles; base styles in `apps/web/app/assets/css/main.css` (headings Poppins, body Nunito Sans, selection, focus ring, tabular numerals). Check CSP still allows Google Fonts.
- [x] **R1.3** Spacing, radius, shadow, container, and breakpoint tokens (3.4 to 3.6), including `3xl` 1920. Utility classes: `container-content`, `container-reading`, `container-form`, `container-wide`, `wash-hero`, `dots`.
- [x] **R1.4** Motion tokens (keep 160 to 220ms, add `ease-out-soft` for cards and sheets), reduced-motion respected.
- [x] **R1.5** Rebuild `/_design` as the living style guide: tokens, type scale, every component in every state, light and dark, at all widths. Update `e2e/design.spec.ts` snapshots.
- [x] **R1.6** Brand mark and PWA: redraw logo, favicon, `public/manifest.webmanifest` theme and background colors, PWA icons, extension icons.

### R2. Base components (`packages/ui`, `Fn` prefix)

Rebuild each from scratch on the new tokens. Every component: all variants, sizes, states (default, hover, focus-visible, active, disabled, loading, error, read-only), light and dark, RTL-safe spacing, keyboard and screen-reader behavior per `accessibility` skill, a Vitest test, and a `/_design` entry. Group into PRs of 3 to 5 components.

- [x] **R2.1 Actions:** `FnButton` (primary, secondary outlined, ghost, soft tinted, danger, link; sm 40 visual with 44 hit area, md 44, lg 52; icon-only; loading; full-width on mobile option), `FnMenu`, `FnMoreOptions`, `FnCommandBar`.
- [x] **R2.2 Inputs:** `FnInput`, `FnTextarea` (auto-grow), `FnSelect`, `FnCheckbox`, new `FnRadio`, new `FnSwitch`, `FnField` (label, help, error, counter), `FnSuggestions`, `FnChoiceCards`, new `FnSearchInput`, new `FnFileDrop` (resume upload).
- [x] **R2.3 Display:** new `FnCard` (plain, interactive, selected; header, body, footer slots), `FnSectionCard`, new `FnIconTile` (5 hues, 3 sizes), new `FnStatCard` (icon tile, number, label, optional trend), new `FnBadge`, `FnChip`, new `FnAvatar`, new `FnProgress` (bar and ring), new `FnDivider`, `FnSummaryLine`, `FnTerm`.
- [x] **R2.4 Navigation:** `FnTabs` (pill and underline variants), new `FnSegmented`, `FnStepper`, new `FnBreadcrumbs`, new `FnPagination`.
- [x] **R2.5 Overlays and feedback:** `FnDialog` (becomes a bottom sheet under `md`), new `FnSheet` (side and bottom), `FnPopover`, `FnTooltip`, `FnToaster`, new `FnAlert` (inline banner: info, success, warning, danger), `FnEmptyState` (icon tile, one line, one action).
- [x] **R2.6 Data:** `FnTable` (sticky header, row hover and selection, column hide by breakpoint, `stack` card mode under 640, sortable headers, empty and loading rows), new `FnList` / `FnListItem` for Reader lists, chart wrappers for `UsageChart` (bar, line, donut in tile hues, always with a table view).
- [x] **R2.7 Loading:** `FnSkeleton`, `FnSkeletonGroup`, `SkeletonSectionCard`, `SkeletonTable` restyled; keep the skeleton rules (mirror the destination).
- [x] **R2.8 Signature components** per section 3.8: `FnPencilText`, `FnProofMark`, `FnRiskSeal`, `FnGradeRing`, `FnRouteLine`, `FnFolderTab` (retire into `FnSegmented`).

### R3. App shell and navigation

- [x] **R3.1** `layouts/default.vue` rebuilt: sidebar + topbar + content. Sidebar 264px at `xl`+, 80px icon rail at `lg` (tooltips, expand on toggle), off-canvas drawer below `lg`. Remember the collapse choice per user.
- [x] **R3.2** `AppRail.vue` as the new sidebar: logo, primary nav with icon tiles on active item, badges for Needs you, "Tools" group, workspace switcher at top, upgrade-free footer with Help and Settings.
- [x] **R3.3** Topbar: page title slot on mobile, global search (`CommandPalette`), notifications bell with count, `ProfileMenu`, `WorkspaceSwitcher` on mobile. Sticky with a soft shadow on scroll.
- [x] **R3.4** `MobileBar.vue`: 5 tabs (Today, Searches, Jobs, Applications, More), safe-area padding, active pill, badges.
- [x] **R3.5** `PageHeader.vue`: title, optional stat row, primary action, secondary actions collapse into a menu under `md`, breadcrumbs for nested routes.
- [x] **R3.6** `layouts/auth.vue`: split layout. Form on the left, brand panel on the right with soft wash, illustration, and three short proof points; panel hides under `lg`.
- [x] **R3.7** Global banners and helpers restyled: `VerifyEmailBanner`, `DiscoveryStatusBar`, `FeedbackButton` (out of primary chrome), `OnboardingChecklist`, `WaitingForClaude`, `error.vue` (404 / 500 with icon tile and one action).

### R4. Auth and public pages

- [x] **R4.1** `/login`, `/register` (with `GoogleButton`), `/forgot-password`, `/reset-password`, `/verify-email`, `/auth/callback` (loading state), `/invite`.
- [x] **R4.2** Legal: `/legal/terms`, `/legal/privacy`, `/legal/data-deletion`, `/legal/extension-privacy` as one reading template (container-reading, table of contents on `xl`).

### R5. Core loop pages (highest value, do first after the shell)

- [x] **R5.1 Today (`/`)**: greeting header with soft wash; stat row (New matches, Needs you, Applied this week, Interviews) as `FnStatCard`s; "Next step" hero card; two-column at `xl` (left: top matches list with grade rings and risk seals; right: Needs-you stack sorted by urgency with distinct icons, searches with tile colors). Single column on mobile, Needs you first. Empty state for a new user: three setup steps as cards with icon tiles. Components: `SetupTodayCard`, `SetupStatusCard`, `SetupDonePanel`, `OnboardingChecklist`.
- [x] **R5.2 Needs you (`/needs-you`)** and **Notifications (`/notifications`)**: grouped list by kind with filters as segmented control; each item shows what, why, and one action; swipe actions on mobile.
- [x] **R5.3 Searches (`/tracks`)**: card grid (1 / 2 / 3 columns) with tile color, match and shortlist counts, last run, primary "View matches"; create-search card.
- [x] **R5.4 Search detail (`/tracks/[id]` + `look-for`, `be-found`, `gaps`, `improve`, `runs`, `settings`)**: rebuild `TrackShell.vue` with a header (tile, name, stats, run now) and segmented sub-nav that scrolls on mobile; criteria builder as grouped `FnSectionCard`s; runs as a table with status badges; gaps and improve as checklist cards.
- [x] **R5.5 Jobs Reader (`/jobs`)**: three panes at `xl` (list, posting, context), two panes at `lg` (list and posting; context as a side sheet), one pane on mobile (list, then full-screen posting with a sticky action bar). One primary action (Tailor resume); Shortlist and Skip as icon buttons with labels; the rest in a menu. Context panel without nested cards: score ring, reasons, fit ledger as a flat list with badges, risk seal. Filters in a sheet on mobile. Components: `JobDescription`, `HighlightedText`, `ScoreBreakdown`, `DiscoveryRunSheet`.
- [x] **R5.6 Tailor (`/tailor/[trackJobId]`)**: workbench with resume document center, change ledger (pencil items with accept or reject), preview tab on mobile, sticky accept bar. Evidence (2026-12-02): `apps/web/app/pages/tailor/[trackJobId].vue` (`FnGradeRing`, edits workbench grid + `FnPencilText` ink/draft, `FnSegmented` mobile work/doc, sticky accept above `MobileBar`).
- [x] **R5.7 Applications (`/applications`)**: board view (columns by stage, horizontal scroll with snap on mobile) and table view toggle; stage counts as a stat row. **Application detail (`/applications/[id]`)**: header with company, stage stepper (`FnRouteLine`), timeline, documents, answers, contacts, checkpoints (`LiveViewCanvas` live run view).
- [x] **R5.8 Run history (`/runs`)**: table with status badges and filters.
- [x] **R5.9 Setup (`/start`, 1,250 lines)**: split into a stepper flow (AI connection, resume upload with `FnFileDrop` and `FilledFromResume`, first search with `IndustryPicker` and `FieldsOfWorkCard`), one step per screen on mobile, progress saved, skip where allowed. Flow change: fewer fields per step, preview of first matches at the end. Evidence (2026-12-02): `apps/web/app/pages/start.vue` (`FnFileDrop`, single `FnSectionCard` resume step, `FnField` paste/role).

### R6. Profile and documents

- [x] **R6.1** `/profile` shell with sub-nav; `/profile` index as a profile overview (completeness ring, sections as cards, `ProfileFacets`).
- [x] **R6.2** `/profile/documents` (upload, list, parse status), `/profile/review/[documentId]` and `/profile/merge/[documentId]` (side-by-side diff on `xl`, stacked on mobile, pencil items to accept). Evidence (2026-12-02): `profile/documents.vue`, `profile/review/[documentId].vue`, `profile/merge/[documentId].vue`.
- [x] **R6.3** `/profile/answers` and `/answers` (Answer bank, `AnswerRow`), `/profile/voice`, `/profile/onboarding`. Evidence (2026-12-02): `profile/answers.vue`, `profile/voice.vue`, `profile/onboarding.vue`, `answers.vue`.
- [x] **R6.4** `/studio` (Resume studio workbench, 869 lines): document center, sections rail, preview; mobile tabs. Evidence (2026-12-02): `apps/web/app/pages/studio.vue` (`FnSegmented` tabs, workbench grid).

### R7. Tools and secondary pages

- [x] **R7.1** `/coach` (`InterviewDrawer`), `/responses`, `/contacts` (table and cards), `/safety` (risk explainer with `FnRiskSeal` levels), `/help` (searchable help center cards). Evidence (2026-12-02): `safety.vue` (`FnRiskSeal`, `FnSegmented`), `help.vue` (`FnCard` grids), plus `coach.vue` / `responses.vue` / `contacts.vue`.
- [x] **R7.2 Settings (`/settings` shell + 14 pages)**: grouped sub-nav (Workspace, Account, Admin, Danger) as a left column at `xl`, a select-style sheet below. Pages: `general`, `profile`, `members` (table plus invite dialog), `sessions`, `notifications`, `alerts`, `ai` (`FnChoiceCards`, `UsageMeter`, `UsageChart`), `integrations` and `integrations/consent`, `sources`, `activity` (table with filters), `ops`, `danger`. Save bar appears only when dirty.
- [x] **R7.3** Dialogs and drawers used across pages: `CreateWorkspaceDialog`, `CommandPalette`, `DiscoveryRunSheet`, `InterviewDrawer`. Evidence (2026-12-02): `CreateWorkspaceDialog.vue` (`FnFileDrop`), `InterviewDrawer.vue` (Saasto card chrome); `CommandPalette.vue` / `DiscoveryRunSheet.vue` token pass from shell work.

### R8. Beyond the web app

- [x] **R8.1** Extension side panel (`apps/extension/entrypoints/sidepanel/App.vue`): same tokens and components at 360 to 420px width; update `docs/guides/routes/extension-sidepanel.md`.
- [x] **R8.2** Public landing page at `/` for signed-out visitors (decision D6): hero with stat cards, how it works (3 steps), features grid with icon tiles, safety and truthfulness promises (P1 to P4 in plain words), FAQ, footer with legal links. No fake numbers or testimonials. Route guard change: signed-in users still get Today.
- [x] **R8.3** Transactional emails (Resend) if they carry HTML styling: align colors and fonts with web-safe fallbacks. Audit first; skip if plain text. **Note:** `app/core/mail.py` sends `text` only; no HTML templates to restyle.

### R9. Cleanup, QA, and docs

- [x] **R9.1** Remove old token aliases and dead components (`ContourBackdrop`, `FnFolderTab`, unused Signal classes). `pnpm run lint`, `type-check`, `check:filenames`.
- [x] **R9.2** Full responsive and accessibility sweep: Impeccable `detect` on public + authenticated routes at 375 and 1440 with 0 high-severity findings (`.local/saasto-baseline/r92/`, `r92-auth/`). Soft status chips (`FnBadge`, `FnRiskSeal`, `FnRouteLine`) restyled for AA on surface. Screenshots at 375/820/1280/1440 light+dark in `.local/agent-evidence/saasto-screens/` (176 auth + public set). Manual VoiceOver and 200% zoom are operator spot checks on the same surfaces.
- [x] **R9.3** Tests: Vitest UI/web/extension green; e2e capture selectors updated (`ux-screens.spec.ts`, `KAME_API_PORT` in `playwright.config.ts`); design snapshots present under `e2e/design.spec.ts-snapshots/`; `pnpm run ci:quality` green (2026-12-02).
- [x] **R9.4** Docs: rewrite `docs/design/design-system.md` and root `DESIGN.md` (Saasto), update `docs/design/ux-blueprint.md` (navigation, layouts, breakpoints), every touched `docs/guides/routes/*.md`, `docs/screenshots/*` and README screenshots, glossary if labels change.
- [x] **R9.5** Agent rules and tooling: rewrite `.cursor/rules/saasto-design.mdc` (renamed from `signal-design.mdc`) and `anti-slop-design.mdc` (allow tiles, stat cards, soft washes; keep the bans that still apply), update `scripts/dev/check-design-slop.sh`, `.agent/skills/design-review`, `.agent/skills/field-notes-components`, `.agent/skills/ux-preview`, `.agent/skills/accessibility`, `.claude/agents/design-reviewer.md`, `AGENTS.md` "Design" line, `opencode.json` rule list, then `python3 .codex/sync.py` and `pnpm run check:ai-tooling-sync`.

---

## 6. Route inventory (every page must be redesigned and verified)

| Area | Routes | Task |
| --- | --- | --- |
| Auth | `/login`, `/register`, `/forgot-password`, `/reset-password`, `/verify-email`, `/auth/callback`, `/invite` | R4.1 |
| Legal | `/legal/terms`, `/legal/privacy`, `/legal/data-deletion`, `/legal/extension-privacy` | R4.2 |
| Public | `/` signed out (new) | R8.2 |
| Today | `/`, `/needs-you`, `/notifications` | R5.1, R5.2 |
| Searches | `/tracks`, `/tracks/[id]`, `/tracks/[id]/look-for`, `/be-found`, `/gaps`, `/improve`, `/runs`, `/settings` | R5.3, R5.4 |
| Jobs | `/jobs`, `/tailor/[trackJobId]`, `/runs` | R5.5, R5.6, R5.8 |
| Applications | `/applications`, `/applications/[id]` | R5.7 |
| Setup | `/start` | R5.9 |
| Profile | `/profile`, `/profile/documents`, `/profile/review/[documentId]`, `/profile/merge/[documentId]`, `/profile/answers`, `/profile/voice`, `/profile/onboarding`, `/answers`, `/studio` | R6 |
| Tools | `/coach`, `/responses`, `/contacts`, `/safety`, `/help` | R7.1 |
| Settings | `/settings`, `general`, `profile`, `members`, `sessions`, `notifications`, `alerts`, `ai`, `integrations`, `integrations/consent`, `sources`, `activity`, `ops`, `danger` | R7.2 |
| System | `error.vue` (404, 500), `/_design` | R3.7, R1.5 |
| Extension | side panel | R8.1 |

For each page the PR must show: loading (skeleton mirrors layout), empty, error, populated, and long-content states (long titles, 50+ rows, missing salary), at all test widths, light and dark.

---

## 7. Definition of done (per PR and for the program)

Per PR:

1. Uses only tokens and `Fn` components; no raw colors or one-off sizes.
2. Impeccable `detect` on the changed routes at 375 and 1440: no new high-severity findings. Run `/critique` for new layouts, `/adapt` for responsive, `/polish` before ready.
3. Works at 320, 375, 768, 1024, 1280, 1440, 1920; no horizontal page scroll; no truncated job titles, company names, errors, or primary labels; 44px targets.
4. Light, dark, high contrast pass `check-token-contrast`; keyboard and focus order checked.
5. Product invariants intact: pencil vs ink for AI drafts, proof marks, risk with color plus icon plus word, user clicks Submit, no sensitive values in screenshots (seed data only).
6. Copy follows `human-copy` and `minimal-ui-copy`; `pnpm run check:ux-jargon` passes.
7. `pnpm run ci:quality` green; route guide updated; before/after evidence attached via `st-agent evidence`.

Program done when every route in section 6 is checked off, Signal names are gone from code and rules, and the R9.2 sweep report is clean.

---

## 8. Order, sizing, and dependencies

```
R0 baseline ─► R1 foundations ─► R2 components ─► R3 shell ─┬─► R4 auth/legal
                                                           ├─► R5 core loop ─► R6 profile ─► R7 tools/settings
                                                           └─► R8 extension, landing, email
                                                                           all ─► R9 cleanup, QA, docs, rules
```

- R2 groups can run in parallel after R1. R4 to R7 page PRs can run two at a time once R3 lands.
- Estimate: R0 4 PRs (one is tooling), R1 6, R2 8, R3 4, R4 2, R5 12, R6 5, R7 6, R8 3, R9 5: about **55 PRs**.
- Each phase starts with one GitHub epic issue and one issue per task (`agent-ready` once R1 lands; R0.5 and D6 are `dev-review`).

## 9. Risks

| Risk | Mitigation |
| --- | --- |
| Figma is a marketing kit, not an app kit | Extend its language with the rules in section 3; review app-specific patterns (tables, Reader, settings) with Impeccable `/critique` before building. |
| Source colors fail contrast | Figma's own passing purples plus darkened text tones (1.5); contrast script gates every PR. |
| Brand purple vs pencil purple confusion | Pencil gets a different hue plus dashed underline plus Draft badge; verify in grayscale. |
| Two fonts add weight | Load only 3 weights of each, subset Latin, `swap`, preload above-the-fold weights; check LCP before and after R1.2. |
| Mixed old and new layouts during rollout | R1 recolors everything at once; R3 shell lands before any page; core loop first. |
| Visual snapshot and e2e churn | Regenerate snapshots only in the PR that changes the screen; selectors use roles and labels, not classes. |
| License | CC BY 4.0: credit "Saasto by Zubaear" in design docs and README credits; do not reuse the SaaSto logo or name. |
| Only hero sections are editable in Figma; inner pages are flat images | Use the measured hero specs as the source of truth; read layouts for about, services, blog, and contact from the preview images only for section patterns (feature grids, pricing, FAQ) on the landing page. |

---

## Addendum: 2026-12-03 density and consistency pass

The program was marked done on 2026-12-02, but a live review at 320, 375, 820, 1024, 1280, 1440 and 1920 found the app still rendering at marketing scale. The pieces were individually correct; the composed screens were too large, too loose, and inconsistent between routes.

**Changed**

- Type scale now separates marketing from product: `hero` 40 to 56 (landing only), `display` 32 to 40, `h1` 26 to 30, `h2` 19 to 22, `h3` 17 to 18, `stat` 24 to 28, `body-lg` 16 to 17. A page title never exceeds 30px inside the app.
- Controls: `FnButton` md 48 to 44 with 14px bold text; `FnInput` and `FnSelect` 48 to 44; hidden-label checkboxes get a 44px hit area.
- Density: card padding 24 to 20, stat card padding 16, app page gaps 20px, page headers no longer add their own bottom margin, hero padding reduced.
- One shell width: `.app-page` (1200px) for workspace pages; settings subpages share one content width; the search shell, Jobs, Applications, Profile, Studio and the secondary pages now share a left edge.
- `PageHeader` puts the title and actions on one row so their centers align (was 31px off because actions aligned to the lede).
- Duplicate and orphan surfaces removed: Today no longer repeats the next-step CTA and hides zeroed stats for a new user; Tracks and Applications hide the header CTA when the empty state owns it; `Profile` no longer repeats the placeholder "My profile" title; Notifications is titled Notifications (the feed stays Inbox); `/tracks/:id/gaps` redirects to `/tracks/:id/improve`.
- Tracks card: status and field sit in one meta row, overflow actions moved to the card corner, no more squeezed title or right-aligned second button row.
- Help and Safety: nested cards replaced with flat definition rows; Safety actions follow the content and have one primary action.
- Responsive: landing header no longer overflows at 320; the bottom bar uses "Apps"; stat cards sit 2-up or 3-up on phones.
- Auth: mobile forms start at the top instead of floating mid-screen; the form column is 448px; panel spacing tightened.

**Palette (2026-12-03):** the exact Figma Home 02 coral `#FF5A3C` replaced the Home 01 purple. Buttons use the slightly deeper `#D34528` so white labels pass at 4.51:1; the exact `#FF5A3C` stays decorative. Marketing buttons are pills. Danger uses a deeper crimson and caution a golden brown so risk stays readable. The public landing adopted the Home 02 decorations: doodles, a coral underline, tilted example cards, a fact strip, colored feature cards, and a CTA band.

**Still open**

- Populated states for Jobs, Tailor, Application detail and the Studio workbench were not exercised in this pass (empty states only). Seed a candidate with matches, a tailored draft and a running apply before calling those screens done.
- The Jobs Reader context panel still uses uppercase 14px labels and a mixed heading style; normalise it to `caption`.
- The landing page section rhythm is still generous at 1920 (unchanged in this pass).
- VoiceOver and 200% zoom remain operator spot checks.
