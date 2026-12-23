# GEstimator user manual

Use GEstimator to prepare civil and electrical estimates, calculate rates and record measurements. The screenshots show a staff quarters estimate priced with the bundled DSR 2023 (Civil) database.

This manual covers GEstimator 3.2. See [what's new in 3.2](../releases/3.2.0.md), the [3.2.1 packaging notes](../releases/3.2.1.md) and the [3.2.2 maintenance fixes](../releases/3.2.2.md). For development, see the [documentation index](../README.md).

- [1. The workspace](#1-the-workspace)
- [2. Start or open a project](#2-start-or-open-a-project)
- [3. Attach a database](#3-attach-a-database)
- [4. Build the schedule](#4-build-the-schedule)
- [5. Check and edit rate analyses](#5-check-and-edit-rate-analyses)
- [6. Manage resources and rates](#6-manage-resources-and-rates)
- [7. Record measurements](#7-record-measurements)
- [8. Import from and export to Excel](#8-import-from-and-export-to-excel) · [Compose an estimate report](#compose-an-estimate-report)
- [9. Save, tabs and recovery](#9-save-tabs-and-recovery)
- [10. Settings](#10-settings)
- [11. Use an AI assistant (MCP)](#11-use-an-ai-assistant-mcp)
- [12. Keyboard shortcuts](#12-keyboard-shortcuts)

## 1. The workspace

![Schedule of a sample estimate](images/schedule.png)

- The **title bar** has the application menu, navigation, save, undo and redo, theme and keyboard shortcuts.
- The **view tabs** switch between Schedule, Analysis, Resources, Measurements, Reports, Databases and MCP. The ribbon shows tools for the current view. Use the chevron to switch between icons and labels. Hover over a tool or focus it with the keyboard to see its help.
- The **project rail** on the left shows open projects. Click a tile to switch projects or **+** to open a new tab.
- The **status bar** shows calculation status, unsaved drafts and hints.

Double-click a cell or press Enter or F2 to edit it. Enter saves the edit, Tab saves and moves to the next cell, and Escape cancels. Ctrl+click or Shift+click to select several rows. Right-click for row actions.

Use the search field and category filter to narrow a table. In Schedule, Resources and database pickers, typing with the table focused jumps to matches. Use Up or Down to move between matches and Escape to close the find box.

Click the moon icon in the title bar to switch to the dark theme.

![Dark theme](images/schedule-dark.png)

## 2. Start or open a project

![Start page](images/start.png)

On the start page, click **New project** for a blank estimate, **Open project…** for an existing `.eproj` file, or a recent project to reopen it. Use **Application menu → Project settings** to set the project name, code prefixes and notes.

GEstimator makes changes in a working copy. Save the project to write them to disk.

## 3. Attach a database

A database is a read-only `.eproj` file you can copy items and resources from. GEstimator automatically attaches these bundled schedules and any `.eproj` files in your database folder.

- **DSR 2023 (Civil)** includes the CPWD schedule and its Delhi Analysis of Rates through correction slip 12, using the OM 02-E rate basis. See the [unreleased notes](../releases/unreleased.md) for details on stored and recalculated rates.
- **DSR (E&M) 2025** includes the CPWD electrical and mechanical schedule and its analyses.
- **DSR 2025 Horticulture** covers CPWD horticulture and landscaping.

Earlier CPWD schedules are available under [Other databases](https://github.com/manuvarkey/GEstimator/tree/master/Other%20databases).

1. In **Databases**, click **Attach database…**.
2. Browse to a `.eproj` file under **Library project**.
3. Leave **Remember for future projects** selected to attach it automatically next time.
4. Click **Attach library**.

![Attach a database](images/attach-database.png)

Use **Database folder** to open your library folder and **Rescan database folder** to load newly added files. On Flatpak, use **Browse** to grant file access or **Reselect** to update a missing library. For a library that uses SQLite write-ahead logging, attach a standalone SQLite backup.

## 4. Build the schedule

The Schedule groups estimate items by category. Each item has a code, description, unit, rate, quantity, amount and remarks. A heading can group related subitems. The bar below the table shows the item count, current page and total for the whole estimate. Use **Previous** and **Next** to change pages.

![Schedule with the ribbon in icon-only mode](images/schedule-compact.png)

### Add items from a database

1. Select the row that should appear before the new items.
2. Click **Add from database** (Ctrl+L).
3. Choose a database and search for the work, such as `cement plaster`. Use **All categories** to narrow the results.
4. Select the items with Ctrl+click or Shift+click and click **Add selected items**.

![Add items from a database](images/add-from-database.png)

GEstimator copies items together with their analyses, resources and parent headings. Imported resource codes carry a database prefix such as `DC23:0367`.

- **Modify & Add** applies the rate multiplier and analysis replacements from Program settings. **Modify & Add with rules…** applies bulk analysis rules as you import.
- **Database notes** explains how to choose items and what their rates include.

![Database notes](images/database-notes.png)

From the search field, use Up or Down to enter the results and Shift+Up or Shift+Down to select a range. In Resources, Enter adds the selection. In Schedule, Enter runs **Modify & Add**. Use Ctrl+Enter (Command+Enter on macOS) to keep the source rates and analyses.

### Enter items directly

- **Add item** (Ctrl+I) inserts an item in the selected category. **Add subitem** (Ctrl+Shift+I) inserts a child of the selected item.
- **Add category** or pasting a copied category inserts a group after the category of the last selected row, or before the first named category when nothing is selected. Copying a category includes its rows. Pasting ordinary rows onto a category header inserts them at the start of that category.
- Edit quantities directly or copy them from [measurements](#7-record-measurements). Use **Renumber schedule…** to put item codes in order, **Row colour** to highlight rows and **Rate discrepancies** to find stored rates that differ from their analyses.

Open **Estimate adjustments** next to **Overall estimate total** to apply percentage additions, subtotals, multipliers and rounding to the schedule subtotal. Add operations in order and move them with the arrows. Enter `5%` or `0.05` for a 5% addition. Insert **Subtotal** when the next percentage should include earlier additions. Click **Apply adjustments**, then save the project. See the [adjustment rules and example](../features/report-documents.md#estimate-adjustments).

## 5. Check and edit rate analyses

Select a schedule item and click **Edit analysis**. Use the **Project explorer** to look up other items and resources and the **Inspector** to check the selected row.

![Rate analysis of item 5.3](images/analysis.png)

GEstimator calculates an analysis from top to bottom.

| Row | What it does |
|---|---|
| **Group** | Totals materials, labour or other resources from each quantity and rate. |
| **Subtotal** | Sets the base for later percentage additions to the current total. |
| **Weighted addition** | Adds a fraction of the base. Enter `15%` or `0.15` for 15%. |
| **Multiplier** | Multiplies the base by a factor, for example to convert a lot rate to a unit rate. |
| **Round off** | Rounds the total to the chosen increment, such as 0.05. |

Add resources with **From database** or **Custom resource**. Add calculation rows individually or use **Default rows** or **Custom template**. Check the **Calculated unit rate** as you edit. **Apply analysis** updates the item and rates that depend on it. **Discard analysis** closes the draft. **Export analysis** and **Import analysis** exchange a single analysis with Excel.

### Bulk edit analyses

Use **Bulk edit analysis** in the Schedule ribbon to change several items in one step. For example, match a CP&OH row by description and set it to 10%, or match a resource by code and replace it. Review the preview before applying. The edit is one undo step, and you can save the rules as a preset.

## 6. Manage resources and rates

![Resources](images/resources.png)

Resources are the materials, labour and plant used in analyses. Editing a resource rate updates the analyses and items that use it.

- **Add from database** copies resources from an attached database.
- **Database rates** previews and updates the selected rates from another database.
- **Resource usage** shows where and how much of a resource is used. **Find analyses** opens the matches.
- **Refresh rates** recalculates item rates from their analyses.
- **Move resources**, **Cut** and **Paste** move rows between categories. **Renumber resources** updates their codes.

## 7. Record measurements

![Measurements](images/measurements.png)

1. In **Measurements**, click **Add measurement** and pick a template. Use **NLBH** for typical civil work, or pick a template for steel, electrical points or ducting.
2. Double-click the measurement or click **Edit records**.
3. Under **Measured quantity**, find and link the schedule item.
4. Use **Add record** (Ctrl+I) or **Add multiple records** to enter dimensions. Cells accept arithmetic such as `2*3.5+1.2`. Enter a negative quantity for a deduction, such as a door opening.
5. Click **Apply records**.

![Measurement records](images/measurement-records.png)

Click **Update quantities** in Measurements to copy the measured totals to the Schedule using the selected rounding. In the Schedule ribbon, **Measured quantities** updates only the selected items. Use **Import records** to bring in spreadsheet data and **Properties** to change a measurement's constants or links.

### Numeric expressions

Numeric fields accept `+`, `-`, `*`, `/`, `//`, `%`, and `**` for powers, along with parentheses and the constants `pi` and `e`. For example, enter `pi*(0.3**2)/4` for a circular area or `sin(radians(30))` for a 30-degree angle.

Supported functions are `abs`, `max`, `min`, `sqrt`, `cbrt`, `ceil`, `floor`, `trunc`, `round`, `sin`, `cos`, `tan`, `asin`, `acos`, `atan`, `degrees`, `radians`, `exp`, `log` and `log10`. Use `round(x, digits)` for decimal places and `log(x, base)` for a custom logarithm base.

An expression can use up to 200 characters. Power exponents and rounding digits range from −12 to 12. Rounding digits must be integers. Rate and quantity entries round to six decimal places. Measurement records retain their expressions and use the template's rounding. See [numeric evaluation](../architecture/backend.md#numeric-evaluation) for the full limits.

## 8. Import from and export to Excel

- **Import workbook** in Schedule or Resources imports items or resources from an `.xlsx` sheet. Choose the sheet and header row, match columns to fields and review the preview before importing.
- **Import analyses** imports rate analyses from a workbook.
- **Export workbook** in Schedule or Resources writes the full estimate to Excel, including the schedule, resources, measurements, resource usage and rate analyses. The Schedule sheet keeps **SUB ANALYSIS** rows visible. In 3.2.1, it excludes their amounts from the total when estimate adjustments are active. Starting with 3.2.2, it excludes those amounts in every case.

### Compose an estimate report

1. Open **Reports**. Enter the title, organization, office, reference and issue date in **Report details**. You can add a logo, which is saved with the project.
2. Click a numbered badge to include or exclude a section. Drag the handle or press Alt+Up or Alt+Down on it to move the section. Use **Add page or section** to add one. The cover and linked contents are included automatically.
3. Click **Generate preview**. Use **Fit page**, **Fit width**, zoom or **Jump to section** to inspect the pages. Regenerate the preview after project or report edits.
4. Choose PDF, HTML or Excel, then click **Export…**. Watch export progress in Reports.

![Report settings alongside a printed-page preview](images/reports.png)

The report **Schedule** shows category subtotals and the estimate total. Both **Schedule** and **Abstract** omit **SUB ANALYSIS** rows in the preview and all export formats. Those rows can contribute to the rates of billable items.

- **Layout.** Use **Page and typography** to change the font and scale. Where available, open a section to set its orientation or use **Customize columns** to choose and order columns. The arrows in **Report settings** change the sidebar width.
- **Cover, notes and signoff.** Use **Custom facing page template** and **Start from standard fields** to build a cover. Format the cover and notes with the toolbar or **Advanced HTML**. **Insert logo** places the logo field. Notes and signoff text can use fields such as `{{ name_of_work }}` and `{{ estimate_total }}`. Use **Start signoff on a separate page** when needed.
- **Measurements.** Add **Measurement abstract** to show the measured total for each linked schedule item. Include **Measurements** for the detailed tables and links between the two sections. Limit description length in the section settings or clear **Show item descriptions** in Measurements to hide the linked descriptions.

Use **Program settings → Estimate defaults** to set the starting report details, logo, cover, notes and signoff. Saved reports keep their project settings. **Reset report settings** restores the applicable defaults. Project **Undo** restores the previous settings.

Apply or discard pending analysis and measurement drafts before generating a report. Correct invalid report inputs or click **Discard pending edits**. Save the project to keep accepted report settings. See the [report reference](../features/report-documents.md) for section settings, templates and export details.

## 9. Save, tabs and recovery

- **Save project** (Ctrl+S) writes the working copy and keeps a backup of the previous version. **Save project copy** (Ctrl+Shift+S) writes a separate file.
- Each project tab keeps its own view, search, selection and undo history. Use Ctrl+Z to undo and Ctrl+Y to redo.
- After a crash, use the start page to recover unsaved work. When closing a project with unsaved changes, choose whether to save or discard them.

In Flatpak, **Save project** uses the file access you granted. With access to just the file, look for backups in the app's `project-backups` data directory. If the file is read-only, choose its folder when prompted so GEstimator can save and keep backups beside it.

## 10. Settings

- **Program settings** controls number and currency formats, appearance, search, cell editing, default analysis and report settings, **Modify & Add**, and the MCP server. Use **Restore shipped defaults** to load the original values, then **Save program settings** to apply them.
- **Project settings** holds the project name, code prefixes and database notes. Use **Open Reports** to edit report settings for that project.

## 11. Use an AI assistant (MCP)

A local [Model Context Protocol server](https://modelcontextprotocol.io) lets a compatible AI client read or edit the open estimate. Writes appear in the project and can be undone.

1. In **Program settings → MCP**, enable **Enable the MCP server for AI assistants** and save. Pick a guide from **Estimation skillset** in the **MCP** ribbon.
2. Use **Configure server** to set the port and choose **Read only** or **Read and write**. Copy the client configuration into your AI client.
3. Click **Start server** and start a new session in the client so it loads the GEstimator tools.

![MCP server settings](images/mcp.png)

The server listens on your computer and requires a connection token. Keep the token private and use **Rotate token** if it is exposed.

### Ask for an estimate

Choose **IN** for Indian civil and electrical takeoff and building services. Choose **Generic** to use the project's measurement rules and schedule. Give the assistant the drawings, scope and schedule of rates. Ask for draft quantities, source items, assumptions and missing inputs before asking it to apply the estimate.

- “Using DSR 2023, take off the ground-floor brickwork and plaster from plan A-101. Show me the proposed BOQ items first.”
- “Count the light and fan points on this layout and match them to DSR (E&M) 2025.”
- “Draft a preliminary lighting design and estimate for these offices. Flag missing inputs.”

If GEstimator tools are missing, check the client's MCP server list (for example, `claude mcp list` or `codex mcp list`). In Claude Code, type `@` to select a specific guide. Clients without a resource picker can list guides through `describe_source` with `section=skills`. See the [MCP guide](../architecture/mcp.md#estimation-skills-resources) for more on libraries and resources.

### Add an office skill library

1. On the **MCP** tab, click **Open user skill folder**.
2. Add a library with a `library.json` file and at least one skill folder containing `SKILL.md`. See the [folder and manifest format](../architecture/mcp.md#library-folders-and-manifest).
3. Click **Refresh skills**, then select the library in **Estimation skillset**.
4. If the library is missing, check **Configure server → Estimation skill libraries** for scan messages. Refresh after changing or removing library files.

## 12. Keyboard shortcuts

Open **Keyboard shortcuts** with the **?** button in the title bar for the full list.

| Action | Keys |
|---|---|
| Open / save / save copy | Ctrl+O / Ctrl+S / Ctrl+Shift+S |
| Find in current view | Ctrl+F |
| New tab / close tab / next tab | Ctrl+T / Ctrl+W / Ctrl+Tab |
| Undo / redo | Ctrl+Z / Ctrl+Y |
| Add item, record or resource / add subitem | Ctrl+I / Ctrl+Shift+I |
| Add from database | Ctrl+L |
| Copy / paste / duplicate / delete rows | Ctrl+C / Ctrl+V / Ctrl+D / Delete |
| Move row up / down | Alt+Up / Alt+Down |
| Edit cell / cancel / next cell | Enter or F2 / Escape / Tab |

On macOS use ⌘ in place of Ctrl.
