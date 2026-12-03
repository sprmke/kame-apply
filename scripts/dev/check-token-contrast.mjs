#!/usr/bin/env node
// Verifies WCAG contrast for Saasto token pairs in packages/ui/src/tokens.css.
// Themes are read from the CSS itself, so editing a token can never silently break contrast.
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const css = readFileSync(
  join(dirname(fileURLToPath(import.meta.url)), "../../packages/ui/src/tokens.css"),
  "utf8",
);

function body(needle, from = 0) {
  const i = css.indexOf(needle, from);
  if (i < 0) throw new Error(`token block not found: ${needle}`);
  let depth = 0;
  const start = css.indexOf("{", i);
  for (let j = start; j < css.length; j++) {
    if (css[j] === "{") depth++;
    if (css[j] === "}" && --depth === 0) return css.slice(start + 1, j);
  }
  throw new Error("unbalanced braces");
}

function parseDecls(block) {
  const out = {};
  for (const match of block.matchAll(/--([\w-]+):\s*([^;]+);/g)) {
    out[match[1]] = match[2].trim();
  }
  return out;
}

function resolve(theme, name, depth = 0) {
  if (depth > 8) throw new Error(`alias loop on --${name}`);
  const raw = theme[name];
  if (raw == null) return null;
  const varMatch = raw.match(/^var\(--([\w-]+)\)$/);
  if (varMatch) return resolve(theme, varMatch[1], depth + 1);
  return raw;
}

function parseColor(raw) {
  if (!raw) return null;
  const hex = raw.match(/^#([0-9a-fA-F]{6})$/);
  if (hex) {
    const n = parseInt(hex[1], 16);
    return {
      kind: "srgb",
      r: ((n >> 16) & 255) / 255,
      g: ((n >> 8) & 255) / 255,
      b: (n & 255) / 255,
    };
  }
  const oklch = raw.match(/^oklch\(\s*([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)/);
  if (oklch) {
    return { kind: "oklch", L: Number(oklch[1]), C: Number(oklch[2]), H: Number(oklch[3]) };
  }
  return null;
}

function oklchToLinear({ L, C, H }) {
  const h = (H * Math.PI) / 180;
  const a = C * Math.cos(h);
  const b = C * Math.sin(h);
  const l_ = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3;
  const m_ = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3;
  const s_ = (L - 0.0894841775 * a - 1.291485548 * b) ** 3;
  const clamp = (x) => Math.min(1, Math.max(0, x));
  return [
    clamp(4.0767416621 * l_ - 3.3077115913 * m_ + 0.2309699292 * s_),
    clamp(-1.2684380046 * l_ + 2.6097574011 * m_ - 0.3413193965 * s_),
    clamp(-0.0041960863 * l_ - 0.7034186147 * m_ + 1.707614701 * s_),
  ];
}

function toLinear(color) {
  if (color.kind === "oklch") return oklchToLinear(color);
  const channel = (c) => (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4);
  return [channel(color.r), channel(color.g), channel(color.b)];
}

const luminance = (color) => {
  const [r, g, b] = toLinear(color);
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
};

const ratio = (a, b) => {
  const [x, y] = [luminance(a), luminance(b)].sort((p, q) => q - p);
  return (x + 0.05) / (y + 0.05);
};

function themeFrom(block, base = {}) {
  return { ...base, ...parseDecls(block) };
}

const light = themeFrom(body("\n:root {", css.indexOf("@theme")));
const darkRule = themeFrom(body(':root[data-theme="dark"]'), light);
const dark = darkRule;
const hcLight = themeFrom(
  body(':root:not([data-theme="dark"]) {', css.indexOf("prefers-contrast: more)")),
  light,
);
const hcDark = themeFrom(
  body(':root:not([data-theme="light"]) {', css.indexOf("prefers-color-scheme: dark) and")),
  dark,
);

function colorOf(theme, name) {
  const raw = resolve(theme, name);
  const color = parseColor(raw);
  if (!color) throw new Error(`unparsed token --${name}: ${raw}`);
  return color;
}

// [foreground, background, minimum ratio, why]
const pairs = [
  ...["canvas", "surface", "surface-muted"].flatMap((bg) => [
    ["text", bg, 7, "body text"],
    ["text-secondary", bg, 4.5, "secondary text"],
    ["pencil", bg, 4.5, "AI draft text"],
  ]),
  ["text-muted", "canvas", 3, "placeholders (never essential info)"],
  ["primary-700", "canvas", 4.5, "links and active nav"],
  ["primary-700", "surface", 4.5, "links on panels"],
  ["on-brand", "primary-500", 4.5, "text on brand fills"],
  ["border-strong", "canvas", 3, "control borders"],
  ["border-strong", "surface", 3, "control borders on panels"],
  ...["success-700", "warning-700", "danger-700", "info-700"].flatMap((c) => [
    [c, "canvas", 3, "status glyphs and rules"],
    [c, "surface", 3, "status glyphs on panels"],
  ]),
  ["accent-700", "canvas", 4.5, "accent text"],
  ["accent-700", "surface", 4.5, "accent text on panels"],
];

let failures = 0;
for (const [name, theme] of [
  ["light", light],
  ["dark", dark],
  ["high-contrast light", hcLight],
  ["high-contrast dark", hcDark],
]) {
  for (const [fg, bg, min, why] of pairs) {
    if (resolve(theme, fg) == null || resolve(theme, bg) == null) {
      throw new Error(`missing token ${fg} or ${bg} in ${name}`);
    }
    const r = ratio(colorOf(theme, fg), colorOf(theme, bg));
    if (r + 1e-6 < min) {
      failures++;
      console.error(`FAIL ${name}: ${fg} on ${bg} = ${r.toFixed(2)}:1 (need ≥${min}:1 for ${why})`);
    }
  }
}

if (failures) {
  console.error(`\n${failures} contrast failure(s)`);
  process.exit(1);
}
console.log("OK — token contrast");
