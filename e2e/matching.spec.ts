import { expect, test } from "@playwright/test";
import { open, signUp } from "./helpers";

test.describe("Phase 6 matching board", () => {
  test("jobs page loads and shows shortcuts help", async ({ page }) => {
    await signUp(page);
    await open(page, "/jobs");
    await expect(page.getByRole("heading", { name: "Jobs" })).toBeVisible();
    await expect(page.getByRole("combobox", { name: "Sort" })).toBeVisible();
    await page.keyboard.press("?");
    await expect(page.getByText("j/k move")).toBeVisible();
  });

  test("jobs filters open in a dropdown beside sort", async ({ page }) => {
    await signUp(page);
    await open(page, "/jobs");
    await page.getByRole("button", { name: /More filters/ }).click();
    const remote = page.getByRole("checkbox", { name: "Remote" });
    await expect(remote).toBeVisible();
    await remote.check();
    await page.keyboard.press("Escape");
    await expect(page.getByRole("button", { name: /More filters/ })).toContainText("1");
  });
});
