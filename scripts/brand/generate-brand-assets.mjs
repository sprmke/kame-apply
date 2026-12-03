/** Approved option 04. Reference image master for web, browser, extension and sharing. */
import { mkdir, writeFile, readFile } from "node:fs/promises";
import { dirname, resolve, join } from "node:path";
import { fileURLToPath } from "node:url";
import { chromium } from "@playwright/test";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "../..");
const web = join(root, "apps/web/public");
const brand = join(web, "brand");
export const colors = {
  tile: "#CD4421",
  ivory: "#FDF3EB",
  peach: "#F8AD8D",
  ink: "#302C29",
  canvas: "#FFF9F4",
};
// Preserve the approved artwork pixels. Do not replace these with guessed paths,
// a generic rounded rectangle, a palette approximation or a second rotation.
const source = join(root, "scripts/brand/source");
const dataImage = async (name) =>
  `data:image/png;base64,${(await readFile(join(source, name))).toString("base64")}`;
const [approvedIcon, approvedMark, approvedMono] = await Promise.all([
  dataImage("approved-icon.png"),
  dataImage("approved-mark.png"),
  dataImage("approved-mono.png"),
]);
const poppins = `data:font/woff2;base64,${(await readFile(join(source, "poppins-700.woff2"))).toString("base64")}`;
const fontFace = `@font-face{font-family:Poppins;src:url(${poppins}) format("woff2");font-weight:700;font-style:normal}`;
// Reference tile is 302 x 311. A half-source-pixel shift gives equal side margins
// on a square canvas without stretching its original rounded rectangular shape.
const referenceX = (0.5 * 512) / 311;
const imageBody = (href) =>
  `<image x="${referenceX}" y="0" width="512" height="512" href="${href}"/>`;
const mark = (mono) =>
  mono
    ? `<defs><mask id="approved-silhouette">${imageBody(approvedMono)}</mask></defs><rect width="512" height="512" fill="${mono}" mask="url(#approved-silhouette)"/>`
    : imageBody(approvedMark);
const svg = (body, w = 512, h = w) =>
  `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" role="img" aria-label="kame apply">${body}</svg>\n`;
const tile = (full = false, safe = false) =>
  svg(
    `${full ? `<rect width="512" height="512" fill="${colors.tile}"/>` : ""}${safe ? '<g transform="translate(51.2 51.2) scale(.8)">' : ""}${full ? mark() : imageBody(approvedIcon)}${safe ? "</g>" : ""}`,
  );
const inner = (s) => s.replace(/<\/?svg[^>]*>/g, "");
const lockup = (dark = false) =>
  svg(
    `${dark ? `<rect width="1100" height="220" fill="${colors.ink}"/>` : ""}<g transform="translate(20 20) scale(.3515625)">${inner(tile())}</g><text x="238" y="140" fill="${dark ? colors.ivory : colors.ink}" font-family="Poppins,Arial,sans-serif" font-size="100" font-weight="700" letter-spacing="-3">kame apply</text>`,
    1100,
    220,
  );
const social = (w, h, dark = false) =>
  svg(
    `<rect width="${w}" height="${h}" fill="${dark ? colors.ink : colors.canvas}"/><g transform="translate(80 72) scale(.28)">${inner(tile())}</g><text x="80" y="${h > 800 ? 470 : 335}" fill="${dark ? colors.ivory : colors.ink}" font-family="Poppins,Arial,sans-serif" font-size="86" font-weight="700" letter-spacing="-2">kame apply</text><text x="84" y="${h > 800 ? 550 : 408}" fill="${dark ? colors.ivory : colors.ink}" font-family="Arial,sans-serif" font-size="30">Find relevant jobs. Apply with confidence.</text><rect x="84" y="${h - 66}" width="100" height="8" rx="4" fill="${colors.tile}"/>`,
    w,
    h,
  );
const out = async (p, s) => {
  await mkdir(dirname(p), { recursive: true });
  await writeFile(p, s);
};
function ico(frames) {
  const b = Buffer.alloc(6 + 16 * frames.length);
  b.writeUInt16LE(1, 2);
  b.writeUInt16LE(frames.length, 4);
  let offset = b.length;
  frames.forEach(({ size, png }, i) => {
    const o = 6 + 16 * i;
    b[o] = b[o + 1] = size === 256 ? 0 : size;
    b.writeUInt16LE(1, o + 4);
    b.writeUInt16LE(32, o + 6);
    b.writeUInt32LE(png.length, o + 8);
    b.writeUInt32LE(offset, o + 12);
    offset += png.length;
  });
  return Buffer.concat([b, ...frames.map((f) => f.png)]);
}
// Optional native SVG renderer on sandboxed hosts; use an installed Sharp entry point.
const sharp = process.env.BRAND_SHARP_MODULE
  ? (await import(process.env.BRAND_SHARP_MODULE)).default
  : null;
const browser = sharp ? null : await chromium.launch({ headless: true });
try {
  const page = browser ? await browser.newPage({ deviceScaleFactor: 1 }) : null;
  const raster = async (source, w, h = w) => {
    if (sharp) return sharp(Buffer.from(source)).resize(w, h).png().toBuffer();
    await page.setViewportSize({ width: w, height: h });
    await page.setContent(
      `<style>html,body{margin:0;background:transparent}svg{display:block;width:${w}px;height:${h}px}${fontFace}</style>${source}`,
    );
    await page.evaluate(() => document.fonts.ready);
    return page.screenshot({ omitBackground: true, clip: { x: 0, y: 0, width: w, height: h } });
  };
  const png = async (p, s, w, h = w) => out(p, await raster(s, w, h));
  await out(join(brand, "kame-apply-icon.svg"), tile());
  await out(join(web, "favicon.svg"), tile());
  await out(join(brand, "kame-apply-mark.svg"), svg(mark()));
  for (const [name, color] of [
    ["white", "#FFFFFF"],
    ["dark", colors.ink],
    ["coral", colors.tile],
  ]) {
    await out(join(brand, `kame-apply-mark-${name}.svg`), svg(mark(color)));
    await png(join(brand, `kame-apply-mark-${name}-1024.png`), svg(mark(color)), 1024);
  }
  await png(join(brand, "kame-apply-mark-1024.png"), svg(mark()), 1024);
  await out(join(web, "safari-pinned-tab.svg"), svg(mark("#000000")));
  for (const n of [16, 32, 48, 96]) await png(join(web, `favicon-${n}.png`), tile(), n);
  const frames = [];
  for (const n of [16, 32, 48, 256]) frames.push({ size: n, png: await raster(tile(), n) });
  await out(join(web, "favicon.ico"), ico(frames));
  for (const n of [192, 512]) {
    await png(join(web, `icon-${n}.png`), tile(), n);
    await png(join(web, `icon-maskable-${n}.png`), tile(true, true), n);
  }
  for (const n of [512, 1024, 2048]) await png(join(brand, `kame-apply-icon-${n}.png`), tile(), n);
  for (const n of [120, 152, 167, 180])
    await png(join(brand, `apple-touch-icon-${n}.png`), tile(true), n);
  await png(join(web, "apple-touch-icon.png"), tile(true), 180);
  await png(join(brand, "kame-apply-app-store-1024.png"), tile(true), 1024);
  await png(join(web, "notification-icon.png"), tile(), 192);
  await png(join(web, "notification-badge.png"), svg(mark("#FFFFFF")), 96);
  for (const n of [144, 150, 310])
    await png(join(web, `mstile-${n}x${n}.png`), tile(true, true), n);
  await out(
    join(web, "browserconfig.xml"),
    `<?xml version="1.0"?><browserconfig><msapplication><tile><square150x150logo src="/mstile-150x150.png"/><TileColor>${colors.tile}</TileColor></tile></msapplication></browserconfig>`,
  );
  for (const dark of [false, true]) {
    const label = dark ? "dark" : "light";
    await out(join(brand, `kame-apply-lockup-${label}.svg`), lockup(dark));
    await png(join(brand, `kame-apply-lockup-${label}.png`), lockup(dark), 2200, 440);
  }
  await png(join(web, "og-image.png"), social(1200, 630), 1200, 630);
  await png(join(brand, "og-image-dark.png"), social(1200, 630, true), 1200, 630);
  await png(join(brand, "twitter-card.png"), social(1200, 600), 1200, 600);
  await png(join(brand, "social-square.png"), social(1200, 1200), 1200, 1200);
  for (const n of [16, 32, 48, 96, 128])
    await png(join(root, `apps/extension/public/icon/${n}.png`), tile(), n);
  await out(join(root, "apps/extension/public/brand/kame-apply-icon.svg"), tile());
  const preview = svg(
    `<rect width="1440" height="1040" fill="${colors.canvas}"/><text x="60" y="78" font-family="Arial" font-size="36" fill="${colors.ink}">kame apply · approved option 04</text><g transform="translate(60 126) scale(.65)">${inner(tile())}</g><g transform="translate(470 160) scale(.72)">${inner(lockup())}</g><g transform="translate(470 346) scale(.72)">${inner(lockup(true))}</g>${[16, 32, 48, 96].map((n, i) => `<g transform="translate(${60 + i * 142} 554) scale(${n / 512})">${inner(tile())}</g><text x="${60 + i * 142}" y="700" font-family="Arial" font-size="20" fill="${colors.ink}">${n}px</text>`).join("")}<g transform="translate(790 520) scale(.39)">${inner(tile(true, true))}</g><g transform="translate(1040 520) scale(.39)">${inner(tile(true))}</g><text x="790" y="760" font-family="Arial" font-size="22">Maskable safe area</text><text x="1040" y="760" font-family="Arial" font-size="22">Apple full bleed</text><text x="60" y="845" font-family="Arial" font-size="24" fill="${colors.ink}">Terracotta ${colors.tile} · Ivory ${colors.ivory} · Peach ${colors.peach}</text><text x="60" y="902" font-family="Arial" font-size="22" fill="${colors.ink}">Reference placement preserved · Approved image master · Original curves and colors</text>`,
    1440,
    1040,
  );
  await out(join(brand, "brand-preview.svg"), preview);
  await png(join(brand, "brand-preview.png"), preview, 1440, 1040);
  // Web UI references the exact same master as favicons and extension exports.
  await out(
    join(root, "apps/web/app/components/BrandMark.vue"),
    `<script setup lang="ts">\n/** Approved reference-backed identity. Regenerate with pnpm run brand:assets. */\nwithDefaults(defineProps<{ size?: number; wordmark?: boolean }>(), { size: 32, wordmark: false });\n</script>\n\n<template>\n  <span class="inline-flex items-center" :class="wordmark ? 'gap-1.5' : 'gap-2.5'">\n    <img src="/logo-mark.png" :width="wordmark ? 32 : size" :height="wordmark ? 32 : size" alt="" class="shrink-0" draggable="false" aria-hidden="true">\n    <span v-if="wordmark" class="font-display text-[1.125rem] leading-none font-bold tracking-[-0.01em] text-text">{{ $t("app.name") }}</span>\n  </span>\n</template>\n`,
  );
  await png(join(web, "logo-mark.png"), tile(), 1024);
  await png(join(root, "docs/brand/logo-mark.png"), tile(), 1024);
  await png(join(root, "docs/brand/logo-wordmark.png"), lockup(), 2200, 440);
  console.log("Generated approved option 04 assets.");
} finally {
  await browser?.close();
}
