import { test } from "@playwright/test";
import { mkdirSync } from "node:fs";
import { join } from "node:path";
import { open, signUp, uniqueEmail } from "./helpers";

// Baseline "before/after" capture for UX clarity and Saasto R0.3.
// Run: pnpm run capture:design-screenshots
// Output: .local/agent-evidence/saasto-screens/<route>-<width>-<theme>.png (gitignored via .local/)
test.skip(!process.env.CAPTURE_DESIGN_SCREENSHOTS, "set CAPTURE_DESIGN_SCREENSHOTS=1");

const OUT = join(__dirname, "../.local/agent-evidence/saasto-screens");

/** Section 6 public inventory (signed-out landing where noted). */
const PUBLIC_ROUTES = [
  ["landing", "/"],
  ["login", "/login"],
  ["register", "/register"],
  ["legal-terms", "/legal/terms"],
  ["design", "/_design"],
] as const;

/** Saasto §3.5 minimum widths for this pass; full sweep adds more in R9.2. */
const PUBLIC_WIDTHS = [
  { width: 375, height: 812 },
  { width: 1280, height: 900 },
] as const;

const APP = [
  ["today", "/"],
  ["tracks", "/tracks"],
  ["jobs", "/jobs"],
  ["applications", "/applications"],
  ["profile", "/profile"],
  ["answers", "/answers"],
  ["studio", "/studio"],
  ["responses", "/responses"],
  ["contacts", "/contacts"],
  ["safety", "/safety"],
  ["notifications", "/notifications"],
  ["settings", "/settings"],
  ["settings-ai", "/settings/ai"],
  ["settings-integrations", "/settings/integrations"],
  ["settings-notifications", "/settings/notifications"],
  ["settings-general", "/settings/general"],
  ["design", "/_design"],
  ["start", "/start"],
] as const;

const APP_WIDTHS = [375, 820, 1280, 1440] as const;

test("Saasto R0.3 public routes at 375 and 1280, light and dark", async ({ page }) => {
  mkdirSync(OUT, { recursive: true });

  for (const scheme of ["light", "dark"] as const) {
    await page.emulateMedia({ colorScheme: scheme, reducedMotion: "reduce" });
    for (const { width, height } of PUBLIC_WIDTHS) {
      await page.setViewportSize({ width, height });
      for (const [name, path] of PUBLIC_ROUTES) {
        await open(page, path);
        await page.evaluate(() => document.fonts.ready);
        await page.waitForTimeout(200);
        await page.screenshot({
          path: join(OUT, `public-${name}-${width}-${scheme}.png`),
          fullPage: true,
        });
      }
    }
  }
});

test("baseline captures for authenticated app routes", async ({ page }) => {
  mkdirSync(OUT, { recursive: true });
  test.setTimeout(180_000);
  const email = await signUp(page, uniqueEmail("ux-baseline"));

  await open(page, "/tracks");
  // Header CTA and empty-state card both use this label.
  await page.getByRole("button", { name: "New search" }).first().click();
  await page
    .getByLabel(/role|looking for|describe/i)
    .first()
    .fill("Customer support lead, remote");
  await page.getByRole("button", { name: "Create search", exact: true }).click();
  await page.waitForURL(/\/tracks\/[0-9a-f-]+/, { timeout: 30_000 });
  const trackId = page.url().split("/").pop()!;

  const appRoutes = [
    ...APP,
    ["track", `/tracks/${trackId}`],
    ["track-automation", `/tracks/${trackId}/settings`],
    ["track-history", `/tracks/${trackId}/runs`],
  ] as const;

  for (const scheme of ["light", "dark"] as const) {
    for (const width of APP_WIDTHS) {
      await page.emulateMedia({ colorScheme: scheme, reducedMotion: "reduce" });
      await page.setViewportSize({ width, height: 900 });

      for (const [name, path] of appRoutes) {
        await open(page, path);
        await page.evaluate(() => document.fonts.ready);
        await page.waitForTimeout(250);
        await page.screenshot({
          path: join(OUT, `${name}-${width}-${scheme}.png`),
          fullPage: true,
        });
      }
    }
  }

  // eslint-disable-next-line no-console
  console.log(`captures written for ${email} (search ${trackId}) → ${OUT}`);
});
