import { expect, test } from "@playwright/test";
import { useWorkspaceHarness } from "./workspaceHarness";

useWorkspaceHarness();

test("program settings survive repeated tab switches and Cancel discards the draft", async ({ page }) => {
  const settings = page.getByRole("dialog", { name: "Program settings", exact: true });
  async function openSettings() {
    await page.getByRole("button", { name: "Application menu", exact: true }).click();
    await page.getByRole("menuitem", { name: "Program settings…", exact: true }).click();
    await expect(settings.getByLabel("Currency code", { exact: true })).toBeVisible();
  }
  await openSettings();
  const currency = settings.getByLabel("Currency code", { exact: true });
  const originalCurrency = await currency.inputValue();
  await currency.fill(originalCurrency === "GBP" ? "USD" : "GBP");
  await settings.getByRole("tab", { name: "Estimate defaults", exact: true }).click();
  const title = settings.getByLabel("Program default Report title", { exact: true });
  const originalTitle = await title.inputValue();
  await title.fill("Unsaved settings tab draft");
  const headings = settings
    .locator("details")
    .filter({ has: page.getByText("Default block headings", { exact: true }) });
  await headings.locator("summary").click();

  const sections = [
    ["General", currency],
    ["MCP", settings.getByRole("checkbox", { name: "Enable the MCP server for AI assistants", exact: true })],
    ["Appearance", settings.getByLabel("Interface font face", { exact: true })],
    ["Estimate defaults", title],
    ["Default analysis template", settings.getByLabel("Default row 1 description", { exact: true })],
    ["Library Modify & Add", settings.getByLabel("Schedule rate multiplier", { exact: true })],
  ] as const;
  for (let cycle = 0; cycle < 5; cycle++) {
    for (const [name, control] of sections) {
      const tab = settings.getByRole("tab", { name, exact: true });
      await tab.click();
      await expect(tab).toHaveAttribute("aria-selected", "true");
      await expect(control).toBeVisible();
    }
  }
  await settings.getByRole("tab", { name: "Estimate defaults", exact: true }).click();
  await expect(title).toHaveValue("Unsaved settings tab draft");
  await expect(headings).toHaveAttribute("open", "");
  await settings.getByRole("tab", { name: "General", exact: true }).click();
  await expect(currency).toHaveValue(originalCurrency === "GBP" ? "USD" : "GBP");
  await settings.getByRole("tab", { name: "General", exact: true }).press("ArrowRight");
  await expect(settings.getByRole("tab", { name: "MCP", exact: true })).toBeFocused();
  await expect(settings.getByRole("tabpanel", { name: "MCP", exact: true })).toBeVisible();
  await expect(currency).not.toBeVisible();
  await settings.getByRole("button", { name: "Cancel", exact: true }).click();
  await expect(settings).not.toBeVisible();

  await openSettings();
  await expect(currency).toHaveValue(originalCurrency);
  await settings.getByRole("tab", { name: "Estimate defaults", exact: true }).click();
  await expect(title).toHaveValue(originalTitle);
  await expect(headings).not.toHaveAttribute("open", "");
  await settings.getByRole("button", { name: "Cancel", exact: true }).click();
  await expect(settings).not.toBeVisible();
});
