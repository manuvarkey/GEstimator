/** Compose and export reports through the real Python backend and native chooser adapter. */
import { test, expect, type Locator, type Page } from "@playwright/test";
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
i.item_remarks[0] = "Foundation quantity"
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

const htmlDocuments = new WeakMap<Page, Page>();

/** Wait for queued editor saves and the project refresh before requesting a preview. */
async function expectReportEditsApplied(report: Locator) {
  await expect(report.getByText("Report edits update the working project.", { exact: false })).toBeVisible({
    timeout: 25000,
  });
}

async function inspectHtml(page: Page) {
  const report = page.getByRole("region", { name: "Report workspace" });
  await expect(report.getByRole("button", { name: "Export…", exact: true })).toBeEnabled({ timeout: 25000 });
  const captured = frontendCalls.filter((entry) => entry.method === "report.preview.start").at(-1)!;
  const { result } = await call("report.preview", captured.params, captured.session);
  let view = htmlDocuments.get(page);
  if (!view) {
    view = await page.context().newPage();
    htmlDocuments.set(page, view);
  }
  await view.setContent('<iframe title="HTML report" sandbox="" style="width:100%;height:90vh"></iframe>');
  await view.locator("iframe").evaluate((frame: HTMLIFrameElement, html: string) => {
    frame.srcdoc = html.replace("<head>", '<head><base href="about:srcdoc">');
  }, result.html as string);
  await page.bringToFront();
  return view.frameLocator('iframe[title="HTML report"]');
}

async function generatePreview(page: Page, button: Locator) {
  await button.click();
  if (htmlDocuments.has(page)) await inspectHtml(page);
}

test("reports compose ordered sections and export HTML, Excel and PDF", async ({ page }) => {
  test.setTimeout(90000);
  const report = await openReport(page);
  await expect(report.getByLabel("Output format").locator('option[value="pdf"]')).toBeEnabled();
  await expect(report.getByRole("button", { name: "Export…", exact: true })).toBeDisabled();
  await report.getByLabel("Report title", { exact: true }).fill("<Project report>");
  await report.getByLabel("Organization", { exact: true }).fill("Engineering office");
  await report.getByLabel("Include signoff", { exact: true }).click();
  const reorderSchedule = report.getByRole("button", { name: "Reorder schedule", exact: true });
  await reorderSchedule.press("Alt+ArrowUp");
  await reorderSchedule.press("Alt+ArrowUp");
  await generatePreview(page, report.getByRole("button", { name: "Generate preview", exact: true }));
  const preview = await inspectHtml(page);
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
  await report.getByLabel("Output format").selectOption("pdf");
  const pdfPath = resolve(directory, "report.pdf");
  nativeDialogResults.push(pdfPath);
  await report.getByRole("button", { name: "Export…", exact: true }).click();
  const pdfExported = page.getByText(`Report exported: ${pdfPath}`, { exact: true });
  const pdfUnavailable = report.getByRole("alert").filter({ hasText: "WeasyPrint is unavailable" });
  await expect(pdfExported.or(pdfUnavailable)).toBeVisible({ timeout: 60000 });
  if (await pdfExported.isVisible()) {
    expect((await readFile(pdfPath)).subarray(0, 5).toString()).toBe("%PDF-");
  } else {
    await expect(readFile(pdfPath)).rejects.toMatchObject({ code: "ENOENT" });
    await expect(report.getByRole("button", { name: "Export…", exact: true })).toBeEnabled();
  }
  await page.screenshot({ path: "test-results/report-workspace-light.png", animations: "disabled" });
  await page.getByRole("button", { name: "Switch to dark theme" }).click();
  await page.setViewportSize({ width: 700, height: 900 });
  await expect(report.getByLabel("Report title", { exact: true })).toBeVisible();
  await expect(report.getByRole("button", { name: "Export…", exact: true })).toBeVisible();
  await page.screenshot({ path: "test-results/report-workspace-dark-narrow.png", animations: "disabled" });
});

test("report preview scrolls through bordered PDF pages and jumps to Schedule", async ({ page }) => {
  test.setTimeout(90000);
  await page.setViewportSize({ width: 700, height: 740 });
  const report = await openReport(page);
  await expect(report.getByRole("button", { name: "Print preview", exact: true })).toHaveCount(0);
  await generatePreview(page, report.getByRole("button", { name: "Generate preview", exact: true }));
  const pages = report.getByRole("region", { name: "Report pages" });
  const fallback = report.getByRole("status").filter({ hasText: "The PDF renderer is unavailable" });
  await expect(pages.or(fallback)).toBeVisible({ timeout: 25000 });
  test.skip(await fallback.isVisible(), "WeasyPrint is unavailable");
  const cover = pages.getByRole("img", { name: "Page 1", exact: true });
  await expect(cover).toBeVisible();
  const papers = pages.locator("[data-page]");
  await expect(papers).toHaveCount(4);
  await expect(papers.first()).toHaveCSS("outline-style", "solid");
  await expect(papers.last().locator("canvas")).toHaveCount(0);
  await report.getByLabel("Jump to section").click();
  await page.getByRole("listbox").getByRole("option", { name: "Schedule", exact: true }).click();
  const schedule = papers.last().getByRole("img");
  await expect(schedule).toBeVisible();
  await expect(cover).toHaveCount(0);
  const [width, height] = await schedule.evaluate((canvas: HTMLCanvasElement) => [canvas.width, canvas.height]);
  expect(width).toBeLessThan(height);
  const zoom = report.getByLabel("Zoom");
  await expect(zoom).toHaveValue("page");
  // Zoom resizes the sheet before the virtualized canvas finishes repainting.
  const scheduleSheet = papers.last();
  const fittedWidth = (await scheduleSheet.boundingBox())!.width;
  await zoom.selectOption("2");
  await expect.poll(async () => (await scheduleSheet.boundingBox())?.width).toBeGreaterThan(fittedWidth);
  await zoom.selectOption("page");
  await expect
    .poll(async () => (await scheduleSheet.boundingBox())?.height)
    .toBeLessThanOrEqual((await pages.boundingBox())!.height);
  await expect(schedule).toBeVisible();

  await report.getByLabel("Output format").selectOption("pdf");
  const output = resolve(directory, "report-pages.pdf");
  nativeDialogResults.push(output);
  await report.getByRole("button", { name: "Export…", exact: true }).click();
  await expect
    // Native rendering uses the same completion window as the PDF export scenario.
    .poll(async () => (await readFile(output).catch(() => undefined))?.subarray(0, 5).toString(), { timeout: 60000 })
    .toBe("%PDF-");
});

test("reset report settings restores the defaults and can be undone", async ({ page }) => {
  const report = await openReport(page);
  const title = report.getByLabel("Report title", { exact: true });
  const reset = report.getByRole("button", { name: "Reset report settings", exact: true });
  await expect(reset).toBeDisabled();
  const originalTitle = await title.inputValue();
  const schedule = report.getByRole("button", { name: "Include schedule", exact: true });
  await title.fill("Custom report");
  await schedule.click();
  await expect(schedule).toHaveAttribute("aria-pressed", "false");
  await expect.poll(() => frontendCalls.filter((entry) => entry.method === "report.settings.apply").length).toBe(1);
  await expect(report).toHaveAttribute("aria-busy", "false");
  await expect(reset).toBeEnabled();
  await reset.hover();
  const help = page.getByRole("tooltip");
  await expect(help.locator("strong")).toHaveText("Reset report settings");
  await expect(help).toContainText("Project Undo restores your previous settings.");
  await reset.click();
  await expect(help).toBeHidden();
  await expect(title).toHaveValue(originalTitle);
  await expect(schedule).toHaveAttribute("aria-pressed", "true");
  await expect(reset).toBeDisabled();
  await expect(report).toHaveAttribute("aria-busy", "false");

  await page.getByRole("button", { name: "Undo", exact: true }).click();
  await expect(title).toHaveValue("Custom report");
  await expect(schedule).toHaveAttribute("aria-pressed", "false");
  await expect(reset).toBeEnabled();
});

test("reports preserve settings across views, reject stale previews and replace confirmed exports", async ({
  page,
}) => {
  const report = await openReport(page);
  const generate = report.getByRole("button", { name: "Generate preview", exact: true });
  const exportButton = report.getByRole("button", { name: "Export…", exact: true });
  const previewRequests = () => frontendCalls.filter((entry) => entry.method === "report.preview.start");
  await expect(generate).toBeEnabled();
  await expect(report.locator("iframe")).toHaveCount(0);
  expect(previewRequests()).toHaveLength(0);
  await generatePreview(page, generate);
  await expect(exportButton).toBeEnabled({ timeout: 25000 });
  await report.getByLabel("Reference", { exact: true }).fill("REF-1");
  await expect(report.getByRole("status").filter({ hasText: "Preview is out of date" })).toBeVisible();
  await expect(exportButton).toBeDisabled();
  expect(previewRequests()).toHaveLength(1);
  await generatePreview(page, generate);
  await expect(exportButton).toBeEnabled({ timeout: 25000 });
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
  await expect(report.getByRole("status").filter({ hasText: "Preview is out of date" })).toBeVisible();
  await expect(exportButton).toBeDisabled();
  expect(previewRequests()).toHaveLength(2);
  await generatePreview(page, generate);
  await expect(report.locator(".report-summary")).toContainText("60.00", { timeout: 25000 });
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
  await expect(exportButton).toBeEnabled({ timeout: 25000 });
  expect(frontendCalls.filter((entry) => entry.method === "report.export.start")).toHaveLength(before);
});

test("reports handle busy previews and keep composition local to a project tab", async ({ page }) => {
  const report = await openReport(page);
  await report.getByLabel("Report title", { exact: true }).fill("First project report");
  const resume = await holdNextRequest(page, "report.preview.start");
  await generatePreview(page, report.getByRole("button", { name: "Generate preview", exact: true }));
  await expect(report.getByLabel("Report title", { exact: true })).toBeDisabled();
  await expect(report.getByRole("button", { name: "Generate preview", exact: true })).toBeDisabled();
  await resume();
  await expect(report.getByRole("button", { name: "Export…", exact: true })).toBeEnabled({ timeout: 25000 });
  const rail = page.getByRole("navigation", { name: "Open projects" });
  await rail.getByRole("button", { name: "New project tab", exact: true }).click();
  await expect(page.getByRole("region", { name: "Start an estimate" })).toBeVisible();
  await rail.getByRole("tab").first().click();
  await expect(report.getByLabel("Report title", { exact: true })).toHaveValue("First project report");
  await expect(report.getByRole("button", { name: "Export…", exact: true })).toBeEnabled();
  await page.locator("#view-schedule").click();
  await page.locator("#view-reports").click();
  await expect(report.getByRole("button", { name: "Export…", exact: true })).toBeEnabled();
});

test("reports include analyses, resources and usage with shared engine values", async ({ page }) => {
  const report = await openReport(page);
  for (const label of ["Include analyses", "Include resources", "Include resource usage"]) {
    await report.getByLabel(label, { exact: true }).click();
  }
  await generatePreview(page, report.getByRole("button", { name: "Generate preview", exact: true }));
  const preview = await inspectHtml(page);
  await expect(preview.locator("section > h1")).toHaveText([
    "Abstract of estimate",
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

test("reports render measurement templates and editable rich-text notes", async ({ page }) => {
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
  await expect(notes).toContainText("=Office reference");
  await expectReportEditsApplied(report);
  await generatePreview(page, report.getByRole("button", { name: "Generate preview", exact: true }));
  const preview = await inspectHtml(page);
  await expect(preview.locator("#narrative")).toContainText("<Notes>");
  await expect(preview.locator("#narrative script")).toHaveCount(0);
  await expect(preview.locator("#measurements")).toContainText("Sl. No.");
  await expect(preview.locator("#measurements")).toContainText("Measured foundation");
  await expect(preview.locator("#measurements")).toContainText("24.0");
  await notes.fill("Updated notes");
  await expect(report.getByRole("button", { name: "Export…", exact: true })).toBeDisabled();
  await page.locator("#view-schedule").click();
  await page.locator("#view-reports").click();
  await expect(notes).toHaveText("Updated notes");
  await generatePreview(page, report.getByRole("button", { name: "Generate preview", exact: true }));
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
  await move.dragTo(schedule.getByRole("button", { name: "Reorder schedule Description column", exact: true }), {
    targetPosition: { x: 5, y: 1 },
  });
  await schedule.getByLabel("schedule page orientation", { exact: true }).selectOption("landscape");
  await generatePreview(page, report.getByRole("button", { name: "Generate preview", exact: true }));
  const preview = await inspectHtml(page);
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
  await generatePreview(page, report.getByRole("button", { name: "Generate preview", exact: true }));
  await expect(preview.locator("#schedule")).toHaveClass("section portrait");
  await expect(preview.locator("#schedule thead th")).toHaveText(["Amount", "Description", "Quantity", "Remarks"]);
  await schedule.scrollIntoViewIfNeeded();
  await page.screenshot({ path: "test-results/report-layout-light.png", animations: "disabled" });
  await page.getByRole("button", { name: "Switch to dark theme" }).click();
  await page.setViewportSize({ width: 700, height: 900 });
  await schedule.scrollIntoViewIfNeeded();
  await page.screenshot({ path: "test-results/report-layout-dark-narrow.png", animations: "disabled" });
  await schedule.getByLabel("schedule custom columns", { exact: true }).uncheck();
  await generatePreview(page, report.getByRole("button", { name: "Generate preview", exact: true }));
  await expect(preview.locator("#schedule thead th")).toHaveText([
    "Code",
    "Description",
    "Unit",
    "Quantity",
    "Rate",
    "Amount",
  ]);
});

test("report edits update project history and persist after save and reopen", async ({ page }) => {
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
  await generatePreview(page, report.getByRole("button", { name: "Generate preview", exact: true }));
  await expect(report.getByRole("button", { name: "Export…", exact: true })).toBeEnabled({ timeout: 25000 });
  expect(await readFile(path)).toEqual(original);
  await expect.poll(async () => (await call("state")).result.workspace_dirty).toBe(true);
  const titlebar = page.locator(".titlebar");
  const details = report.locator(".settings-group").filter({ hasText: "Report details" });
  await details.locator(":scope > summary").click();
  const title = report.getByLabel("Report title", { exact: true });
  const revision = (await call("state")).result.revision;
  await title.fill("Temporary title");
  await expect.poll(async () => (await call("state")).result.revision).toBeGreaterThan(revision);
  await titlebar.getByRole("button", { name: "Undo", exact: true }).click();
  await expect(title).toHaveValue("Saved office report");
  await titlebar.getByRole("button", { name: "Redo", exact: true }).click();
  await expect(title).toHaveValue("Temporary title");
  await title.fill("Saved office report");
  await titlebar.getByRole("button", { name: "Save project", exact: true }).click();
  await expect.poll(async () => (await call("state")).result.workspace_dirty).toBe(false);
  expect(await readFile(path)).not.toEqual(original);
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
  await expect(report.getByLabel("Notes text", { exact: true })).toContainText("<Literal>");
  await schedule.locator("summary").click();
  await expect(schedule.getByLabel("schedule page orientation", { exact: true })).toHaveValue("landscape");
  await expect(schedule.getByLabel("Include schedule Rate column", { exact: true })).not.toBeChecked();
  await generatePreview(page, report.getByRole("button", { name: "Generate preview", exact: true }));
  await expect((await inspectHtml(page)).locator("#narrative")).toContainText("<Literal>");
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
  await generatePreview(page, report.getByRole("button", { name: "Generate preview", exact: true }));
  await expect(report.getByRole("button", { name: "Export…", exact: true })).toBeEnabled({ timeout: 25000 });
  expect(await readFile(path)).toEqual(original);
  await expect(report.getByLabel("Report title", { exact: true })).toBeDisabled();
  await report.getByRole("button", { name: "Replace unreadable settings", exact: true }).click();
  await report.getByLabel("Report title", { exact: true }).fill("Replacement");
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
  await generatePreview(page, report.getByRole("button", { name: "Generate preview", exact: true }));
  const preview = await inspectHtml(page);
  await expect(preview.locator("body")).toHaveCSS("font-size", "16.6667px");
  await expect(preview.locator("body")).toHaveCSS("font-family", new RegExp(selected));
  const current = frontendCalls.filter((entry) => entry.method === "report.preview.start").at(-1)!;
  expect(current.params.specification).toMatchObject({ font_family: selected, font_scale: 1.25 });
  await typography.getByLabel("Font scale (%)", { exact: true }).fill("110");
  await expect(report.getByRole("button", { name: "Export…", exact: true })).toBeDisabled();
  await expect
    .poll(async () => {
      const { result } = await call("state");
      return (await call("report.settings", { revision: result.revision })).result?.specification?.font_scale;
    })
    .toBe(1.1);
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
  await expect(report.getByRole("button", { name: "Include notes signoff", exact: true })).toHaveAttribute(
    "aria-pressed",
    "true",
  );
  await expect(item("narrative").getByLabel("narrative show section title")).toBeChecked();
  await item("narrative").getByLabel("narrative show section title").uncheck();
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
  await expect(item("signoff").getByLabel("signoff show section title", { exact: true })).not.toBeChecked();
  await expect(item("signoff").getByLabel("signoff show name of work", { exact: true })).not.toBeChecked();
  await expect(item("signoff").getByLabel("signoff page orientation", { exact: true })).toBeDisabled();
  await item("signoff").getByLabel("Signoff signature block 1 caption", { exact: true }).fill("Designed by");
  await item("signoff").getByLabel("Signoff signature block 1 text", { exact: true }).fill("Engineer\nDepartment");
  await report.getByLabel("Add page or section").selectOption("signoff");
  await report.getByRole("button", { name: "Add section", exact: true }).click();
  const extra = item("signoff").last();
  await extra.locator("summary").click();
  await extra.getByLabel("signoff title", { exact: true }).fill("Approval page");
  await extra.getByLabel("Start signoff on a separate page").check();
  await extra.getByLabel("signoff show section title", { exact: true }).check();
  await expect(extra.getByLabel("signoff page orientation", { exact: true })).toBeEnabled();
  const notes = item("narrative");
  const abstract = item("abstract");
  const abstractBounds = await abstract.boundingBox();
  await notes.getByRole("button", { name: "Reorder narrative", exact: true }).dragTo(abstract, {
    targetPosition: { x: 20, y: abstractBounds!.height - 2 },
  });
  await expect(
    report.locator(".report-sections > li").nth(1).getByRole("button", { name: "Include abstract", exact: true }),
  ).toBeVisible();
  await generatePreview(page, report.getByRole("button", { name: "Generate preview", exact: true }));
  const preview = await inspectHtml(page);
  await expect(preview.locator("#narrative")).toContainText("OFFICE REFERENCE");
  await expect(preview.locator("#narrative .note-page")).toHaveCount(2);
  await expect(preview.locator("#narrative > h1, #signoff > h1, #notes-signoff > h1")).toHaveCount(0);
  await expect(preview.locator("#signoff")).toHaveClass("section inline");
  await expect(preview.locator("#signoff")).toContainText("Designed by");
  await expect(preview.locator('.toc a[href="#measurements:measurement:0"]')).toContainText("Measured foundation");
  await expect(preview.locator(".item-heading").first()).toHaveCSS("font-size", "13.3333px");
  await expect(preview.getByRole("heading", { name: "Approval page", exact: true })).toBeVisible();
  await page.screenshot({ path: "test-results/report-composition-pages.png", animations: "disabled" });
});

test("program estimate defaults seed Reports and Project settings links to the report", async ({ page }) => {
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
  await program.getByLabel("Schedule default heading", { exact: true }).fill("Schedule of work");
  const heading = program.getByText("Resource Usage", { exact: true });
  const headingInput = program.getByLabel("Resource Usage default heading", { exact: true });
  const captionBox = (await heading.boundingBox())!;
  const inputBox = (await headingInput.boundingBox())!;
  expect(inputBox.x).toBeGreaterThanOrEqual(captionBox.x + captionBox.width);
  expect(Math.abs(inputBox.y + inputBox.height / 2 - captionBox.y - captionBox.height / 2)).toBeLessThan(2);
  const facing = program.locator(".facing-editor");
  await facing.getByText("Custom facing page template", { exact: true }).click();
  await expect(facing.getByRole("textbox", { name: "Facing page text" })).toHaveAttribute("contenteditable", "true");
  await facing.getByRole("button", { name: "Advanced HTML", exact: true }).click();
  await expect(facing.getByRole("textbox", { name: "Facing page HTML" })).toBeVisible();
  await expect(facing.getByRole("button")).toHaveText(["Rich text", "Insert logo"]);
  await program.getByText("Default notes pages", { exact: true }).click();
  await expect(program.getByLabel("Notes format", { exact: true })).toHaveCount(0);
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
  await expect(project.getByRole("tab", { name: "Report", exact: true })).toHaveCount(0);
  await project.getByRole("button", { name: "Open Reports", exact: true }).click();
  await expect(project).not.toBeVisible();
  const report = page.getByRole("region", { name: "Report workspace" });
  await expect(report.getByLabel("Organization", { exact: true })).toHaveValue("Default office");
  const signoff = report
    .locator(".report-sections > li")
    .filter({ has: page.getByRole("button", { name: "Include signoff", exact: true }) });
  await signoff.locator("summary").click();
  await expect(signoff.getByLabel("Signoff signature block 1 caption", { exact: true })).toHaveValue("Office engineer");
  await expect(report.getByLabel("Report title", { exact: true })).toBeHidden();
  await expect(report.locator("details[open]")).toHaveCount(1);
  await generatePreview(page, report.getByRole("button", { name: "Generate preview", exact: true }));
  const preview = await inspectHtml(page);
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
  await generatePreview(page, report.getByRole("button", { name: "Generate preview", exact: true }));
  const preview = await inspectHtml(page);
  await expect(preview.locator('#measurement_abstract a[href="#measurements:measurement:0"]')).toBeVisible();
  await expect(preview.locator('#measurements a[href="#measurement_abstract:item:0"]')).toBeVisible();

  const resume = await holdNextRequest(page, "report.export.status");
  const path = resolve(directory, "background.html");
  nativeDialogResults.push(path);
  await report.getByRole("button", { name: "Export…", exact: true }).click();
  await expect(report.getByRole("progressbar", { name: "Exporting report" })).toBeVisible();
  await page.waitForFunction(() => typeof Reflect.get(window, "resumeHeldRequest") === "function");
  await expect(report.getByRole("button", { name: "Generate preview", exact: true })).toBeDisabled();
  await page.locator("#view-schedule").click();
  await expect(page.locator("#view-schedule")).toHaveAttribute("aria-selected", "true");
  await resume();
  await expect(page.getByText("Report exported: " + path, { exact: true })).toBeVisible();
  expect(await readFile(path, "utf8")).toContain("Qty C/o Page No.");
});

test("report preview contents links navigate within the PDF page stack", async ({ page }) => {
  const report = await openReport(page, true);
  await report.getByRole("button", { name: "Include measurements", exact: true }).click();
  await generatePreview(page, report.getByRole("button", { name: "Generate preview", exact: true }));
  const pages = report.getByRole("region", { name: "Report pages" });
  const fallback = report.getByRole("status").filter({ hasText: "The PDF renderer is unavailable" });
  await expect(pages.or(fallback)).toBeVisible({ timeout: 25000 });
  test.skip(await fallback.isVisible(), "WeasyPrint is unavailable");
  const contents = pages.locator('[data-page="2"]');
  await contents.scrollIntoViewIfNeeded();
  const link = contents.getByRole("link", { name: "Go to linked report location" }).first();
  await link.scrollIntoViewIfNeeded();
  const before = await pages.evaluate((region) => region.scrollTop);
  await link.click();
  await expect.poll(() => pages.evaluate((region) => region.scrollTop)).toBeGreaterThan(before);
  await expect(pages.locator('[data-page="3"] canvas')).toBeVisible();
  await expect(report.getByRole("button", { name: "Export…", exact: true })).toBeEnabled();
});

test("mouse reorders report sections and columns, and keyboard focus survives refresh", async ({ page }) => {
  const report = await openReport(page);
  const section = (kind: string) =>
    report
      .locator(".report-sections > li")
      .filter({ has: page.getByRole("button", { name: "Include " + kind, exact: true }) });
  async function dragBefore(handle: Locator, target: Locator) {
    await handle.scrollIntoViewIfNeeded();
    const [source, destination] = await Promise.all([handle.boundingBox(), target.boundingBox()]);
    await page.mouse.move(source!.x + source!.width / 2, source!.y + source!.height / 2);
    await page.mouse.down();
    await page.mouse.move(destination!.x + destination!.width / 2, destination!.y + 4, { steps: 8 });
    await expect(target).toHaveClass(/drop-before/);
    await page.mouse.up();
    await expect(report.locator(".drop-before,.drop-after")).toHaveCount(0);
  }
  const abstract = section("abstract");
  const schedule = section("schedule");
  const scheduleGrip = schedule.getByRole("button", { name: "Reorder schedule", exact: true });
  await dragBefore(scheduleGrip, abstract);
  await expect(report.locator('[data-reorder-key="schedule"] + [data-reorder-key="abstract"]')).toBeVisible();
  await expect(scheduleGrip).toBeFocused();
  await page.keyboard.press("Alt+ArrowDown");
  await expect(report.locator('[data-reorder-key="abstract"] + [data-reorder-key="schedule"]')).toBeVisible();
  await expect(scheduleGrip).toBeFocused();

  await schedule.locator("summary").click();
  await schedule.getByLabel("schedule custom columns", { exact: true }).check();
  const columns = schedule.getByRole("list", { name: "schedule columns", exact: true });
  const amountGrip = columns.getByLabel("Reorder schedule Amount column", { exact: true });
  await dragBefore(amountGrip, columns.locator("li").first());
  await expect(columns.locator("li").first()).toContainText("Amount");
  const undo = page.locator(".titlebar").getByRole("button", { name: "Undo", exact: true });
  async function acceptedAmountPosition() {
    const { result } = await call("state");
    const settings = await call("report.settings", { revision: result.revision });
    return settings.result?.specification?.sections
      .find((value: { kind: string }) => value.kind === "schedule")
      ?.columns?.indexOf("amount");
  }
  await expect.poll(acceptedAmountPosition).toBe(0);
  await expect(undo).toBeEnabled();
  await expect(amountGrip).toBeFocused();
  await page.keyboard.press("Alt+ArrowDown");
  await expect(columns.locator("li").nth(1)).toContainText("Amount");
  await expect(amountGrip).toBeFocused();
  await expect.poll(acceptedAmountPosition).toBe(1);
  await expect(undo).toBeEnabled();
  await page.keyboard.press("Control+z");
  await expect(columns.locator("li").first()).toContainText("Amount");
  await expect(amountGrip).toBeFocused();
  await page.keyboard.press("Alt+ArrowDown");
  await expect(columns.locator("li").nth(1)).toContainText("Amount");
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
  await generatePreview(page, report.getByRole("button", { name: "Generate preview", exact: true }));
  const preview = await inspectHtml(page);
  const items = preview.locator("#measurements .measurement-item");
  await expect(items).toHaveCount(2);
  await expect(items.first().locator(".item-heading")).toContainText("Measured …");
  const descriptions = items.first().locator(".measurement-description");
  await expect(descriptions).toHaveText(["P — Parent …", "A — Foundation"]);
  const showDescriptions = section.getByLabel("Show item descriptions", { exact: true });
  await expect(showDescriptions).toBeChecked();
  await expect(items.first().locator("thead th em")).toHaveText("Foundation quantity");
  await expect(items.first().locator("thead th").last()).toContainText("Total");
  const fontSizes = await descriptions.evaluateAll((elements) =>
    elements.map((element) => getComputedStyle(element).fontSize),
  );
  expect(new Set(fontSizes).size).toBe(1);
  await expect(items.first().locator(".item-heading")).toContainText("1.1.");
  await expect(items.nth(1).locator(".item-heading")).toContainText("1.2.");
  await expect(items.nth(1)).toHaveCSS("margin-top", "45.3543px");
  await section.getByLabel("measurements separate item pages", { exact: true }).check();
  await showDescriptions.uncheck();
  await generatePreview(page, report.getByRole("button", { name: "Generate preview", exact: true }));
  await expect(preview.locator("#measurements")).toHaveAttribute("data-item-pages", "separate");
  await expect(items.nth(1)).toHaveCSS("margin-top", "0px");
  await expect(descriptions).toHaveCount(0);
  await expect(items.first().locator(".item-heading")).toContainText("Measured …");
  await expect(items.first().locator("thead th em")).toHaveText("Foundation quantity");
  await expect(preview.locator("#measurements > .work-name")).toHaveCount(0);
  await page.screenshot({ path: "test-results/measurement-item-pages.png" });
});

test("project notes and report section controls remain spaced and accessible", async ({ page }) => {
  const report = await openReport(page);
  await page.getByRole("button", { name: "Application menu", exact: true }).click();
  await page.getByRole("menuitem", { name: "Project settings…", exact: true }).click();
  const project = page.getByRole("dialog", { name: "Project settings", exact: true });
  const notes = await project.locator(".notes-heading").boundingBox();
  const prefixes = await project.locator(".field-pair").boundingBox();
  expect(notes!.y - prefixes!.y - prefixes!.height).toBeGreaterThanOrEqual(12);
  await page.screenshot({ path: "test-results/project-settings-general-spacing.png" });
  await expect(project.getByRole("tab", { name: "Report", exact: true })).toHaveCount(0);
  await project.getByRole("button", { name: "Open Reports", exact: true }).click();
  const schedule = report.getByRole("button", { name: "Include schedule", exact: true });
  const heading = schedule.locator("..");
  await expect(schedule).toHaveCSS("border-top-color", "rgb(146, 64, 14)");
  await expect(schedule).toHaveCSS("background-color", "rgb(146, 64, 14)");
  await expect(heading).toHaveCSS("color", "rgb(42, 42, 49)");
  await expect(heading).toHaveCSS("background-color", "rgba(0, 0, 0, 0)");
  await schedule.click();
  await expect(schedule).toHaveAttribute("aria-pressed", "false");
  await expect(schedule).toHaveCSS("border-top-color", "rgb(212, 212, 216)");
  await expect(heading).toHaveCSS("color", "rgb(95, 95, 101)");
  await expect(heading).toHaveCSS("background-color", "rgba(0, 0, 0, 0)");
  await page.getByRole("button", { name: "Switch to dark theme" }).click();
  await schedule.click();
  await expect(schedule).toHaveAttribute("aria-pressed", "true");
  await expect(schedule).toHaveCSS("border-top-color", "rgb(251, 191, 36)");
  await expect(schedule).toHaveCSS("background-color", "rgb(251, 191, 36)");
  await expect(heading).toHaveCSS("color", "rgb(237, 235, 232)");
  await expect(heading).toHaveCSS("background-color", "rgba(0, 0, 0, 0)");
  const add = report.getByRole("button", { name: "Add section", exact: true });
  await add.scrollIntoViewIfNeeded();
  expect(await add.innerText()).toBe("");
  const dropdown = await report.getByRole("combobox", { name: "Add page or section", exact: true }).boundingBox();
  const addBox = await add.boundingBox();
  expect(addBox!.x).toBeGreaterThan(dropdown!.x + dropdown!.width);
  await expect(report.getByRole("button", { name: "Apply settings", exact: true })).toHaveCount(0);
  await expect(report.getByRole("button", { name: "Reload settings", exact: true })).toHaveCount(0);
});
test("editable history notes and custom facing templates preview, persist and reject active markup", async ({
  page,
}) => {
  const report = await openReport(page);
  await report.getByLabel("Report title", { exact: true }).fill("History estimate");
  await report.getByText("Custom facing page template", { exact: true }).click();
  await report.getByRole("button", { name: "Advanced HTML", exact: true }).click();
  await expect(report.locator(".facing-editor").getByRole("button")).toHaveText(["Rich text", "Insert logo"]);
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
  await expect(section.getByLabel("Notes format", { exact: true })).toHaveCount(0);
  await section.getByRole("button", { name: "Insert history-sheet structure", exact: true }).click();
  const notes = section.getByRole("textbox", { name: "Notes text", exact: true });
  await expect(notes.getByRole("heading", { name: "Design & Scope", exact: true })).toBeVisible();
  const generate = report.getByRole("button", { name: "Generate preview", exact: true });
  await generatePreview(page, generate);
  const preview = await inspectHtml(page);
  await expect(preview.locator(".custom-facing h1")).toHaveText("History estimate");
  await expect(preview.locator(".custom-facing h1")).toHaveCSS("text-align", "center");
  await expect(preview.locator("#narrative ol ol li")).toHaveText("Provision");
  const historyTables = preview.locator("#narrative table");
  await expect(historyTables).toHaveCount(2);
  await expect(historyTables.first()).toContainText("Name of Work");
  await expect(historyTables.last()).toContainText("By call of tenders");
  await expect(historyTables.locator("th")).toHaveCount(0);
  await expect(preview.locator("#schedule > h1")).not.toHaveCSS("color", "rgb(0, 0, 128)");
  await report.locator("summary").filter({ hasText: "Report details" }).click();
  const custom = await facing.inputValue();
  await facing.fill('<p onclick="alert(1)">Invalid</p>');
  await expect(report.getByRole("alert")).toContainText("Unsupported template HTML attribute");
  const { result } = await call("state");
  const settings = await call("report.settings", { revision: result.revision });
  expect(settings.result.specification.facing_template).toBe(custom);
  await report.getByRole("button", { name: "Discard pending edits", exact: true }).click();
  await expect(facing).toHaveValue(custom);
  await expect(report.getByRole("alert")).toHaveCount(0);
  await generatePreview(page, generate);
  await expect(report.getByRole("button", { name: "Export…", exact: true })).toBeEnabled();
  await preview.getByRole("heading", { name: "Design & Scope", exact: true }).scrollIntoViewIfNeeded();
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

test("rich report editing retains source and provides a wider working area", async ({ page }) => {
  const report = await openReport(page);
  const settings = report.getByRole("complementary", { name: "Report settings" });
  const settingsScroll = settings.locator(".report-scroll");
  const overflow = () => settingsScroll.evaluate((node) => node.scrollWidth - node.clientWidth);
  const narrow = await settings.boundingBox();
  const expand = settings.getByRole("button", { name: "Expand settings", exact: true });
  const collapse = settings.getByRole("button", { name: "Narrow settings", exact: true });

  await report.getByText("Custom facing page template", { exact: true }).click();
  await report.getByRole("button", { name: "Start from standard fields", exact: true }).click();
  const facing = report.getByRole("textbox", { name: "Facing page text", exact: true });
  await expect(facing.locator("h1")).toHaveText("{{ title }}");
  await expect(expand).toBeVisible();
  await facing.click();
  await expect(collapse).toBeVisible();
  await expect(collapse).toHaveText("");
  await expect(collapse).toHaveAttribute("data-tooltip", "Make more room for the report preview.");
  expect((await settings.boundingBox())!.width).toBeGreaterThan(narrow!.width + 200);
  await expect.poll(overflow).toBeLessThanOrEqual(1);
  await facing.fill("Office cover");
  await facing.press("ControlOrMeta+a");
  const coverEditor = report.locator(".facing-editor");
  await coverEditor.getByRole("button", { name: /^Bold/ }).click();
  await expect(facing.locator("strong, b")).toHaveText("Office cover");
  await coverEditor.getByRole("button", { name: "Advanced HTML", exact: true }).click();
  const source = report.getByRole("textbox", { name: "Facing page HTML", exact: true });
  const html = await source.inputValue();
  expect(html).toMatch(/<(strong|b)>Office cover<\/(strong|b)>/);
  await coverEditor.getByRole("button", { name: "Rich text", exact: true }).click();
  await expect(facing.locator("strong, b")).toHaveText("Office cover");
  await coverEditor.getByRole("button", { name: "Advanced HTML", exact: true }).click();
  await expect(source).toHaveValue(html);

  const section = report.locator(".report-sections > li").filter({ has: page.getByLabel("Include narrative") });
  await section.getByLabel("Include narrative").click();
  await section.locator("summary").click();
  await expect(section.getByLabel("Notes format")).toHaveCount(0);
  const notes = section.getByRole("textbox", { name: "Notes text", exact: true });
  await expect(collapse).toBeVisible();
  await collapse.click();
  await expect(expand).toBeVisible();
  await notes.click();
  await expect(collapse).toBeVisible();
  await expect.poll(overflow).toBeLessThanOrEqual(1);
  await notes.fill("Prepared for {{ title }}");
  await section.getByRole("button", { name: "Add notes page" }).click();
  await section.getByRole("textbox", { name: "Notes text page 2", exact: true }).fill("Second visual page");
  await section.getByRole("tab", { name: "Page 1" }).click();
  await expect(notes).toHaveText("Prepared for {{ title }}");

  await generatePreview(page, report.getByRole("button", { name: "Generate preview", exact: true }));
  const preview = await inspectHtml(page);
  await expect(preview.locator(".custom-facing strong, .custom-facing b")).toHaveText("Office cover");
  await expect(preview.locator("#narrative")).toContainText("Prepared for Detailed estimate");
  await expect(preview.locator("#narrative")).toContainText("Second visual page");
  await notes.scrollIntoViewIfNeeded();
  await page.screenshot({ path: "test-results/report-rich-light.png" });
  await page.getByRole("button", { name: "Switch to dark theme" }).click();
  await page.setViewportSize({ width: 700, height: 900 });
  await notes.scrollIntoViewIfNeeded();
  await expect(notes).toHaveText("Prepared for {{ title }}");
  await expect.poll(overflow).toBeLessThanOrEqual(1);
  await page.screenshot({ path: "test-results/report-rich-dark-narrow.png" });
  await collapse.click();
  await expect(expand).toHaveAttribute("data-tooltip", "Make more room for editing report settings.");
});

test("SunEditor typography, tables, and rules survive report preview and reopening", async ({ page }) => {
  const report = await openReport(page);
  await report.getByRole("button", { name: "Expand settings", exact: true }).click();
  await report.getByText("Custom facing page template", { exact: true }).click();
  const cover = report.locator(".facing-editor");
  const text = cover.getByRole("textbox", { name: "Facing page text" });
  const menus = page.locator(".sun-editor-carrier-wrapper");
  await text.fill("Styled cover");
  await text.press("ControlOrMeta+a");
  await cover.getByRole("button", { name: /^Strike/ }).click();
  await expect(text.locator("del")).toHaveText("Styled cover");
  await text.press("ControlOrMeta+a");
  await cover.locator('button[data-command="fontSize"]').click();
  await menus.getByRole("button", { name: "18pt", exact: true }).click();
  await expect(text.locator("[style*='font-size:']")).toHaveCSS("font-size", "24px");
  await text.press("ControlOrMeta+a");
  await cover.getByRole("button", { name: /^Font color/ }).click();
  const colors = menus.locator(".se-color-pallet button[data-value^='#']:visible");
  await colors.first().click();
  await expect(text.locator("[style*='color:']")).toContainText("Styled cover");
  await text.press("ControlOrMeta+a");
  await cover.getByRole("button", { name: /^Background color/ }).click();
  await colors.last().click();
  await expect(text.locator("[style*='background-color:']")).toContainText("Styled cover");
  await text.press("End");
  await cover.getByRole("button", { name: /^Horizontal line/ }).click();
  await menus.getByRole("button", { name: "Dashed", exact: true }).click();
  await expect(text.locator("hr")).toHaveCount(1);
  await cover.getByRole("button", { name: "Table", exact: true }).click();
  await menus.locator(".se-controller-table-picker").click({ position: { x: 25, y: 25 } });
  await expect(text.locator("td")).toHaveCount(4);
  const cell = text.locator("td").first();
  await cell.click();
  await page.keyboard.insertText("Scope item");
  await page.getByRole("button", { name: "Cell menu", exact: true }).click();
  await page.locator('button[data-command="openCellProperties"]:visible').click();
  const properties = page.locator(".se-table-props:visible");
  await properties.locator('[data-command="props_onborder_style"]').click();
  await page.getByText("solid", { exact: true }).filter({ visible: true }).click();
  await properties.getByPlaceholder("Color", { exact: true }).fill("#0c2238");
  await properties.getByPlaceholder("Width", { exact: true }).fill("2");
  await properties.getByRole("button", { name: "Submit", exact: true }).click();
  await expect(cell).toHaveCSS("border-top-color", "rgb(12, 34, 56)");

  await cover.getByRole("button", { name: "Advanced HTML", exact: true }).click();
  await expect(cover.getByRole("textbox", { name: "Facing page HTML" })).toHaveValue(
    /<\/p>\n<hr[^>]*>\n<table[^>]*>\n  <colgroup>\n    <col[^>]*>/,
  );
  await cover.getByRole("button", { name: "Rich text", exact: true }).click();
  await expect(cell).toHaveText("Scope item");
  await expect(cell).toHaveCSS("border-top-color", "rgb(12, 34, 56)");
  await expect(text.locator("hr")).toHaveCSS("border-top-style", "dashed");
  await text.locator("td").nth(1).click();
  await page.keyboard.insertText("Cost");
  await expect(text.locator("td").nth(1)).toHaveText("Cost");
  await expectReportEditsApplied(report);
  await generatePreview(page, report.getByRole("button", { name: "Generate preview", exact: true }));
  const preview = (await inspectHtml(page)).locator(".custom-facing");
  const label = preview.locator("del").filter({ hasText: "Styled cover" });
  await expect(label).toBeVisible();
  await expect(label).toHaveCSS("font-size", "24px");
  await expect(label).toHaveCSS("color", "rgb(239, 68, 68)");
  await expect(preview.locator("hr")).toHaveCSS("border-top-style", "dashed");
  await expect(preview.locator("td").first()).toHaveText("Scope item");
  await expect(preview.locator("td").first()).toHaveCSS("border-top", "2px solid rgb(12, 34, 56)");
  await expect(preview.locator("td").nth(1)).toHaveText("Cost");
});

test("report editors insert and render the reusable logo field", async ({ page }) => {
  const report = await openReport(page);
  const logoMarkup = '<img src="{{ logo }}" alt="Estimate logo">';
  await report.getByText("Custom facing page template", { exact: true }).click();
  const cover = report.locator(".facing-editor");
  const visual = cover.getByRole("textbox", { name: "Facing page text", exact: true });
  await visual.click();
  await page.keyboard.insertText("Cover");
  await visual.press("Enter");
  await cover.getByRole("button", { name: "Insert logo", exact: true }).click();
  await expect(visual).toContainText("{{ logo }}");
  await expect(visual.getByRole("img")).toHaveCount(0);

  await report.getByLabel("Report logo", { exact: true }).setInputFiles({
    name: "office.svg",
    mimeType: "image/svg+xml",
    buffer: Buffer.from(
      '<svg xmlns="http://www.w3.org/2000/svg" width="640" height="80"><rect width="640" height="80"/></svg>',
    ),
  });
  await expect(report.getByRole("img", { name: "Selected report logo", exact: true })).toBeVisible();
  await expect(visual.getByRole("img")).toHaveCount(0);
  await cover.getByRole("button", { name: "Advanced HTML", exact: true }).click();
  const coverSource = cover.getByRole("textbox", { name: "Facing page HTML", exact: true });
  const coverHtml = await coverSource.inputValue();
  expect(coverHtml).toContain("{{ logo }}");
  expect(coverHtml).not.toContain("<img");
  await cover.getByRole("button", { name: "Rich text", exact: true }).click();
  await expect(visual).toContainText("{{ logo }}");

  const notes = report.locator(".report-sections > li").filter({ has: page.getByLabel("Include narrative") });
  await notes.getByLabel("Include narrative").click();
  await notes.locator("summary").click();
  await notes.getByRole("button", { name: "Advanced HTML", exact: true }).click();
  const notesSource = notes.getByRole("textbox", { name: "Notes HTML", exact: true });
  await notesSource.fill("<p>Prepared for <strong>{{ organization }}</strong></p>\n  <p></p>");
  await notesSource.evaluate((node: HTMLTextAreaElement) =>
    node.setSelectionRange(node.value.length - 4, node.value.length - 4),
  );
  await notes.getByRole("button", { name: "Insert logo", exact: true }).press("Enter");
  const authored = `<p>Prepared for <strong>{{ organization }}</strong></p>\n  <p>${logoMarkup}</p>`;
  await expect(notesSource).toHaveValue(authored);
  const withBareLogo = authored + "\n<p>Office {{logo}}</p>";
  await notesSource.fill(withBareLogo);
  await notes.getByRole("button", { name: "Rich text", exact: true }).click();
  const notesText = notes.getByRole("textbox", { name: "Notes text", exact: true });
  await expect(notesText).toContainText("{{ logo }}");
  await expect(notesText).toContainText("{{logo}}");
  await expect(notesText.getByRole("img")).toHaveCount(0);
  await notes.getByRole("button", { name: "Advanced HTML", exact: true }).click();
  await expect(notesSource).toHaveValue(withBareLogo);

  await expectReportEditsApplied(report);
  await generatePreview(page, report.getByRole("button", { name: "Generate preview", exact: true }));
  const preview = await inspectHtml(page);
  const facingLogo = preview.locator(".custom-facing").getByRole("img", { name: "Estimate logo", exact: true });
  await expect(facingLogo).toBeVisible();
  await expect(facingLogo).toHaveAttribute("src", /^data:image\/svg\+xml;base64,/);
  const notesLogos = preview.locator("#narrative").getByRole("img", { name: "Estimate logo", exact: true });
  await expect(notesLogos).toHaveCount(2);
  await expect(notesLogos.last()).toHaveAttribute("src", /^data:image\/svg\+xml;base64,/);
});
