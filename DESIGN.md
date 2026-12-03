# Design: Saasto for Kame Apply

Saasto is the current visual system. It replaces Signal. The product should feel warm, clear, and human: a job-search workspace with visible numbers and calm chrome, not a generic admin dashboard.

**Credit:** Layout and color patterns adapted from **Saasto** by Zubaear ([Figma community](https://www.figma.com/community/file/1202426685198179521/saas-app-website-i-saasto), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). **Kame Apply** is the only product name we ship. Never use the SaaSto name or logo.

**Concept:** Poppins + Nunito Sans, warm cream canvas, white surfaces, the Figma Home 02 coral family: bright `#FF5A3C` for decoration and `#D34528` for buttons with white labels, golden accent, multicolor tile cards, pill buttons on marketing surfaces, hand-drawn landing decorations. Documents and decisions get the space. Every screen has one obvious next action (filled primary). Pencil vs ink and proof marks stay mandatory.

Full spec: [`docs/design/design-system.md`](docs/design/design-system.md) · UX flows: [`docs/design/ux-blueprint.md`](docs/design/ux-blueprint.md) · Tokens: [`packages/ui/src/tokens.css`](packages/ui/src/tokens.css).

## Color

Use Tailwind classes mapped from CSS variables. No raw hex in app code.

| Token                                             | Role                              |
| ------------------------------------------------- | --------------------------------- |
| `canvas`                                          | App background (`#FFF9F4` light)  |
| `surface` / `surface-muted`                       | Cards, chrome / recessed areas    |
| `border` / `border-strong`                        | Hairlines / control borders       |
| `text` / `text-secondary` / `text-muted`          | Body hierarchy                    |
| `primary-500`                                     | Primary button fill (`#D34528`)   |
| `primary-600` / `primary-700`                     | Hover / links and active nav      |
| `primary-50` … `primary-400`                      | Surfaces, focus, decorative brand |
| `on-brand`                                        | Text on primary fills             |
| `accent-400` / `accent-700`                       | Golden highlight / accent text    |
| `pencil`                                          | AI drafts (`#0E6B63`)             |
| `tile-sky` … `tile-mint`                          | Search identity, icon tiles       |
| `info-*` / `success-*` / `warning-*` / `danger-*` | Status only                       |

One filled primary per view. Status and risk: color + glyph + word. Hero-only `wash-hero` utility; disabled in high contrast.

## Type

- **Poppins:** `display`, `h1`–`h4`, `stat` (tabular).
- **Nunito Sans:** `body-lg` for postings and resumes, `body` for UI.

## Shape and elevation

Radius: `radius-md` controls, `radius-xl` cards, `radius-2xl` dialogs, `radius-tile` on icon tiles. Shadows: `shadow-card`, `shadow-float`, `shadow-tile`; 1px `border` on cards. Optional `dots` pattern in hero zones only.

## Buttons

- **Primary:** `primary-500` fill, `on-brand` text, bold Nunito Sans, min 44px hit area.
- **Secondary:** 1px primary stroke, no fill, primary text.
- **Ghost / link:** `primary-700` text.
- **Danger:** deeper `danger-*` crimson, not brand coral.

## Layouts

- **Sidebar:** 264px labeled nav at `xl+`; **80px icon rail** at `lg`; drawer below `lg`.
- **Mobile bar:** 5 tabs (Today, Searches, Jobs, Applications, More).
- **Reader:** three panes at `xl`; **two panes at `lg`** (context in sheet); stacked on phone with sticky action bar.
- **Today:** stat cards + one next step; optional `wash-hero` on header.
- **Workbench:** document center, pencil ledger, preview.

Breakpoints: base · `sm` 640 · `md` 768 · **`lg` 1024** · `xl` 1280 · `2xl` 1536 · `3xl` 1920.

## Signature UI

Proof marks, pencil text, risk seals, grade rings, route lines (icon tiles per stage). AI is never implied by sparkle icons. Folder tabs retire into segmented sub-nav.

## Motion

180ms steady easing; soft ease-out for sheets and cards. Reduced motion = instant state change.

## Voice and a11y

Short plain copy. WCAG 2.2 AA, 44px targets, focus visible, test **320 through 2560** light/dark.

## Never

- Another Kame app's tokens or components.
- SaaSto as product branding.
- Gradients on buttons or tables.
- Card-in-card in Reader context, emoji in chrome.
- Color-only status.
