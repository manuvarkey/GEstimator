/** Exercise report disclosures with the real backend; native WebKit covers the renderer abort. */
import { expect, test, type Page } from "@playwright/test";
import { execFileSync } from "node:child_process";
import { resolve } from "node:path";
import { directory, openFixture, python, useWorkspaceHarness } from "./workspaceHarness";

useWorkspaceHarness();

async function openReports(page: Page) {
  const path = resolve(directory, "disclosures.eproj");
  execFileSync(python, ["-m", "modern.e2e.create_fixture", path], { cwd: resolve("..") });
  await openFixture(page, path);
  await page.locator("#view-reports").click();
  const report = page.getByRole("region", { name: "Report workspace" });
  await expect(report.getByLabel("Report title", { exact: true })).toBeVisible();
  return report;
}

test("Reports disclosures remain exclusive and preserve edits across view switches", async ({ page }) => {
  const report = await openReports(page);
  const title = report.getByLabel("Report title", { exact: true });
  await title.fill("Disclosure report");
  for (let cycle = 0; cycle < 4; cycle++) {
    for (const summary of await report.locator("summary").all()) {
      if (await summary.isVisible()) await summary.click();
    }
    expect(await report.locator('details[name="report-settings"][open]').count()).toBeLessThanOrEqual(1);
    await page.locator("#view-schedule").click();
    await expect(report).not.toBeVisible();
    await page.locator("#view-reports").click();
    await expect(report).toBeVisible();
  }
  const details = report.locator("details.settings-group").first();
  const toggle = details.locator(":scope > summary");
  if (await details.evaluate((element: HTMLDetailsElement) => element.open)) await toggle.click();
  await expect(title).not.toBeVisible();
  await toggle.focus();
  await toggle.press("Enter");
  await expect(title).toBeVisible();
  await expect(title).toHaveValue("Disclosure report");
});

for (const host of ["Program Settings", "Reports"]) {
  test(`${host} facing editor preserves source through repeated mode and disclosure changes`, async ({ page }) => {
    await page.setViewportSize({ width: host === "Program Settings" ? 820 : 1600, height: 1000 });
    async function openHost() {
      if (host === "Reports") return openReports(page);
      await page.getByRole("button", { name: "Application menu", exact: true }).click();
      await page.getByRole("menuitem", { name: "Program settings…", exact: true }).click();
      const settings = page.getByRole("dialog", { name: "Program settings", exact: true });
      await settings.getByRole("tab", { name: "Estimate defaults", exact: true }).click();
      return settings;
    }
    const root = await openHost();
    if (host === "Reports") await page.locator("html").evaluate((element) => (element.dataset.theme = "dark"));
    const facing = root.locator(".facing-editor");
    const summary = facing.locator("summary");
    await summary.click();
    const visual = facing.getByRole("textbox", { name: "Facing page text", exact: true });
    const source = facing.getByRole("textbox", { name: "Facing page HTML", exact: true });
    await expect(visual).toBeVisible();
    await facing.getByRole("button", { name: "Advanced HTML", exact: true }).click();
    const original = await source.inputValue();
    const markup = "<p>Disclosure <strong>cover</strong></p>";
    await source.fill(markup);
    await facing.getByRole("button", { name: "Rich text", exact: true }).click();
    await expect(visual).toHaveText("Disclosure cover");
    await visual.scrollIntoViewIfNeeded();
    await page.screenshot({ path: `test-results/facing-${host === "Reports" ? "dark" : "compact-light"}.png` });

    for (let cycle = 0; cycle < 8; cycle++) {
      await facing.getByRole("button", { name: "Advanced HTML", exact: true }).click();
      await expect(source).toHaveValue(markup);
      await facing.getByRole("button", { name: "Rich text", exact: true }).click();
      await expect(visual).toHaveText("Disclosure cover");
      await summary.click();
      await expect(visual).not.toBeVisible();
      await summary.press("Enter");
      await expect(visual).toHaveText("Disclosure cover");
    }
    if (host === "Program Settings") {
      await root.getByRole("button", { name: "Cancel", exact: true }).click();
      await expect(root).not.toBeVisible();
      await openHost();
      await summary.click();
      await facing.getByRole("button", { name: "Advanced HTML", exact: true }).click();
      await expect(source).toHaveValue(original);
      await root.getByRole("button", { name: "Cancel", exact: true }).click();
    } else {
      await page.locator("#view-schedule").click();
      await page.locator("#view-reports").click();
      await expect(visual).toHaveText("Disclosure cover");
    }
  });
}
