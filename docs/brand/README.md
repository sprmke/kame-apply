# Approved option 04 identity

The approved image, not a hand-drawn approximation, is authoritative. It comes from option 04 of the original `exec-3d743910-b5b0-414f-b5f6-a9588b04498d.png` board. The supplied close-up shows that same artwork.

## Fidelity

`scripts/brand/source/approved-reference-crop.png` records the unmodified source region. `approved-icon.png` removes only the presentation canvas outside the tile; all opaque artwork pixels retain their source RGB values. The tile is **302 × 311**, deliberately not stretched into a generic square. Its original wing curvature, angle, color variation, and relative placement are preserved. Equal horizontal margins on the output square come from a half-source-pixel alignment correction. No guessed Bezier paths, corner radius, added rotation, or recoloring.

The SVG files embed the reference PNG to prevent geometry or color drift. They are **reference-backed SVGs, not newly drawn vector artwork**. The source artwork is 311 pixels tall; larger 512/1024/2048 exports are resampled and cannot add original detail. Two-tone and monochrome standalone marks use the extracted silhouette. The approved reference contains slight color variation, which is retained; displayed hex values are sampled metadata only.

## Regenerate

Run `pnpm run brand:assets`. Uses existing Playwright Chromium, or `BRAND_SHARP_MODULE` pointing to an installed Sharp entry point on sandboxed hosts. No new dependency. Generator plus source PNGs must travel together. Do not redraw icons independently.

## Coverage

- `apps/web/public/logo-mark.png` and `BrandMark.vue`: landing, footer, auth, navigation, error and legal pages.
- `docs/brand/logo-mark.png` and `logo-wordmark.png`: canonical documentation copies.
- Browser SVG/ICO/PNG, Apple touch sizes, Windows tiles, Android/PWA icons.
- Install icons use a full-bleed background and the same extracted wing artwork; the maskable version stays within the safe area.
- The wordmark is lowercase `kame apply` in Poppins Bold at 18px beside a 32px mark with a 6px gap. Use that casing in UI labels, browser titles, install prompts, emails, and lockups; prose may start a sentence with the same lowercase name.
- Extension toolbar and side-panel icons, without an extra CSS corner mask.
- OG, Twitter, light/dark lockups, square social export, push icon and monochrome badge.

Metadata preserves the current redesign's product copy, site URL, screenshots and UI theme color. Only the logo's actual pixels determine logo colors. `brand-preview.png` shows actual regenerated output.

activity-log: N/A — static identity assets only; no tenant data mutation.
