# Repository code quality audit — 2026-11-23

Navigation: [documentation index](README.md) · [current architecture](architecture/README.md)
· [development workflow](development-guidelines.md) · [verification](testing.md).
This is a dated audit/debt record; current contracts are maintained separately.

## 2026-12-05 remaining crashes with WebKitGTK 2.50.4

Resolved in source with the scoped disclosure rendering workaround described in
the [report contract](features/report-documents.md#desktop-workspace-lifetime).
The initial Program Settings outer-tab fix did not cover the following nested
lifetimes, which reproduced the same `RenderBox` weak-pointer abort:

| Priority | Area | Reproduction and resolution |
| --- | --- | --- |
| P2 | Reports settings | Opening the settings accordions in sequence and switching to Schedule aborted on 2.50.4. A CSS guard now hides closed bodies without native `content-visibility`; 20 accordion/navigation cycles passed on 2.50.4 and 2.52.6. |
| P2 | Shared facing-page editor | Repeated open, Advanced HTML/Rich text and close actions aborted in Reports and Program Settings → Estimate defaults. The same guard covers both containers, including other collapsed defaults panels; 25 cycles in each location and Program Settings Cancel passed on both renderer versions. |

The workaround preserves native disclosure semantics and does not alter editor
source conversion or persistence. Native checks used the application and real
backend outside Snap confinement; no patched store package has been verified.
The [validation log](migration/validation.md#report-and-facing-editor-disclosure-patch-2026-12-05)
records regression checks and remaining platform limits.

## 2026-12-01 report template maintainability

Report markup formerly lived in three Python string builders, its CSS in a
Python constant, and its facing/history starters in Vue/TypeScript strings.
These now live in one installed Jinja template directory with a strict loader,
escaped text and named data adapters. The
[developer guide](features/report-templates.md) maps the files, context and
other application adjustment points. The bounded author renderer and shared
presentation validator remain separate from trusted installed layouts.

The existing workbook writer exceeds the module/function review triggers.
This change only replaces its standard-cover row source; typed cells, formula
addressing and print coordination stay together. Converting that machinery
into text templates would obscure its spreadsheet contracts. A future workbook
refactor should extract cover/section presentation by concern while preserving
formula ownership and existing regression evidence.

Remaining findings: section titles/default order in `estimate_fields.py`, allowed
fields in `specification.py`, columns in `tables.py`, frontend choices in
`ReportSections.vue` and types in `reportTypes.ts` remain separate adjustment
points. Template iteration currently uses the application preview and regression
fixtures. Large shell/editor owners remain tracked below, and the production
build still warns about large frontend chunks. Proposed improvements are in the
[roadmap](roadmap.md#developer-customization-follow-ups).

This review is limited to reporting and the documented adjustment points; it
does not establish a complete UI audit.
Actual checks and platform limits belong in the
[validation log](migration/validation.md).

## Scope and conclusion

Reviewed the repository structure, development/release tooling, Python service
and engine boundaries, measurement loading and editing, Vue orchestration and
table helpers, native Rust bridge, stylesheet organization and regression suite.
This is a structural and targeted source audit, not a claim that every branch,
platform or external input has been exhaustively verified.

The domain/UI separation is sound: Python remains authoritative, desktop and MCP
share operations, and project copies, revisions, drafts and undo have useful
regression coverage. The main maintainability problems are oversized orchestration
modules, weak types in parts of the frontend, accumulated CSS overrides and an
absence of checks on ordinary pull requests. Project-loaded measurement text also
crossed an unsafe execution boundary; that warranted an immediate fix.

## Findings and changes

| Priority | Finding and evidence | Result |
| --- | --- | --- |
| P1 | `RecordCustom`, six measurement templates and `Spreadsheet.read_rows` evaluated numeric text with Python `eval`. Loading saved records bypasses the modern request validator. | Replaced these calls with `estimator/arithmetic.py`. It accepts bounded numeric AST operations and preserves legacy integer/float types and rounding. Regression tests assert that record callbacks and worksheet input never call the file-opening payload. |
| P1 | `template_loader.load_template` constructed a Python filename directly from a project-supplied plugin name. | Validate identifier names before reading source; reject symlinks and paths outside the installed template directory. Content-keyed caching and independent template instances are retained. Installed Python templates remain trusted executable code. |
| P2 | `ProjectEditor` combined transaction/history ownership with measurement presentation, item editing and record editing. `project.py` was 2,287 lines. | Extracted views/item operations into `measurements.py` and record operations into `measurement_records.py`. Small forwarding methods retain callers' existing API. Transaction and draft history ownership stays in `ProjectEditor`/`MeasurementDraft`. That phase left 1,869 lines; the later library extraction below leaves 1,527. |
| P2 | `App.vue` owned navigation/history/tab memory and MCP polling alongside shell rendering and the unsaved-work guard. | Extracted `useWorkspaceNavigation.ts` and `useWorkspaceMCP.ts`, with explicit workspace/guard/load/focus callbacks and document-local lifecycle state. The shell retains the single draft guard. Shared selection, history, ribbon context and status contracts are unchanged. |
| P2 | Project file dialogs, recovery, recent paths and OS-open completion/handoff also lived in `App.vue`. | Extracted `useProjectFiles.ts` with explicit guard, tab-action and post-save callbacks. Reused the guarded open handler for file-dialog submission. Native listener installation/cleanup and the single pending-action guard remain in the shell. `App.vue` decreased from 2,052 to 1,903 lines without template changes. |
| P2 | Analysis resources, workbook operations, custom templates and project analysis rules put dialog state and form markup in the shell. | Extracted `AnalysisDialogs.vue` with a shared resource insertion target and a typed workspace interface. Shared commands, error state and the shell's post-rule navigation are reused. `App.vue` decreased from 1,903 to 1,717 lines. |
| P2 | The analysis inspector mixed selected-row presentation and field handlers with shell coordination. | Extracted `AnalysisInspector.vue` with typed row and visibility inputs and events. The shell reuses the grid's edit callback and retains the navigation binding. `App.vue` decreased from 1,717 to 1,611 lines. |
| P2 | The Analysis ribbon groups and insertion button definitions were rendered inline in `App.vue`. | Extracted `AnalysisRibbon.vue` with typed command arguments and dialog events. The shell retains the shared host, workspace commands, tab navigation and panel visibility. `App.vue` decreased from 1,506 to 1,308 lines. |
| P2 | The Analysis explorer rendered search, pagination and item activation controls in the shell. | Extracted `AnalysisExplorer.vue`. The workspace still owns searches and the shell retains guarded navigation and resource insertion routing. `App.vue` decreased from 1,308 to 1,205 lines. |
| P2 | Schedule and resource database picker state and errors lived in the shell. | Extracted `ProjectDatabasePickers.vue` with a typed selection carrying the original revision, separate picker instances and the existing project-view command and error path. `App.vue` decreased from 1,611 to 1,563 lines. |
| P2 | `ProjectViews.vue` combined main-table coordination with record-page/detail loading, description editing, measurement properties and link-picker state. | Extracted `useMeasurementRecords.ts` and `useMeasurementProperties.ts`, retaining the common command/error boundary and parent-owned memory snapshot. `projectViewTypes.ts` types nullable measurement detail, metadata, records, links and properties. `measurementColumns.ts` isolates the existing Tabulator typing gaps and text-safe column presentation. |
| P2 | Resource category move and renumbering dialogs were staged in `ProjectViews.vue`. | Extracted `ResourceEditingDialogs.vue`. The view still owns command execution, selection, table refresh and undo notifications. |
| P2 | Schedule row colour, measured quantity updates and renumbering dialogs added form state and markup to `ProjectViews.vue`. | Extracted `ScheduleEditingDialogs.vue` and shared the rounding options with the Measurements ribbon. The view retains ribbon and keyboard routing, command execution and grid state. `ProjectViews.vue` decreased from 2,143 to 2,044 lines. |
| P2 | Deletion preview and confirmation were coupled to grid coordination in `ProjectViews.vue`. | Extracted `ProjectDeletionDialog.vue` with typed preview data and an explicit revision and selection snapshot. The project view retains the command, busy state and selection. `ProjectViews.vue` decreased from 2,044 to 1,962 lines. |
| P2 | Item add, edit and duplicate forms and category creation lived in `ProjectViews.vue`. | Extracted `ProjectItemDialogs.vue`. The view retains grid state, action routing and the common command path. Numbering and placement defaults still come from Python. `ProjectViews.vue` decreased from 1,962 to 1,823 lines. |
| P2 | Project and analysis workbook exports duplicated the save chooser and replacement flag. | Extracted `workbookExport.ts`. Both views keep their command and error handling, and Python retains the portal replacement and publication rules. |
| P2 | Three workbook import entry points in `ProjectViews.vue` carried dialog state, apply bindings and import status presentation. | Extracted `ProjectImportDialogs.vue`. The view retains ribbon routing, current revision and selection, shared commands and mapped-import refresh. `ProjectViews.vue` decreased from 1,820 to 1,790 lines. |
| P2 | Project grids and database pickers used dynamic row indexes and untyped table callbacks. | Typed schedule, resource, category and measurement list rows, full pages, row deltas and discrepancy results. `DataTable` carries the row type into selection, activation, editing and patches. Tabulator's untyped row access stays at the adapter. Grid projection helpers moved out of `ProjectViews.vue`. |
| P2 | `ProjectViews.vue` mixed project grid reads and refresh with command, ribbon and focus coordination. | Extracted page loading, search, type-ahead, incremental patches and table restoration into `useProjectGrid.ts`. The view retains selection, focus and the common command boundary. |
| P2 | The file form and recovery controls were rendered directly in `App.vue`. | Extracted `ProjectFileDialog.vue` with the same mode and path bindings and file-workflow handlers. The shell retains the shared unsaved-work guard. |
| P2 | `ProjectViews.vue` rendered the measurement properties form and schedule-link picker inline. | Moved both dialogs and their staged state into `MeasurementPropertiesDialog.vue`. The view still routes actions from the ribbon, grid and record links through the same command boundary. |
| P2 | The measurement record header, inline description field, totals and page controls were rendered in `ProjectViews.vue`. | Extracted `MeasurementRecordLayout.vue`. The view provides the shared grid and link controls, and the layout forwards draft, description and page actions to their existing owners. |
| P2 | The measurement record editor ribbon was rendered inline in `ProjectViews.vue`. | Extracted `MeasurementRecordRibbon.vue`, keeping the groups in the shared ribbon host and routing commands and dialogs through the view. |
| P2 | The Schedule, Resources and Measurements list ribbon groups were rendered inline in `ProjectViews.vue`. | Extracted `ProjectListRibbon.vue`. The view retains command routing, keyboard handlers and the rounding selection across measurement list and record transitions. `ProjectViews.vue` decreased from 1,351 to 1,025 lines. |
| P2 | Project keyboard event filtering and shortcut precedence were embedded in command dispatch in `ProjectViews.vue`. | Extracted `projectViewShortcuts.ts` and reused the same history action for local and workspace requests. The view still consumes events and executes the selected actions. `ProjectViews.vue` decreased from 1,025 to 994 lines. |
| P2 | `ProjectEditor` also owned attachment snapshots, catalog/notes presentation and a large library import pipeline. | Extracted `libraries.py` and `library_import.py`; factored the dependency stage and source ordering into helpers. Editor methods remain forwards, and the editor retains attachment lifetime and transaction/undo ownership. The factoring reconstructs the original import AST; focused and full backend regressions cover its behavior. |
| P2 | Schedule and resource edits shared a 255-line dispatcher inside `ProjectEditor`. | Extracted `project_edits.py` and separated row, category, clipboard, and selected-item operations. The editor retains the public forwarding method, revision and draft checks, transactions and history. `project.py` decreased from 1,523 to 1,271 lines. |
| P2 | `Service` implemented analysis row edits and resource insertion alongside draft guards and history. | Extracted `analysis_edits.py` and retained the public forwarding method. Guard, preview, rollback, acceptance and history ownership stay with the service. `service.py` decreased from 971 to 728 lines. |
| P2 | Project table reads, type-ahead, row deltas and presentation were embedded in `ProjectEditor`. | Extracted `project_tables.py`. It reads source and change state from the editor and returns the same table responses. `project.py` decreased from 1,271 to 1,019 lines. |
| P2 | Ribbon, table and dialog base selectors were repeatedly overridden later in the shared stylesheet. | Consolidated 17 repeated selectors and removed the obsolete compact ribbon mode. Dark/light and wide/narrow comparisons matched for the affected surfaces. |
| P2 | Six workbook writers were embedded in `ScheduleDatabase` alongside calculations and storage. | Extracted `workbook_export.py` with the existing database methods as forwards. The schedule, measurement abstract and analysis-item writers keep their worksheet row counters and formula anchors together. Compared baseline and refactored workbook contents, layout and progress across bundled data and a linked-measurement project. |
| P2 | Project connection and schema lifecycle lived in `ScheduleDatabase`, and version validation could leave a migrated column with the old file marker. | Extracted `database_lifecycle.py`. Version-one validation commits the column and marker together and closes its connection on every exit. Expected database errors keep their validation messages. Modern project and library callers still migrate their isolated copies. |
| P3 | The manual, About, Program Settings and Project Settings were bundled into the startup entry. | Load their local assets when opened. A cold Chromium production preview measured about 16.5 KB less compressed JavaScript before workspace reveal. Verified all four dialogs from local assets. |
| P2 | No root agent rules, no formatter configuration, inconsistent imports/spacing, and failing `cargo fmt --check`. | Added root rules and compatible Ruff, Prettier, rustfmt, EditorConfig and Git newline settings. Applied formatting to the changed Python files and the small Rust crate. Existing license headers are retained. |
| P2 | The only workflow was the tagged/manual release build. | Added a pull-request/master quality workflow. Hosted run `45185055551` exposed two portal fixture failures. The canonical temporary mount path passed the local reproduction and the Windows backend test step in run `45197823245`. |

Arithmetic remains bounded. Both numeric modes now share `NumericExpression`,
which allows `+ - * / // % **`, `pi`, `e` and the math functions documented in
the [manual](manual/README.md#numeric-expressions). Direct function calls are
explicitly listed; attribute access, containers, booleans, arbitrary names and
Python execution remain blocked. Input is limited to 200 characters and 64 AST
nodes, with finite real intermediate values of magnitude at most `1e12`.
Power exponents lie between -12 and 12, including fractional exponents for real
results; `round` digits are integers in the same range. Invalid loaded numeric
cells retain their raw text and use the engine's zero/blank fallback. Financial
entry uses Decimal arithmetic and six-place computed-entry rounding; template
evaluation retains integer/float semantics. Trigonometric functions necessarily
use standard math approximations. Custom installed templates should use
`evaluate_number` for their inputs.

## Follow-up on 2026-11-24

- Document lookup now compares current canonical paths for open projects. The
  same tab is reused for duplicate opens, its path clears on close, and later
  requests resolve symlinks again.
- Failed resource-category inserts roll back category ordering. A failed
  resource edit or insert returns the rejection without recording an undo step.
- The schedule view delegates rate discrepancy highlighting and its status
  panel. The keyboard shortcuts dialog owns the reference and its styling.
  Project reporting and file operations have dedicated Python modules. The
  measurement selection handler reuses the existing editor transaction and
  identity state.
- Project file browser workflows moved to a separate spec and reuse the
  existing real-backend harness. [The Windows failure evidence and validation](migration/validation.md)
  record the three affected scenarios.

### MCP estimating feedback

The Antigravity transcripts exposed clients that display successful MCP text
without the data in the structured envelope. The server now includes the compact
data in both representations. The same test runs exposed grouping and source
discovery gaps. See the [current MCP contract](architecture/mcp.md) for explicit
measurement placement and the [validation review](migration/validation.md#schedule-wrapping-and-mcp-estimating-feedback-2026-11-24)
for the observed project results. An agent's adherence to estimation guidance
still depends on the inputs it can obtain and how it applies that guidance.

`mcp_writes.py` (657 formatted lines) still groups existing write adapters by
public intent and shares the project transaction. This change extends two
existing paths. `DataTable.vue` (617 lines) keeps its Tabulator callbacks and
row lifecycle together. The sizing fix is scoped to attached tree rows in the
basic renderer. Review module boundaries when adding a new concern to either
module.

## Remaining work, in order

| Priority | Area | Next bounded change and acceptance check |
| --- | --- | --- |
| P2 | `modern/src/components/ProjectViews.vue` — 982 formatted lines | Rate discrepancies and resource usage have separate owners. Grid reads, paging, forms, the measurement record layout, both ribbons and shortcut recognition are extracted. Review the remaining grid command routing when extending an editor. |
| P2 | `modern/src/App.vue` — 1,134 formatted lines | Navigation, MCP refresh, file workflows, keyboard-shortcut help, project database pickers and the Analysis dialogs, inspector, ribbon and explorer are extracted. The shell retains the draft guard, active view, shared ribbon host and native lifecycle. Review editor presentation when it next changes. |
| P2 | `modern/backend/project.py` — 928 lines; `service.py` — 580 | Reporting, project file operations, library snapshot/import handling, project table presentation, schedule/resource edit dispatch and analysis edits are extracted. Keep revision checks, transaction scopes and undo ownership with the editor and service. Split further operation families when extended. |
| P2 | `library_import.import_items` — 255 lines; navigation, project-file and measurement composable setup | The import coordinator retains coupled conflict, batch numbering and final rate policies so it does not publish per row; split policy families when next extended. Composable setup keeps one closure for related state/lifetimes and smaller nested operations. File workflows share dialog/open completion state; measurement owners share record/detail lifetimes or staged form/picker state. These owners exceed the function-size review trigger for an explicit ownership reason, not because the trigger was disabled. |
| P2 | `modern/src/style.css` — 3,715 formatted lines | The repeated ribbon, table and dialog rules are consolidated, the document rail rules are grouped, and the keyboard-shortcuts styles live with their dialog. Continue consolidating feature-local overrides when editing a surface, with dark/light/narrow verification. |
| P2 | `estimator/data/schedule.py` — 3,318 formatted lines; broad legacy exception handlers | Workbook output, database lifecycle and billable amounts have separate owners. The batch rate operation now lives in the engine and keeps its graph traversal, bulk reads and ordered writes together. The legacy rate update has distinct one-pass behavior and undo. Narrow the remaining broad handlers when editing their owning operation, with fixed calculation baselines and real-data parity for engine changes. |
| P3 | Production frontend entry — about 1.22 MB, 312 KB gzip | The optional help and settings dialogs load on demand. Further startup work needs a native WebView profile before splitting core editors. Keep Vite's large-chunk warning visible. |
| P3 | `tools/` database builders and large test modules | Project file workflows have their own browser spec. Split further editor workflows and build phases when next edited. Preserve generated database results. |

The remaining items are explicit follow-up debt, not completed refactors. A
single broad rewrite of all large files would make behavior changes harder to
review and validate. The root rules require extracting new concerns before
growing these hotspots further.

### Flatpak behavior to preserve

The file chooser changes in `f1d55d3` add acceptance checks for refactors that
touch file workflows, library management or workbook export. The project database
pickers still use attached database IDs. The database manager owns path selection
and library reselection.

- Keep portal paths from the chooser and file-manager forwarding on the guarded
  project-open path. A cancelled folder chooser leaves edits and any pending
  Save/Discard action intact. Preserve the writable file grant and folder grant
  behavior described in the [save contract](architecture/database-format.md#working-copies-save-and-recovery).
- Keep remembered-library reselection tied to its original entry. A successful
  attachment replaces the saved path, and a cancellation or failure leaves the
  original entry available to retry.
- Keep SQLite write-ahead-log rejection for single-file grants. Publish a
  chooser-confirmed replacement only after writing a complete project or workbook.

Run the relevant [portal persistence tests](../tests/test_portal_files.py) and
[browser workflows](testing.md#browser-integration-suite) when moving these
paths. Use the [installed Flatpak review](../packaging/flathub/README.md#linux-desktop-review)
to verify native chooser behavior, file forwarding and Documents mount access.

## Enforcement

- `AGENTS.md` defines ownership, safe input handling, meaningful regression
  coverage, comments in simple English and logical-step comments for complex
  functions. 600-line modules and 80-line functions trigger review, not automatic
  rejection; line count alone does not establish code quality.
- `pyproject.toml` uses the requested FreeCAD-HVAC settings: 120 columns,
  `skip-magic-trailing-comma`, `E302/E303/I` and
  `split-on-trailing-comma = false`, with preview enabled for spacing checks.
- `tools/check_quality.py` checks staged, unstaged and untracked source. With
  `--base <ref>`, it also checks changes since the merge base. It runs Ruff,
  local pinned Prettier and Rust formatting as applicable. It does not claim to
  replace tests, architectural review or a full semantic linter.
- Formatting adoption is incremental. Untouched legacy Python/Vue/CSS files are
  not a passing whole-tree formatting baseline. The current changed files pass;
  later edits must bring their changed files into the checked-in style.
- Current development contracts now have a [documentation index](README.md),
  separate [architecture references](architecture/README.md), source/test maps,
  [verification guide](testing.md) and explicitly labeled migration history.
  `tools/check_docs.py` checks local targets/anchors and current-page discovery
  in CI. Documentation links are checked automatically; semantic accuracy still
  requires comparing the owning source and tests when behavior changes.

Actual commands, results and platform limits are recorded in the
[validation log](migration/validation.md).

## 2026-11-29 report release packaging blocker

The initial audit at report commit `818a93d` tested the frozen Linux backend outside the checkout with all
eight measurement templates, bundled fonts and an isolated PATH. HTML and XLSX
exports succeeded, but PDF availability was false without an external renderer.
Supplying the development WeasyPrint executable made PDF export succeed.

That build did not satisfy the [required renderer release gate](releasing.md#required-pdf-renderer-gate).
At that point, root runtime requirements omitted WeasyPrint; `modern/bundle_backend.py` built
only the backend, and the Tauri configuration shipped no renderer resource or
additional renderer binary. Required work remains: package the managed renderer
and native libraries for each distribution, update offline package inputs, and
verify PDF export from clean Linux/Windows installations. The standalone Windows
executable remains an allowed route. Passing source tests or this frozen-backend
smoke test must not be described as complete release readiness.

The follow-up implements the required dependency closure, embedded Linux renderer,
checksum-verified Windows onedir payload and offline Flatpak inputs. Sidecar
builds must pass PDF export with no renderer on PATH. The implementation blocker
is resolved; clean installed package verification remains a release gate. See
the [validation log](migration/validation.md) for current local evidence.

The build-only PDF smoke-check routine is 83 lines including its nested 13-line
JSON request helper. It intentionally keeps subprocess startup, export proof,
watchdog and failure cleanup in one lifecycle; no application domain module was
extended to own packaging concerns.


## 2026-11-24 report prototype audit limit

The [report rendering experiment](report-module-plan.md) is isolated under tools;
its optional dependencies are not yet shipped by the application. No oversized
app module was extended. Before production integration, prove real-project amount
parity and revision/draft preservation, bound custom-template rendering in an
isolated worker, validate template bundles and saved definitions, and verify
native font/Pango packaging. Sample-document success does not close those gates.


## 2026-11-26 report foundation boundary

The initial [report document contract](features/report-documents.md) lives in a
dedicated reporting package with a small Service forward. No runtime dependency,
project schema, transaction owner or public MCP surface was added. Frozen values
separate data assembly from the optional rendering experiment. Production export
publication, additional section datasets, workspace/browser workflows and
packaged rendering remain unfinished; this does not close the prototype gates.


## 2026-11-26 initial Reports workflow

The named ReportWorkspace component owns its form, preview, chooser and error
state. The shell only adds navigation/forwarding; reporting calculations remain
in Python. Fixed HTML and Excel renderers consume one immutable document. The
managed CLI adapter is shared with the prototype via a compatibility import,
with no new runtime dependencies or packaged template assets. Native Windows
CLI distribution, quotas/cancellation, richer section adapters, persisted report
settings and custom template lifecycle remain open. The new workflow does not
claim the complete report proposal or production package gates are finished.


## 2026-11-26 core report datasets

Added a bounded reporting dataset adapter for batch analysis/catalog reads and
engine-owned direct usage. The engine change is an optional selection on the
existing usage read plus joined schedule data; no arithmetic rule changed.
The large schedule module was not structurally expanded beyond that owner method.
HTML/workbook section bodies have named helpers rather than growing shell
functions past the review threshold. Full baseline usage and analysis parity
were compared against bundled databases. GElectrical's supplied template/CSS
were reviewed for layout patterns; the runtime uses GEstimator's own fixed output.
Measurements/narrative, persisted definitions, customization and renderer release
hardening remain future work.


## 2026-11-26 measurement and narrative reports

A dedicated measurement report adapter snapshots accepted engine records without
allocating editor IDs or activating drafts. Existing column/output metadata and
renderer helpers are reused. Multi-output sheets retain all outputs when filtered
by a matching schedule link; unlike units are never aggregated. Narrative bodies
are bounded plain text per section and use the existing HTML escaping and literal
Excel cell boundaries. No engine, persistence schema or runtime dependency changed.
Saved definitions, custom layouts/templates and renderer release hardening remain
open. Native installed-package and portal behavior were not exercised here.


## 2026-11-26 report column and orientation settings

Fixed-table column definitions, validation and immutable row projection share a
small reporting module instead of duplicating column selection in HTML and Excel.
Default renderer differences are retained, while explicit selections agree across
formats. The new ReportSectionLayout component owns bounded presentation input;
financial data and validation remain in Python. Explicit orientation overrides
apply to each section after renderer defaults. No engine, project schema, native
code or runtime dependency changed. Saved definitions, office templates, custom
layouts and release hardening remain open. Browser checks can use a separate
PLAYWRIGHT_PORT, including secondary contexts, to avoid occupying the Tauri port.


## 2026-11-27 optional saved report definitions

A dedicated reporting settings adapter validates/normalizes an optional project
key. Service adds only forwards; ProjectEditor.mutate retains transaction/undo
ownership. A single App.vue changed-event forward refreshes authoritative state.
Read-only snapshots and local composition remain separate from explicit Apply
and normal project Save. Unknown/future optional JSON survives untouched until
explicit replacement. The archived engine's existing writers were exercised on
a disposable project before enabling persistence; no tables or file marker changed.
Persisted selection filters are rejected until deletion/key-reuse invalidation
is covered. Office templates, packaging and renderer hardening remain open.


## 2026-11-27 report presentation

Added a focused ReportAppearance component reusing the existing system-font
operation; no new font enumerator, native command or runtime dependency. Python
validates saved typography, quotes CSS family strings and applies margins/font
roles in the existing document renderers. Shared proportional widths follow
column meaning and survive projection/reordering without changing amounts.
ReportWorkspace uses numbered native disclosure groups; section settings share
one open group, with inclusion/order controls still available when collapsed.
The fixed stylesheet now has a GElectrical-inspired running header and ruled
footer. Office templates and installed-platform renderer/font verification
remain outside this change. Validation evidence is recorded in the dated log.


## 2026-11-27 estimate report composition

ReportSections now owns repeated instances, drag/keyboard ordering and numbered
include toggles. EstimateFieldsEditor, SignoffEditor and ReportNotesEditor share
bounded form controls across program/project/report settings. Project settings
writes forward to a focused metadata helper, retaining ProjectEditor transactions.
Grouped immutable datasets and a bounded Jinja AST renderer supply HTML/Excel
without new calculations. Original Iosevka faces/license are packaged and embedded
for offline HTML/PDF. Full renderer cancellation/quotas, office layout bundles and
installed Windows/portal verification remain open; local frozen Linux evidence
is recorded in validation. XLSX retains font names rather than embedding fonts.

## 2026-11-27 report settings and export follow-up

Settings use shared, keyboard-accessible tabs for notes and signature blocks.
The report sidebar keeps scrolling input separate from preview and export
controls. The Tauri WebView permits embedded images and fonts. The preview
frame retains its sandbox and restrictive content policy.

The project owner still validates revisions and captures accepted data.
Background rendering uses an immutable snapshot and the existing export
publication boundary. The PDF renderer has its own 120-second limit.
Renderer process-tree cancellation, installed WebView and Flatpak portal
verification remain deployment work.

Excel formulas refer to generated cells and validated numeric inputs. Formula
addressing and analysis state live in a separate workbook module. The HTML
measurement layout owns printable cross-references. The engine continues to
own accepted quantities and rates. Stored schedule overrides retain their value
in the workbook. Measurement formula inputs may appear beside the print area
when an installed template's visible record precision differs from its sum inputs.

## 2026-11-29 browser teardown validation limit

The full Chromium run reported one `write after end` in the report busy-preview
scenario, with its stack at `workspaceHarness.ts` writing to backend stdin.
`useWorkspaceHarness` ends that stream in `afterEach` before the page fixture is
closed, leaving a possible race with late frontend requests. All 18 report cases,
including the affected scenario, passed on the subsequent focused run. This does
not establish a clean full-suite result. Follow-up should coordinate page/request
shutdown before backend teardown while retaining failure artifacts; no application
behavior was changed to suppress this test error. Actual evidence is in the
[validation log](migration/validation.md).

## 2026-11-29 author report templates

Formatted notes and custom facing pages share `reporting/markup.py` rather than
adding independent HTML sanitizers in each editor/export. Estimate substitutions
are escaped before presentation validation. Existing notes without a format stay
plain text; new defaults use Markdown. The editable history-sheet starter is opt-in. `workbook_markup.py` owns the Excel
projection and its row/cell bounds. CSS stays scoped to facing-page descendants;
active content, external assets and unsupported syntax fail visibly.

The existing `Section.parse` validator remains above the 80-line review trigger:
it keeps one immutable section schema and its cross-field constraints together.
The new format choice adds a bounded field to that owner. Workbook coordination
remains in the existing writer; parsing and formatted output are separate modules.
Custom browser CSS/positioning and images deliberately do not map to Excel.
Native WebView/installed-package checks remain outside local browser/PDF proof.

The report browser spec remains above the module-size trigger. The added scenario
uses its existing real-backend fixture and report navigation helper; it keeps
one complete author-template workflow together rather than duplicating the
harness in a new test owner.

## Pending notes review — 2026-11-30

Report notes use the shared rich-text and Advanced HTML editor. Review the
default notes and inheritance workflow against the
[implemented contract](features/report-documents.md#formatted-notes-and-custom-facing-pages).
The [historical validation record](migration/validation.md#markdown-history-notes-follow-up--2026-11-29)
describes the earlier Markdown implementation.

## 2026-11-30 report settings consolidation

Reports owns editing of the project report definition. Its settings composable
groups input edits and coordinates with the existing ProjectEditor transaction,
history and save boundaries. The application shell connects the report editor to
the existing file, navigation and history actions. Legacy estimate defaults
remain readable and are retained during ordinary project saves.

Template validation on edits checks markup using the report fields and sample
totals and counts. Preview and export still validate the rendered output with
actual estimate data, which can select other branches in a template. The pending
notes syntax and export fidelity review remains open.


## 2026-11-30 measurement and notes layout

Measurement columns use a shared mapping for italic link remarks in HTML/PDF
and Excel. Excel writes rich text inside the existing header cells, preserving
record and total formula positions. Headerless notes use the shared
presentation tree. The separate owner review of notes syntax remains open.


## 2026-11-30 report reordering

Report row reordering now shares a pointer-capture and keyboard helper. Native
file drop stays with the desktop shell. The report editor restores the focused
handle across a settings refresh when that control still exists. The dated
[validation](migration/validation.md#report-reordering-2026-11-30) records the
Windows WebView2 comparison and browser coverage.


## 2026-11-30 visual report editing

**Pending owner review.** Review the facing-page and notes toolbar, table cell
properties and borders, and formatting in report exports. The
[validation log](migration/validation.md#suneditor-formatting-and-table-controls-2026-11-30)
records the checks performed.

`ReportHtmlEditor` owns source and visual mode selection. `ReportVisualEditor`
integrates the locally bundled SunEditor toolbar and only receives HTML prepared
by the existing backend markup validator. The table adapter removes editor
wrappers before saving cell and column presentation as standard HTML. Custom
layout and complex template logic use the source editor. The report's autosave and preview
boundaries continue to govern authored content. The editor is a separate Vite
chunk loaded when the visual field mounts. Installed WebView behavior and the
offline Flatpak build remain outside the Chromium checks.

## 2026-12-02 shared Schedule and report controls

The Schedule and Resources share their page controls and grid page-size
constant. The Schedule footer composes that control with the existing
adjustments dialog and money formatter. Its extraction reduces the UI owned
directly by `ProjectViews.vue`.

`RibbonToolbar` owns density and overflow presentation across views. The ribbon
and report settings toggles use the central icon and button styles, and report
reset uses the existing settings write and project history. The Schedule footer
layout and report sidebar width remain specific to their own surfaces.

Button help uses one overlay and the button's accessible name. Workspaces
provide action details through `data-tooltip`.
