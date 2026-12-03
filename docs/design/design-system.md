# Design system: Saasto (Home 02 coral)

**Status:** Current (Home 02 coral palette, 2026-12-03) · **Implemented in:** `packages/ui/src/tokens.css` · **Plan:** `docs/workflow/done/saasto-redesign.md`

Kame Apply has its own visual identity. It must not look like the other Kame apps. **Saasto Home 02** is a warm, clear workspace: white surfaces on a soft cream canvas, coral brand, golden accent, multicolor tile cards, and stat cards for numbers you can see. Documents and decisions still get the space; chrome stays calm.

**Source credit:** Visual language adapted from the Figma community file [Saasto](https://www.figma.com/community/file/1202426685198179521/saas-app-website-i-saasto) by **Zubaear** ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). The product brand remains **Kame Apply** only. Do not use the "SaaSto" name, logo, or marketing copy from the kit.

| Other Kame apps | Kame Apply (Saasto) |
| --- | --- |
| React + shadcn/Radix default look | Vue + Reka UI with `Fn*` components |
| Cool blue-grey admin kits | Cream canvas, white cards, **coral** primary |
| Plus Jakarta Sans, IBM Plex | **Poppins** (headings, stats) + **Nunito Sans** (UI, documents) |
| Lucide icons | **Phosphor** (Regular; Duotone in icon tiles and empty states) |
| KPI tile grid dashboards | Sidebar or icon rail + **Reader** + **stat cards** on Today |
| Flat gray admin chrome | Soft **wash-hero** zones, icon tiles, outlined secondaries |

## 1. Concept

A job search is a series of decisions, not a dashboard to admire. The interface should feel like a helpful workspace: postings and resumes are the documents; the shell is warm but quiet; the next action is obvious.

Three ideas run through every screen (unchanged from Signal):

1. **Documents are the hero.** Job postings and resumes get the widest column (`container-reading`, 72ch) and comfortable body type (`body-lg`, Nunito Sans 17 to 18px).
2. **Pencil vs ink.** Anything the AI drafted is shown in *pencil* (`--pencil`, dashed underline, optional Draft badge). Accepted content is normal *ink* (`--text`).
3. **Every claim has a proof mark.** AI reasons, resume lines, filled fields, and risk flags carry an evidence mark that reveals the source fact or posting quote.

## 2. Principles

1. **Warm and clear.** White surfaces, soft cream canvas, one coral brand, one golden accent, multicolor tile cards where identity or stats need color.
2. **One next action per view.** Filled primary (`primary-500`, white `on-brand` label). Secondary actions and standalone text actions are outlined (`1px primary` stroke). Only inline prose links use the text link style.
3. **Numbers you can see.** Key counts use **stat cards**: icon tile + Poppins **stat** number + label, not a buried sentence.
4. **Read first, act second.** Actions sit in a consistent context panel, sticky bar, or page header primary slot.
5. **Quiet automation, loud exceptions.** Background work is calm; only "Needs you" and danger use strong color and motion.
6. **Honest by design.** No fake precision, no dark patterns.
7. **Two channels for meaning.** Status and risk always pair color, glyph, and word (risk seals).
8. **Phone-first for decisions; desktop-first for editing.** Fluid between breakpoints (320 to 2560).
9. **44px minimum** touch targets.

## 3. Color tokens

Role names are canonical (`canvas`, `surface`, `text`, `primary`, tile hues, status). Old Signal aliases were removed in R9.1.

Contrast: body text ≥ 7:1, secondary ≥ 4.5:1, UI boundaries ≥ 3:1. `scripts/dev/check-token-contrast.mjs` gates CI. Button fills use **`primary-500` `#D34528`** with **white labels (4.51:1)**. The exact Figma coral **`primary-400` `#FF5A3C`** is decoration, underlines, and washes only; white on it is 3.10:1. Hover **`primary-600` `#C24127`**, links and active nav **`primary-700` `#A93720`**.

**Status stays separate from brand.** The brand is coral-orange, so danger uses a deeper crimson (`danger-700 #A21B1B`), caution uses a golden brown (`warning-700 #8C6A0A`), and success stays green. Every risk seal still pairs color with a glyph and a word.

### Light (`:root`)

| Token | Hex | Use |
| --- | --- | --- |
| `canvas` | `#FFF9F4` | App background (warm cream) |
| `surface` | `#FFFFFF` | Cards, header, sidebar |
| `surface-muted` | `#FDF0E8` | Table heads, tab tracks, recessed areas |
| `border` | `#F0DED2` | Hairlines, card borders |
| `border-strong` | `#A08B80` | Control borders (≥ 3:1) |
| `text` | `#211D3F` | Primary text (navy ink) |
| `text-secondary` | `#514C66` | Secondary text |
| `text-muted` | `#736E82` | Metadata, placeholders |
| `primary-50` … `primary-300` | `#FFF2ED` … `#FF9F85` | Soft surfaces, focus halo, selected row |
| `primary-400` | `#FF7A5C` | Decorative brand, charts, large display |
| `primary-500` | `#D34528` | Primary button fill |
| `primary-600` | `#C24127` | Hover / pressed |
| `primary-700` | `#A93720` | Links, active nav text |
| `on-brand` | `#FFFFFF` | White labels on coral fills |
| `accent-400` | `#F2B33D` | Highlights, badge fills (with dark text) |
| `accent-700` | `#8A5A00` | Accent text on cream |
| `pencil` | `#0E6B63` | AI drafts (teal ink, distinct from brand; dashed underline) |
| `tile-sky` | `#6DCBFF` | Icon tile / search hue |
| `tile-violet` | `#7B61FF` | Icon tile / search hue |
| `tile-blue` | `#5A8DEE` | Icon tile / search hue |
| `tile-yellow` | `#FDB44B` | Icon tile / search hue |
| `tile-mint` | `#5BC8C4` | Icon tile / search hue |
| `feature-teal` / `feature-violet` | `#0E7C74` / `#5B45D6` | Landing feature-card fills only (white text) |
| `info-500` / `info-700` | `#2F80ED` / `#1872EB` | Info status |
| `success-500` / `success-700` | `#27AE60` / `#1E864A` | Success |
| `warning-500` / `warning-700` | `#E2B93B` / `#8C6A0A` | Caution |
| `danger-500` / `danger-700` | `#D64545` / `#A21B1B` | Danger |

**Tile rule:** fill is the tile hue at ~20% opacity; line icons use the full hue when decorative (`aria-hidden`) or a darkened tone when the icon alone carries meaning. Tile hues encode **search identity only**, never application status.

**State rule:** `info`, `success`, `warning`, `danger` tokens are for verdicts and status only, never decoration.

**Gradients:** allowed only as the fixed **`wash-hero`** utility (soft radial blobs under hero headers). Not on buttons, body text, or data surfaces. Disabled when `prefers-contrast: more`. Optional **`dots`** pattern in hero zones only.

### Dark

Derived from warm brown-black, not pure black: `canvas` `#171210`, `surface` `#201916`, `surface-muted` `#2A211D`, `text` `#FBF3EE`, raised `primary-500` `#D34528` with white `on-brand`; bright `primary-400` `#FF8A70` is decoration only. Shadows drop; borders carry structure. High-contrast theme tightens borders and text further (see `tokens.css`).

### One brand fill per view

The primary action is the only large filled coral control. Active nav may use `primary-50` surface and `primary-700` text, or an icon tile on the active item. Do not stack multiple filled primaries in one view.

### Dark theme

Dark mode uses neutral slate surfaces, not warm brown: canvas `#0f1115`, surface `#171a20`, muted surface `#20242b`, borders `#2c313a`. Text is `#f5f6f8`, `#c6cbd4`, and `#9aa2ae`. The brand scale lifts to coral `#ff8a70` with dark `on-brand` labels so primary fills, active nav, and links stay readable. Status hues keep their meaning. Teal, violet, and sky tiles stay token-based. Dialogs, sheets, and the command bar use a black scrim in both themes, never a light wash.

## 4. Typography

Google Fonts: **Poppins** (500, 600, 700) for display and headings; **Nunito Sans** (400, 600, 700) for UI and long reading. `font-display: swap`; preload above-the-fold weights. Tabular numerals on all data (`stat`, scores, IDs, timestamps).

Fluid scale (`clamp` between 375 and 1440) via `@theme`:

| Token | Size (375 → 1440) | Family | Use |
| --- | --- | --- | --- |
| `hero` | 40 → 56 | Poppins 700 | Public landing hero only |
| `display` | 32 → 40 | Poppins 700 | Rare in-app emphasis |
| `h1` | 26 → 30 | Poppins 600 | Page titles |
| `h2` | 19 → 22 | Poppins 600 | Section and feature titles |
| `h3` | 17 → 18 | Poppins 600 | Card titles, dense section heads |
| `h4` | 15 → 16 | Poppins 600 | Sub-sections, list titles |
| `stat` | 24 → 28 | Poppins 600, tabular | Stat cards, grade rings, scores |
| `body-lg` | 16 → 17 | Nunito Sans 400 | Postings, resumes, long reading |
| `body` / `body-strong` | 16 | Nunito Sans | Default UI; labels and list titles bold |
| `small` / `caption` | 14 / 13 | Nunito Sans | Meta, helpers, badges, table heads (sentence case) |

App screens stay dense: a page title never exceeds 30px and `display` is reserved for rare emphasis. Marketing surfaces use `hero`. Utility sizes `text-sm` (14px), `text-base` (16px), etc. remain for dense UI. No third typeface.

## 5. Iconography and imagery

- **Phosphor** via `@nuxt/icon`: Regular in chrome, **Duotone** inside icon tiles. Default 20px; 24px in tiles; 16px dense.
- **Icon tiles:** rounded square at **`radius-tile` (31% of size)**; tinted secondary fill; soft `shadow-tile`. Sizes 48, 64, 128 per layout.
- **No stock illustrations** on working screens. The landing illustrations are authored SVG, not downloaded stock. Empty states use a large icon tile. Auth, onboarding, and the public landing page may each use one open-licensed illustration recolored to tokens (no SaaSto art).
- **No emoji** in chrome. No sparkle icons for AI; use pencil text and proof marks.

## 5b. Brand assets

The approved option 04 artwork is the source of truth for its rounded rectangle, wing curves, angle, color variation, and placement. Do not redraw it or substitute UI palette tokens. `BrandMark.vue` renders `logo-mark.png`; all browser, install, extension, and social exports derive from the same reference-backed master. See [`docs/brand/README.md`](../brand/README.md) for provenance and regeneration.

- The wordmark is lowercase `kame apply`, set in Poppins Bold at 18px beside a 32px mark with a 6px gap. Do not title-case it in UI or metadata.
- Keep clear space at 25% of the mark width and a minimum size of 16px.
- Never rotate, recolor, outline, or add effects.
- Social and store previews use the cream field, not the dark theme.

## 6. Shape, elevation, and decoration

| Token | Value | Use |
| --- | --- | --- |
| `radius-sm` | 10px | Chips, badges |
| `radius-md` | 12px | Inputs, buttons at 44 to 48px |
| `radius-lg` | 15px | Large buttons (52px+) |
| `radius-xl` | 20px | Cards, panels |
| `radius-2xl` | 24px | Dialogs, sheets |
| `radius-tile` | 31% | Icon tiles |

Shadows (light theme): `shadow-tile`, `shadow-card`, `shadow-float`, `shadow-float-left`, `shadow-control`, `shadow-button`. Cards also keep a 1px `border` hairline on the cream canvas. **No nested cards** in the Reader context panel; use flat lists and badges.

**Buttons (Saasto Home 02 specs, adapted):** primary fill `primary-500` with navy `on-brand` label; secondary 1px `primary-500` stroke, no fill; sm 40px visual with 44px hit area, md 44px, lg 52px. App controls use `radius-md`; marketing buttons (landing header, hero, CTA) use the Figma pill (`FnButton shape="pill"`).

**Motion:** `--dur-steady` 180ms, `--ease-steady` and `--ease-out-soft`. Meaningful only: pencil to ink, route line advance, Needs-you settle, live handoff. `prefers-reduced-motion` sets duration to 0ms.

## 7. Spacing, grid, containers

- Base unit `--spacing: 4px`; 8px rhythm.
- App pages use a 20px block gap (`gap-5`) between the header and sections. Landing sections use 112px on phones and 160px on desktop, with a continuous surface after the hero.
- 12-column grid, 24px gutters (16px under 640px).
- `app-page` 1200px (every workspace page; the app shell already supplies side gutters) · `container-content` 1280px (public and full-bleed) · `container-reading` 72ch · `container-form` 640px · `container-wide` 1600px (Reader, tables). Side padding via `clamp(1rem, …, 2.5rem)`.
- Page headers share `PageHeader`: title and actions on one row (centered against each other), lede on the next. No page adds its own header margin.

## 8. Breakpoints and test widths

| Name | Min width | Layout intent |
| --- | --- | --- |
| base | 0 | Single column, bottom bar, sheets |
| `sm` | 640px | Two-up cards, wider forms |
| `md` | 768px | Tablet portrait; two-pane where useful |
| `lg` | 1024px | **Icon rail** sidebar (80px), **two-pane Reader** |
| `xl` | 1280px | Full sidebar (264px), **three-pane Reader** |
| `2xl` | 1536px | Wider content; context panels open by default |
| `3xl` | 1920px | Cap content width; center; no stretched lines |

**Required test widths:** 320, 375, 414, 768, 820, 1024, 1280, 1440, 1920, 2560, light and dark, plus 200% zoom and landscape phone (844×390).

## 9. Layouts

- **Page width:** every route fills the shared `app-page` container (`max-width: 75rem`, centered) and does not add its own page-level max width. Cards, forms, and tables stretch to that width. Long prose may use `max-w-prose` inside a card; dialogs and focused consent or auth screens may stay narrow.
- **App shell:** sidebar 264px at `xl+`, **80px icon rail** at `lg` (tooltips, expand on toggle), off-canvas drawer below `lg`. At `xl` a 28px circular handle sits on the sidebar's right border beside the logo; it shows a left chevron to collapse and a right chevron to expand, with a 44px hit area. In the icon rail, Tools opens a right-side flyout with labels only, so a submenu never wraps inside 80px. Topbar: workspace switcher, wide command search, theme switch, notifications, profile. Sticky with soft shadow on scroll.
- **Mobile bar (5 tabs):** Today · Searches · Jobs · Applications · More. Safe-area padding; active pill; badges on Today / Needs you where applicable.
- **Reader:** at `xl`, list · document · context (inside `container-wide`). At `lg`, list + document; context in a side sheet. Below `lg`, stacked: list, then full-screen document with sticky action bar. **One primary action** in context (e.g. Tailor resume); shortlist/skip as secondary icon buttons; remainder in a menu.
- **Today (Brief):** optional `wash-hero` on greeting; **stat row** (New matches, Needs you, Applied, Interviews) as stat cards; one next-step hero card; two columns at `xl`.
- **Workbench:** tailor and studio. Document center, change ledger (pencil items), preview.
- **Auth layout:** split form on cream with a soft coral shape; the brand panel carries the proof points, a trophy and target, and two floating example cards (match and draft). The panel hides under `lg` and the form starts at the top on phones.
- **Public landing (Home 02):** cream `wash-hero` hero with a coral hand-drawn underline and star / squiggle / triangle doodles. Two tilted phone mockups sit at the edges from 1360px and tuck under a curved white fact strip. Below: one continuous white surface with no alternating section bands. Three saturated feature cards (teal, violet, coral) carry colored shadows, a Reader showcase floats with a risk card, a flow section holds a dashboard mock, a real source wall, an inset principle quote panel, promises, FAQ, and a floating coral CTA card. Soft colored circles sit behind sections as backdrops. The landing header is seamless with the cream hero at the top and turns white with a hairline after 8px of scroll. The Home 02 illustration set is authored SVG: trophy, dart target, search scroll, heart badge, glossy 3D icon tiles, and pointing-hand tiles. All are token-colored. Landing section headings use Poppins 700 to match the Figma; app section headings stay at 600. Phone and dashboard illustrations are decorative examples; the page uses no invented user counts, logos, or testimonials.
- **Settings:** grouped sub-nav column at `xl`; sheet below.

## 10. Components (`packages/ui`, `Fn` prefix)

Rebuild on Saasto tokens. Signature components keep **meaning**, new **look**:

| Component | Behavior |
| --- | --- |
| `FnPencilText` | Pencil color, dashed underline, small Draft badge; accepted = ink |
| `FnProofMark` | Coral-tint pill, quote icon; popover shows source |
| `FnRiskSeal` | State color at 12% tint, deep text, icon + word (Clear / Caution / High risk) |
| `FnGradeRing` | Donut in primary; Poppins stat number; 40 / 64 / 96 |
| `FnRouteLine` | Horizontal stepper with icon tiles per stage; vertical under `md` |
| `FnIconTile` | Five tile hues, three sizes |
| `FnStatCard` | Icon tile + stat number + label + optional trend |
| `FnSectionCard` | Title, intro, body, summary, More options fold |
| `FnEmptyState` | Icon tile, one line, one action |

Folder-tab chrome retires into **segmented** sub-nav where needed. Tables: sticky header, `stack` card mode under 640px, tabular numerals.

Full inventory and states: `/_design` living style guide.

## 11. Copy and voice

Plain, warm, direct. Short labels. No hype, exclamation marks, or em dashes. Errors say what happened and what to do next. AI output is a draft until accepted. See `.cursor/rules/ui-minimal-copy.mdc` and `human-copy.mdc`.

## 12. Accessibility

WCAG 2.2 AA. 44px targets. Visible 2px primary focus ring with `primary-100` halo. Two channels for meaning. Skip link. Keyboard overlays. Table captions; charts with table view. `wash-hero` off in high contrast.

## 13. Do and don't

**Do**

- Use only `tokens.css` and `Fn*` components.
- Give documents the widest column.
- One filled primary per view.
- Use stat cards and icon tiles for counts and search identity.
- Keep pencil vs ink, proof marks, and risk seals.

**Don't**

- Reuse another Kame app's look.
- Use the SaaSto product name or logo.
- Put gradients on buttons or data.
- Use tile or state colors for the wrong semantics.
- Nested cards in Reader context.
- Sparkles for AI; color-only status.
- Truncate job titles, company names, errors, or primary labels.

## Loading and skeletons

Unchanged policy: mirror destination layout, one transition, skeleton then empty, stable chrome, quiet pulse, `FnSkeletonGroup` for `aria-busy`. See prior Signal doc for component table (`FnSkeleton`, `SkeletonSectionCard`, `SkeletonTable`).

## Program decisions (D1–D8)

| ID | Decision |
| --- | --- |
| D1 | Ship incrementally on `main`; R1 recolors globally, then layout page by page |
| D2 | **Kame Apply** brand and mark in Home 02 coral; never **SaaSto** |
| D3 | Home 02: coral primary + golden accent (2026-12-03, replaces Home 01 purple) |
| D4 | Dark and high-contrast themes kept |
| D5 | Illustrations only on auth, onboarding, landing |
| D6 | Public landing at `/` for signed-out users; signed-in → Today |
| D7 | Role token names; Signal aliases removed in R9.1 |
| D8 | Impeccable critique tooling wired for design QA |