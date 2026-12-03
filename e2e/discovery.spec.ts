import { expect, test } from "@playwright/test";
import { open, signUp } from "./helpers";

test.describe("Phase 5 discovery", () => {
  test("run now appears on a track and sources settings loads for owner", async ({ page }) => {
    await signUp(page);
    await open(page, "/tracks");
    await page.getByRole("button", { name: "New search" }).click();
    await page.getByLabel("Name this search").fill("Software Engineer");
    await page.getByLabel("What role are you looking for?").fill("software engineer remote Python");
    await page.getByRole("button", { name: "Create search" }).click();
    await expect(page).toHaveURL(/\/tracks\/[0-9a-f-]+/);
    await expect(page.getByRole("button", { name: "Find jobs now" }).first()).toBeVisible();
    await page.getByRole("button", { name: "Find jobs now" }).first().click();
    await expect(page.getByRole("dialog")).toBeVisible();
    await expect(page.getByText(/Finding jobs|Searching company boards/i).first()).toBeVisible();
    await page.keyboard.press("Escape");
    await expect(page.getByRole("dialog")).toHaveCount(0);
    await page
      .getByRole("navigation", { name: "Search sections" })
      .getByRole("tab", { name: "How we work" })
      .click();
    await expect(page.getByText("Where we look", { exact: true }).first()).toBeVisible();
    await open(page, "/settings/sources");
    await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
  });

  test("jobs board seeds New from the URL", async ({ page }) => {
    await signUp(page);
    await open(page, "/tracks");
    await page.getByRole("button", { name: "New search" }).click();
    await page.getByLabel("Name this search").fill("Product Designer");
    await page.getByLabel("What role are you looking for?").fill("product designer remote");
    await page.getByRole("button", { name: "Create search" }).click();
    await expect(page).toHaveURL(/\/tracks\/[0-9a-f-]+/);
    const trackUrl = page.url();
    const trackId = trackUrl.match(/\/tracks\/([0-9a-f-]+)/)?.[1];
    expect(trackId).toBeTruthy();
    await open(page, `/jobs?track=${trackId}&status=new`);
    await expect(page.getByRole("tab", { name: "Not reviewed" })).toHaveAttribute(
      "aria-selected",
      "true",
    );
    await expect(page.getByText("No new matches").first()).toBeVisible();
  });
});
