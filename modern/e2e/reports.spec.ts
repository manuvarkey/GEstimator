/** Compose and export reports through the real Python backend and native chooser adapter. */
import { test, expect, type Page } from "@playwright/test";
import { execFileSync } from "node:child_process";
import { readFile, writeFile } from "node:fs/promises";
import { resolve } from "node:path";
import {
  directory,
  call,
  python,
  openFixture,
  useWorkspaceHarness,
  nativeDialogResults,
  frontendCalls,
  holdNextRequest,
} from "./workspaceHarness";

useWorkspaceHarness();

async function openReport(page: Page, measurements = false, measurementCount = 1, parentContext = false) {
  const path = resolve(directory, "report.eproj");
  execFileSync(python, ["-m", "modern.e2e.create_fixture", path], { cwd: resolve("..") });
  if (measurements) {
    execFileSync(
      python,
      [
        "-c",
        `
import sys
from estimator.data.schedule import ScheduleDatabase, ScheduleItemModel
from estimator.data.measurement import MeasurementItemCustom, MeasurementItemHeading, RecordCustom
from estimator.undo import Stack
s = ScheduleDatabase(Stack())
s.open_database(sys.argv[1])
m = s.get_measurement()
if ${parentContext ? "True" : "False"}:
    s.insert_item(ScheduleItemModel("P", "Parent work", "", category="Work"))
    parent = s.ScheduleTable.get(code="P")
    s.ScheduleTable.update(parent=parent.id).where(s.ScheduleTable.code == "A").execute()
    m.append_item(MeasurementItemHeading(["Measurements category"]))
i = MeasurementItemCustom(plugin="_1_NLBH")
i.remark = "Measured foundation"
i.itemnos[0] = s.ScheduleTable.get(code="A").id
i.append_record(RecordCustom(["Foundation", "", "1", "2", "3", "4", ""], i.cust_funcs, i.total_func_item, i.columntypes))
m.append_item(i)
for repeat in range(${measurementCount} - 1):
    m.append_item(MeasurementItemCustom(i.get_model()[1], i.itemtype))
s.set_measurement(m)
s.close_database()
`,
        path,
      ],
      { cwd: resolve("..") },
    );
  }
  await openFixture(page, path);
  await page.locator("#view-reports").click();
  return page.getByRole("region", { name: "Report workspace" });
}

test("reports compose ordered sections and export matching HTML, Excel and available PDF", async ({ page }) => {
  test.setTimeout(90000);
  const report = await openReport(page);
  await expect(report.getByLabel("Output format").locator('option[value="pdf"]')).toBeDisabled();
  await report.getByLabel("Report title", { exact: true }).fill("<Project report>");
  await report.getByLabel("Organization", { exact: true }).fill("Engineering office");
  await report.getByLabel("Include signoff", { exact: true }).click();
  const reorderSchedule = report.getByRole("button", { name: "Reorder schedule", exact: true });
  await reorderSchedule.press("Alt+ArrowUp");
  await reorderSchedule.press("Alt+ArrowUp");
  await report.getByRole("button", { name: "Generate preview", exact: true }).click();
  const preview = page.frameLocator('iframe[title="Report preview"]');
  await expect(preview.getByRole("heading", { name: "<Project report>" })).toBeVisible();
  await expect(preview.locator("section h1")).toHaveText(["Schedule", "Abstract of estimate"]);
  await expect(preview.locator("section").first()).toContainText("20.00");
  await expect(report.getByRole("button", { name: "Export…", exact: true })).toBeEnabled();
  const htmlPath = resolve(directory, "report.html");
  nativeDialogResults.push(htmlPath);
  await report.getByRole("button", { name: "Export…", exact: true }).click();
  await expect(page.getByText(`Report exported: ${htmlPath}`, { exact: true })).toBeVisible();
  const html = await readFile(htmlPath, "utf8");
  expect(html).toContain("&lt;Project report&gt;");
  expect(html).toContain("20.00");
  expect(html).not.toContain('id="signoff"');
  await report.getByLabel("Output format").selectOption("xlsx");
  const excelPath = resolve(directory, "report.xlsx");
  nativeDialogResults.push(excelPath);
  await report.getByRole("button", { name: "Export…", exact: true }).click();
  await expect(page.getByText(`Report exported: ${excelPath}`, { exact: true })).toBeVisible();
  expect((await readFile(excelPath)).subarray(0, 2).toString()).toBe("PK");
  const pdfOption = report.getByLabel("Output format").locator('option[value="pdf"]');
  if (!(await pdfOption.isDisabled())) {
    await report.getByLabel("Output format").selectOption("pdf");
    const pdfPath = resolve(directory, "report.pdf");
    nativeDialogResults.push(pdfPath);
    await report.getByRole("button", { name: "Export…", exact: true }).click();
    await expect(page.getByText(`Report exported: ${pdfPath}`, { exact: true })).toBeVisible({ timeout: 60000 });
    expect((await readFile(pdfPath)).subarray(0, 5).toString()).toBe("%PDF-");
  }
  await page.screenshot({ path: "test-results/report-workspace-light.png", animations: "disabled" });
  await page.getByRole("button", { name: "Switch to dark theme" }).click();
  await page.setViewportSize({ width: 700, height: 900 });
  await expect(report.getByLabel("Report title", { exact: true })).toBeVisible();
  await expect(report.getByRole("button", { name: "Export…", exact: true })).toBeVisible();
  await page.screenshot({ path: "test-results/report-workspace-dark-narrow.png", animations: "disabled" });
});

test("reports preserve settings across views, reject stale previews and replace confirmed exports", async ({
  page,
}) => {
  const report = await openReport(page);
  const generate = report.getByRole("button", { name: "Generate preview", exact: true });
  const exportButton = report.getByRole("button", { name: "Export…", exact: true });
  await generate.click();
  await expect(exportButton).toBeEnabled();
  await report.getByLabel("Reference", { exact: true }).fill("REF-1");
  await expect(report.getByRole("status")).toContainText("out of date");
  await expect(exportButton).toBeDisabled();
  await generate.click();
  await expect(exportButton).toBeEnabled();
  await page.locator("#view-schedule").click();
  const quantity = page
    .locator('.project-view:visible .project-main-grid .tabulator-row [tabulator-field="qty"]')
    .last();
  await quantity.dblclick();
  await quantity.locator("input").fill("3");
  await quantity.locator("input").press("Enter");
  await expect(quantity).toHaveText("3");
  await page.locator("#view-reports").click();
  await expect(report.getByLabel("Reference", { exact: true })).toHaveValue("REF-1");
  await expect(report.getByRole("status")).toContainText("out of date");
  await expect(exportButton).toBeDisabled();
  await generate.click();
  await expect(report.locator(".report-summary")).toContainText("60.00");
  const path = resolve(directory, "existing.html");
  await writeFile(path, "original");
  nativeDialogResults.push(path);
  await exportButton.click();
  await expect(page.getByText(`Report exported: ${path}`, { exact: true })).toBeVisible();
  expect(await readFile(path, "utf8")).toContain("REF-1");
  await expect(report.getByLabel("Reference", { exact: true })).toHaveValue("REF-1");
  const before = frontendCalls.filter((entry) => entry.method === "report.export.start").length;
  nativeDialogResults.push(null);
  await exportButton.click();
  await expect(exportButton).toBeEnabled();
  expect(frontendCalls.filter((entry) => entry.method === "report.export.start")).toHaveLength(before);
});

test("reports handle busy previews and keep composition local to a project tab", async ({ page }) => {
  const report = await openReport(page);
  await report.getByLabel("Report title", { exact: true }).fill("First project report");
  const resume = await holdNextRequest(page, "report.preview");
  await report.getByRole("button", { name: "Generate preview", exact: true }).click();
  await expect(report.getByLabel("Report title", { exact: true })).toBeDisabled();
  await expect(report.getByRole("button", { name: "Generate preview", exact: true })).toBeDisabled();
  await resume();
  await expect(report.getByRole("button", { name: "Export…", exact: true })).toBeEnabled();
  const rail = page.getByRole("navigation", { name: "Open projects" });
  await rail.getByRole("button", { name: "New project tab", exact: true }).click();
  await expect(page.getByRole("region", { name: "Start an estimate" })).toBeVisible();
  await rail.getByRole("tab").first().click();
  await expect(report.getByLabel("Report title", { exact: true })).toHaveValue("First project report");
  await expect(report.getByRole("button", { name: "Export…", exact: true })).toBeEnabled();
});

test("reports include analyses, resources and usage with shared engine values", async ({ page }) => {
  const report = await openReport(page);
  for (const label of ["Include analyses", "Include resources", "Include resource usage"]) {
    await report.getByLabel(label, { exact: true }).click();
  }
  await report.getByRole("button", { name: "Generate preview", exact: true }).click();
  const preview = page.frameLocator('iframe[title="Report preview"]');
  await expect(preview.locator("section > h1")).toHaveText([
    "Abstract of estimate",
    "Signoff",
    "Schedule",
    "Analyses of rates",
    "Resources",
    "Resource usage",
  ]);
  const analyses = preview.locator("#analyses");
  await expect(analyses).toContainText("Stored schedule rate: 20");
  await expect(analyses).toContainText("Calculated analysis rate: 20.00");
  await expect(analyses.getByRole("cell", { name: "Material", exact: true })).toBeVisible();
  await expect(preview.locator("#resources")).toContainText("Materials");
  await expect(preview.locator("#resource_usage")).toContainText("2.0000");
  await expect(preview.locator("#resource_usage")).toContainText("20.00");
  const exportButton = report.getByRole("button", { name: "Export…", exact: true });
  await expect(exportButton).toBeEnabled();
  const htmlPath = resolve(directory, "complete.html");
  nativeDialogResults.push(htmlPath);
  await exportButton.click();
  await expect(page.getByText(`Report exported: ${htmlPath}`, { exact: true })).toBeVisible();
  const html = await readFile(htmlPath, "utf8");
  expect(html).toContain('href="#analyses:analysis:0"');
  expect(html).toContain('class="section" id="resources"');
  await report.getByLabel("Output format").selectOption("xlsx");
  const excelPath = resolve(directory, "complete.xlsx");
  nativeDialogResults.push(excelPath);
  await exportButton.click();
  await expect(page.getByText(`Report exported: ${excelPath}`, { exact: true })).toBeVisible();
  const titles = execFileSync(
    python,
    [
      "-c",
      "import sys,json;from openpyxl import load_workbook;w=load_workbook(sys.argv[1]);print(json.dumps([s['A1'].value for s in list(w)[2:]]));w.close()",
      excelPath,
    ],
    { cwd: resolve(".."), encoding: "utf8" },
  );
  expect(JSON.parse(titles)).toEqual([
    "Abstract of estimate",
    "Schedule",
    "Analyses of rates",
    "Resources",
    "Resource usage",
  ]);
  await analyses.getByRole("heading", { name: "Analyses of rates", exact: true }).scrollIntoViewIfNeeded();
  await page.screenshot({ path: "test-results/report-analyses.png", animations: "disabled" });
});

test("reports render measurement templates and editable plain-text notes", async ({ page }) => {
  const report = await openReport(page, true);
  await report.getByLabel("Include measurements", { exact: true }).click();
  await report.getByLabel("Include narrative", { exact: true }).click();
  await report
    .locator(".report-sections > li")
    .filter({ has: page.getByLabel("Include narrative", { exact: true }) })
    .locator("summary")
    .click();
  const notes = report.getByLabel("Notes text", { exact: true });
  await notes.fill("<Notes>\n=Office reference");
  await notes.press("Enter");
  await expect(notes).toHaveValue("<Notes>\n=Office reference\n");
  await report.getByRole("button", { name: "Generate preview", exact: true }).click();
  const preview = page.frameLocator('iframe[title="Report preview"]');
  await expect(preview.locator("#narrative")).toContainText("<Notes>");
  await expect(preview.locator("#narrative script")).toHaveCount(0);
  await expect(preview.locator("#measurements")).toContainText("Sl. No.");
  await expect(preview.locator("#measurements")).toContainText("Measured foundation");
  await expect(preview.locator("#measurements")).toContainText("24.0");
  await notes.fill("Updated notes");
  await expect(report.getByRole("button", { name: "Export…", exact: true })).toBeDisabled();
  await page.locator("#view-schedule").click();
  await page.locator("#view-reports").click();
  await expect(notes).toHaveValue("Updated notes");
  await report.getByRole("button", { name: "Generate preview", exact: true }).click();
  await expect(preview.locator("#narrative")).toContainText("Updated notes");
  await report.getByLabel("Output format").selectOption("xlsx");
  const path = resolve(directory, "notes.xlsx");
  nativeDialogResults.push(path);
  await report.getByRole("button", { name: "Export…", exact: true }).click();
  await expect(page.getByText(`Report exported: ${path}`, { exact: true })).toBeVisible();
  await page.screenshot({ path: "test-results/report-notes-light.png", animations: "disabled" });
  await page.getByRole("button", { name: "Switch to dark theme" }).click();
  await page.setViewportSize({ width: 700, height: 900 });
  await notes.scrollIntoViewIfNeeded();
  await expect(notes).toBeVisible();
  await page.screenshot({ path: "test-results/report-notes-dark-narrow.png", animations: "disabled" });
});

test("reports customize column order and page orientation without changing totals", async ({ page }) => {
  const report = await openReport(page);
  const schedule = report
    .locator(".report-sections > li")
    .filter({ has: page.getByLabel("Include schedule", { exact: true }) });
  await schedule.locator("summary").click();
  await schedule.getByLabel("schedule custom columns", { exact: true }).check();
  for (const name of ["Code", "Unit", "Rate"]) {
    await schedule.getByLabel(`Include schedule ${name} column`, { exact: true }).uncheck();
  }
  await schedule.getByLabel("Include schedule Remarks column", { exact: true }).check();
  const move = schedule.getByRole("button", { name: "Reorder schedule Amount column", exact: true });
  await move.press("Alt+ArrowUp");
  await move.dragTo(schedule.getByRole("button", { name: "Reorder schedule Description column", exact: true }));
  await schedule.getByLabel("schedule page orientation", { exact: true }).selectOption("landscape");
  await report.getByRole("button", { name: "Generate preview", exact: true }).click();
  const preview = page.frameLocator('iframe[title="Report preview"]');
  await expect(preview.locator("#schedule thead th")).toHaveText(["Amount", "Description", "Quantity", "Remarks"]);
  await expect(preview.locator("#schedule")).toHaveClass("section wide");
  await expect(report.locator(".report-summary")).toContainText("20.00");
  await report.getByLabel("Output format").selectOption("xlsx");
  const path = resolve(directory, "layout.xlsx");
  nativeDialogResults.push(path);
  await report.getByRole("button", { name: "Export…", exact: true }).click();
  await expect(page.getByText(`Report exported: ${path}`, { exact: true })).toBeVisible();
  const exported = execFileSync(
    python,
    [
      "-c",
      "import sys,json;from openpyxl import load_workbook;w=load_workbook(sys.argv[1]);s=w['Schedule'];print(json.dumps([[c.value for c in s[3]],s.page_setup.orientation,s['A4'].value]));w.close()",
      path,
    ],
    { cwd: resolve(".."), encoding: "utf8" },
  );
  expect(JSON.parse(exported)).toEqual([["Amount", "Description", "Quantity", "Remarks"], "landscape", 20]);
  await schedule.getByLabel("schedule page orientation", { exact: true }).selectOption("portrait");
  await expect(report.getByRole("button", { name: "Export…", exact: true })).toBeDisabled();
  await page.locator("#view-schedule").click();
  await page.locator("#view-reports").click();
  await expect(schedule.getByLabel("schedule page orientation", { exact: true })).toHaveValue("portrait");
  await report.getByRole("button", { name: "Generate preview", exact: true }).click();
  await expect(preview.locator("#schedule")).toHaveClass("section portrait");
  await expect(preview.locator("#schedule thead th")).toHaveText(["Amount", "Description", "Quantity", "Remarks"]);
  await schedule.scrollIntoViewIfNeeded();
  await page.screenshot({ path: "test-results/report-layout-light.png", animations: "disabled" });
  await page.getByRole("button", { name: "Switch to dark theme" }).click();
  await page.setViewportSize({ width: 700, height: 900 });
  await schedule.scrollIntoViewIfNeeded();
  await page.screenshot({ path: "test-results/report-layout-dark-narrow.png", animations: "disabled" });
  await schedule.getByLabel("schedule custom columns", { exact: true }).uncheck();
  await report.getByRole("button", { name: "Generate preview", exact: true }).click();
  await expect(preview.locator("#schedule thead th")).toHaveText([
    "Code",
    "Description",
    "Unit",
    "Quantity",
    "Rate",
    "Amount",
  ]);
});

test("reports apply settings to the working project and restore them after save and reopen", async ({ page }) => {
  const report = await openReport(page);
  const path = resolve(directory, "report.eproj");
  const original = await readFile(path);
  await report.getByLabel("Report title", { exact: true }).fill("Saved office report");
  await report.getByLabel("Include narrative", { exact: true }).click();
  await report
    .locator(".report-sections > li")
    .filter({ has: page.getByLabel("Include narrative", { exact: true }) })
    .locator("summary")
    .click();
  await report.getByLabel("Notes text", { exact: true }).fill("Saved notes\n<Literal>");
  const schedule = report
    .locator(".report-sections > li")
    .filter({ has: page.getByLabel("Include schedule", { exact: true }) });
  await schedule.locator("summary").click();
  await schedule.getByLabel("schedule page orientation", { exact: true }).selectOption("landscape");
  await schedule.getByLabel("schedule custom columns", { exact: true }).check();
  await schedule.getByLabel("Include schedule Rate column", { exact: true }).uncheck();
  await report.getByRole("button", { name: "Generate preview", exact: true }).click();
  await expect(report.getByRole("button", { name: "Export…", exact: true })).toBeEnabled();
  const resume = await holdNextRequest(page, "report.settings.apply");
  await report.getByRole("button", { name: "Apply settings", exact: true }).click();
  await expect(report.getByLabel("Report title", { exact: true })).toBeDisabled();
  await resume();
  await expect(page.getByText("Report settings applied. Save project to keep them.", { exact: true })).toBeVisible();
  await expect(report.getByRole("button", { name: "Export…", exact: true })).toBeDisabled();
  expect(await readFile(path)).toEqual(original);
  await expect.poll(async () => (await call("state")).result.workspace_dirty).toBe(true);
  await page.locator(".titlebar").getByRole("button", { name: "Save project", exact: true }).click();
  await expect.poll(async () => (await call("state")).result.workspace_dirty).toBe(false);
  expect(await readFile(path)).not.toEqual(original);
  await report.locator(".settings-group").filter({ hasText: "Report details" }).locator(":scope > summary").click();
  await report.getByLabel("Report title", { exact: true }).fill("Unapplied change");
  await report.getByRole("button", { name: "Reload settings", exact: true }).click();
  await expect(report.getByLabel("Report title", { exact: true })).toHaveValue("Saved office report");
  await page.getByRole("button", { name: "Application menu", exact: true }).click();
  await page.getByRole("menuitem", { name: "Close project", exact: true }).click();
  await expect(page.getByRole("region", { name: "Start an estimate" })).toBeVisible();
  await openFixture(page, path);
  await page.locator("#view-reports").click();
  await expect(report.getByLabel("Report title", { exact: true })).toHaveValue("Saved office report");
  await report
    .locator(".report-sections > li")
    .filter({ has: page.getByLabel("Include narrative", { exact: true }) })
    .locator("summary")
    .click();
  await expect(report.getByLabel("Notes text", { exact: true })).toHaveValue("Saved notes\n<Literal>");
  await schedule.locator("summary").click();
  await expect(schedule.getByLabel("schedule page orientation", { exact: true })).toHaveValue("landscape");
  await expect(schedule.getByLabel("Include schedule Rate column", { exact: true })).not.toBeChecked();
  await report.getByRole("button", { name: "Generate preview", exact: true }).click();
  await expect(page.frameLocator('iframe[title="Report preview"]').locator("#narrative")).toContainText("<Literal>");
  await page.screenshot({ path: "test-results/report-saved-settings.png", animations: "disabled" });
});

test("reports preserve unreadable future settings until explicitly replaced", async ({ page }) => {
  const path = resolve(directory, "future-report.eproj");
  execFileSync(python, ["-m", "modern.e2e.create_fixture", path], { cwd: resolve("..") });
  execFileSync(
    python,
    [
      "-c",
      "import sqlite3,sys;c=sqlite3.connect(sys.argv[1]);c.execute('INSERT INTO projecttable (key,value) VALUES (?,?)',('project_report_specification','{\"schema_version\":99}'));c.commit();c.close()",
      path,
    ],
    { cwd: resolve("..") },
  );
  const original = await readFile(path);
  await openFixture(page, path);
  await page.locator("#view-reports").click();
  const report = page.getByRole("region", { name: "Report workspace" });
  await expect(report.getByRole("alert")).toContainText("remain unchanged");
  await report.getByRole("button", { name: "Generate preview", exact: true }).click();
  await expect(report.getByRole("button", { name: "Export…", exact: true })).toBeEnabled();
  expect(await readFile(path)).toEqual(original);
  await report.getByLabel("Report title", { exact: true }).fill("Replacement");
  await report.getByRole("button", { name: "Apply settings", exact: true }).click();
  await expect(page.getByText("Report settings applied. Save project to keep them.", { exact: true })).toBeVisible();
  await report.getByRole("button", { name: "Reload settings", exact: true }).click();
  await expect(report.getByRole("alert")).not.toBeVisible();
  await expect(report.getByLabel("Report title", { exact: true })).toHaveValue("Replacement");
  expect(await readFile(path)).toEqual(original);
});

test("report typography uses installed fonts, persists and invalidates previews", async ({ page }) => {
  const report = await openReport(page);
  const typography = report.locator(".settings-group").filter({ hasText: "Page and typography" });
  await typography.locator("summary").focus();
  await page.keyboard.press("Enter");
  const font = typography.getByLabel("Report font", { exact: true });
  await expect(font).toBeEnabled();
  const fonts = await font
    .locator("option")
    .evaluateAll((options) => options.map((option) => (option as HTMLOptionElement).value));
  expect(fonts.length).toBeGreaterThan(1);
  const selected = fonts.find((value) => value === "DejaVu Serif") ?? fonts[1]!;
  await font.selectOption(selected);
  await typography.getByLabel("Font scale (%)", { exact: true }).fill("125");
  await report.getByRole("button", { name: "Generate preview", exact: true }).click();
  const preview = page.frameLocator('iframe[title="Report preview"]');
  await expect(preview.locator("body")).toHaveCSS("font-size", "16.6667px");
  await expect(preview.locator("body")).toHaveCSS("font-family", new RegExp(selected));
  const current = frontendCalls.filter((entry) => entry.method === "report.preview").at(-1)!;
  expect(current.params.specification).toMatchObject({ font_family: selected, font_scale: 1.25 });
  await typography.getByLabel("Font scale (%)", { exact: true }).fill("110");
  await expect(report.getByRole("button", { name: "Export…", exact: true })).toBeDisabled();
  await report.getByRole("button", { name: "Apply settings", exact: true }).click();
  await expect(page.getByText("Report settings applied. Save project to keep them.", { exact: true })).toBeVisible();
  await report.getByRole("button", { name: "Reload settings", exact: true }).click();
  await expect(font).toHaveValue(selected);
  await expect(typography.getByLabel("Font scale (%)", { exact: true })).toHaveValue("110");
  const schedule = report
    .locator(".report-sections > li")
    .filter({ has: page.getByLabel("Include schedule", { exact: true }) });
  const abstract = report
    .locator(".report-sections > li")
    .filter({ has: page.getByLabel("Include abstract", { exact: true }) });
  await schedule.locator("summary").click();
  await expect(schedule.getByLabel("schedule title", { exact: true })).toBeVisible();
  await abstract.locator("summary").click();
  await expect(schedule.getByLabel("schedule title", { exact: true })).not.toBeVisible();
  await expect(abstract.getByLabel("abstract title", { exact: true })).toBeVisible();
  await typography.scrollIntoViewIfNeeded();
  await page.screenshot({ path: "test-results/report-typography-light.png", animations: "disabled" });
  await page.getByRole("button", { name: "Switch to dark theme" }).click();
  await page.setViewportSize({ width: 700, height: 900 });
  await typography.locator("summary").click();
  await expect(font).toBeVisible();
  await page.screenshot({ path: "test-results/report-typography-dark-narrow.png", animations: "disabled" });
});

test("reports edit templated pages, repeat signoffs, group items and reorder by drag handle", async ({ page }) => {
  const report = await openReport(page, true);
  const item = (kind: string) =>
    report
      .locator(".report-sections > li")
      .filter({ has: page.getByRole("button", { name: `Include ${kind}`, exact: true }) });
  await report.getByLabel("Organization", { exact: true }).fill("Office reference");
  await report.getByRole("button", { name: "Include narrative", exact: true }).click();
  await item("narrative").locator("summary").click();
  await report
    .getByLabel("Notes text", { exact: true })
    .fill("Office: {{ organization | upper }}\nTotal: {{ estimate_total }}");
  await report.getByRole("button", { name: "Add notes page", exact: true }).click();
  await report
    .getByLabel("Notes text page 2", { exact: true })
    .fill("Reference: {{ reference | default('Not issued', true) }}");
  // Bounded Jinja supports positional default arguments, without arbitrary calls.
  await report.getByLabel("Notes text page 2", { exact: true }).fill("Second page: {{ title }}");
  for (const kind of ["analyses", "measurements"]) {
    await report.getByRole("button", { name: `Include ${kind}`, exact: true }).click();
    await item(kind).locator("summary").click();
    await item(kind).getByLabel(`${kind} separate item pages`, { exact: true }).check();
  }
  await item("schedule").locator("summary").click();
  await item("schedule").getByLabel("schedule show name of work", { exact: true }).check();
  await item("signoff").locator("summary").click();
  await expect(item("signoff").getByLabel("signoff page orientation", { exact: true })).toBeDisabled();
  await item("signoff").getByLabel("Signoff signature block 1 caption", { exact: true }).fill("Designed by");
  await item("signoff").getByLabel("Signoff signature block 1 text", { exact: true }).fill("Engineer\nDepartment");
  await report.getByLabel("Add page or section").selectOption("signoff");
  await report.getByRole("button", { name: "Add section", exact: true }).click();
  const extra = item("signoff").last();
  await extra.locator("summary").click();
  await extra.getByLabel("signoff title", { exact: true }).fill("Approval page");
  await extra.getByLabel("Start signoff on a separate page").check();
  await expect(extra.getByLabel("signoff page orientation", { exact: true })).toBeEnabled();
  const notes = item("narrative");
  const abstract = item("abstract");
  const abstractBounds = await abstract.boundingBox();
  await notes.getByRole("button", { name: "Reorder narrative", exact: true }).dragTo(abstract, {
    targetPosition: { x: 20, y: abstractBounds!.height - 2 },
  });
  await expect(
    report.locator(".report-sections > li").first().getByRole("button", { name: "Include abstract", exact: true }),
  ).toBeVisible();
  await report.getByRole("button", { name: "Generate preview", exact: true }).click();
  const preview = page.frameLocator('iframe[title="Report preview"]');
  await expect(preview.locator("#narrative")).toContainText("OFFICE REFERENCE");
  await expect(preview.locator("#narrative .note-page")).toHaveCount(2);
  await expect(preview.locator("#signoff")).toHaveClass("section inline");
  await expect(preview.locator("#signoff")).toContainText("Designed by");
  await expect(preview.locator('.toc a[href="#measurements:measurement:0"]')).toContainText("Measured foundation");
  await expect(preview.locator(".item-heading").first()).toHaveCSS("font-size", "13.3333px");
  await expect(preview.getByRole("heading", { name: "Approval page", exact: true })).toBeVisible();
  await page.screenshot({ path: "test-results/report-composition-pages.png", animations: "disabled" });
});

test("program estimate defaults populate project fields and the report", async ({ page }) => {
  await openReport(page);
  await page.getByRole("button", { name: "Application menu", exact: true }).click();
  await page.getByRole("menuitem", { name: "Program settings…", exact: true }).click();
  const program = page.getByRole("dialog", { name: "Program settings", exact: true });
  await program.getByRole("tab", { name: "Estimate defaults", exact: true }).click();
  await expect(program.getByLabel("Program default Issue date", { exact: true })).toHaveCount(0);
  await program.getByLabel("Program default Organization", { exact: true }).fill("Default office");
  await program.getByLabel("Program default Office", { exact: true }).fill("Engineering Division\nNorth Office");
  await program.getByLabel("Program default logo", { exact: true }).setInputFiles({
    name: "office.svg",
    mimeType: "image/svg+xml",
    buffer: Buffer.from(
      '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 20"><metadata>Editor logo metadata</metadata><rect width="40" height="20" fill="navy"/></svg>',
    ),
  });
  await expect(program.getByRole("img", { name: "Selected report logo" })).toBeVisible();
  await program.getByText("Default block headings", { exact: true }).click();
  await program.getByLabel("schedule default heading", { exact: true }).fill("Schedule of work");
  await program.getByText("Default notes pages", { exact: true }).click();
  await expect(program.getByRole("button", { name: "Remove current page" })).toBeDisabled();
  const addPage = program.getByRole("button", { name: "Add notes page" });
  for (let index = 2; index <= 6; index++) await addPage.click();
  await expect(addPage).toBeDisabled();
  await expect(program.getByRole("tab", { name: "Page 6" })).toHaveAttribute("aria-selected", "true");
  await program.getByLabel("Notes text page 6", { exact: true }).fill("Remove this page");
  await program.getByRole("button", { name: "Remove current page" }).click();
  await expect(program.getByRole("tab", { name: "Page 6" })).toHaveCount(0);
  await program.getByRole("tab", { name: "Page 1" }).click();
  await program.getByLabel("Notes text", { exact: true }).fill("Prepared for {{ organization }}");
  await program.locator("summary").filter({ hasText: "Signoff blocks" }).click();
  await program.getByLabel("Program default signoff block 1 caption", { exact: true }).fill("Office engineer");
  await program
    .getByLabel("Text before signature blocks (Jinja2)", { exact: true })
    .fill("Certified by {{ organization }}");
  await expect(program.getByRole("button", { name: "Remove current block" })).toBeDisabled();
  const addBlock = program.getByRole("button", { name: "Add signature block" });
  for (let index = 4; index <= 6; index++) await addBlock.click();
  await expect(addBlock).toBeDisabled();
  await expect(program.getByRole("tab", { name: "Block 6" })).toHaveAttribute("aria-selected", "true");
  await program.getByRole("button", { name: "Remove current block" }).click();
  await expect(program.getByRole("tab", { name: "Block 6" })).toHaveCount(0);
  await program.getByRole("button", { name: "Save program settings", exact: true }).click();
  await expect(program).not.toBeVisible();
  await page.getByRole("button", { name: "Application menu", exact: true }).click();
  await page.getByRole("menuitem", { name: "Project settings…", exact: true }).click();
  const project = page.getByRole("dialog", { name: "Project settings", exact: true });
  await project.getByRole("tab", { name: "Report", exact: true }).click();
  await expect(project.getByLabel("Project Organization", { exact: true })).toHaveValue("Default office");
  await expect(project.getByLabel("Project Office", { exact: true })).toHaveValue("Engineering Division\nNorth Office");
  await expect(project.getByRole("img", { name: "Selected report logo" })).toBeVisible();
  await project.getByLabel("Project Organization", { exact: true }).fill("Override");
  await project.getByRole("button", { name: "Use program default for organization", exact: true }).click();
  await expect(project.getByLabel("Project Organization", { exact: true })).toHaveValue("Default office");
  await project.getByRole("button", { name: "Apply settings", exact: true }).click();
  await expect(project).not.toBeVisible();
  const report = page.getByRole("region", { name: "Report workspace" });
  await report.getByRole("button", { name: "Reload settings", exact: true }).click();
  await expect(report.getByLabel("Organization", { exact: true })).toHaveValue("Default office");
  const signoff = report
    .locator(".report-sections > li")
    .filter({ has: page.getByRole("button", { name: "Include signoff", exact: true }) });
  await signoff.locator("summary").click();
  await expect(signoff.getByLabel("Signoff signature block 1 caption", { exact: true })).toHaveValue("Office engineer");
  await expect(report.getByLabel("Report title", { exact: true })).toBeHidden();
  await expect(report.locator("details[open]")).toHaveCount(1);
  await report.getByRole("button", { name: "Generate preview", exact: true }).click();
  const preview = page.frameLocator('iframe[title="Report preview"]');
  await expect(preview.getByRole("img", { name: "Office logo" })).toBeVisible();
  await expect(preview.locator(".cover-office")).toContainText("Engineering Division");
  await expect(preview.locator("#signoff")).toContainText("Certified by Default office");
  await expect(preview.locator("#schedule h1")).toHaveText("Schedule of work");
});

test("report export keeps the workspace interactive and measurement sections cross-reference", async ({ page }) => {
  const report = await openReport(page, true);
  await expect(report.getByLabel("Include measurement abstract", { exact: true })).toHaveAttribute(
    "aria-pressed",
    "false",
  );
  await report.getByLabel("Include measurement abstract", { exact: true }).click();
  await report.getByLabel("Include measurements", { exact: true }).click();
  await report.getByRole("button", { name: "Generate preview", exact: true }).click();
  const preview = page.frameLocator('iframe[title="Report preview"]');
  await expect(preview.locator('#measurement_abstract a[href="#measurements:measurement:0"]')).toBeVisible();
  await expect(preview.locator('#measurements a[href="#measurement_abstract:item:0"]')).toBeVisible();

  const resume = await holdNextRequest(page, "report.export.status");
  const path = resolve(directory, "background.html");
  nativeDialogResults.push(path);
  await report.getByRole("button", { name: "Export…", exact: true }).click();
  await expect(report.getByRole("progressbar", { name: "Exporting report" })).toBeVisible();
  await page.waitForFunction(() => typeof Reflect.get(window, "resumeHeldRequest") === "function");
  await expect(report.getByRole("button", { name: "Generate preview", exact: true })).toBeEnabled();
  await page.locator("#view-schedule").click();
  await expect(page.locator("#view-schedule")).toHaveAttribute("aria-selected", "true");
  await resume();
  await expect(page.getByText("Report exported: " + path, { exact: true })).toBeVisible();
  expect(await readFile(path, "utf8")).toContain("Qty C/o Page No.");
});

test("report preview contents and measurement links stay inside the report", async ({ page }) => {
  const report = await openReport(page, true);
  for (const kind of ["measurement abstract", "measurements"]) {
    await report.getByRole("button", { name: `Include ${kind}`, exact: true }).click();
  }
  await report.getByRole("button", { name: "Generate preview", exact: true }).click();
  const preview = page.frameLocator('iframe[title="Report preview"]');
  const schedule = preview.locator('.toc a[href="#schedule"]');
  await schedule.click();
  await expect(preview.locator("#schedule")).toBeVisible();
  await expect(preview.locator("body")).toContainText("Measured foundation");
  await preview.locator('#measurements .reference-row a[href^="#measurement_abstract:"]').click();
  await expect(preview.locator("#measurement_abstract")).toBeVisible();
  await preview.locator('#measurements .reference-row a[href^="#schedule:"]').click();
  await expect(preview.locator("#schedule")).toBeVisible();
  await expect(report.getByRole("button", { name: "Export…", exact: true })).toBeEnabled();
});

test("report insertion markers show the drop edge for sections and columns", async ({ page }) => {
  const report = await openReport(page);
  const section = (kind: string) =>
    report
      .locator(".report-sections > li")
      .filter({ has: page.getByRole("button", { name: `Include ${kind}`, exact: true }) });
  const transfer = await page.evaluateHandle(() => new DataTransfer());
  const abstract = section("abstract");
  const schedule = section("schedule");
  await schedule
    .getByRole("button", { name: "Reorder schedule", exact: true })
    .dispatchEvent("dragstart", { dataTransfer: transfer });
  const bounds = await abstract.boundingBox();
  await abstract.dispatchEvent("dragover", { dataTransfer: transfer, clientY: bounds!.y + 1 });
  await expect(abstract).toHaveClass(/drop-before/);
  await expect(abstract).toHaveCSS("position", "relative");
  await abstract.dispatchEvent("drop", { dataTransfer: transfer });
  await expect(report.locator(".report-sections > li").nth(1)).toContainText("Schedule");
  await expect(report.locator(".drop-before,.drop-after")).toHaveCount(0);
  await schedule.locator("summary").click();
  await expect(schedule.getByLabel("schedule show name of work", { exact: true })).toBeChecked();
  await schedule.getByLabel("schedule custom columns", { exact: true }).check();
  const columns = schedule.getByRole("list", { name: "schedule columns", exact: true });
  const first = columns.locator("li").first();
  const last = columns
    .locator("li")
    .filter({ has: page.getByLabel("Reorder schedule Amount column", { exact: true }) });
  await last.getByRole("button").dispatchEvent("dragstart", { dataTransfer: transfer });
  const columnBounds = await first.boundingBox();
  await first.dispatchEvent("dragover", { dataTransfer: transfer, clientY: columnBounds!.y + 1 });
  await expect(first).toHaveClass(/drop-before/);
  await first.dispatchEvent("drop", { dataTransfer: transfer });
  await expect(columns.locator("li").first()).toContainText("Amount");
  await section("analyses").locator("summary").click();
  await expect(section("analyses").getByLabel("analyses separate item pages", { exact: true })).toBeChecked();
});

test("clicking the active table returns from another ribbon to its own tools", async ({ page }) => {
  await openReport(page);
  for (const view of ["schedule", "resources", "analysis"]) {
    await page.locator(`#view-${view}`).click();
    await page.locator("#view-databases").click();
    await expect(page.locator("#view-databases")).toHaveAttribute("aria-selected", "true");
    const surface = view === "analysis" ? page.locator(".analysis-content") : page.locator(".project-view:visible");
    await surface
      .getByRole("grid")
      .first()
      .click({ position: { x: 15, y: 15 } });
    await expect(page.locator(`#view-${view}`)).toHaveAttribute("aria-selected", "true");
  }
});

test("estimate settings keep themed logo and signature controls spaced in both themes", async ({ page }) => {
  await openReport(page);
  for (const theme of ["light", "dark"]) {
    if (theme === "dark") await page.getByRole("button", { name: "Switch to dark theme" }).click();
    await page.getByRole("button", { name: "Application menu", exact: true }).click();
    await page.getByRole("menuitem", { name: "Program settings…", exact: true }).click();
    const dialog = page.getByRole("dialog", { name: "Program settings", exact: true });
    await dialog.getByRole("tab", { name: "Estimate defaults", exact: true }).click();
    await dialog.getByLabel("Program default logo", { exact: true }).setInputFiles({
      name: "company-logo-with-a-long-name.svg",
      mimeType: "image/svg+xml",
      buffer: Buffer.from(
        '<svg xmlns="http://www.w3.org/2000/svg" width="40" height="20"><metadata>Artwork</metadata><rect width="40" height="20" fill="navy"/></svg>',
      ),
    });
    const logo = dialog.locator(".logo-field");
    await expect(logo.getByRole("img")).toBeVisible();
    expect(await logo.evaluate((element) => element.scrollWidth <= element.clientWidth)).toBe(true);
    const fields = dialog.locator(".estimate-fields");
    const spacing = await fields.evaluate((element) => {
      const children = Array.from(element.children).filter((child) => child.getBoundingClientRect().height > 0);
      return children
        .slice(1)
        .every(
          (child, index) => child.getBoundingClientRect().top - children[index]!.getBoundingClientRect().bottom >= 7,
        );
    });
    expect(spacing).toBe(true);
    await page.screenshot({ path: `test-results/estimate-settings-logo-${theme}.png` });
    await dialog.locator("summary").filter({ hasText: "Signoff blocks" }).click();
    const add = dialog.getByRole("button", { name: "Add signature block", exact: true });
    const remove = dialog.getByRole("button", { name: "Remove current block", exact: true });
    await add.scrollIntoViewIfNeeded();
    const a = await add.boundingBox(),
      b = await remove.boundingBox();
    expect(Math.abs(a!.y - b!.y)).toBeLessThan(2);
    expect(a!.x + a!.width).toBeLessThan(b!.x);
    await page.screenshot({ path: `test-results/estimate-settings-signoff-${theme}.png` });
    await dialog.getByRole("button", { name: "Save program settings", exact: true }).click();
    await expect(dialog).not.toBeVisible();
  }
});

test("measurements truncate captions and add item gaps only on continuous pages", async ({ page }) => {
  const report = await openReport(page, true, 2, true);
  const section = report
    .locator(".report-sections > li")
    .filter({ has: page.getByRole("button", { name: "Include measurements", exact: true }) });
  await section.getByRole("button", { name: "Include measurements", exact: true }).click();
  await section.locator("summary").click();
  await expect(section.getByLabel("measurements show name of work", { exact: true })).not.toBeChecked();
  await section.getByLabel("Maximum description words (0 for all)", { exact: true }).fill("1");
  await report.getByRole("button", { name: "Generate preview", exact: true }).click();
  const preview = page.frameLocator('iframe[title="Report preview"]');
  const items = preview.locator("#measurements .measurement-item");
  await expect(items).toHaveCount(2);
  await expect(items.first().locator(".item-heading")).toContainText("Measured …");
  const descriptions = items.first().locator(".measurement-description");
  await expect(descriptions).toHaveText(["P — Parent …", "A — Foundation"]);
  const fontSizes = await descriptions.evaluateAll((elements) =>
    elements.map((element) => getComputedStyle(element).fontSize),
  );
  expect(new Set(fontSizes).size).toBe(1);
  await expect(items.first().locator(".item-heading")).toContainText("1.1.");
  await expect(items.nth(1).locator(".item-heading")).toContainText("1.2.");
  await expect(items.nth(1)).toHaveCSS("margin-top", "45.3543px");
  await section.getByLabel("measurements separate item pages", { exact: true }).check();
  await report.getByRole("button", { name: "Generate preview", exact: true }).click();
  await expect(preview.locator("#measurements")).toHaveAttribute("data-item-pages", "separate");
  await expect(items.nth(1)).toHaveCSS("margin-top", "0px");
  await expect(preview.locator("#measurements > .work-name")).toHaveCount(0);
  await page.screenshot({ path: "test-results/measurement-item-pages.png" });
});

test("settings space heading fields and notes actions and reports combine full-width settings actions", async ({
  page,
}) => {
  const report = await openReport(page);
  await page.getByRole("button", { name: "Application menu", exact: true }).click();
  await page.getByRole("menuitem", { name: "Project settings…", exact: true }).click();
  const project = page.getByRole("dialog", { name: "Project settings", exact: true });
  const notes = await project.locator(".notes-heading").boundingBox();
  const prefixes = await project.locator(".field-pair").boundingBox();
  expect(notes!.y - prefixes!.y - prefixes!.height).toBeGreaterThanOrEqual(12);
  await page.screenshot({ path: "test-results/project-settings-general-spacing.png" });
  await project.getByRole("tab", { name: "Report", exact: true }).click();
  await project.getByText("Default block headings", { exact: true }).click();
  const gap = await project
    .locator(".default-group-body")
    .first()
    .evaluate((element) => {
      const labels = Array.from(element.querySelectorAll("label"));
      return labels
        .slice(1)
        .every(
          (label, index) => label.getBoundingClientRect().top - labels[index]!.getBoundingClientRect().bottom >= 10,
        );
    });
  expect(gap).toBe(true);
  for (const button of await project.locator(".restore-default").all())
    await expect(button).toHaveClass(/button secondary/);
  await project.getByText("Default notes pages", { exact: true }).click();
  const actions = project.locator(".notes-pages .editor-page-actions");
  await expect(actions.getByRole("button", { name: "Add notes page" }).locator("svg")).toHaveCount(1);
  await expect(actions.getByRole("button", { name: "Remove current page" }).locator("svg")).toHaveCount(1);
  const sizes = await actions
    .getByRole("button")
    .evaluateAll((buttons) =>
      buttons.map((button) => ({ y: button.getBoundingClientRect().y, width: button.getBoundingClientRect().width })),
    );
  expect(Math.abs(sizes[0]!.y - sizes[1]!.y)).toBeLessThan(1);
  expect(Math.abs(sizes[0]!.width - sizes[1]!.width)).toBeLessThan(1);
  await actions.scrollIntoViewIfNeeded();
  await page.screenshot({ path: "test-results/project-settings-notes-spacing.png" });
  await project.getByRole("button", { name: "Cancel", exact: true }).click();
  const add = report.getByRole("button", { name: "Add section", exact: true });
  await add.scrollIntoViewIfNeeded();
  expect(await add.innerText()).toBe("");
  const dropdown = await report.getByRole("combobox", { name: "Add page or section", exact: true }).boundingBox();
  const addBox = await add.boundingBox();
  expect(addBox!.x).toBeGreaterThan(dropdown!.x + dropdown!.width);
  const group = report.getByRole("group", { name: "Report settings actions", exact: true });
  const groupBox = await group.boundingBox();
  const boxes = await group
    .getByRole("button")
    .evaluateAll((buttons) => buttons.map((button) => button.getBoundingClientRect().width));
  expect(Math.abs(boxes[0]! - boxes[1]!)).toBeLessThan(1);
  expect(Math.abs(boxes[0]! + boxes[1]! - groupBox!.width)).toBeLessThan(2);
  await page.screenshot({ path: "test-results/report-settings-actions.png" });
});

test("editable history notes and custom facing templates preview, persist and reject active markup", async ({
  page,
}) => {
  const report = await openReport(page);
  await report.getByLabel("Report title", { exact: true }).fill("History estimate");
  await report.getByText("Custom facing page template", { exact: true }).click();
  await report.getByRole("button", { name: "Start from standard fields", exact: true }).click();
  const facing = report.getByRole("textbox", { name: "Facing page HTML", exact: true });
  await facing.fill(
    '<h1 class="custom-title">{{ title }}</h1><p>{{ name_of_work }}</p><table><tr><td>Reference</td><td>{{ reference }}</td></tr></table>',
  );
  await report
    .getByRole("textbox", { name: "Facing page CSS", exact: true })
    .fill(".custom-title { text-align:center; color:navy; }");
  await report.getByRole("button", { name: "Include narrative", exact: true }).click();
  const section = report
    .locator(".report-sections > li")
    .filter({ has: page.getByRole("button", { name: "Include narrative", exact: true }) });
  await section.locator("summary").click();
  await expect(section.getByLabel("Notes format", { exact: true })).toHaveValue("markdown");
  await section.getByRole("button", { name: "Insert history-sheet structure", exact: true }).click();
  await expect(section.getByLabel("Notes format", { exact: true })).toHaveValue("markdown");
  const notes = section.getByRole("textbox", { name: "Notes text", exact: true });
  await expect(notes).toHaveValue(/## HISTORY SHEET/);
  await notes.fill(
    (await notes.inputValue()).replace("Work group", "Electrical services").replace("Provision", "Lighting provision"),
  );
  const generate = report.getByRole("button", { name: "Generate preview", exact: true });
  await generate.click();
  const preview = page.frameLocator('iframe[title="Report preview"]');
  await expect(preview.locator(".custom-facing h1")).toHaveText("History estimate");
  await expect(preview.locator(".custom-facing h1")).toHaveCSS("text-align", "center");
  await expect(preview.locator("#narrative ol ol li")).toHaveText("Lighting provision");
  await expect(preview.locator("#narrative table")).toHaveCount(3);
  await expect(preview.locator("#schedule > h1")).not.toHaveCSS("color", "rgb(0, 0, 128)");
  await report.getByRole("button", { name: "Apply settings", exact: true }).click();
  await expect(page.getByText("Report settings applied. Save project to keep them.", { exact: true })).toBeVisible();
  await report.locator("summary").filter({ hasText: "Report details" }).click();
  const custom = await facing.inputValue();
  await facing.fill("changed locally");
  await report.getByRole("button", { name: "Reload settings", exact: true }).click();
  await expect(facing).toHaveValue(custom);
  await section.locator("summary").click();
  await expect(notes).toHaveValue(/Electrical services/);
  await report.locator("summary").filter({ hasText: "Report details" }).click();
  await facing.fill('<p onclick="alert(1)">Invalid</p>');
  await generate.click();
  await expect(report.getByRole("alert")).toContainText("Unsupported template HTML attribute");
  await facing.fill(custom);
  await generate.click();
  await expect(report.getByRole("alert")).toHaveCount(0);
  await expect(report.getByRole("button", { name: "Export…", exact: true })).toBeEnabled();
  await preview.locator("#narrative h2").scrollIntoViewIfNeeded();
  await page.screenshot({ path: "test-results/report-history-custom-light.png" });
  await page.getByRole("button", { name: "Switch to dark theme" }).click();
  await page.setViewportSize({ width: 700, height: 900 });
  await section.locator("summary").click();
  await notes.scrollIntoViewIfNeeded();
  await expect(notes).toBeVisible();
  expect(await notes.evaluate((node) => node.scrollWidth <= node.clientWidth + 2)).toBe(true);
  await page.screenshot({ path: "test-results/report-history-custom-dark-narrow.png" });
  await report.getByLabel("Output format").selectOption("xlsx");
  const destination = resolve(directory, "custom-history.xlsx");
  nativeDialogResults.push(destination);
  await report.getByRole("button", { name: "Export…", exact: true }).click();
  await expect(page.getByText(`Report exported: ${destination}`, { exact: true })).toBeVisible();
  expect((await readFile(destination)).subarray(0, 2).toString()).toBe("PK");
});
