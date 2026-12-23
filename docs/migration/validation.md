# Validation record — 2026-11-13

> Dated validation evidence. Use the [documentation index](../README.md) and
> [testing guide](../testing.md) for current guidance. Later entries may supersede
> earlier limits; keep historical results in their original date context.

Report editor CI timing (2026-12-22). Run 51 logged a 5.2-second report
settings write during the SunEditor workflow. The three checks for completed
edits now allow the report suite's 25-second wait for the status change.
All three focused Playwright tests passed locally, including the new check
for the edited cell before preview. Run 52 also passed all 341 backend tests
on Windows, including the symlink isolation case.

Shared resource isolation (2026-12-22). CI run 51 exposed a stale resource
count in the symlink test. The test now checks every published URI against
the office skill and shared guides, including any unexpected reference.
Local Windows skill tests passed 18 with the symlink case skipped for lack
of privileges. Changed-file quality and whitespace checks passed.

Compact MCP discovery (2026-12-22). Tested both state formats, short template
listings and exact code lookup against full definitions, the five-result
search default and optional item details. Windows Python discovery with
`GIT_CONFIG_COUNT=0` passed 338 tests with three symlink skips. Playwright
passed 145 with the large-project performance test skipped. The frontend
build passed with a chunk-size warning. Quality, documentation and whitespace
checks passed. The writable discovery response measured 16,362 bytes.

Replayed the 60 [search examples](../../tests/data/search_eval.json) through
`search_items` with limits of 5 and 10. At least one expected code appeared
in 50 and 55 queries respectively. Mean recall over each query's expected
codes was 83.3% and 90.8%. Counting one compact JSON tool response with
`o200k_base` gave a mean of 534 and 926 tokens. Retrying only the ten known
misses at limit 10 would average 699 response tokens. This assumes perfect
recognition of misses and excludes request tokens. With a new project and
the IN library, full and compact state used 1,852 and 57 tokens. Full and
compact template listings used 2,431 and 327 tokens. NLBH alone used 389.

MCP database note tracking and guidance precedence (2026-12-22). Verified
independent overview and category reminders across clients and same-named
database snapshots, anonymous requests and skill refresh. The initialization
instructions remain within the word budget. Windows Python discovery with
`GIT_CONFIG_COUNT=0` passed 335 tests with three symlink skips. Playwright
passed 145 with the large-project performance test skipped. The production
build passed with a chunk-size warning. Changed-file quality, documentation
and whitespace checks passed.

MCP shared skill reminders (2026-12-22). Verified startup and state guidance,
two isolated HTTP sessions, resource and tool reads, refresh invalidation,
anonymous requests and one reminder per guide in an undoable batch. Entered
the four documented expression examples through MCP and checked retained text
and NLBH totals (18, 0.071, 5 and 6.928). On Windows, Python discovery with
`GIT_CONFIG_COUNT=0` passed 333 tests with three symlink skips. Playwright
passed 145 with the large-project performance test skipped. The frontend build
passed with a chunk-size warning. Changed-file quality, documentation and
whitespace checks passed. Retrieval tracking cannot verify agent comprehension.

Shared estimating skills (2026-12-22). Added estimate preparation, measurement
and common Indian guidance. Verified catalog selection, refresh, shared references
and coverage of the installed measurement templates. Checked DSR (E&M) 2025
schedule warnings for omitted parents, skipped conflicts with a different
reference and renamed parent and child codes. On Windows, 331 Python
tests passed and three symlink tests skipped. The full run used
`GIT_CONFIG_COUNT=0` to avoid an inherited empty Git configuration value.
Playwright passed 145 tests and skipped one. The frontend build passed with
a large-chunk warning. Changed-file quality, documentation and whitespace
checks passed. These checks cover skill delivery and content, not agent adherence.

Windows CI browser validation and workflow decoupling (2026-11-23): **239 Python tests pass** and the production frontend build (`vue-tsc --noEmit && vite build`) succeeds cleanly. Resolved eight failing Playwright browser scenarios on Windows CI across four root causes:
1. Windows 8.3 short name and canonical path identity: added backend `path.canonical` service method to resolve filesystem paths via `resolve_input` (strictly resolving 8.3 aliases and symlinks), implemented canonical/case-insensitive path comparison in `documents.ts` (`findDocumentForPath`, `pathsEqual`, `normalizePath`), deduplicated recent project entries consistently without stripping requested paths, and prevented duplicate tab instantiation when opening existing projects through OS events or dialog inputs.
2. Cross-platform layout: added a 3px cushion to 2D canvas measurement in `RibbonToolbar.vue` to prevent subpixel word wrapping on Segoe UI under 80px button width; enforced bounded `targetHeight` and width-sensitive ResizeObserver handling in `middleEllipsis.ts` with `calc(5 * 1.35em)` fallback in `style.css`; documented subpixel row centering in Tabulator versus text editor flex-start alignment in `workspace.spec.ts`.
3. Persistent dialog Escape handling: fixed Escape closing in `PersistentDialog.vue` by ignoring only currently visible child popovers/menus rather than stale DOM nodes, and registering keydown listener in the capture phase.
4. CI architecture and test diagnostics: split `.github/workflows/quality.yml` into non-blocking `formatting` (Ubuntu) and independent blocking `backend`, `browser`, and `native` jobs (Windows) with Playwright artifact capture on failure (`playwright-report` and `test-results`). Target browser tests and full regression test suite pass.

Filter-inspired bulk-edit continuation (2026-11-16): **93 Python tests pass**; the two affected analysis browser workflows and the new nested-condition/preset workflow pass, building on the 32-workflow baseline below. New checks exercise nested AND/OR groups, numeric ranges/inequality and empty-value operators, bounded nesting, project-independent typed MCP validation, named preset save/reload/delete across page reload, exclusion of project scope/IDs/revision from presets, and storage-write failures retaining current rules and project data. Production frontend, locked offline Linux native debug and rebuilt Python sidecar builds pass. The final frozen-process contract verifies nested rule validation, range/OR preview/apply, dependency rates, undo and original-source preservation. The reference filter components were inspected through GitHub; an interactive browser connection was unavailable.

Native packaging check (2026-11-16): the locked offline Linux debug build passes and produces `modern/src-tauri/target/debug/gestimator-modern`. The Python sidecar has been rebuilt with the project analysis-rule module.

Project analysis rules and persistent pickers (2026-11-16): **91 Python tests and all 32 Chromium workflows pass**, with browser coverage completed in two batches after the first long run was terminated at 20 successful cases. Focused follow-up checks also pass after the final changes. New regression proof covers ordered type/text/numeric matches, category/child scope deduplication, insert/replace/delete and resource reassignment, dependency rates, atomic validation, dirty/stale guards, no-op history, preview/apply equivalence, project undo/redo, MCP adapters and source preservation. Persistent picker tests verify the same table instance, page, filters, selection and exact scroll without repeating library item queries, including editor switches and the separate rate workflow. Back-to-Schedule and Alt+Left use the dirty-draft prompt. Ribbons fit every tab from 1600 to 700 px, retain equal depth/aligned full icons, support enlarged desktop text and top-align short stacks. TypeScript/Vue production builds pass. The rebuilt frozen Python backend passes rules preview/apply/dependency/undo/source-preservation contracts. The existing bundle-size warning remains; native OS interaction is still a platform test gate.

Latest workbench/agent continuation (2026-11-15): **87 Python tests and 28 Chromium/Playwright workflows pass**, with TypeScript/Vue production and locked offline Linux native debug builds and frozen-backend MCP read/write contracts. See the final section, [workbench refinement](workbench-refinement.md) and [server workflow](mcp-server.md) for scope and protocol boundaries.

Database picker refinement (2026-11-15): the Vue/TypeScript production build and five targeted Chromium workflows pass. Two new workflows cover Schedule/Resource picker category filters composed with search, source-change filter/selection resets, plain drag selection across category headings without selecting text, importing only the double-clicked item, undo and source-file preservation. The existing database/rate workflow, project category/toolbar workflow and cross-editor cell-navigation workflow also pass. Python/native code is unchanged in this increment; the prior full-suite/native results above are the baseline, not a new native platform test.

Environment: Ubuntu 26.04 x86_64, Python 3.14.4, Node 24.21.0, Rust 1.98.1, GTK 3.24.52 and WebKitGTK 2.52.6. Python dependencies are the existing requirements; PyInstaller 6.22.3 was added only to the development environment. npm/Cargo dependency locks are included.

Passed:

* `python -m unittest discover -s tests -v`: six tests. Golden original-source calculations cover every analysis item type, VAT/discount, order-sensitive weights, rounding and final-rate selection. Service tests cover multiline edits, quantity/rate edits, copying/pasting, stable identities through moves, delete, undo/redo, stale revision, invalid decimals, subprocess protocol recovery and absence of GTK imports. Real DSREM2022 database tests cover isolated opening, paging, transaction rollback, edited analysis/resource persistence, saved calculated rate, project metadata preservation, source hash preservation, overwrite refusal and analysis Excel formula output.
* `npm run --prefix modern build`: TypeScript checking and production Vue build. One expected bundle-size warning: approximately 800 kB uncompressed JS with full Tabulator and component theme.
* `cargo check --manifest-path modern/src-tauri/Cargo.toml --offline`: Rust/Tauri compile check.
* `python modern/bundle_backend.py`: native Linux one-file sidecar build, GTK excluded. Frozen executable smoke test: state request, 100 sequential requests and shutdown exit 0.
* Legacy GTK compatibility import using system Python with the installed pure-Python dependencies: MainApp and CellRendererMultilineText import successfully. The moved GTK application is byte-identical to HEAD's original package initializer; all extracted misc function/class ASTs match their originals. No source edits to the calculation/database implementation.
* `git diff --check` passes.

Performance smoke measurements (single local run, not a release budget): frozen sidecar startup/state about 204 ms, mean warm state IPC 0.033 ms for an empty demo; 10,000 resource entries with multiline descriptions, median Python state construction/evaluation 27.33 ms over ten iterations; Python maximum RSS about 59,184 KiB. These exclude Rust/WebView rendering and JSON transport of the large table. Reproduce engine benchmark with `python -m modern.benchmark`.

Not validated: interactive desktop flows, table navigation/clipboard behavior in WebKit, UI responsiveness at scale, full application memory/startup, crash replay, v1 migration, all external library variants, estimates containing custom measurement plugins, full Excel workbook/style/print equivalence, Windows/macOS installers and PDF output. A compile/build success is not feature parity. No original project file was migrated or replaced.


## Workspace refinement validation

* Seven Python regression tests pass, including dirty-state transitions, undo back to a clean checkpoint, explicit discard, metadata, and save-copy clearing the checkpoint.
* Two Chromium/Playwright integration scenarios pass against the real Python process: custom resource entry with multiline text/VAT/discount, inspector quantity editing, calculated rates, undo, calculation-row insertion, Tabulator header alignment through state updates, light/dark themes, panel toggling, compact/narrow layout; and real project loading, search/navigation, unsaved-draft guard/cancel, save-copy and clean-state feedback.
* TypeScript + Vite production build and native `tauri build --debug --no-bundle` pass. The native dialog plugin and close-event capabilities compile. The approximately 841 kB JS bundle still produces a size warning.
* The Python sidecar was rebuilt with PyInstaller. GTK entry points and calculation implementation remain unchanged by this refinement.

These browser tests substitute the Tauri transport, not the engine. They do not validate real OS dialogs, native close interception, platform WebView differences, installers, or crash recovery. Screenshots are generated from real backend responses; the project screenshot uses DSREM2022. The computer-use browser host was unavailable, so native interaction remains a manual gate.

Reviewed rendered dark/light layouts and the populated DSREM2022 analysis; preview images are in `screenshots/`. A final frozen-backend smoke check passed state retrieval, structured missing-file error and clean shutdown. Native OS interaction remains unverified.

## Schedule/resource/measurement implementation and system typography

Final checks for this increment:

* **24 Python regression tests pass.** Coverage now includes selection-based analysis insertion, entry/group/analysis metadata, safe arithmetic, independent resource duplication, copy/paste preserving destination resource definitions, apply across several items, persisted currency precision, transactional project undo/redo, schedule/resource CRUD and dependency updates, row/cell paste, mapped Excel import rollback, external-library snapshots/prefixes/source hashes, new-project settings, and version 1 migration on a copy.
* Each of the **eight shipped measurement templates** was populated through the service, compared with direct use of its existing Python callbacks, and included in a workbook export. NLBH schedule links, quantities, record duplication/undo and persisted measurement models also pass.
* **Four browser integration scenarios pass** against the persistent real Python backend: analysis editing/undo/themes, real-project draft guard/save-copy, native-sized typography plus schedule/resource/measurement editing and cell paste, and new-project/settings/mapped import. Browser tests replace only the native IPC/OS-event transport. Typography uses the current desktop setting (`Iosevka 11`) in the test transport; the actual native Rust bridge reads GTK/Pango settings, observes changes and compiles successfully.
* `npm run tauri -- build --debug --no-bundle` passes, including TypeScript, Vite and native Rust linking. The production JS bundle is approximately 874 kB uncompressed and still emits a size warning.
* The PyInstaller sidecar includes all measurement template source assets. Its frozen-process check passes new project creation, template discovery (8), custom measurement insertion, record calculation and clean shutdown.
* Legacy GTK MainApp and multiline renderer imports pass. Calculation methods were not changed. The v1 migration's table target/connection lifetime were corrected under regression tests.
* Source whitespace verification uses `git -c core.whitespace=cr-at-eol diff --check` because the legacy schedule source retains its original CRLF line endings.

Rendered schedule, resource and measurement examples are in `screenshots/*-desktop.png`. These are browser renderings of the desktop workspace, not evidence of native OS menu/dialog interaction. Native menus, OS dialogs, close events, live typography changes, Windows/macOS, cross-instance clipboard, save/recovery and the remaining entries in [the parity ledger](parity.md) remain explicit gates. This increment does **not** declare full replacement parity.


## Application menu / context ribbon milestone

Before shell edits, 24 Python tests and the production frontend build passed. After the change, five browser scenarios pass, including the four existing editing/export/import flows and a new logo-menu/ribbon/header-history scenario. Menu Escape/focus restoration, disabled file commands, icon-only accessible buttons, removal of duplicate tabs, active-view tool changes and project undo/redo through the header are covered. TypeScript/Vite and Rust checks pass. The Python protocol and calculation engine were unchanged in this milestone. Native OS interaction remains a manual platform gate.

## Category and measurement ordering milestone

* **30 Python regression tests pass** (`.venv/bin/python -m unittest discover -s tests -v`). Added coverage includes empty category visibility/rename/order/undo, category deletion with measurement records/remarks retained and links restored on undo, preventing association reuse after inserting another schedule item, used-resource protection/unused/all deletion and rate restoration, complete-category selection beyond a 100-row page, overlapping selection deduplication and invalid-ID rollback, prefixed library imports with parent code collisions/source hash preservation, and measurement record ordering with stable IDs/values/totals/undo/redo.
* **Six Playwright integration scenarios pass** against the persistent Python service. The new scenario exercises category add/move/delete/cancel/undo, whole-category library import, and both used-resource deletion policies. The measurement scenario now exercises record duplication/reordering/deletion and header undo. Testing exposed and resolved a source-switch/import race; the source selector is disabled during requests and selection resets on source changes.
* TypeScript/Vite production compilation, `cargo check --offline`, and `npm run --prefix modern tauri -- build --debug --no-bundle` pass. The approximately 895 kB uncompressed JS bundle retains its existing size warning.
* Rebuilt the Linux PyInstaller sidecar and exercised new-project creation, empty-category creation, delete preview/delete/undo, discovery of all eight measurement templates and clean process shutdown in the frozen executable.
* Reviewed the rendered category-deletion dialog with all three policy buttons and inherited system typography. Refreshed editor screenshots and added [the deletion preview](screenshots/category-deletion.png). `git diff --check` passes.

The original GTK views and calculation methods are unchanged by these two milestones. No database schema change is introduced. Full parity is still gated by the remaining workflows in [parity.md](parity.md), especially save/recovery, advanced editor operations, spreadsheet equivalence and native/cross-platform interaction. Chromium tests substitute native IPC/dialog transport; they do not verify real WebKit/OS behavior.

## Windows x64 development and packaging

Validated on Windows 11 x64 (build 26200) with Visual Studio Build Tools 2022, Windows SDK 10.0.26100.0, Edge WebView2 157.0.4341.46, Rust 1.99.0 (MSVC), Node.js 24.20.0, npm 11.19.0, CPython 3.14.8 and PyInstaller 6.22.3.

* Dependency installation, all 30 baseline Python tests, six baseline Playwright scenarios using Chrome, the production Vue build, and the locked Cargo check passed.
* The frozen Windows sidecar returned UTF-8 JSON, created a project, discovered all eight measurement templates and shut down cleanly.
* `npm.cmd run --prefix modern tauri -- dev` started the app in WebView2 and connected to the Python engine. The open-project dialog launched the native Windows file picker.
* `npm.cmd run --prefix modern tauri -- build --bundles nsis -- --locked` produced an x64 installer. Archive inspection confirmed it contains the app and sidecar executables. A clean-machine installation and the full native interaction matrix remain to be exercised.

## Resource price updates from attached libraries

All 31 Python regression tests and seven Windows Chrome/Playwright scenarios pass. The price update tests cover selected categories, exact resource-code matching with library prefixes, unmatched resources, dependent rate recalculation, undo and redo, and preservation of the attached source. The Windows x64 NSIS installer was rebuilt, and its release sidecar passed a preview, apply, dependent rate and shutdown smoke test.

## Resource usage and analysis references

The Windows suite passed 32 Python tests and eight Chrome/Playwright scenarios. Resource usage tests exercise the original aggregate quantity method, analysis multipliers, VAT, discount, search, paging, direct-reference lookup and navigation into the analysis editor. The dependency browser lists directly referencing analyses. Resource totals reflect the current project working database.

## Schedule colours and selected measurement quantities

The Schedule ribbon now exposes row colouring, selected-item quantity refresh from linked measurements, and the project Resource usage dialog. Colour and quantity updates reuse the legacy database methods and apply to explicitly selected items. Category rows and unselected descendants are excluded. Custom colours persist in project copies, and the table chooses black or white text against each saved colour.

Windows validation passed 34 Python regression tests, nine Chrome/Playwright scenarios, the locked Cargo check and the production Vue build. Coverage includes saved colour round-trips, multi-row selection, colour contrast, clearing and undo/redo, and applying legacy measurement rounding to selected items. The frozen sidecar passed a colour, undo and shutdown smoke test.

## Schedule hierarchy, numbering and library sub-analyses

Windows validation passed 36 Python tests, nine Playwright scenarios and the Vue production build. Tests cover moving whole branches across categories, cycle rejection, hierarchical codes, preserved measurement IDs and active analysis across undo/redo, prefixed library sub-analysis insertion, dependent rates and source-file preservation.

## Save, backup and recovery milestone

Windows validation passed the 38 persistence-inclusive Python tests, ten Playwright scenarios, the locked Cargo check and Vue production build. Fixtures cover backup contents, external edits, preservation of a rejected draft, recovery of an unapplied analysis, and saving a recovered project as a new file. Browser coverage exercises Ctrl+S and reopening via the recent-project selector.

## Indirect resource dependencies

The resource usage browser follows references through nested sub-analyses, deduplicates results and marks indirect references. The 39-test Python suite passed, including a three-level dependency fixture. Aggregate resource totals still use the GTK calculation.

## Workbook ranges and whole-item measurement selection

The Analysis ribbon previews and imports six-column analysis ranges through the GTK parser. The Measurement record toolbar imports editable template columns from a worksheet range, with original callbacks calculating the derived columns and totals. Formula cells rely on saved workbook values. Whole-item measurement selections support ordered copy, paste, duplication, movement and deletion. Changes are undoable.

The Windows checks passed 42 Python tests, the ten existing Playwright scenarios and the new Excel import scenario. Tests cover worksheet preview, draft undo, measurement calculations, rollback on an invalid record, and measurement selection order.

## Default analysis rows and selected rate refresh

The Analysis ribbon inserts the shipped GTK default rows into a draft. The Schedule ribbon recalculates the selected analyses and their dependents. Both operations are undoable. All 43 Python tests passed, including these operations.

## Handoff checkpoint

Implementation commit `6cd7f7d` passed 43 Python tests, 11 Playwright scenarios on Windows Chrome and the Vue production build. The locked Windows release build produced the x64 NSIS installer. Archive inspection verified the desktop and sidecar executables. A separate frozen-sidecar smoke test restored an unapplied analysis across two processes, saved it to a new file and verified the recovery entry was cleared.

The browser suite uses the real Python engine with a test transport. Native Windows coverage to date includes startup, engine connection and opening the OS file picker. Clean-machine installation, concurrent GTK saves, native dirty-window close, and the wider platform and workbook comparison matrix remain open. See the [handoff plan](handoff.md#next-milestones).

## Ribbon UI parity pass

The application menu now contains application/file commands only. Explorer visibility is an icon-only quick action immediately after undo/redo, while compact rows, group expansion and inspector visibility are owned by an Analysis ribbon View group. Schedule, Analysis, Resources and Measurements use the same fixed ribbon depth and categorized action groups. Review restored the earlier Analysis scale (24 px icons and normal-size toolbar text) and made a single row standard, with a two-row Analysis clipboard group. Familiar edit, ordering and view operations use icons with accessible names. A shared ribbon measures the actual action widths after tab changes, resizing and font loading, switching to a two-row icon layout when necessary rather than clipping at a fixed breakpoint. Tooltips explain the action, selection scope and save/undo implications.

Browser coverage includes control placement, Explorer hide/show, equal ribbon depth, all four ribbons fitting at 700/800/1100/1280/1366/1600 px, descriptive tooltip content, and manual-activation keyboard tab navigation. Arrow keys/Home/End focus tabs; Enter/Space activates through the existing draft guard. Project tables add Ctrl+D, Delete and Alt+Up/Down, including focused measurement records, while text editors retain native shortcuts and modal dialogs suppress background editor shortcuts. The measurement regression exercises record duplication by keyboard. Python computation, database and protocol implementations are unchanged. Native WebView scaling and accessibility settings remain platform validation gates; this pass does not claim the remaining data, file-safety, reporting or cross-platform parity gates are complete.

Review validation: all 43 Python tests and 11 Chromium/Playwright scenarios passed, along with the Vue/TypeScript production build, locked offline Cargo check and whitespace check. The existing production bundle-size warning remains. Reviewed the restored Analysis and Schedule toolbar scale in rendered screenshots.

## Broader parity continuation — 2026-11-14

Implemented persisted library paths and a shared attach/retry/forget manager. Browser evidence uses actual file snapshots and fresh backend processes: repeated attachment, browser reload, process restart, moved/missing sources, forgetting stale paths and byte-for-byte library source preservation. An editor session key resets visible project tables on open/new rather than retaining rows from the previous working copy.

Bulk analysis editing and configurable row templates use a bounded Python batch adapter that calls the existing row-edit, numeric-validation and calculation methods. Preview evaluates an isolated draft copy, preserves revision/history and restores the original even when an operation fails. Apply uses the existing transaction around draft edits, producing one undo step. Regression tests cover currency rounding, preview/apply agreement, partial-batch rollback, stale revisions, unsupported operations, template ordering and undo. The template is stored as versioned application preferences; saving it first validates through preview. No frontend arithmetic or database schema migration is introduced.

Measurement state now exposes the eight templates' existing column widths, expansion flags and numeric-input metadata. Python tests compare these against each original template while retaining the calculation/export checks. Browser checks exercise the 16-column steel template, user data, arithmetic strings, narrow layout and read-only calculated cells. Shared keyboard table handling covers Home/End, arrow navigation, Shift range selection, Ctrl/⌘+A, Escape and Enter-to-analysis.

Repeated transition testing exposed a loading-state render loop: a fresh empty-array prop caused table replacement, empty-selection emission and another render while the first measurement response was pending. Stable empty-row props and ignoring redundant empty selections resolve the loop; the transition passed five consecutive browser runs. Its regression now deliberately delays the measurement response to exercise the loading state. Temporary debugger instrumentation was removed.

Save/recovery fault tests cover partial snapshot writes, backup failures, failed destination replacement, failed checkpoint publication, modern save locking and stale second-window saves. They verify source/checkpoint bytes, dirty draft state and staging cleanup; replacement failure is injected and is not a claim of a real Windows file-held-open test. GTK concurrent writes, hard process interruption, clean installers, cross-instance clipboard and the full Excel/LibreOffice/platform matrix remain explicit parity gates.

Final checks: **48 Python tests** and **14 Chromium/Playwright workflows** pass. The TypeScript/Vue production build and locked offline Linux native debug build (`tauri build --debug --no-bundle -- --locked --offline`) pass. Rebuilt the PyInstaller sidecar; a frozen-process smoke check verified template discovery, non-mutating batch preview, apply/undo and measurement layout metadata. Reviewed the custom-template dialog and narrow steel-table layout screenshots. The existing JavaScript bundle-size warning remains.

The all-template export regression now compares the modern workbook with a workbook produced by directly invoking the existing GTK data-layer writers: all five worksheets match on cell values/formulas/types/styles/number formats, merges, row/column dimensions and page/print settings. With LibreOffice installed, the same test additionally uses an isolated profile to round-trip the workbook through headless LibreOffice and checks that all five sheets remain and no cached formula-error cells appear. This passed locally with all eight templates populated. It does not establish visual print equivalence or the full real-project/Microsoft Excel corpus.

## Program Settings and Modify & Add — 2026-11-14

Checkpoint `dd90598` commits the preceding ribbon/editor increment. Program Settings is implemented separately, following the GTK `default_program_settings`, ProgramSettings dialog and SelectScheduleDialog behavior: workbook description splitting, five-place schedule-rate multiplication, trailing-row replacement count (0–5), default analysis rows, Modify & Add replacement rows and custom database folder access. Settings are available without a project, stored as versioned JSON application preferences, validated using existing Python decimal/currency and analysis routines, and applied only on Save. Cancel and restore-defaults act on an isolated dialog draft. The existing custom template editor shares the default-row setting; old modern custom-template JSON is carried forward. No GTK pickle preferences are deserialized.

The configured default rows are used both by the ribbon and for empty analyses as an undoable dirty draft. Modify & Add is a distinct schedule-library action and one project undo step. It preserves the GTK guard on replacing trailing rows (nonzero count, nonempty replacement, source length greater than count) and the original multiplied stored rate even when the changed analysis calculates a different rate. Tests cover code collisions, source references, invalid-settings rollback, undo/redo and unchanged library source bytes. Plain import is unchanged.

The library dialog discovers bundled and legacy-folder custom databases. The sidecar now includes DSR2021/DSREM2022 assets; stable `bundled:` identifiers avoid persisting PyInstaller extraction paths. Backend canonical-path deduplication reuses a snapshot across path aliases, and the attach result identifies the reused source for the frontend. Directory discovery is non-recursive; choosing a database still attaches an isolated read-only snapshot. Native folder opening is implemented with platform file-manager commands and remains an interactive target-platform check.

**52 Python tests and 16 Chromium/Playwright workflows pass.** Browser evidence includes no-project settings access, invalid arithmetic, Save/Cancel/reset/reload behavior, blocked preference storage preserving active settings, visible fallback warnings for invalid saved settings, real joined/split workbook exports, configured default rows/blank analyses, Modify & Add and source preservation. Reviewed the settings dialog screenshot. The TypeScript/Vue build, locked offline Linux native debug build and whitespace check pass. The rebuilt frozen sidecar passes settings validation, bundled database discovery, read-only attachment and deduplication. The existing bundle-size warning remains; native folder opening and Windows/macOS packaging are not claimed by these checks.

## System row clipboard and GTK insertion interactions — 2026-11-14

Committed the Program Settings checkpoint as `8f6c35c` before proceeding. Added the Tauri clipboard-manager plugin with text read/write permissions and a bounded versioned JSON codec in Python. Analysis, schedule, resource, whole measurement and measurement-record copy/paste now work across modern instances. The codec validates the editor/version, fields, decimal arithmetic, hierarchy and installed measurement templates before mutation. It rejects GTK pickle payloads and arbitrary Python expressions. Paste delegates to existing analysis/project transactions and undo; no calculation engine or database backend is ported.

Regression coverage exercises destination resource reuse, copied schedule stored rates, category/subtree overlap, empty categories, duplicate-code suffixes, required sub-analysis transfer/conflicts, measurement schedule-code remapping, missing-link warnings, template-matched record paste, all eight templates' raw values/user data/totals, malformed/cyclic payload rejection, stale revisions and rollback after an injected second insertion failure. Unnamed legacy resource groups use an empty string in the wire format. Numeric measurement input is validated before calling legacy callbacks. Limits are 500,000 characters, 1,000 items/dependencies and 1,000 records per measurement item.

Browser tests run two isolated browser contexts and two independent persistent Python processes, sharing only a simulated native clipboard transport. They cover keyboard/toolbar copying, toolbar/native-paste-event insertion, rejection of ordinary text by row paste, undo, matching-template records and explicit fallback feedback when clipboard access fails. Existing TSV cell paste and text-field behavior continue to pass. Tabulator's competing built-in clipboard copy is disabled. This proves the UI/protocol integration; actual OS clipboard read/write remains a native-platform gate.

Added explicit schedule Add subitem and the GTK Ctrl+I/Ctrl+Shift+I insertion shortcuts, Ctrl+E analysis and Ctrl+M colour; Analysis selects library/custom resource entry, and a focused measurement record table inserts records. Creation, duplication and paste retain schedule parents and inherit their category, including parents with a unit and nested items. Adding with a category selected uses item creation rather than category-edit dispatch. The focused keyboard browser workflow and backend hierarchy tests pass. GTK automatic numbering/insertion positions and remaining dialog/shortcut details remain in the parity ledger.

**62 Python tests and 19 Chromium/Playwright workflows pass**, along with the TypeScript/Vue production build, locked offline Cargo check, Linux native debug build and whitespace check. Rebuilt the PyInstaller sidecar and exercised all five clipboard kinds across two frozen processes, with arithmetic totals, schedule links, undo, saved-project reopening and source byte preservation. Reviewed the Schedule screenshot with the new subitem action; shared-depth/narrow-ribbon tests pass. The existing JavaScript bundle-size warning remains. Native clipboard operation, Windows/macOS builds and the broader file-safety/report/platform matrix are not established by these checks.

## Insertion, editor interactions and measurement efficiency — 2026-11-14

Implemented the three requested editor areas after `c649ec6`: selection-aware schedule/resource insertion and GTK numbering suggestions, modern keyboard/context interactions and resource editing/relocation, and the remaining measurement-template workflows. The [editor review](editor-review.md) records the detailed behavior, unusual legacy conventions and deliberate modern alternatives.

Insertion tests cover category starts, last selection in visual order, root/child positioning, explicit parent inheritance, generated codes with and without a selection, blank-code subitems, duplicate/paste hierarchy, library destination selection and unchanged source bytes. Queries honor saved child order. SQL rank counts reveal inserted rows on another page without materializing all IDs in Python. Browser evidence covers insertion into a collapsed category, selection/reveal, F2 editing, right-click analysis navigation, whole-resource editing and category moves with undo. Context menus filter actions that do not apply to categories or multiple selections.

Measurement Properties stages and atomically saves descriptions, schedule links/remarks and user data. Steel labels/constants are grouped by bar, and mapped column headings use their corresponding labels/remarks. Browser checks cover Save/Cancel, invalid arithmetic, constant normalization, schedule search/selection, safe text headers, bulk insertion, record pages, ordered multi-record copying/pasting/deletion, undo and authoritative restoration after rejected cell edits. Ctrl+A and TSV paste avoid tree-only calls on flat record tables. Module-cache tests verify reuse, independent mutable defaults and changed-source invalidation, including equal-length edits within one second.

The 200-cell/100-record comparison with the previous committed editor path returned the same NLBH total (2400). Model reads/writes dropped from **600/200 to 1/1**; observed local elapsed time dropped from 0.8032s to 0.0048s. Both paths used the new module cache, isolating batching. Regression assertions cover counts, totals and rollback rather than wall-clock thresholds. Record rendering is paged; the underlying legacy JSON model is still parsed as a whole. Template formulas, currency routines and project schema remain unchanged.

Final checks: **72 Python tests and 21 Chromium/Playwright workflows pass**, including the original all-template calculation/export comparison and optional LibreOffice round trip. TypeScript/Vue production and locked offline Linux native debug builds pass; incremental Cargo output is disabled for the native build to limit disk usage. The rebuilt frozen sidecar passed a two-process smoke check of generated numbering, blank-code children, eight template descriptors, grouped steel properties, arithmetic constants, 105-record paging, cell batches, multi-record clipboard, missing schedule links, undo and saved-project reopening with original source bytes preserved. Reviewed the steel-properties dialog screenshot. The existing JavaScript bundle-size warning remains; OS clipboard, native input methods, Windows/macOS packaging and broader real/custom-template projects remain platform/corpus validation work.

## Database selectors, text entry and original measurement display — 2026-11-14

Starting checkpoint `c813c2c` was clean. Schedule and Resources now open a separate database selector while retaining the working project and insertion target. Attachment management belongs to the fifth, equal-depth Databases ribbon tab. Attaching keeps its dialog open, updates the attached rows immediately and uses a separate Close action. Selected schedule-rate refresh previews and copies matching stored rates without replacing descriptions or analysis rows; resource refresh retains the existing rate/VAT/discount/reference update and dependent calculation behavior. Both apply through existing undo transactions. Program Settings consolidates all Modify & Add options in one tab. See the [workflow review](database-selection-workflow.md), including the proposed named-rule presets.

Native single-select controls now open themed menus matching the application menu. Browser checks click these popups to select databases and grouped General/Civil/E&M templates. Enter accepts dialog/table text; Shift/Ctrl+Enter preserves multiline descriptions. The original Python record renderer supplies accepted numeric values and Breakup, while editors retain raw expressions. All eight templates compare against their existing render callbacks. NLBH fixtures verify numbers, length, area, volume and empty records with optional blank dimensions; no formula or database schema changes are introduced.

**76 Python tests and 23 Chromium/Playwright workflows pass.** New coverage includes repeated attachment without closing, dialog-to-tab attachment refresh, selection-aware schedule/resource imports, schedule-rate preview/apply/undo, unchanged source bytes, themed popup interaction, multiline acceptance, raw-expression editing and original Breakup display. The rebuilt frozen backend passed attachment/import, rate preview/apply/undo, template groups, expression/rendered-value agreement, optional NLBH dimensions and saved-file reopening with source bytes unchanged. Reviewed the database-picker and measurement-expression screenshots. The TypeScript/Vue production build, locked offline Linux native debug build and whitespace check pass. The existing bundle-size warning and native/platform/corpus validation gates remain.

## Application ribbons and local MCP server — 2026-11-14

After `c28a449`, Databases changes only the ribbon and opens the existing attachment dialog; the unnecessary database page is removed. The new MCP tab also preserves the active editor, selection, draft, inspector and header undo context. Full ribbon buttons reserve equal caption height so one/two-line captions align their 24 px icons. Browser assertions compare visible full-button icon positions, exercise all six equal-depth ribbons at the established narrow widths/enlarged font size, and preserve schedule selection and dirty analysis state across application-tab changes.

The local authenticated, read-only MCP listener implements initialization, tool discovery/calls, notifications, ping and JSON HTTP responses using Python's standard library. Its seven bounded tools expose the current project, schedule, resources, active analysis, measurements and attachments through existing service methods. HTTP requests and desktop commands share one service/SQLite owner thread via a bounded queue. Desktop operations retain their existing timeout behavior; MCP reads have a 30-second wait limit. Start/Stop, port validation, automatic-start preferences, token rotation, copied/revealed client configuration and tool/activity inspection are implemented. Bind conflicts and invalid saved settings are visible outside the MCP tab and recover through its configuration dialog. See the [supported protocol, tools and lifecycle](mcp-server.md).

**81 Python tests and 25 Chromium/Playwright workflows pass.** New HTTP tests cover discovery/initialization, notifications, malformed transport messages, authentication, Host/Origin restrictions, concurrent desktop/HTTP reads, live project/measurement results, rejected write/extra-argument attempts, configuration validation, port conflicts, restart, token rotation and shutdown cleanup. Browser tests use the real backend and HTTP listener to verify saved automatic startup across a backend restart, client configuration, old-token rejection, startup-error recovery and unchanged project files. Existing calculation/export, clipboard, insertion and persistence workflows remain green.

A repeated browser run exposed an existing test wait that parsed plain clipboard text before asynchronous copying completed. The wait now tolerates the intermediate value, matching the other clipboard assertions. The corrected clipboard workflow and the new MCP workflow each passed three consecutive runs, with a clean runner exit. The other 24 workflows passed in the full run; no application change was needed for the test timing issue.

The TypeScript/Vue production build, locked offline Linux native debug build and whitespace check pass. Rebuilt the frozen sidecar and verified initialization/discovery, live schedule reads, raw measurement expressions, original evaluated display/Breakup, unchanged state/source bytes, saved-file reopening and listener release on shutdown. A final artifact smoke check repeats authenticated live reads and shutdown cleanup. Reviewed the MCP settings screenshot with masked token and aligned ribbon icons. The existing bundle-size warning remains. Third-party client setup, native Windows/macOS behavior and the broader platform/report/corpus gates remain explicit validation work; no Python computation/database port or project schema change is introduced.

## Compact workbench, cell navigation, category filters and MCP editing — 2026-11-15

Implemented all nine requested workbench/agent areas after `fe9cd45`. Light-theme fonts are darker and secondary dark-theme text has higher contrast. Tighter chrome/forms/table spacing and removal of visible instructional headings/legends expose content. Minor ribbon actions use two rows with captions; full action icons remain aligned. Tauri disables native decorations and enables client-side drag/minimize/maximize/close controls; Close uses the existing dirty-project guard. Browser evidence verifies the transport calls, while native compilation verifies configuration/capabilities. Native platform/window-manager interaction remains a manual gate.

Schedule omits category/parent columns and Resources omits category. Category rows are bold. All trees remain expanded, without tree controls or collapse commands. Category filters run in SQL before paging/counting, compose with search and preserve matching ancestors/selected empty categories. Fixtures cover 105 items across pages, parent/child context, multiple categories, resources and malformed inputs.

Shared cell navigation starts editing with Enter/F2 and commits before Tab/Shift+Tab/arrows continue editing. It skips calculated fields and rows where the target column is not editable, retains raw measurement expressions/Breakup and preserves modified-Enter newlines. Invalid/stale values restore authoritative data and reopen for correction with typed text retained. A regression exposed F2 retaining the previous anchor after insertion; focus now follows explicit row selection, and the insertion/relocation workflow passes. Tests that previously blurred by clicking removed headings now use the table header. Narrow-window review also found transparent frozen headers; the Amount header is now opaque, and navigation scrolls off-screen editors into view without hiding them behind that column. A browser assertion verifies the editor's bounds and header background at 1100 px.

MCP now exposes **110 typed application operations plus seven read aliases**. A saved read/read-write mode controls discovery and execution; existing settings remain read-only. Every write requires the current revision, and existing engine guards/transactions/undo remain authoritative. New operations cover project files/settings/recovery, complete database metadata/definitions, schedule/resources, analyses, measurement items/records/properties/links, portable transfer, imports/exports and batches. Status polling omits schemas and refreshes desktop content only after a change sequence, deferring while a cell/dialog is edited. Browser tests verify the real HTTP write path, visible updates, retained human input and stale-edit retry, returning to an agent-created dirty analysis, and resetting after agent-created projects.

**87 Python tests and all 28 Chromium/Playwright workflows pass.** Python contracts prepare an estimate, calculate/preview/apply analysis, measure/link/update quantities, export, save with backup and reopen; they also verify attached-database metadata/import/source preservation, concurrent revision races, strict argument/access guards, atomic failure and committed-operation recovery warnings. A held-body HTTP regression first reproduced a write arriving through an old listener after Stop; listener generations are now checked on the owner thread, rejecting that request even after a restart with the same token. The rebuilt frozen executable passes three of these complete HTTP contracts: preparation/save/reopen, database reads/import/source preservation, and read-mode/revision/rollback boundaries. TypeScript/Vue production, locked offline Linux native debug build and whitespace checks pass. Reviewed compact light-category and dark-workbench screenshots. The existing bundle-size warning remains; third-party MCP clients, native input/window-manager behavior and Windows/macOS packaging remain platform gates. No computation/database backend port or project schema change is introduced.

## MCP efficiency migration — 2026-11-16

Implemented the coordinated 19-tool MCP migration and metadata/dictionary/FTS5 core.
Old aliases/dotted names are removed only from MCP exposure; desktop service operations
and original calculation engines remain authoritative. Embeddings, bulk AI generation
and changed bundled database files remain deferred.

Validation on Linux:

* `.venv/bin/python -m unittest discover -s tests -v`: **111 tests pass**. Coverage includes atomic compound failure/preview rollback, one-step undo/redo, revision races, dirty drafts, parent imports/placement/cycles, source preservation, rate warnings/stored-rate mode, measurement title mapping, malformed/missing enrichment, FTS5 fallback, and bounded SQL view isolation (including CTE impersonation and non-JSON values).
* Representative house fixture: **15 actual HTTP tool calls**, 11 priced items plus three parents, linked measurements, expected total **58,660.00**, export/save/reopen, and unchanged source hash. This replaces the unavailable historical trial with a committed reproducible fixture.
* Full read/write `tools/list` result: **16,204 bytes** with compact JSON; a JSON-RPC response with integer ID 1 is **16,238 bytes**, below 16 KiB. Exactly 19 unique valid names; eight tools in read-only mode. Measured tool tokens: **3,601 cl100k_base / 3,731 o200k_base**. Server instructions: **217 / 215 tokens**, before the short access-mode suffix. Tokenizer was installed under `/tmp` for measurement only; no runtime dependency was added.
* `.venv/bin/python tools/evaluate_search.py --output docs/migration/mcp-search-report.json`: 30 queries per bundled database. Dictionary-assisted recall@5 is **0.8667 DSREM2022 / 0.9000 DSR2021**. MRR@5 is **0.8167 / 0.6744**; corresponding plain FTS5 MRR is **0.8000 / 0.6761**. This is modest ranking benefit on the electrical set and near-neutral on the civil set, not evidence for adding embeddings yet.
* `npm run build --prefix modern`: production build passes. The existing large-bundle advisory remains.
* `PLAYWRIGHT_CHROMIUM_EXECUTABLE=/home/manu/.cache/ms-playwright/chromium_headless_shell-1234/chrome-headless-shell-linux64/chrome-headless-shell npm run test:e2e --prefix modern -- --grep 'MCP|enrichment'`: **four browser tests pass**, including UI synchronization/stale human edits, MCP controls/startup recovery, and enrichment label/clear/undo with source preservation. The executable override uses the installed browser because the current Playwright default revision is absent. Enrichment screenshot was visually checked.
* `npm run bundle:backend --prefix modern`: native sidecar rebuild passes; its JSON-line smoke test finds `1.10.1` in the top five and reads the packaged socket/outlet dictionary entry. Dictionary assets are explicitly included in the package.
* `git diff --check`: passes.

Third-party MCP client interoperability and other native platforms remain separate release checks.


## Pending workbench review fixes — 2026-11-17

The compact Analysis editor padding regression was reproduced by comparing
committed multiline text coordinates against its textarea: the editor moved text
7 px horizontally because the compact cell's CSS padding overrode the editing
rule and duplicated the shell padding. The final editing override passes the
same coordinate assertions, retains row height after Enter, and preserves
existing schedule/resource tree decorations and measurement multiline geometry.

Appearance now uses a themed installed-font autocomplete. Browser coverage
checks the full installed list, filtering, popup colors and stacking above the
settings dialog, pointer and keyboard selection, typed names, Escape dismissal,
and persisted independent interface/table settings. Open-combobox Enter is
excluded from the shared dialog-submit handler.

All **four focused Chromium/Playwright workflows passed** in one run: appearance
settings/library rules, text editor geometry, tree geometry/focus rings and the
new multiline Analysis regression. The **Vue/TypeScript production build passed**
with the existing bundle-size warning. Screenshots of the font suggestion popup,
editing Analysis text and accepted Analysis text were visually reviewed. The
installed Chromium headless shell was selected through
`PLAYWRIGHT_CHROMIUM_EXECUTABLE`; the current Playwright default browser download
was unavailable. Python, frozen-backend and native-platform checks were not rerun
for these frontend-only fixes. Broader release gates remain open.


## Cell focus, explorer and measurement serials — 2026-11-17

The earlier padding/font review fixes were committed as `20a2b3a` before this
increment. Escape is handled by the shared cell-navigation controller: it cancels
the editor, retains its coordinate and focuses the cell. Browser checks exercise
cancel/reopen and adjacent-cell navigation in Schedule, Resources and Analysis,
and cancellation/reopening in measurement records. Canceled text is not stored.

Analysis loading refreshes the schedule explorer using its existing query/page.
A browser fixture adds a schedule item after opening the project and verifies
that it appears in the explorer on Edit analysis without submitting Find.

Measurement records prepend display-only serial numbers across all templates.
Checks cover two template layouts and values 1 and 101 on successive pages,
alongside existing insertion, deletion, clipboard and atomic undo workflows.
The generated field is read-only and is not added to backend template data.
The record grid screenshot was reviewed for the new column and existing ranges.

Ctrl/⌘+F targets existing search bars in Schedule, Resources, both explorer tabs,
database selection and the frontmost linked-schedule picker above Properties.
Analysis reveals a hidden explorer. Ctrl/⌘+K no longer changes views or focus.
The help overlay and status bar show Ctrl/⌘+F. Measurements and records do not
receive new search fields, as requested by the user.

**All 50 browser workflows were verified across the full run and focused rerun.**
The full run passed 49 workflows; the new shortcut workflow used a nonexistent
Close button for a database picker whose footer says Cancel. Correcting that
locator passed the focused rerun, including help/status-bar assertions.
The **Vue/TypeScript production build** and whitespace check passed. The existing
bundle-size warning remains. No backend or project-file changes were made;
Python, frozen-backend and native-platform validation were not rerun.


## Overall Schedule total and categorized shortcuts — 2026-11-17

The prior interaction increment and default typography are committed as
`218aa52`. Schedule now displays a highlighted overall estimate total beneath
the grid. Its exact decimal calculation rounds each billable rate × quantity
with the existing Currency helper, excludes unitless headings and the
sub-analysis category, and includes all pages regardless of search/category
filters. Full and incremental state responses carry the total. Backend checks
cover rounding, child items, excluded sub-analyses, filtering/paging, an off-page
quantity edit with no visible-row updates, and undo.

Shortcut help uses five named sections with headings and includes Escape's cell
focus behavior. Browser checks verify group membership, the 25.00 → 45.00 → 25.00
schedule edit/undo sequence while filtered, hiding the summary in Resources,
and the existing search shortcut help. Screenshots of the total and grouped
help were reviewed.

The summary row exposed a virtual-table scroll regression: switching views
restored 700 px before Tabulator's delayed visibility redraw shifted it to
707 px. An IntersectionObserver registered after table initialization restores
the saved position following Tabulator's visibility callback. Existing picker
retention, insertion/reveal, cached navigation, scroll/save/export and focus-ring
checks pass with this change.

**124 Python tests, eight focused browser workflows and the Vue/TypeScript
production build passed.** The existing bundle-size warning remains. Project
schema, GTK computations and workbook exporters are unchanged; native-platform
and standalone-backend builds were not rerun for this increment.


## Hidden main window until startup is ready — 2026-11-17

The preceding Schedule total/shortcut work is committed as `2caa018`. Tauri's
main window now starts with `visible: false`, and its capability allows the
frontend's explicit show command. App initialization waits for platform fonts,
settings/backend state, MCP and recovery handling, Vue updates, font readiness,
table construction/data replacement and synchronous initial table/ribbon layout
before showing the window. Explicit preparation avoids a dependency on animation
frames in a hidden WebView. Startup errors still reveal a window with the error
message instead of leaving it hidden.

A mocked native startup holds font retrieval and backend state independently,
asserting that neither permits an early show command. At reveal, it verifies
the saved light theme, custom typography, loaded fonts, rendered analysis rows,
fitted ribbon and exactly one show call. Another workflow injects backend startup
failure and verifies the revealed error. Existing appearance persistence, compact
layout and application/ribbon interactions are included in the focused gate.

**Five focused browser workflows, the Vue/TypeScript production build and
`cargo check --locked --offline` passed.** A preceding rerun lost its reused
local development server and reported connection refusals; rerunning with the
available server completed all five checks. The existing bundle-size warning
remains. Native visual startup across supported operating systems remains a
manual validation gate; Python/backend logic is unchanged.


## Long first-level text, caret arrows and monochrome SVGs — 2026-11-18

The preceding startup work is committed as `ac14230`. Inspected the supplied
`/home/manu/Desktop/Rates/test.eproj` through read-only SQLite access and isolated
backend working copies. Item 1.1 is a unitless first-level parent with children;
1.2 is a billable first-level item. Both contain long wrapping descriptions.
The source file retains its original size and modification timestamp.

Two padding/geometry mechanisms were reproduced. A flex tree connector shrank
from its configured 7 px to approximately 3 px next to long display text, while
the editor retained 7 px. Connectors and spacers now have zero flex shrink.
Accepting unchanged text also follows Tabulator's cancel path, where height is
measured before the tree marker is restored. The shared controller now measures
again after restoration. A generated fixture with both parent and leaf shapes
checks identical text left edges and padding, full connector width, stable
height on unchanged Enter, and font-weight preservation through changed edits.

Arrow keys retain native caret movement while a cell editor is open; Shift+arrows
select text. Outside editing they still navigate cells. Tab/Shift+Tab and Enter
retain commit/navigation behavior. Checks exercise caret movement and selection
in Schedule, Resources, Analysis and measurement records. The existing editor
navigation workflow was updated to use the new semantics.

Toolbars use custom inline SVG paths, not an icon library/font. Per user approval,
the existing shapes use 2 px strokes, square caps, miter joins and black/white
colors in light/dark themes. Destructive controls retain red. Browser checks
verify both palettes and stroke geometry; native WebKit light/dark screenshots
were also inspected during the investigation.

**Bold reports remain unconfirmed.** Chromium checks against the supplied project
and native GTK/WebKit probes with Iosevka 11 retained normal text at computed
weight 400 during editing and after library attachment. Dialog headings and
saved-library names intentionally use 700; buttons retain their existing 550.
The tests preserve these distinctions. The user's current saved appearance was
light with no custom font overrides. A restart confirmation was requested; these
two reports have not been marked fixed or given a speculative CSS override.

The full browser run passed **55 of 56 workflows**; the scroll-retention workflow
again exposed an observer-order-dependent 700 → 707 px shift. DataTable now
preserves pixel position around public renderStarted/renderComplete events,
replacing the extra visibility observer. Picker retention, insertion/reveal,
cached navigation and scroll/save/export each passed **two consecutive runs**
(eight repeated workflows). The five focused editor/typography/icon workflows
passed, and the final **Vue/TypeScript production build** and whitespace check
passed. The existing bundle-size warning remains. Backend/Python and native
builds were not rerun for these frontend changes.


### Escaping investigation requested by the user

The user cannot currently retest the bold reports and asked whether unescaped
characters cause them. Both supplied descriptions and all schedule descriptions
in the provided file contain no `<`/`&` characters. The only matches in inspected
resource categories are ordinary ampersands, such as `STEEL & PVC`.

Source inspection confirms that Tabulator's textarea/plaintext formatters escape
HTML before content insertion. Table editors assign `input.value`; library
names, attachment messages and categories use Vue text interpolation. No `v-html`
or direct raw-HTML insertion exists in the frontend source.

An additional browser fixture uses literal `<b>`, `<strong>`, `<style>`, ampersands
and quotes in descriptions, a category and the library's project name. It verifies
literal text before/during/after cell editing and attachment, no injected tag
nodes, unchanged normal cell/body/dialog-intro weights, and unchanged source
bytes. The **three-workflow rerun passed** (markup, long first-level geometry,
and caret/monochrome SVGs). No escaping failure was found, and the two reported
bold effects remain unresolved rather than being labeled fixed.


## Repeated database attachments and sharp toolbar states — 2026-11-18

User confirmed that Schedule's bold issue is resolved; Attach Database remained
reported after repeated built-in database attachments. A native GTK/WebKit probe
now follows the themed Available databases menu, attaches four distinct catalog
entries, then repeats the two bundled entries. This checkout ships DSR2021 and
DSREM2022; the other two entries were custom databases already in the catalog.
All six attempts retained 400 for the dialog root, intro, labels and input. The
attached count increased to four and remained four for duplicate attempts.
Snapshots were inspected. The original all-bold native transition did not occur.

The manager previously inherited its base font weight. A scoped regular-weight
rule now isolates its body typography from a bold native/application font context.
Browser coverage deliberately sets the parent body to 700 during four bundled
attachment attempts and verifies manager/field weights remain 400, with h3 and
saved-name emphasis still 700. It uses the themed menu, checks duplicate
prevention and verifies both bundled source files remain byte-identical. This is
an explicit inheritance guard; the original renderer transition is unconfirmed.

Clipboard icons are now angular, filled SVG outlines with even-odd holes and
crispEdges rendering. Toolbar hover/pressed states have zero-radius inset outlines,
including full ribbon actions, minor actions and title-bar controls. The styling
was informed by OpenCADStudio's flat toolbar hover/outline implementation:
[OpenCADStudio toolbar source](https://github.com/HakanSeven12/OpenCADStudio/blob/main/src/ui/kit/toolbar.rs).
No external implementation code or icon dependency was added.

**Four focused browser workflows passed:** repeated bundled attachment, clipboard
icon/hover geometry, existing multi-source attachment/import/rate refresh and the
caret/monochrome icon workflow. Assertions verify both icon palettes, fill/stroke
mode and unchanged button position/size on hover. Screenshots in light and dark
were visually reviewed. The **Vue/TypeScript production build** and whitespace
check passed. A first test run used a nonexistent Save project toolbar label; its
locator was corrected to the existing Save copy label before the clean rerun.
No backend/schema changes; Python and native builds were not rerun.


## Native scroll-layer font smoothing — 2026-11-18

The user's three screenshots showed regular text after the first attachment,
then heavy ordinary text as the dialog began scrolling after the second. The
title, input values and button labels stayed regular. This narrowed the issue
to the scrollable content's rasterization, not HTML escaping or a CSS font-weight
transition.

Reproduced in GTK/WebKit 2.52.6 at 1280×900 using Iosevka 11 and the light theme.
The decisive difference was capture method: WebKit.get_snapshot rendered the
page with regular text, while Gdk.pixbuf_get_from_window captured the visible
window with the heavy text seen by the user. Computed body/dialog/field weights
remained 400 in both cases. This explains the earlier false-negative native
checks. Native screenshots must capture display output for this regression.

Compared opaque scroll-area backgrounds, transforms, opacity, filters, text
shadow, geometric text rendering, removed overflow and explicit font smoothing.
The confirmed narrow fix is `-webkit-font-smoothing: antialiased` on the database
dialog's `.p-dialog-content`; the saved-library scroll area inherits it. It
preserves actual font weights, geometry, scrolling and heading emphasis.

After attaching four distinct catalog databases, an A/B/A-style native check
verified normal text with the fix, reproduced heavy text by overriding smoothing
to `auto`, then restored normal text by removing the override. Both captures used
the same window and content. Display artifacts are
`/tmp/font-regression-auto-display.png` and
`/tmp/font-regression-fixed-display.png`. A stable intro-text crop had red-channel
ink mass 786387 with auto smoothing and 530350 with antialiasing, consistent with
the visible weight difference despite unchanged CSS weight.

**Four focused browser workflows and the production frontend build passed.**
The repeated-attachment regression now uses 1280×900, asserts that overflow is
actually active after the second database, and checks inherited antialiasing in
both the intro and nested saved-library text, alongside stable weights and
source preservation. Chromium tests verify the CSS/overflow contract; the native
display captures verify the visual fix. No backend or native-source changes.


The same native display-capture toggle was repeated in dark mode after four
attachments. Auto smoothing showed the heavier, color-fringed text; antialiasing
restored consistent neutral regular text and retained bold headings. Artifacts:
`/tmp/dark-font-regression-auto-display.png` and
`/tmp/dark-font-regression-fixed-display.png`. Light and dark captures were
visually reviewed, with the scope limited to the database dialog's content.


## 2026-11-18 — editor corrections and GTK parity review

- `.venv/Scripts/python.exe -m unittest discover -s tests -v`: **138 passed** (47.174 seconds in the final run).
- `npm.cmd run --prefix modern build`: **passed**, including TypeScript checking. Vite reports the existing large-chunk size advisory.
- Full Playwright run against installed Chrome and real Python transport: **63 passed** (6.1 minutes).
- After the final clean-records-draft lifecycle correction, the affected measurement, records, clipboard, cell navigation, regional-formatting and font-default browser scenarios were rechecked: **16 existing scenarios passed**, plus **one new lifecycle scenario passed**. All **64 distinct browser scenarios** passed across these runs.
- Browser regressions check repeated Analysis → Schedule activation without scrolling at 1280/1366/1600/1920 px, retained scroll position, large custom fonts at 1080 px, and accessible horizontal scrolling in a narrow 820 px workspace. Frozen borders allow up to two pixels of extent rounding in the compact-layout assertion; desktop checks also inspect the last amount cell's bounds.
- Regional formatting checks Indian grouping with the symbol enabled, German grouping/decimals with the symbol disabled, exact large decimal-string display and raw numeric cell editing. Program-settings validation covers old preferences and invalid format fields.
- Records tests cover all eight shipped templates, separate draft/project undo, apply/discard, navigation, main-list Properties after closing records, switching measurement items, save/recovery and failed/stale operations. MCP reads remain committed; agent edits cannot replace a dirty human draft.
- Batch tests count use of original schedule/resource batch helpers, prohibit individual add wrappers for library selection, verify ordering/parentage/source preservation, and inject a mid-batch failure to check complete rollback.
- Native Windows font detection returned **Segoe UI / 13 px**. Browser tests verify independent OS defaults for interface and tables, saved overrides and restart persistence.

The [source/workflow parity review](parity-review-2026-11-18.md) records six remaining GTK command gaps and corrects the previous PDF claim. No native installer was rebuilt or installed. Native OS dialogs/clipboard, installed packaging, other platforms and larger real/custom-template corpora remain validation limits.

## 2026-11-18 — dropdowns, draft headerbars, record totals and remaining commands

Implemented PARITY-001 through PARITY-006 in the [ledger](parity.md), plus native value dropdowns, shared draft headerbars, an all-page measurement total footer, currency-setting explanation and [central UI guidelines](../ui-guidelines.md). `modern/AGENTS.md` directs future UI work to those guidelines.

Validation:

- `.venv/bin/python -m unittest discover -s tests`: **151 passed**. New fixtures cover original rate-discrepancy boundaries and saved-colour preservation, resource identities/exclusions/references with undo/redo, same-code synchronization, real multi-item XLSX matching, parser options, metadata preservation, duplicate/unmatched/bounded inputs, rollback on the second item and one-operation undo/redo.
- `cargo test` in `modern/src-tauri`: **5 passed**, covering launch paths with spaces, relative/absolute paths, invalid argument filtering, startup event deduplication and subsequent reopening. Argument fixtures use platform-native paths.
- `npm run --prefix modern build`: TypeScript and production build passed. Vite retains its existing large-chunk advisory.
- Full browser run initially passed **66 of 69** scenarios. The three failures identified a duplicate code label, an ambiguous workbook field label and an incorrect pagination parameter in a new test; these were corrected before the affected recheck. The recheck also exposed a multi-table parser boundary issue when “Say” was absent and an incorrect virtualized-row-count assertion. Both are fixed and covered.
- Affected browser recheck: **8 passed**; final workbook/measurement recheck: **2 passed**. Together with the full run, **all 69 distinct browser scenarios passed across runs**. The final workbook regression includes multiple analyses without “Say” terminators; the measurement regression verifies the same total on both pages of 101 records.
- `git diff --check` passed.

Browser tests replace the Tauri transport but use the real Python service. New scenarios cover Manual/About and embedded licence, Apply/Discard headerbars, native-event forwarding through Cancel/Discard guards, invalid/missing project paths, discrepancy clearing, resource renumber exclusions and synchronization, multi-analysis workbook import, and an all-record total across 101 records on two pages.

Installed-package association registration, real Finder/Explorer second-instance delivery, native drops, clipboard/input methods and platform scaling still require the supported-platform smoke checks; no installed Windows/macOS validation is claimed.

## 2026-11-18 — themed dropdowns and editor completion

The shared `ThemedDropdowns` presenter renders value choices as anchored, field-width, themed listboxes, with option groups and keyboard navigation. Form values and bindings remain on their selects. Editable locale/category suggestions use the shared themed autocomplete and retain free-text entry; browser-native datalists are removed. Command menus remain separate. Draft headerbar Apply/Discard now returns to the corresponding Schedule/Measurements list; independent back buttons were removed. Finishing records updates draft state before returning, including clean drafts, so no stale close request is sent. Resource renumbering lists each database prefix on its own row with an accessible Enable/Exclude switch. Shared checkbox/radio rules set control dimensions, remove text-field padding and align wrapping labels.

The [UI guidelines](../ui-guidelines.md), modern workspace instructions, README and offline manual describe these conventions.

- Focused browser checks: **6 passed**, covering themed dropdown keyboard interaction, groups, draft completion, discarded data, clean-draft exit, database switch rows, checkbox dimensions and manual access.
- Broader browser verification: **58 scenarios passed** before the process ended with signal 15. The remaining **14 passed** in a separate run: **all 72 distinct scenarios passed across runs**. Both dropdown themes were checked in the browser; dark-dropdown and shared-checkbox screenshots were inspected.
- Editable-suggestion follow-up: **6 affected scenarios passed**, plus the new locale/category selection and free-text regression (**1 passed** after correcting its Description field locator). All **73 distinct browser scenarios** passed across the completed runs. No native datalists remain.
- `npm run --prefix modern build`: TypeScript and production build passed; existing Vite chunk-size advisory remains.
- `git diff --check` passed.

The broader browser suite uses the real Python backend through the mocked desktop transport. Native WebView and installed-platform checks remain separate.


## 2026-11-18 — selection-only preferences, measurement header and OpenAEC styling

Checkpoint before this revision: `2c846ed` (`feat(workbench): close parity gaps and unify controls`).

Fonts and regional formats use the shared non-editable themed dropdown. Installed font choices, Desktop default and labelled saved unavailable values are retained; categories still support new typed values. Measurement records show the template type and Discard/Apply actions on the first row, with the editable description/status below and no duplicate template row.

The palette maps Open Planner Studio's OpenAEC 0.4 frame, panel, field, workspace and border colours to the shared theme tokens. Locally maintained SVG silhouettes gain restrained amber details; semantic/disabled/filled-button glyphs keep a single foreground colour. Source references and the upstream icon-generation pipeline are recorded in the UI guidelines. The Blueprint upstream returned 404; the pipeline was verified from Planner's public generation script, lock file, generated definitions and renderer.

Validation: production build and `git diff --check` passed. **15 distinct affected browser scenarios passed across runs**, covering installed-font selection/persistence, regional formatting, category entry, caret and table navigation, clipboard glyphs, dropdown themes, checkbox alignment, measurement properties and totals, editor completion, ribbon/window controls, and the new first-row layout at 700/1280 px. Dark/light measurement-header screenshots were inspected. The remaining rechecks corrected old expected colour constants and aligned the ribbon panel surface with the reference. Native WebView/platform checks remain separate.

## 2026-11-18 — save analysis without leaving

The analysis header now includes a save icon that applies the current analysis through the existing `analysis.apply` command while retaining the editor. The existing Apply and Discard actions still return to Schedule. Its tooltip distinguishes applying to the working project from saving the project file to disk.

Production build, `git diff --check` and **3 focused browser scenarios passed**. The new regression checks an injected failed apply retains the draft/view, retry clears draft dirty state without navigating, the source project file remains unchanged, and later Discard preserves the previously applied analysis rate. Existing headerbar and finish-and-return flows also pass.


## 2026-11-18 — analysis action grouping and icon decision

Analysis header actions are ordered **Discard analysis → Save analysis → Apply analysis**. Save uses the shared labelled green action styling and retains the editor; Apply returns to Schedule. Current locally maintained icons remain in production. The OpenAEC comparison is retained under `artifacts/icon-comparison` for separate review.

Validation: production build, `git diff --check` and **3 focused browser scenarios passed**. Header action order, equal button heights, save-without-leaving, failed-save retention and finish-and-return behavior are covered.

## 2026-11-19 — B2-style icon redraw

All `AppIcon` glyphs were redrawn locally in the OpenAEC B2 visual grammar: rounded 1.6-unit corners, open line work, about 1.25 px lines at 16–18 px and 1.75 units on CSS-sized ribbon icons, a neutral body and at most one small amber detail. Navigation, window and state glyphs are monochrome. Oversized accents (import/export arrows, help glyph, library book, undo/redo heads, percent slash, half-plus) were removed or reduced. Copy/Paste are now stroked like the rest, replacing the filled crisp-edge special case. The light-theme `--icon-accent` is `#b45309` (about 5:1 on white panels). No B2 artwork is copied.

Validation: production build passed; full browser suite 73/75 on the first run. The pane-icon test now asserts `data-icon` instead of path data, and the analysis header order check uses an auto-waiting assertion; both pass. `schedule row colour is visible and undoable` also fails on the unchanged checkpoint and is unrelated. Icon contact sheets and ribbon screenshots were inspected in both themes.

## 2026-11-19 — tax display, numeric edit selection, transient notices and Linux shadows

- Tax % values keep four-place rounding but drop padding zeros (`18`, `2.5`, `1.2345`) in resource and analysis rows; new-resource forms default to `0`.
- Editing a right-aligned numeric cell (rate, quantity, tax, discount, measurement numbers) selects the whole value; text cells keep the caret at the end.
- Copy, paste and import results appear in the status bar via `notify()` and clear after 5–10 s instead of persisting below the ribbon. Analysis copy/paste feedback uses the same path.
- Linux: the main window keeps GTK client-side decorations with an empty, zero-height titlebar widget (widget CSS removes the theme headerbar height that otherwise left a transparent strip), so GTK draws the compositor shadow and resize border while the web titlebar remains the only title bar. Applied before first show.

Validation: production build, `cargo build`, Python unit tests (151 OK) and the full browser suite passed except `schedule row colour is visible and undoable`, which also fails on the earlier checkpoint. A new browser regression covers select-all, tax display and the transient status notice. The Linux shadow still needs a visual check on an installed or `tauri dev` build (an XWayland capture confirmed no strip above the web titlebar and symmetric 24–29 px shadow margins).

## 2026-11-19 — project landing page

Schedule, Resources and Measurements show a landing page while no project is open: New project, Open project… (straight to the system picker), recent projects (file name and folder, with Clear list) and recovery checkpoints when present. It replaces the "Open a project to use this editor." message. Analysis keeps its scratch workspace without a project. The app now starts on Schedule, so startup without a project shows the landing page; the empty ribbon is hidden while it is shown. Browser scenarios that exercise the scratch analysis select the Analysis tab after startup.

Validation: production build and full browser suite: 77 passed; `schedule row colour is visible and undoable` still fails as on earlier checkpoints. New regressions cover the landing page visibility, Open…, reopening a recent project in a fresh session and New project. A dark-theme screenshot was inspected.

## 2026-11-19 — schedule row colour visible without hover

The project grid also carries `.analysis-table`, so the shell rule `.analysis-table .tabulator-row.tabulator-row-even` (same specificity as the colour rule, declared later) painted even coloured rows with the workspace surface; only `:hover` showed the colour. The shell rule now skips rows with `data-schedule-colour`. The row-colour scenario moves the pointer away before checking the background; it fails without the fix and passes with it. Full browser suite: 78 passed.

## 2026-11-19 — selection highlight, import speed, GTK paste and project tabs

- Selected rows: the shell row-surface rule (`.analysis-table .tabulator-row:not([data-schedule-colour])`, declared late with equal specificity) hid `.tabulator-selected`, hover and group backgrounds in every grid, including database pickers and Resources. Row surfaces now live in the base `.tabulator-row` rules. Resources highlight whole selected rows again; the focused cell range keeps its own outline.
- Database import: plain schedule imports no longer recalculate every imported analysis (`update_rates`). GTK keeps the stored library rate. Recalculation is opt-in (`recalculate`, the MCP default `rate_mode=recalculate`, and the calculated rules policy). Resource imports recalculate dependants only for replaced definitions. 20 DSR 2021 items: 3.7 s → 0.9 s (first add, with sub-analysis dependencies), 1.7 s → 0.24 s (second add). The GTK flow takes about 0.5 s for the same items.
- Schedule copy/paste follows GTK `ScheduleView`: copy takes only the selected rows (selected categories still bring their contents); paste inserts at the last selected row with `insert_item_multiple(number_with_path=True)`, so subitems go under a selected heading (unit empty) or after a selected subitem, and codes are numbered from the position. Rows from another project carry its instance code and their resources and sub-analyses become `<instance>.<code>`, as in GTK. Resource paste follows GTK `ResourceView`: new codes after the selected resource, inserted after it. Without a selection, rows keep their codes (with `-copy` on collision) in their own categories.
- Project tabs: one backend process holds a `Service` per tab (`session` field on each request; `session.open/activate/close`). MCP acts on the active tab and the live recovery copies of other tabs are not offered for recovery. The vertical `DocumentRail` follows Open Planner Studio's ProjectRail. New/Open use a new tab when the current one holds a project; opening an open file switches to it; tab and window close prompt for each tab with unsaved work. At ≤1200 px the rail is hidden while only one tab exists.

Validation: Python unit tests (154 OK, new session, stored-rate and GTK paste tests), `vue-tsc`, production build, full browser suite (79 passed, with new project-tab and selected-row background checks). Native tab close/window close prompts and OS file-open into tabs still need a check in `tauri dev`.

## 2026-11-19 — GTK library add, resource cut, rate engine and search speed

- Add from database (schedule) follows GTK `SelectScheduleDialog` + `add_item_at_selection`: items are inserted at the last selected row with `insert_item_multiple(number_with_path=True)`, so codes come from the position and subitems go under a selected heading. Remarks become `<library project_item_code> <library code>`. Sub-analysis items keep their (resource-prefixed) codes, so analysis links stay valid. Category imports and MCP `on_conflict` imports keep library codes. In the picker, Enter/double-click is Modify & Add and Ctrl+Enter/Ctrl+double-click adds unmodified, as in GTK.
- Resources Cut (Ctrl+X, ribbon, context menu) follows GTK `ResourceViewReference`: Paste moves the resources after the selected resource or to the start of a selected category, keeping codes and analysis links, within the same project only; the clipboard is cleared after the move.
- Ctrl+Shift+R runs GTK `reorder_items` (repair stored orders) with project undo.
- Rates: `modern/backend/rates.py` replaces `ScheduleDatabase.update_rates` for dependent-rate updates and full refreshes. It loads the analysis graph once (raw SQL) and evaluates each affected item once, children first. On DSR 2021 (3910 items, perturbed resource rates) it matches GTK `update_rates` run repeatedly until stable (0 differences; a single GTK pass stops after two sub-analysis levels), in 0.43 s instead of 38.9 s per pass. A resource rate edit in DSR 2021 went from 7.2 s to 65 ms.
- Search: abbreviation expansion prefilters by substring and caches compiled patterns; unchanged rows reuse their expanded text across index rebuilds; BM25 term counts are built only without FTS5; description extraction is memoized. First schedule search in DSR 2021: 4.3 s → 0.8 s; searches after an edit 0.15–0.36 s (previously a full 4.3 s rebuild). The schedule grand total reads tuples instead of models (state 72 → 24 ms).
- Same-project schedule paste no longer fails when an analysis uses another schedule item as a resource (existing item reused).

## 2026-11-20 — everyday operation speed and guided imports

Profiled on DSR 2021 (3910 items) as the open project, backend and browser end to end (`GESTIMATOR_PERF=1 npx playwright test -g "perf:"`; "visual" is the time to the last DOM change).

- Frontend: after every full table refresh, `DataTable` called `treeExpand()` on every row; each call re-renders the whole Tabulator table (O(rows²)). It now expands only collapsed rows. Add item/subitem/duplicate/renumber went from about 3 s to 0.45–0.55 s visual, including dialog animation; the browser suite runs in 3.2 instead of 4.2 minutes.
- Dialog open/close animations shortened from 300 ms to 120/90 ms.
- `ScheduleDatabase.get_item` (shared with GTK) reads an item with four statements instead of one `get_resource` per analysis row; output is identical for every item of DSR 2021, DSR EM 2022 and DSR BLDC 2019 (3× faster). `insert_item_atomic` resolves referenced resources in one query and bulk-inserts analysis rows.
- Renumbering uses one prepared `executemany` (schedule 680 → 124 ms, resources 567 → 68 ms). Library and paste placement normalize only the destination category.
- Backend times, 20 items: library add 989 → 339 ms, Modify & Add 911 → 311 ms, copy 265 → 83 ms, paste 296 → 139 ms. Analysis → Schedule with no edit: 125 ms visual.
- Search indexes are built in the background right after a project opens (`search.warm`), so the first search takes ~30 ms instead of ~1 s.

Imports: schedule/resource, single and multiple analysis, and measurement-record imports share a guided layout: numbered steps, worksheet dropdown, and a spreadsheet-like preview (`WorkbookSheetGrid`, `workbook.sheet`) where clicking a cell sets the start (Shift+click the last row, or the header row for mapped imports) and imported columns are labelled in place. Mapped imports show each field's first value and a live dry-run count (`project.import_apply` with `dry_run`, rolled back). Analysis imports re-parse automatically and list the parsed rows (`analysis.import_preview` `items`), or per-code matched/current/imported rates for multiple analyses (`analyses`). Record imports list rows under the template's column names.

Validation: 157 Python tests, `vue-tsc`, production build, browser suite 81 passed (new records-import scenario; perf scenario skipped by default).

## 2026-11-20 — lenient imports, code hierarchy, analysis parser and export speed

- Schedule/resource imports take a first/last data row (Ctrl+click / Shift+click in the worksheet preview; no page text selection). Number cells accept thousands separators, currency marks, percent signs and dash placeholders; formulas use the saved value or are evaluated; other text imports as 0 with a per-row warning instead of stopping. Header auto-mapping recognises common synonyms.
- Schedule import option "Deduce hierarchy from codes" (default on) follows GTK's structured import: uppercase description-only rows start a category, unpriced code rows are headings (following description rows continue them), 1.1.1 becomes a subitem of 1.1, and headings are added with their first priced subitem.
- Application menu: Close project (Save/Discard guard; closes the tab when others are open).
- `modern/backend/analysis_import.py` replaces the GTK parser for imports: it evaluates formulas without saved values (arithmetic, ROUND, MROUND, SUM, MIN, MAX), accepts header synonyms, title-case groups, resources without codes or rates, restores base rate/tax/discount/reference from GEstimator exports, classifies totals, additions, multipliers (including "Cost for 100 m") and rounding (incl. nearest 0.5/0.05) from the amounts as well as keywords, and reports rows it cannot use. Round trip of exported analyses: DSR EM 2022 1190/1190 and DSR 2021 3059/3059 imported at the original rate (GTK parser: 54 and 2679 wrong). Remaining structural differences are only equivalent factor digits or rounding rules giving the same amount.
- Export: `Spreadsheet.set_page_settings(font=...)` indexed `sheet[row]`, which rescans every cell for the sheet width on each call; it now iterates once. With the cached row extent and direct merged-row registration, the DSR EM 2022 analysis sheet exports in 4 s instead of 160 s (DSR 2021 full workbook 22 s).

Validation: 165 Python tests, browser suite 81 passed.

## 2026-11-20 — E&M 2025 workbook, layering cleanup

- UI text no longer mentions the GTK application (import option, shortcut help, paste tooltip). The guideline is recorded in `docs/ui-guidelines.md`.
- Layering: record-import previews are read by the backend (`measurement.record_import_preview`, read-only) instead of the Vue component; analysis-import project operations moved from `importing.py` to `analysis_import.py` (dead `analysis_data` removed); project-tab commands moved from `App.vue` to `useDocumentTabs.ts`.
- `Other databases/reference/DSR EandM 2025 3 09 2025.xlsx`: misspelt headers ("Descripion", "Descpription", "SR.NO."), repeated page headers, section totals ("Total B" of the additions only), totals in the unit column, item codes up to 15 rows above the header, rounded final totals without "Say", "per cent" additions, deductions, multipliers above 1 and sentence notes containing "labour" are now handled; duplicate codes in a sheet are reported instead of failing. 41 chapter sheets: 2,136 of 2,181 analysis tables import; the remainder are sheet issues (missing or duplicate codes) and are listed. With resources from "APPENDIX-II BASIC MATERIAL RATE" and schedule from "DSR 2025" (code hierarchy on), all 175 "CH-1 Wiring" analyses match and import at the sheet rates; 48 analyses across the book differ by ₹1 because the sheet keeps unrounded intermediate amounts while GEstimator rounds each step (reported as warnings). DSR 2021 and DSR EM 2022 export round trips still import every analysis at its original rate.

Validation: 174 Python tests, browser suite 81 passed.

## 2026-11-20 — older analysis books

The importer was checked against the source analysis sheets of the 2016 databases (`spreadsheets/DSR2016/ANALYSIS.xlsx`, `spreadsheets/DSREM2016/analysis.xlsx`), compared with the analyses stored in `DSR2016.eproj` / `DSREM2016.eproj`: civil 2016 — all 2,780 tables parsed, 1,818 at the stored rate (previous parser 1,105); E&M 2016 — 934 of 937 parsed, 863 at the stored rate (previous parser 831). Remaining differences come from rates edited in the databases after import, or sheets carrying zero rates. Fixes: an item code row may repeat the item's rate in the amount column; analysis ranges are no longer limited to 10,000 rows (whole books up to 200,000 rows import in one pass, reading only the six analysis columns).

## 2026-11-20 — DSR (E&M) 2025 database

`Other databases/DSREM2025.eproj` built from `spreadsheets/DSREM2025` with `tools/prepare_dsrem2025.py` and `tools/build_dsrem2025.py` (see the folder README): 2,425 schedule items in 41 chapter categories (code hierarchy), 2,196 resources in 71 categories, 2,099 analyses attached (47 analyses have no matching schedule item). Settings: name "DSR E&M 2025", item code prefix DSREM25, resource code prefix DE25 (distinct from 2022's DE). Published rates are kept; 1,937 analyses reproduce them exactly, 113 within ₹2, and 49 differ because of inconsistencies in the book. Importer fixes found while building: headings in the code hierarchy keep their own Category column; priced rows without a unit are items; a repeated analysis code attaches the block closest to the item's rate. Database notes are not written yet (roadmap).

## 2026-11-20 — DSR (E&M) 2025 reconciliation, search and analysis editing

- DSR (E&M) 2025 rebuilt (`spreadsheets/DSREM2025/README.md`). Prepare: CH-16's seven-column layout (an extra unit column before Rate) no longer drops the amounts; repeated schedule codes are renumbered as the analyses number them (11.1.34–36, 23.4.1–4, 24.9.6); analyses numbered differently from the schedule move to the item with the same description and published rate (31.12.x, 8.19.x, 30.10.x, 26.1.4, 20.15). Build: `tools/dsrem2025_reconcile.py` keeps every book line amount — codeless or mis-coded lines are relinked to the matching Appendix II resource or become the "X – Unit item" resource (rate 1, quantity = amount) with the book's description in the line remarks; other differences back-calculate the quantity; book subtotals that count a row twice get a unit item adjustment, kept only when it reaches the published rate. Result: analyses matched 2,099 → 2,123; analysis rates differing from the published rate by more than ₹1: 60 → 0 (84 within ₹0.10 and 19 within ₹1 from unrounded intermediate amounts); priced items without an analysis 39 → 20 (none in the book). All 104 line changes are in `corrections.csv`.
- Analysis import: an unlabelled amount equal to the section or running total is a total, not a percentage (30.3.10 imported a ×1.10002 weight).
- Schedule rows report `has_children`; items with subitems cannot be opened in the Analysis editor (ribbon, context menu, Ctrl+E, double-click; `analysis.load` refuses them). Bundled databases have no parent item with an analysis.
- Analysis resource lines show an editable Remarks column. It shares the free width with the description and is hidden in a fitted pane narrower than 720 px (the fixed numeric columns leave no room); it shows again when the pane widens or scrolls (< 500 px).
- Searching (and paging) Schedule, Resources and the database picker shows the first rows. Program setting "Search as you type" (off by default) searches 300 ms after typing stops; a search typed while the view is busy runs when it is free.
- Tauri: `Queue::opened` is compiled only for macOS/iOS and tests (dead-code warning on other platforms).

Validation: 178 Python tests; `vue-tsc`, production build; browser suite 82 passed (new search/live search/remarks scenario; insertion scenario checks the subitem rule; perf scenario skipped by default).

## 2026-11-20 — DSR (E&M) 2025: coefficients kept, Correction Slip No. 1, book remarks

- Policy: analysis coefficients are the book's and are never changed. Line amounts that differ from coefficient × Appendix II rate, and subtotals that add a row twice, are documented (line remarks, analysis remarks, `spreadsheets/DSREM2025/discrepancies.csv`). Lines with a coefficient but no Appendix II resource get a resource with a rate back-calculated from the book (17 resources, category RESOURCES FROM ANALYSES); only rows without a coefficient use the "X – Unit item" resource (30.15–30.18).
- Correction Slip No. 1 (27-11-2025) transcribed (`correction_slip_1.csv`, `correction_slip_1_analysis.csv`) and applied by the prepare step: 31 schedule rates (4 already in the workbook), 39.10 deleted, two descriptions, specification notes, Appendix II 5246–5249, resource 1021 Technician; corrected analyses 19.1.6, 19.10.1, 27.17.2, 28.1.10. All analyses but 11.2.23/11.2.24 (Appendix II kit rates inverted; documented) reproduce the published rates within ₹1.
- Book remarks under resource lines are imported: the prepare step wrote notes starting with "=" as formulas, which the importer could not evaluate. Lines with remarks 132 → 707.
- Analysis Remarks column shown in italics with the muted text colour.

Validation: 178 Python tests; `vue-tsc`, production build; browser tests for search/remarks, compact widths and cell ranges pass.

## 2026-11-20 — DSR (E&M) 2025: slip specifications merged, kit rates 2322/2323

- Correction Slip No. 1 specification changes are merged into the schedule descriptions as exact phrase replacements (46 phrases in 22 items, each verified present); chapter 40 camera/NVR specifications are not in the schedule workbook and stay as remarks.
- Appendix II 2322/2323 (3½ × 150 / 185 sq. mm outdoor kits) swapped to ₹946/₹1326, derived from the slip's swap of 11.2.23/11.2.24. All analyses now reproduce the published rates within ₹1 (0 larger differences).

## 2026-11-20 — DSR (E&M) 2025 schedule from the printed book

- `tools/printed_dsrem2025.py` reads the printed `DSR E&M 2025.pdf` (poppler `pdftohtml -xml`: positions and font sizes) and the prepare step takes the schedule's numbering, descriptions (with full specification lists and group subheadings), units and rates from it. All 2,434 printed items pair with workbook rows (order-preserving alignment per chapter); chapter 6 takes the printed numbering (6.2–6.15) and its analyses follow; 703 workbook continuation rows are replaced by the printed text.
- Rates: printed unless the item's analysis contradicts it while the workbook agrees (194 of 199 differences, e.g. 1.14.3 printed ₹4508 against ₹373 in the printed analysis); 5 printed rates used. `printed_differences.csv` lists every difference.
- All Correction Slip No. 1 phrase changes now apply to the printed text, chapter 40 included (55 phrases). Every analysis still reproduces its published rate within ₹1.


## 2026-11-20 — DSR (E&M) 2025 completed and bundled

- Prepare (`spreadsheets/DSREM2025/README.md`): analyses under the wrong heading are attached to their item when exactly one unanalysed priced item has the analysis result as its rate (4.2.9, 4.2.14, 19.3.1, 20.20.1, 31.1.1–31.1.3, 42.11.6, and the testing joint 6.12 read as a second 6.1); analyses without a schedule item are removed (DELETED items, the #REF! tables of chapter 25, 39.10, the DAR heading 18.19). 42.11.6/42.11.7 keep the analysis rates ₹4585/₹8868 (the printed schedule is one item late through 42.11.x). Chapter 19 is FAÇADE LIGHTING. Appendix II sub-headings with schedule numbers (19.2, 19.3, 35.1, 40.2) are not resources; "Hot Dipped Galvanized CABLE TRAYS" is a section heading; 1020 is removed for 1021 (slip). Printed rates within ₹0.50 of the workbook are used, so rates are whole rupees (civil 15.7/15.9 excepted). The printed-book reader joins a page-top continuation line to the item before the page break (9.2.3, 24.27.23, 24.28.38).
- Importer: the code hierarchy adds every heading level (30.7 over 30.7.1 is a row of its own) and closes all heading levels a code is not under (previously a heading after a three-level block was dropped). Test: `StructuredImportNestedHeadingTests`.
- Result: 2,131 priced items, 2,129 with an analysis (15.7, 15.9 are civil rates); every analysis within ₹1 of its published rate; analysis import 2,129 matched, 0 unmatched.
- Note on 6.12: the printed analysis book has no analysis for the testing joint and the printed schedule says ₹3614; the workbook's analysis (₹140) is used and the workbook rate kept.
- Bundling: `estimator/database/DSREM2025.eproj` replaces DSREM2022, now in `Other databases/`. Tests that rely on DSREM2022's figures (analysis parity, canonical MCP estimate, desktop refresh, multi-analysis import, stored-rate import, e2e navigation) read `Other databases/DSREM2022.eproj`; bundled-source tests use `bundled:DSREM2025.eproj`. The search evaluation set maps the 30 DSREM2022 queries to DSREM2025 codes: recall@5 0.8333, MRR@5 0.7667 with the dictionary (DSREM2022: 0.8667 / 0.8167); the misses are broad cable/fan queries with one expected code. `unittest`: 179 tests OK.

## 2026-11-20 — Database notes for AI agents (DSR (E&M) 2025)

- `spreadsheets/DSREM2025/database_notes.md` is loaded into `project_metadata` by `tools/build_dsrem2025.py`: the book's metadata (issuer, edition, Correction Slip No. 1, specifications, rate basis, Appendix basis), how items are built (codes, headings and priced children, supply vs installation-only items, analysis overhead chain, resource codes, units) and one `## Category:` section per chapter (42) on coverage and item selection. The wiring groups follow CPWD General Specifications for Electrical Works Part I (Internal) 2023, clause 3.4.4 (A: Type I–III quarters and hostels; B: Type IV and above, barracks; C: non-residential), with clauses 3.4.5–3.4.8: socket outlet wiring per metre, group controlled points counted per point (1.54, 1.55), a twin controlled light as two points (2 × the twin control item, whose analysis has one 2-way switch).
- MCP: `metadata.notes` splits the notes into the general part and category sections. `describe_source` returns the general part (overview), marks categories that have notes, and returns a category's notes with `section=category:<name>`; `get_state` adds `read_first` to sources with notes; `search_items` adds `notes` (read-first hint and the result categories that have notes). The server instructions tell agents to read the notes before choosing items. Tests: `test_database_notes_are_offered_before_choosing_items`, `test_bundled_em_database_carries_category_notes`; `unittest`: 181 tests OK.

## 2026-11-20 — Database notes in the attach dialog and the item picker; Analysis remarks header

- `library.list` marks each attached database that has notes (`notes`); `library.notes` returns an attached database's notes, read-only. The attach dialog lists **Database notes** under each attached database with notes, and the database picker shows them for the selected database; both expand on demand and render Markdown with the existing escaped renderer (`DatabaseNotes.vue`). Tests: `test_program_settings` (bundled DSR (E&M) 2025 notes, unchanged state, unknown id rejected) and the browser workflow "database notes show read-only in the attach dialog and the item picker" (only databases with notes show the panel, headings/bold/lists render, source file unchanged).
- Fix: the Analysis REMARKS column used the CSS class of the analysis remarks field, whose bottom margin lifted its header 6 px above the others (caught by the header alignment check in "resource editing, authoritative calculations, undo and workspace presentation"). The column now uses `analysis-line-remarks`.
- `unittest`: 181 tests OK; `vue-tsc` and production build pass; browser suite 82 of 83 passed in the full run, the one failure ("measurement properties, searchable links and paged batch records keep atomic undo", alert not shown in time) passed 6 of 6 on rerun and does not touch the changed code. Playwright's headless Chromium was reinstalled for Playwright 1.65.

## 2026-11-20 — Table scrolling, child-item search, DSR (E&M) 2025 heading 1.14

- Fast scrolling: Tabulator 6.7's virtual renderer set a negative top padding after a large scroll near the top when rows are taller than its average; the browser ignores a negative `padding-top`, so the old padding stayed and the viewport showed no rows (reproduced: 7 empty viewports in 400 wheel steps on the DSR (E&M) 2025 schedule). `guardVirtualRenderer` (`modern/src/virtualRows.ts`) renders the rows above, sets the padding to 0 and keeps the view: 0 empty viewports.
- Keyboard scrolling: Tabulator's `row.scrollTo` re-renders the window starting at the row whenever the row is not fully visible, so the table jumped to put the selection at the top every screen. `revealRow` moves the scroll position by the least amount when the row is rendered (arrow keys, cell navigation, selection restore) and keeps `scrollTo` for rows outside the rendered window. Measured: the view now follows the selection by at most the selected row's height; the selection stays inside the viewport to the last row.
- Browser test: "large schedule keeps rows drawn on fast scrolling and arrow keys scroll by the selected row".
- Search for child items (MCP and desktop share the index): each child was already indexed with its parent's text; title headings above by code (30.7 over 30.7.3) are now indexed too unless the parent repeats them. `search_items` returns `headings` (heading text by code, ≤ 600 characters, enough to tell 1.54 steel conduit from 1.55 PVC conduit). Server instructions explain the hierarchy (query heading words plus the variant; pick a priced child; `browse under=<parent_code>` lists all variants). Desktop search already shows matched children under their heading rows. Search evaluation unchanged (DSR (E&M) 2025: recall@5 0.8333, MRR@5 0.7667; DSR 2021: 0.9 / 0.6744).
- DSR (E&M) 2025: heading 1.14 had the unit "Meter" and no rate, so the import made it an item and its 11 children had no parent (only their size in the text). The structured schedule import now treats a row without a rate that is followed by its own subitem code as a heading. Rebuilt database compared with the previous one: only 1.14 (unit removed) and 1.14.1–1.14.11 (parent 1.14) differ; rates, resources and 8,733 analysis lines are identical.
- Tests: `test_heading_with_a_unit_but_no_rate_takes_its_subitems`, `test_child_items_are_found_with_heading_words_and_return_heading_text`, `test_title_headings_by_code_are_indexed_when_not_linked_as_parent`; `unittest`: 184 tests OK.

## 2026-11-20 — Cell tooltips only for clipped text, themed like text fields

- Number cells (schedule/resource rate and amount, analysis unit, quantity, rate and amount, database picker code, unit and rate) showed a Tabulator tooltip on every hover. `overflowTooltip` (`modern/src/cellTooltip.ts`) shows it only when the cell's text is wider than the cell. Right-aligned cells are flex boxes that overflow to the left, which `scrollWidth` does not report, so the text is measured with a `Range`. Tooltip text is set as text, not HTML.
- The tooltip uses the text field tokens (`--well`, `--line`, `--text`, table font) in both themes.
- Browser test: "cell tooltips show only clipped text and follow the text field theme". Browser suite 85 passed, 1 skipped.

## 2026-11-20 — Release 3.0.0 packaging; GTK interface removed from master

- The GTK interface (`estimator/gtk_app.py`, `gtk_misc.py`, `view/`, `interface/`, `gestimator.py`) and its packaging (`setup.py`, `MANIFEST.in`, `pyinstaller_spec.spec`, `installer.nsi`, the pip-based Flatpak manifest and the Python snap) are removed; the GTK application is kept on the `archive/gtk` branch (master at `0927aa7`, release 2.7). The calculation engine (`estimator/misc.py`, `data/`, `meas_templates/`, `database/`) stays.
- Identity: GEstimator 3.0.0, identifier `com.kavilgroup.gestimator` (the Flatpak id and snap name of the GTK releases), binary `gestimator`. The Tauri local data folder (recovery checkpoints) and the WebView storage move from `com.kavilgroup.gestimator.modern` to `com.kavilgroup.gestimator`.
- Packages: Tauri NSIS (Windows), `.deb` and `.AppImage` (with the `.eproj` MIME type and AppStream metainfo from `packaging/linux`); Flatpak `packaging/flatpak/com.kavilgroup.gestimator.yml` (GNOME 51 runtime, repackages the `.deb`); Snap `snapcraft.yaml` (core22, gnome extension, repackages a `.deb` built on Ubuntu 22.04). `.github/workflows/release.yml` builds and tests on Ubuntu 22.04 and Windows, then the snap and Flatpak, and drafts a GitHub release on a `v*` tag.
- Checks: `unittest` 184 tests OK after the removal; `appstreamcli validate` and `desktop-file-validate` pass; local `tauri build --bundles deb,appimage` produced `GEstimator_3.0.0_amd64.deb` and `.AppImage` (the `.deb` package name is `g-estimator`, derived by Tauri from the product name).

## 2026-11-21 — Flatpak built from source for Flathub; snap single-instance slot

- `packaging/flathub/com.kavilgroup.gestimator.json` builds from source offline on GNOME 51 with the rust-stable and node24 SDK extensions. `generate-sources.py` writes the Rust (517 crates), npm (127 packages) and Python (6 packages) source lists from the lock files. The backend runs from source on the runtime's Python 3.14 through the `gestimator-backend` wrapper; peewee's optional C extensions are skipped (`NO_SQLITE=1`; they fail with the SDK's Cython and are unused). `wcwidth` (needed by prettytable) is now pinned in `requirements.txt`. The deb-based `packaging/flatpak` recipe is removed.
- Local build with the working tree (`build-local.sh`): bundle 6.1 MB (19 MB when repackaging the `.deb`). In the build sandbox, `unittest` 184 tests OK on Python 3.14.9 with the Flatpak's Python packages; the desktop window started and the backend answered its start-up requests. aarch64 was not built locally.
- Snap: D-Bus slot for `com.kavilgroup.gestimator.SingleInstance` (tauri-plugin-single-instance), so a second launch hands its files to the running window under strict confinement; the Release workflow publishes tagged snaps to `edge` (secret `SNAPCRAFT_STORE_CREDENTIALS`). Not built locally.
- Metainfo: bug tracker and source code URLs.

## 2026-11-21 — Schedule keeps two levels; About text

- The schedule model has two levels: items (`order`) and subitems (`suborder`); the workbook export and the GTK tree read only those. **Add subitem** with a subitem selected made it a parent, creating a third level that the export leaves out. It now adds a sibling under the same item, numbered from the selected subitem (1.1 selected: 1.2), placed after it. `relocate_schedule` rejects a subitem as parent and an item with subitems becoming a subitem, which covers adding, editing the parent, MCP `upsert_items`/`move_items` and paste. Two tests that built three levels were changed to expect the error. Projects that already hold a third level are not repaired.
- About showed "Modern workspace version 0.1.0" (the browser test still expected it after the 3.0.0 change); it now shows "Version 3.0.0", and the help text no longer mentions the modern workspace.
- Tests: `test_schedule_keeps_two_levels`; browser workflow "GTK insertion shortcuts retain schedule parents and target the active editor" (Add subitem on a subitem). `unittest` 185 tests OK; `vue-tsc` passes; browser suite 84 passed, 1 skipped, 1 failed (the About text, fixed and rerun).

## 2026-11-21 — MCP server off by default

- The MCP server is now an explicit user choice. Program settings has **AI assistants (MCP) → Enable the MCP server for AI assistants** (`mcp_enabled`, default off). While it is off the MCP tab is hidden, the backend refuses `mcp.start` (`MCPServer.enabled`, set through `mcp.enable`), and a saved "start automatically" preference is ignored. Turning it off stops a running server and closes its listener. Before this change the server never started without a user action, but the tab and Start button were always available.
- Tests: `MCPOptIn.test_server_is_off_until_enabled_and_disabling_stops_it` (no listener on the port until enabled; disabling stops it); browser workflow "MCP server is off until enabled in Program Settings". The browser suite enables MCP for the other scenarios unless a test asks for the shipped default. `unittest` 186 tests OK; `vue-tsc` and production build pass; browser suite 86 passed, 1 skipped.

## 2026-11-22 — DSR 2023 is the bundled civil database

- Bundling: `estimator/database/DSR2023.eproj` (built by `tools/build_dsr2023.py`, edited by `tools/edit_dsr2023.py`; notes in `spreadsheets/DSR2023/database_notes.md`) replaces DSR 2021, now in `Other databases/`. Browser tests that only need some project or attach a civil database for timing (open a second project, perf workflow) read `Other databases/DSR2021.eproj`; the bundled-attachment test checks `DSR2023.eproj` is left unchanged.
- Search evaluation: the 30 DSR 2021 queries keep their expected codes in DSR 2023 (same items). Recall@5 0.8333, MRR@5 0.6144 with and without the dictionary (DSR 2021: 0.9 / 0.6744). The five misses rank similar items first (5.4–5.20 now repeat the "1:1.5:3 … 20 mm … natural sources" text of 5.1.2; 9.1.1, 19.1.1 behind items with the same words). `unittest`: 186 tests OK.

## 2026-11-22 — Project tabs keep their view state; manual and website

- Switching project tabs remounts the workspace, which kept only the active view. `src/tabMemory.ts` now saves, per tab, the view tab (including Databases and MCP), the open measurement, back/forward history and, for each project view, the search text, category filters, page, selected rows and scroll position (`DataTable.viewState` / `restoreViewState`). State is saved when the tab is switched away and forgotten when the tab's project changes or the tab closes. A remounted workspace also takes the current MCP change counter as its baseline; before, the first MCP poll after remounting could treat earlier MCP edits as a new project and reset the views.
- Database notes and item remarks no longer describe build sources (workbooks, estimating programs, repository paths): DSR 2023, DSR (E&M) 2025, DSR 2025 Horticulture and Other Electrical Installations rev 2026. DSR (E&M) 2025 remarks "workbook rate N kept" now read "analysis rate N used"; "Numbered … in the workbook" and "Printed rate N (workbook M)" remarks are dropped (`tools/prepare_dsrem2025.py` writes the same).
- User manual `docs/manual/README.md` with screenshots generated by `modern/manual/screenshots.spec.ts` (`npx playwright test -c playwright.manual.config.ts`) from the sample estimate `modern/e2e/create_sample_project.py` (DSR 2023 items through the MCP tool layer). README, metainfo screenshots and the website (`tools/build_site.py` writes `manual.html` into a gh-pages checkout) use these images; the GTK screenshots and tutorial links are removed.
- Tests: browser workflow "project tabs keep separate projects in a vertical rail" checks search text and selection after switching tabs. `unittest` 186 tests OK; `vue-tsc` and production build pass; browser suite 86 passed, 1 skipped.

## 2026-11-23 — Estimation skills as MCP resources

- The MCP server declares `resources` and serves three skill packages from `modern/backend/data/skills/` (`mcp_skills.py`): `civil-measurement-estimation`, `electrical-measurement-estimation` and `preliminary-lighting-design`, each at `gestimator://skills/<id>`, with 11 linked references at `gestimator://skills/<id>/references/<file>.md`. Descriptions come from front matter. Only files found by the directory scan can be read; unknown, traversal and symlinked paths return `-32002`. Resource calls are handled on the HTTP thread (static files), work in read-only mode and without a project. The server instructions (224 words, limit 230) tell clients to read the fitting skill before the project and rate tools. `bundle_backend.py` now bundles all of `modern/backend/data`.
- Skill content: IS 1200 Parts 2, 3, 5 and 12 and IS 3646 (Part 1) clauses were checked against the public BIS texts (OCR copies); DSR 2023 and DSR (E&M) 2025 item codes come from the database notes and were confirmed with `search_items`/`get_items` for the lighting worked example (8.7.4, 8.7.10, 1.10.3, 1.55.3). Each package has a standards register that lists what still needs verification (IS 1200 Parts 1, 8, 13, 15; CPWD Specifications 2019 clauses; CPWD Electrical Part I 2023 clauses as cited in the notes; NBC 2016 Part 8 Section 1; ECSBC limits).
- Tests: `tests/test_mcp_skills.py` (listing, reads, link integrity, invalid URIs, new package by content only, invalid metadata, symlinks, HTTP without a project in read-only mode, protocol errors); `test_mcp_server` expects the new capability. `unittest` 198 tests OK.
- Installed distribution: the PyInstaller sidecar contains the 14 skill files and served all of them over MCP HTTP when run from a directory outside the repository; a Flatpak-layout copy (`estimator` + `modern/backend` run with `python -m modern.backend`) did the same. A headless Claude Code 2.1.330 session (`--mcp-config`, HTTP transport) connected to the sidecar, listed the 14 resources with `ListMcpResourcesTool` and read the lighting skill and its worked example with `ReadMcpResourceTool`. The interactive `@` mention was not exercised (headless only).
- Refinement from licensed copies supplied locally in `references/` (git-ignored, not committed): CPWD Electrical Part I Internal 2023 (3.3 to 3.4 measurement, 3.9.3, 3.10 circuit capacity), NBCS 2026 SP 7 (Part D Section 1: room index, 850 mm working plane, Table 6 Ēm/Uo/Ra/RUGL, lumen method and spacing; Part D Section 2, 5.4.4.3 sub-circuit limits) and ECSBC 2024 (7.2.2 controls, 7.2.4, 7.3 and Tables 7.1 to 7.6 lighting power). The skills use NBCS 2026 and ECSBC 2024 as the current codes; IS 3646 (Part 1) supplies only the maintenance factor. The point-counting rules are cited from the CPWD specification itself. ECSBC 2024 makes an occupancy sensor mandatory in habitable spaces under 30 sqm, so the lighting worked example now has a sensor line (DSR (E&M) 7.1, flagged ambiguous: rated for 2.8 m mounting and 5 m coverage against a 3.0 m ceiling).

## 2026-11-23 — Skills reachable through tools; notes warning

- A Codex test session added the server mid-session, so Codex had no native GEstimator tools. It wrote its own HTTP client, discarded the `initialize` instructions, never listed resources, and planned the estimate in a spreadsheet. It read the source overview (its client printed only the first 4,500 characters, mostly settings) and the WIRING notes, and read the other category notes only after choosing items. The saved project showed the effects: Groups B and C point wiring in one building, SUB ANALYSIS items given quantities, and a 0.04 sqm opening deducted from brickwork.
- Changes: `get_state` starts with `start_here` and `skills`. `describe_source` reads skills (`section=skills`, `skill:<id>[/<path>]`, `gestimator://skills/...`) without a project and returns overview notes first. `import_items` warns `notes_not_read` with the unread note sections. The skills now say to work inside GEstimator (measurement records, `export_xlsx` for a workbook) and to read the notes before choosing items. No tool was added: `tools/list` stays at 19 tools and 16,383 bytes (budget 16,384). The manual tells users to start a new client session after adding the server.
- Tests: `SkillsThroughTools` in `tests/test_mcp_skills.py` (skills in `get_state` and through `describe_source` without a project, invalid sections, notes-first overview, `notes_not_read` before and after reading the notes). `unittest` full suite OK.

## 2026-11-23 — Second Codex run: errors, external searches, criteria gaps

- With the server loaded natively, Codex read `start_here`, all three skills, every reference and the category notes, and recorded the estimate as measurement sheets (plaster deductions followed the skill). Remaining issues:
  - Codex shows only an error's text, not `structuredContent`, so `field`/`allowed`/`hint` were invisible (browse `limit` 300, NLBH `c1` Breakup used for No, `"null"` in a dimension). The error text now includes them; range and length errors give the bound; a non-numeric measurement value names its record and column (`invalid_number`).
  - Two web searches: NBCS 2026 Table 6 "dormitories" (the skill listed no row for sleeping rooms) and the CPWD DSR 2023 book (to cite a URL). The lighting skill now lists general-area rows (resting rooms, toilets, stores, surveillance station, plant rooms, wards) and says how to pick a comparable row for unlisted rooms (4.1.4.1(b)). All skills now say to use the GEstimator sources and skills only, cite the schedule by book and edition, and list gaps for review instead of searching; the standards registers say the same.
  - Points in one building used Group B (dormitory) and Group C (office); the wiring reference now says the group belongs to the building.
  - Codex "corrected" the exported workbook, believing the SUB ANALYSIS dependency rows inflated the total. A fresh `export_xlsx` of its project totals 1,772,031.03 against `get_summary` 1,772,031.04 (rounding); the zero-quantity dependency rows add nothing. The skills now say not to edit the export and to report any difference.
- Tests: `test_error_text_carries_field_allowed_values_and_hint`. `unittest` full suite OK.

## 2026-11-23 — SUB ANALYSIS last; selected dependencies imported

- Import placed the SUB ANALYSIS category (analysis dependencies, zero quantity) before the categories of the selected items, so it led the schedule view and the Schedule sheet of the workbook export; Codex took those rows for part of the total and edited the export. `insertion.keep_sub_analysis_last` now moves it after every other category (schedule and resource categories) after each mutation or compound write and when a project is opened (display order only; the project is not marked changed).
- Import bug: an item selected together with an item whose analysis uses it (6.1.1 with 19.7.1.1 in DSR 2023) was skipped. Only its `DC23:` copy reached SUB ANALYSIS, `code_map` had no entry and its heading stayed empty, which is how the first Codex run ended up measuring sub-analysis copies. Selected items are now always imported; the analyses keep referencing the prefixed copy, as when the two are imported separately. Rates are unchanged (19.7.1.1: 12770.55).
- The skills and `start_here` now name the saved project as the deliverable and allow a workbook only on request, unedited.
- Tests: `tests/test_sub_analysis_order.py`. `unittest` full suite OK.

## 2026-11-23 — Security shed MCP transcript replay

- New SUB ANALYSIS dependencies import with quantity zero. The libraries can store quantity one on the original item. The selected schedule item still retains its source quantity until measured or edited.
- `get_state` reports the active MCP enable flag. Quantity recalculation reports the number of schedule quantities whose values actually changed.
- In the security shed transcript, a duplicate-code error using `on_conflict=error` rolled back the whole batch. The retry with `rename` succeeded. Replaying the workflow over HTTP without the client's 21 quantity corrections reproduced the saved project total of 1,649,144.00, all 164 schedule codes, rates and quantities, and the 87 serialized measurements. SQLite integrity and foreign-key checks passed.

## 2026-11-23 — Repository code quality audit and measurement extraction

- Added the [repository audit](../code-quality-audit.md) with resolved findings,
  explicit follow-up debt and review limits. Root `AGENTS.md` now records
  layering, transaction/draft ownership, modularity review triggers, safe input
  handling and explanatory comments in simple English. Ruff matches the supplied
  FreeCAD-HVAC rules; Prettier, rustfmt, EditorConfig and Git attributes provide
  compatible formatting for the other source languages.
- Added pinned development tooling, `tools/check_quality.py` for changed-file
  checks (including branch changes with `--base`) and a PR/master quality
  workflow. The workflow definition is added as source for review; a hosted
  GitHub Actions run has not been observed in this local task.
- Extracted measurement views/item edits into `backend/measurements.py` and
  record edits into `backend/measurement_records.py`. `ProjectEditor` retains
  its public methods, transaction boundaries and draft-aware access. The state,
  batch and import-preview extractions were also compared by normalized AST
  with their original implementations; only documentation, names and import
  placement differ.
- Replaced direct `eval` in measurement loading, installed template callbacks
  and worksheet numeric entry with bounded arithmetic. Legacy integer/float
  semantics remain; financial entry still uses Decimal. Arbitrary Python,
  non-finite numbers, excessive syntax/powers and intermediate magnitudes over
  `1e12` are now rejected. Loaded invalid numeric cells keep their raw text and
  use zero/blank fallback. Template loading now rejects path-like names and
  symlink escapes before reading source.
- Validation on Windows: `python -m unittest discover -s tests` ran **213 tests,
  OK, two skipped** (symlink creation unavailable). Changed-file Ruff lint and
  format checks, Prettier and `cargo fmt --check` passed. An additional unused
  import/undefined-name check passed on the extracted/new backend code.
  `npm run build` passed, including `vue-tsc`; Vite's existing 1.25 MB entry
  chunk warning remains recorded as debt. `cargo test --locked` passed all five
  tests; `cargo clippy --locked --all-targets -- -D warnings` passed.
- Browser regression suite: **89 passed, one skipped**, in 8.0 minutes, using
  the installed Chrome executable with
  `PLAYWRIGHT_CHROMIUM_EXECUTABLE=C:\Program Files\Google\Chrome\Application\chrome.exe`.
  The real Python transport, measurement drafts, table editing and project-tab
  workflows all completed; native OS dialogs are outside this browser bridge.
- Compared the pre-change engine and template sources from Git HEAD against
  the new implementation: 24 expression records across all eight templates
  matched rendered cells and totals; two additional duct records matched
  nonzero areas. Fixed reference totals are retained in `test_arithmetic.py`.
  Payload tests assert that unsafe record/worksheet text never calls `open`.
  Existing tests cover drafts, undo/redo, imports, MCP and workbook signatures.
- Rebuilt the native Python sidecar. From a temporary directory outside the
  repository, the frozen executable listed eight templates, created/edited a
  measurement, evaluated `2*3`, exported a workbook and shut down successfully.
  PyInstaller still reports the platform-guarded macOS framework references
  while building on Windows; this did not prevent the build or smoke test.
- Native Linux/macOS window behavior and new installer installation were not
  exercised. This audit does not claim exhaustive malformed-file coverage or
  a clean whole-tree formatting baseline for untouched legacy sources.

## 2026-11-23 — Mathematical functions and constants in numeric expressions

- Extended the explicit expression function list with `abs`, `max`, `min`,
  `sqrt`, `cbrt`, `ceil`, `floor`, `trunc`, `round`, `sin`, `cos`, `tan`,
  `asin`, `acos`, `atan`, `exp`, `log`, `log10`, `degrees` and `radians`.
  Constants `pi` and `e` are available directly. Powers (`**`) now also accept
  fractional exponents when the result is real; the exponent bound remains
  -12 through 12. Trigonometry uses radians. `log(x, base)` and
  `round(x, digits)` accept their optional positional arguments; round digits
  must be integers between -12 and 12. `min`/`max` accept numeric arguments,
  not arbitrary Python iterables.
- `NumericExpression` now shares AST parsing, function dispatch and limits
  between `evaluate_number` and modern Decimal entry. Measurement calculations
  retain integer/float semantics. Financial literals and ordinary arithmetic
  stay Decimal; Decimal roots/logs/exp are used where available. Trigonometric
  approximations are converted back to Decimal for six-place entry rounding.
  Function names are explicitly listed; attributes, keywords, starred
  arguments, arbitrary names and Python execution remain rejected. Invalid
  domains and non-finite, complex or oversized results raise validation errors.
- Worksheet normalization retains commas inside calls such as `max(1, 2)` and
  `round(1.2345, 2)` while still accepting grouped literals (`1,234.50`,
  `1,00,000`) and currency prefixes. This prevents silently merging arguments
  when importing numeric expression strings.
- Added `test_math_expressions.py`: every requested function/constant in both
  numeric modes, nested calls, fractional powers, precision, domains, invalid
  syntax, work limits, MCP measurement entry, worksheet comma handling and
  measurement apply/save/reopen. Original template golden totals still pass.
  Browser assertions now edit a named-function expression in a measurement
  record and in a schedule quantity cell. The touched browser test file was
  also formatted with the required Prettier configuration.
- Validation: full Python suite **219 tests, OK, two skipped**; all 41 project
  editor tests and the focused mathematical-expression tests passed.
  `npm run build`, changed-file Ruff/Prettier/rustfmt checks and an additional
  unused-import/undefined-name check passed. The production bundle warning is
  unchanged. The rebuilt frozen backend, run outside the repository, evaluated
  nested functions, `pi`/`e`, negative cube roots, logarithms and fractional
  powers, then exported a workbook and shut down cleanly.
- Updated the [numeric-expression manual](../manual/README.md#numeric-expressions),
  development guidelines and repository audit to describe the supported syntax
  and retained bounds.
- Browser verification: the full run had **88 passed, one skipped, one failed**.
  Both new math-entry assertions passed. The failure was the MCP test's final
  token-rotation restart: it fetched the endpoint immediately after clicking
  Start, before the asynchronous command completed (`ECONNREFUSED`). The test
  now waits for the existing Stop control to become enabled, matching its
  earlier startup assertion. The corrected test passed **five consecutive
  isolated repetitions**. No production MCP logic or automatic retries were
  changed; the other 88 passing workflows were not rerun after this wait-only
  test correction.

## 2026-11-23 — Current documentation structure and agent discovery

- Added [docs/README.md](../README.md) as the development entry point, with
  reading order, task routing, document ownership and maintenance rules. Root
  and modern AGENTS files, repository/developer READMEs and relevant guides now
  route agents through the current contracts rather than old handoff plans.
- Added current [architecture references](../architecture/README.md) for the
  database format, backend, frontend and MCP. Each links source owners, invariants,
  extension guidance, related contracts and regression tests. Verified schema
  field names/nullability/Decimal declarations against `get_orm_model`, session
  and transaction ownership against runtime/service/editor code, and MCP tool
  counts/reporting views against their registries (19 tools, eight reads, six views).
- Moved the current MCP reference and analysis-rule feature contract out of
  `migration/`, preserving forwarding pages and their existing section anchors.
  Corrected the analysis-rule documentation to distinguish internal desktop
  methods from public `apply_analysis_rules` and its code-based scope.
- Added a migration archive index and context banners; retained dated evidence.
  Simplified the build README and development workflow, centralized verification
  in [testing.md](../testing.md), and separated completed baselines from remaining
  release gates in the roadmap. Removed the old MCP counts, DSR 2023/screenshot
  pending items and unlimited-undo wording from current guidance. The Node minimum
  in the developer README now matches the locked Vite constraint (22.12 or later).
- Added `tools/check_docs.py` and its CI step. It checks local inline/reference/HTML
  destinations, Markdown section anchors, current-contract reachability and links
  back to the index; it does not fetch external URLs or execute documentation.
  The first run found two pre-existing broken migration anchors, now corrected.
- Validation: documentation checks passed across **36 Markdown files**;
  `tools/check_quality.py`, an additional Ruff unused-import/undefined-name check
  for the new checker, and `git diff --check` passed. Disposable fixture checks
  verified valid graphs, ignored fenced/inline examples, missing paths/anchors,
  orphan pages, missing backlinks and duplicate heading IDs. The existing manual
  renderer also rendered the updated manual successfully in memory.
- No application behavior or database schema changed. Full app/native suites
  were not rerun for this documentation/tooling change. Hosted CI, external store
  state and clean-machine packages were not observed. The roadmap records that
  the current locked Prettier dependency is absent from the offline Flathub Node
  source list; that build input still needs regeneration/verification.

## 2026-11-23 — Workspace navigation/MCP and library handler extraction

- Documentation cleanup was committed separately as `cf04477` before this
  refactoring batch. Current architecture maps, audit status and roadmap now
  reflect the new owners.
- `useWorkspaceNavigation.ts` owns editor/ribbon state, visited views, history,
  measurement-entry identity, inspector visibility and document memory. Its
  explicit callbacks use the existing shell draft guard and analysis-load/focus
  path; there is no second unsaved-work guard. `useWorkspaceMCP.ts` owns the
  mounted workspace's change/project counters, status polling, refresh ordering
  and interval cleanup. Initial counters still suppress replay of agent writes
  that occurred before a document remounted.
- `libraries.py` owns read-only attachment snapshots, catalog, source summaries
  and notes. `library_import.py` owns import staging/rate policies, with separate
  source-order and dependency helpers. `ProjectEditor` retains its methods as
  forwarding API, attachment handles, transaction/undo and placement helpers.
  Selected dependencies still import separately from their prefixed zero-quantity
  SUB ANALYSIS copies. `project.py` shrank from 1,869 to 1,527 lines.
- The five initial library extractions matched the original AST excluding
  receiver names/import placement. After factoring source order and dependencies,
  reconstructing the helper stage also matched the entire original import
  coordinator AST. No schema, calculation or public desktop/MCP method changed.
- Required formatting was applied to touched source only. Prettier expanded
  compact App markup, so its physical line count rose while responsibility moved
  into the two composables. The audit documents the retained size-review triggers
  for the staged import coordinator and cohesive composable setup.
- Focused backend tests passed (three sub-analysis ordering tests and five
  database workflow tests). Full Python suite: **219 tests, OK, two skipped**.
  Type checking/production build passed with the existing entry-chunk size warning.
  Extra Ruff unused-import/undefined-name checks passed for extracted backend code.
- Rebuilt the frozen sidecar and ran it outside the checkout: external and
  bundled attachment, selected dependency import, project undo/redo, save and
  shutdown passed. The external source database's SHA-256 hash was unchanged.
  PyInstaller's platform-guarded macOS framework warnings remain on Windows.
- Full browser suite: **89 passed, one performance test skipped**. This includes
  MCP refresh, unsaved draft guards, navigation history, database imports and
  document-tab restoration. The other 45 `ProjectEditor` methods retained identical
  ASTs, and the 43 remaining shell handlers retained normalized TypeScript syntax.
- Documentation links/anchors, changed-source formatting and `git diff --check`
  passed. No Rust source changed; native tests were not rerun for this batch.

## 2026-11-23 — Guarded project file workflow extraction

- After `730d8fa`, extracted project file dialogs, recent paths, recovery choices,
  New/Open/Save/Close and native-open completion/handoff into `useProjectFiles.ts`.
  Explicit callbacks reuse the shell's one draft guard, document-tab routing and
  post-save continuation. Native event/drop listener installation and cleanup
  remain in the shell and `projectOpening.ts`. Cancelling the draft guard still
  releases the pending native open, and queued paths still hand off across tabs.
- File-dialog submission now reuses `openProjectPath` instead of duplicating its
  tab/guard/load sequence. No request, database, calculation or template changed.
  `App.vue` decreased from 2,052 to 1,903 lines. The composable setup retains a
  closure over shared file/queue state; its individual workflow handlers remain
  below the function-size review trigger. Architecture, audit and roadmap maps
  now identify this owner and the remaining shell/view work.
- A normalized TypeScript comparison verified all 14 moved handlers and the
  29 remaining shell handlers against the previous commit after expanding the
  explicit callbacks and shared open handler. The template is byte-for-byte
  unchanged. Existing regression workflows are used for this mechanical move.
- Full Python suite: **219 tests, OK, two skipped**. Backend/native source and
  packaging inputs are unchanged; no sidecar rebuild or Rust checks were needed.
- `npm run build` passed type checking and the production build. The existing
  entry-chunk size warning remains (about 1.26 MB, 323 KB gzip). Changed-source
  formatting, documentation checks across 36 Markdown files and `git diff --check`
  passed. No installed WebView/OS-dialog or hosted CI validation was performed.
- Full browser suite: **89 passed, one performance test skipped**. It covers
  recent files, New/Open/Close document routing, Save Copy and in-place backups,
  unsaved drafts, queued OS opens/invalid files, startup/error reveal and
  inspector/record-view restoration after switching tabs.

## 2026-11-23 — Measurement view state and response types

- After `d2ab69c`, extracted `useMeasurementRecords.ts` for record paging,
  selection, draft-aware detail loading, description editing and record memory.
  `useMeasurementProperties.ts` owns the staged properties form, revision and
  schedule-link picker. Both receive the existing view command/busy/error path;
  `ProjectViews` retains main-table state, command routing, focus coordination,
  history notifications and the combined document-memory snapshot. Python still
  owns drafts, calculations, validation and undo. Request-token, item-ID and
  revision checks on asynchronous detail publication remain in place.
- Added explicit measurement detail/template/record/link/property and memory
  contracts in `projectViewTypes.ts`. `GridState.detail` and properties detail
  now account for the backend's nullable detail; linked/picker schedule units
  retain their database nullability. The legacy dynamic `GridRow`
  adapter is retained as recorded main-table typing debt.
- `measurementColumns.ts` preserves raw editable strings, calculated display
  strings, serial numbers, dimensions and literal DOM title/tooltip rendering.
  The installed Tabulator 6.3 implementation accepts `editor: false` and an
  HTMLElement header tooltip, but its published types omit them. The narrow
  column adapter documents and isolates that compatibility cast; the table's
  row callback is typed at the same boundary. Type checking initially exposed
  these gaps; no `any` was added to the measurement response or composables.
- Normalized runtime AST comparisons verified the 13 moved and 34 retained
  handlers after expanding callback/restoration calls and erasing types.
  Formatting-normalized templates match the previous commit. Required Prettier
  adoption expanded compressed markup: the file has 2,205 lines compared with
  1,716 originally or 2,437 for the formatted original. Composable setup retains
  shared state in one closure with smaller handlers, as documented in the audit.
- Full Python suite: **219 tests, OK, two skipped**. `npm run build` passed
  strict type checking and the production build. The existing entry-chunk size
  warning remains (about 1.26 MB, 324 KB gzip). Changed-source formatting, local
  documentation links/anchors across 36 Markdown files and `git diff --check`
  passed. Backend/native code and packaging inputs did not change, so sidecar
  rebuild and Rust checks were not rerun. Installed WebView/OS and hosted CI
  validation were not performed.
- Full browser suite: **89 passed, one performance test skipped**. Coverage
  includes properties and schedule-link picking, paged batch records and atomic
  undo, description/category editing, literal markup, clipboard/import, draft
  Apply/Discard/navigation/Save, all-record totals, keyboard/focus and measurement
  entry restoration after switching project tabs. The unchanged behavior is
  covered by existing regressions; no implementation-mirroring tests were added.

## 2026-11-23 — Analysis workspace dialogs

- After `786ef20`, moved the custom resource form, database resource picker,
  workbook import and export, custom template and project analysis rules dialog
  into `AnalysisDialogs.vue`. The resource workflows share the existing
  insertion-target rule. The dialog owner uses the document workspace's state,
  commands and errors. `App.vue` keeps the draft guard, routes shortcuts and
  database management requests, and refreshes the schedule after rule changes.
- Removed the duplicate-resource dialog whose visibility state had no opening
  action. The active row-duplication commands remain available. `App.vue`
  decreased from 1,903 to 1,717 lines. Architecture and audit pages record the
  new owner and the remaining shell work.
- All five moved dialog templates compile to the same Vue render code after
  normalizing the new binding names.
- Full Python suite ran **219 tests, two skipped**. `npm run build` passed strict
  type checking and the production build. The existing entry-chunk warning
  remains (1.26 MB, 325 KB gzip). Backend and native source did not change.
  Installed WebView and OS-dialog behavior were outside this verification.
- A focused browser check exercised analysis export from the ribbon and the
  application menu. Both paths submitted the selected destination to the real
  Python bridge and wrote an XLSX workbook using the stubbed file chooser.
- Full browser suite with installed Chrome and a standalone Vite process
  finished with **89 passed, one opt-in performance test skipped**. It covers
  resource insertion and focus, Excel import and undo, custom template
  persistence, project analysis rules, draft guards and tab restoration.
  An earlier run stopped after 56 passes when its Vite connection dropped.
- Changed-source formatting, documentation checks across 36 Markdown files
  and `git diff --check` passed.

## 2026-11-23 — Analysis inspector

- After `dcadb57`, moved the selected-row inspector into
  `AnalysisInspector.vue`. The component emits typed edit and row actions.
  `App.vue` routes edits through the grid's existing callback and retains the
  keyboard shortcuts dialog and workspace command routing. Selection remains
  in the workspace, and inspector visibility remains in document-tab memory.
- The inspector keeps its single keyed row form, visibility behavior, labels,
  classes and DOM structure. The normalized Vue render output matched the
  previous markup after substituting the new bindings. `App.vue` decreased
  from 1,717 to 1,611 lines.
- The full Python suite ran **219 tests, two skipped**. `npm run build` passed
  type checking and the production build. The existing entry-chunk size
  warning remains (1.26 MB, 325 KB gzip). This change touches Vue and
  documentation. Installed WebView behavior was outside verification.
- A focused browser check verified Move up, Move down, Delete row, Undo,
  Hide inspector and reopening it from the ribbon against the real Python
  bridge. Row selection followed the moved row.
- Full browser suite: **89 passed, one opt-in performance test skipped**.
  Coverage includes rejected and valid inspector edits, undo, keyboard
  focus and restoration of inspector visibility after switching project tabs.
- Changed-source formatting, documentation checks across 36 Markdown files
  and `git diff --check` passed.


## Flatpak file access — 2026-11-23

**Linux review pending.** Complete the [installed Flatpak smoke test](../../packaging/flathub/README.md#linux-desktop-review) before resubmitting to Flathub.

- Windows Python suite ran 224 tests with 222 passing and two skipped. The
  portal regressions cover both mount paths, folder and file identity checks,
  sibling backups, WAL rejection and rollback of a failed workbook overwrite.
- The full Chromium integration run passed 90 tests with the opt-in performance
  test skipped. A separate targeted run passed the folder-picker cancellation
  test. The full run included the remembered-library reselection test.
- The production frontend, changed-file formatting, documentation checks,
  native Rust formatting, five Windows Rust tests and Windows Clippy passed.
  Vite retained its bundle-size warning. The rebuilt Windows sidecar saved a
  project and attached it as a read-only library in a smoke test.
- Locked Cargo feature resolution selected the portal backend on both Linux
  architectures. Manifest generation and offline Cargo source checks passed.
  The installed Linux Flatpak and its real file chooser, file-manager
  forwarding and Documents mount still require a desktop smoke test.

## 2026-11-23 — Project database picker extraction and Flatpak plan review

- Moved project database picker coordination from `App.vue` to
  `ProjectDatabasePickers.vue`. Separate schedule and resource add pickers and
  the shared rate refresh picker keep their existing lifetimes. The project
  view still submits commands with the captured selection and revision.
  `App.vue` decreased from 1,611 to 1,563 lines.
- Reviewed the `f1d55d3` Flatpak changes. The picker extraction uses attached
  IDs and the existing database manager handoff. The audit prioritizes
  schedule and resource editing dialogs for the next extraction and records
  the portal acceptance checks for affected file workflows. The roadmap now
  points to the pending installed review and reflects the locked Prettier
  tarball already present in the offline Node inputs.
- Changed-file formatting, strict frontend type checking and production build
  passed. Vite retained its existing large-chunk warning
  (about 1.26 MB, 325 KB gzip). The Python suite ran 224 tests with 222 passing
  and two skipped, including the portal persistence tests. Documentation
  checks across 36 Markdown files and `git diff --check` passed.
- A focused browser check against the real Python bridge verified that a
  stale import uses the original revision, surfaces the project view error,
  preserves the selected row and can hand off to the database manager.
- The full browser run with installed Chrome and standalone Vite finished with
  90 passing, one opt-in performance test skipped and one timeout waiting for
  the engine to connect in the landing-page test. A focused rerun passed that
  test, the folder-picker cancellation test and remembered-library reselection.
  The installed Linux chooser and file-manager forwarding remain pending.

## 2026-11-23 — Resource editing dialogs

- After `3ad4ecd`, moved the resource category and renumbering dialogs to
  `ResourceEditingDialogs.vue`, including destination selection and database
  prefix switches. The resource view still supplies its current selection and
  revision through the shared command. The prefix lookup uses the view's existing
  busy/error path. `ProjectViews.vue` decreased from 2,216 to 2,143 lines.
- A comparison of the Vue template trees matched the markup, labels, field
  bindings and form submission directives.
- Changed-source formatting, documentation checks across 36 Markdown files
  and `git diff --check` passed. The full Python suite ran 224 tests with 222
  passing and two skipped. Strict frontend type checking and the production
  build passed. Vite retained the existing large-chunk warning
  (about 1.26 MB, 326 KB gzip).
- Ran the full browser suite with installed Chrome and a test server on an
  alternate port while the native development session used the default port.
  It finished with 89 passing, one opt-in performance test skipped and two
  clipboard tests timing out when their second browser contexts loaded the
  hard-coded default port. Both passed on a focused rerun using a temporary
  copy of the test file with the two URLs pointed at the test server.
  Resource move and undo, prefix exclusions and database switches also passed
  on a focused rerun.

## 2026-11-23 — Schedule editing dialogs

- After `a8d4a1b`, moved schedule row colour, selected quantity updates and
  renumbering to `ScheduleEditingDialogs.vue`. The view still owns selection,
  revision, command errors, grid refresh and undo. The same rounding choices
  serve the quantity dialog and the Measurements ribbon.
  `ProjectViews.vue` decreased from 2,143 to 2,044 lines.
- Compared the three normalized Vue dialog templates against the previous
  markup. The labels, bindings and actions matched after the rounding option
  binding was renamed.
- `tools/check_quality.py --fix`, `tools/check_quality.py`, documentation
  checks across 36 Markdown files and `git diff --check` passed.
  The Python suite ran 224 tests with 222 passing and two skipped.
  `npm run build` passed strict type checking and the production build.
  Vite retained the large-chunk warning (1.26 MB, 326 KB gzip).
- The active development server held `esbuild.exe` open and blocked
  `npm ci` in the checkout. The lockfile install succeeded in a temporary
  directory, and the missing local dependencies were restored from it. The
  initial focused browser run on the existing server timed out at startup.
  After rebuilding its Vite dependency cache, three focused browser tests
  passed, covering the colour keyboard shortcut, colour apply/clear and
  undo/redo, renumbering and undo, and selected quantities with rounding.
- The full browser suite passed 91 tests and skipped the opt-in performance
  test. It used installed Chrome and a standalone Vite server in a temporary
  source copy. The Vite and Playwright settings and the two clipboard context URLs
  in that copy used the same alternate port. Installed WebView behavior
  was outside this verification.

## 2026-11-23 — Project deletion confirmation

- After `bfdc275`, moved deletion preview, confirmation and staged revision
  into `ProjectDeletionDialog.vue`. The view still supplies the selected IDs,
  routes actions, and handles commands, errors, grid refresh and undo.
  The normalized dialog template matched HEAD. `ProjectViews.vue` decreased
  from 2,044 to 1,962 lines.
- `tools/check_quality.py --fix`, `tools/check_quality.py`, documentation
  checks across 36 Markdown files and `git diff --check` passed.
  The Python suite ran 224 tests with 222 passing and two skipped.
  Strict frontend type checking and production build passed. Vite retained
  the large-chunk warning (1.26 MB, 326 KB gzip).
- The category and used-resource browser workflow passed, including cancel,
  deletion policies and undo. An additional scenario in a temporary test
  copy verified matching preview and write IDs and revision, inline rejection
  after a concurrent project edit, and measurement category deletion and undo.
  Its initial assertion expected different wording for the stale-edit error.
  The rerun passed after matching the existing message. No application code
  changed between those runs.
- The full browser suite passed 91 tests and skipped the opt-in performance
  test. It used installed Chrome and the temporary Vite source copy on the
  alternate port described above.

## 2026-11-23 — Item and category forms

- After `2b28581`, moved item creation, editing, duplication and category
  creation into `ProjectItemDialogs.vue`. The view retains action routing,
  selection, measurement templates, command execution, refresh and undo.
  The dialog still requests insertion defaults from Python.
  `ProjectViews.vue` decreased from 1,962 to 1,823 lines.
- Compared both Vue template trees before and after extraction. The markup,
  labels and bindings matched after substituting the new category bindings and
  submit handler.
- `tools/check_quality.py --fix`, `tools/check_quality.py`, documentation
  checks across 36 Markdown files and `git diff --check` passed. The Python suite
  ran 224 tests with 222 passing and two skipped. Strict frontend type checking
  and production build passed. Vite retained the large-chunk warning (1.26 MB,
  326 KB gzip).
- Five focused browser tests passed, covering schedule insertion shortcuts and
  subitem placement, resource editing, measurement categories, and editable
  category suggestions. A temporary scenario in the focused run also verified
  the proposed codes, submission and undo for schedule and resource duplication.
- The full browser suite passed 91 tests and skipped the opt-in performance
  test. It used installed Chrome and the same temporary Vite source copy and
  alternate port as the deletion confirmation checks.

## 2026-11-23 — Shared workbook export chooser

- After `205cbda`, moved the native save chooser and its replacement flag to
  `workbookExport.ts` for project and analysis exports. The project still uses
  its description wrapping preference and shared view command. Analysis keeps
  its draft export and workspace status handling. Python still publishes
  the workbooks and applies the portal replacement rules.
- `tools/check_quality.py --fix`, `tools/check_quality.py`, documentation
  checks across 36 Markdown files and `git diff --check` passed. The Python suite
  ran 224 tests with 222 passing and two skipped. All five focused portal tests
  passed, including preservation of the original workbook on export failure.
  Strict frontend type checking and production build passed. Vite retained
  the large-chunk warning (1.26 MB, 326 KB gzip).
- Three focused browser tests passed. A temporary test verified the project
  ribbon and analysis menu paths, native chooser filenames and filters,
  cancellation without an export request, and the replacement flag and workbook
  output for both commands. Existing tests verified project description
  wrapping and workbook export from the ribbon.
- The full browser suite passed 91 tests and skipped the opt-in performance
  test. It used installed Chrome on the alternate port in the temporary Vite
  source copy. The installed Flatpak chooser review remains pending.

## 2026-11-23 — Project workbook import dialogs

- After `c01f046`, moved the mapped schedule/resource import and the range
  imports for multiple analyses and measurement records to
  `ProjectImportDialogs.vue`. The view keeps ribbon routing, revision and
  selection state, the shared command and the mapped-import refresh. Import
  counts are still shown after refresh, and Python retains preview and write
  ownership. `ProjectViews.vue` decreased from 1,820 to 1,790 lines.
- `tools/check_quality.py --fix`, `tools/check_quality.py`, documentation
  checks across 36 Markdown files and `git diff --check` passed. The Python
  suite ran 224 tests with 222 passing and two skipped. Strict frontend type
  checking and production build passed. Vite retained the large-chunk warning
  (1.26 MB, 326 KB gzip).
- The three focused browser tests passed for mapped schedule import, multiple
  analysis import and measurement record import. A temporary resource-import
  scenario also passed, covering cancel and reopen, mapped preview, grid refresh,
  the status message and Undo.
- The full browser suite passed 91 tests and skipped the opt-in performance
  test. It used installed Chrome and a temporary source copy with a clean
  `npm ci` install. Vite, Playwright and the two clipboard context URLs used an
  alternate port because the checkout's default port was occupied. The first
  run stopped because the temporary copy lacked `LICENSE`, which is imported
  by About. The complete rerun included that file. Installed native chooser
  behavior remains outside browser verification.

## 2026-11-23 — Typed project grid contracts

- After `fb32288`, typed project table rows, paged responses, incremental
  updates and rate discrepancies against the Python responses. Measurement
  list and detail responses have separate types. The view keeps its existing
  selection, refresh and draft coordination.
- `DataTable` now carries each caller's row type through its callbacks and
  patch method. Project views, measurement records and database pickers use
  the typed bindings. Row grouping, highlight projection and traversal live
  in `projectGridRows.ts`. The touched Vue files were formatted with the
  pinned Prettier.
- `tools/check_quality.py --fix`, `tools/check_quality.py`,
  `tools/check_docs.py` and `git diff --check` passed. The Python suite ran
  224 tests with 222 passing and two skipped. The production build passed
  strict type checking and retained Vite's large-chunk warning
  (1.26 MB, 326 KB gzip).
- Six focused browser tests passed for keyboard editing, both database picker
  workflows, measurement categories, schedule rate discrepancies and type-ahead
  across pages.
- The full browser run in installed Chrome used a temporary Vite source copy
  and alternate port with a clean `npm ci` install. It ended with 90 passed,
  one skipped opt-in performance test and one failure. The final save-folder
  scenario reported `write after end` from the test bridge's Python stdin.
  The same test passed once in isolation and then three times with
  `--repeat-each 3`, with the application and test source unchanged.

## 2026-11-23 — Project grid coordination and file dialog

- After `96ffd34c`, moved page loads, search, type-ahead, incremental
  refresh and table restoration into `useProjectGrid.ts`.
  `ProjectViews.vue` decreased from 1,785 to 1,654 lines. The view retains
  command execution, focus and selection, and the grid uses the existing
  measurement draft and summary operations.
- Moved the file and recovery form into `ProjectFileDialog.vue`.
  `App.vue` decreased from 1,563 to 1,506 lines. The file workflow still
  owns the dialog state, guarded navigation, native open completion and
  folder grants. Compared the moved grid logic and dialog markup to the
  previous source, accounting for their new callback and event bindings.
- The same eight browser scenarios passed before and after the extractions.
  They cover landing, native-open routing, folder selection cancellation,
  live search, cross-page type-ahead, incremental refresh and record view
  memory. Playwright used its bundled headless Chromium and the local Vite
  server on the default port.
- A temporary browser scenario exercised Browse and Cancel in the extracted
  dialog, then reopened it and selected a checkpoint. It verified the
  recovery request used the chosen ID and Python restored a dirty workspace
  from the isolated recovery directory.
- `tools/check_quality.py --fix`, `tools/check_quality.py`,
  `tools/check_docs.py` and `git diff --check` passed. All 224 Python tests
  passed. Strict frontend type checking and the production build passed
  with the existing Vite large-chunk warning (1.26 MB, 326 KB gzip).
- The first full browser run ended with 90 passed, one skipped and one
  failure. The remembered-library test's path locator matched both the path
  label and the unavailable-file error. The same failure reproduced four
  times on the original revision. The test now matches the exact saved path
  text and still checks cancellation, replacement and saved preferences.
- With the locator corrected, the focused scenario passed four consecutive
  runs. The full browser rerun passed 91 tests and skipped the opt-in
  performance test. Browser checks exercise the Tauri chooser bridge with
  simulated chooser results. Installed Flatpak chooser behavior remains a
  separate native verification item.

## 2026-11-23 — Measurement properties dialog and Windows CI fixture

- [Code quality run 45185055551](https://github.com/manuvarkey/GEstimator/actions/runs/45185055551)
  stopped at Windows backend regression tests. The two failures in
  `test_portal_files.py` showed that resolved chooser paths were outside the
  simulated portal mount as spelled by the fixture. A Linux run with
  `TMPDIR` pointing to a symlink reproduced both failures. With the fixture
  resolving the temp directory before setting `XDG_RUNTIME_DIR`, all five
  portal tests passed through that alias. The production code and assertions
  are unchanged. Hosted Windows validation of the fix is pending.
- Moved the measurement properties form, its original-revision snapshot
  and the shared schedule-link picker into `MeasurementPropertiesDialog.vue`,
  replacing `useMeasurementProperties.ts`. `ProjectViews.vue` decreased from
  1,654 to 1,508 lines. The view retains the common command boundary and
  opens the same picker from the active record editor. Compared the template
  and staged form logic with the originals.
- Four focused browser scenarios passed before and after the extraction,
  covering measurement properties, schedule-link search, category edits,
  draft navigation and tab restoration. All 224 Python tests passed.
  Changed-source formatting, documentation checks, `git diff --check`
  and the production build passed. Vite retained its large-chunk warning
  (1.26 MB, 327 KB gzip).
- The Linux sidecar bundle, Rust formatting check, five Rust tests and
  Clippy with warnings denied passed. The requested hosted run stopped
  before its native steps.
- The full Linux browser suite used Node 22.23.5 and Playwright's bundled
  headless Chromium. It passed 91 tests and skipped the opt-in performance
  test. The production build also passed under Node 22.23.5.

## 2026-11-23 — Measurement record layout

- Moved the measurement draft header, description field, totals and page
  controls into `MeasurementRecordLayout.vue`, reducing `ProjectViews.vue`
  from 1,508 to 1,442 lines. The view supplies the link fields and record
  table. The record composable retains the description draft and uses the
  layout's textarea focus method. Draft and page actions use their existing
  handlers. The footer displays Python totals for all records.
- Six focused browser scenarios passed before and after the extraction
  under Node 22.23.5. They cover the shared link picker, caption focus and
  Escape, narrow heading layout, draft Apply and Discard, all-record totals,
  header order in both themes, and restoration when switching document tabs.
- A temporary browser scenario injected a rejected description edit and
  verified that the textarea regained focus with its text intact and that
  resubmitting saved the description.
- All 224 Python tests passed. Changed-source formatting, documentation
  checks, `git diff --check` and the production build passed. Vite retained
  its large-chunk warning (1.26 MB, 327 KB gzip).
- The full Linux browser suite passed 91 tests under Node 22.23.5 with
  Playwright's bundled headless Chromium. The opt-in performance test was
  skipped.

## 2026-11-23 — Measurement record ribbon

- After `3879a0ee`, moved the record editor's four ribbon groups into
  `MeasurementRecordRibbon.vue`. `ProjectViews.vue` decreased from 1,442
  to 1,351 lines. The groups still render as siblings in the shared host.
  Compared the group order, button markup and disabled predicates with the
  original. The view retains command routing, dialog state and keyboard
  actions.
- Five focused browser scenarios passed before extraction. The same
  scenarios passed afterward along with three additional scenarios covering
  clipboard actions, batch insertion and record movement.
- A temporary browser scenario verified the four group captions in order,
  fit at the 700 px workspace minimum, accessible import and insert actions,
  and copy availability after selecting a record.
- All 224 Python tests, changed-source formatting, documentation checks and
  `git diff --check` passed. The production build passed under Node 22.23.5
  with the existing Vite large-chunk warning (1.26 MB, 327 KB gzip).
- The full Linux browser suite passed 91 tests under Node 22.23.5 and
  skipped the opt-in performance test.
- [Hosted run 45197823245](https://github.com/manuvarkey/GEstimator/actions/runs/45197823245)
  on `3879a0ee` passed the Windows backend test step that had failed on the
  previous revision. Documentation and the frontend build passed too.
  Browser workflows were in progress at the time of this check.

## 2026-11-23 — Project list ribbon

- Moved the Schedule, Resources and Measurements list groups into
  `ProjectListRibbon.vue`. `ProjectViews.vue` decreased from 1,351 to
  1,025 lines and retains command and dialog routing, keyboard handlers,
  and the rounding selection used when returning from the record editor.
  Compared the template structure, labels, static attributes and all 33 click
  handlers against the original.
- Seven focused browser scenarios passed before and after extraction,
  covering clipboard transfers, resource usage, schedule colouring, the
  measurement record transition, toolbar geometry, rate and numbering
  actions, and analysis workbook import.
- A temporary browser scenario selected `Round to 10`, edited and applied
  measurement records, and verified that the selection persisted on return
  to the list and produced the rounded schedule quantity.
- All 224 Python tests passed. Changed-source formatting, documentation
  checks, `git diff --check` and the production build passed. Vite retained
  its large-chunk warning (1.27 MB, 328 KB gzip).
- The full Linux browser suite passed 91 tests with Node 24.21.0 and
  Playwright's bundled headless Chromium. The opt-in performance test was
  skipped. Ribbon layout checks passed from 1,600 down to 700 px and
  with enlarged system text.

## 2026-11-23 — Project editor shortcut recognition

- Extracted shortcut matching into `projectViewShortcuts.ts`, reducing
  `ProjectViews.vue` from 1,025 to 994 lines. Both keyboard entry points
  share the same matching rules. Event consumption and command, history,
  draft and dialog dispatch stay in the view.
- Compared the original and extracted handlers across 1,451,520 synthetic
  combinations of keys, modifiers, editing targets, guards and selections.
  Observed event consumption and action arguments matched.
- Eight focused browser scenarios passed before the extraction and in the
  full suite afterward. The full suite passed 91 tests and skipped the
  opt-in performance test. All 224 Python tests and the production build
  passed. Vite retained the large-chunk warning (1.27 MB, 328 KB gzip).

## 2026-11-23 — Analysis ribbon

- Moved the six Analysis ribbon groups and row insertion button definitions
  into `AnalysisRibbon.vue`, reducing `App.vue` from 1,506 to 1,308 lines.
  Compared group structure, availability rules, labels, row definitions and
  the 15 template click bindings with the originals.
- The production build passed with the existing large-chunk warning
  (1.27 MB, 328 KB gzip). The full Linux browser suite passed 91 tests and
  skipped the opt-in performance test, matching the baseline. Analysis
  resource, workbook, project navigation and narrow ribbon workflows passed.

## 2026-11-23 — Schedule and resource edit handlers

- Moved schedule and resource edit operations into `project_edits.py`,
  reducing `ProjectEditor`'s module from 1,523 to 1,271 lines. The dispatcher
  and its nine operation helpers reconstruct the original edit AST after
  normalizing the editor reference and imports. The service, editor
  revision and draft guards, and transaction entry points retain their roles.
- The same 82 focused project editor, parity, clipboard and MCP editing
  tests passed before and after extraction. All 224 Python tests passed.
- Rebuilt the Linux Python sidecar and ran it outside the checkout against
  a disposable project. Resource edits updated dependent rates, undo and
  redo restored their expected values, category creation succeeded, and
  save copy and workbook export completed. The source bytes were preserved
  and the sidecar shut down cleanly.
- The full Linux browser suite passed 91 tests and skipped the opt-in
  performance test. Changed-source formatting, documentation checks and
  `git diff --check` passed.

## 2026-11-23 — Analysis draft edits, project table reads and Analysis explorer

- Extracted `analysis_edits.py` and `project_tables.py`. The analysis handler
  AST reconstructs the original edit method after normalizing the receiver
  and import locations. Service and editor revision, guard, preview and
  history boundaries retain their existing roles.
- The initial focused rerun caught a missing ranked-list input in type-ahead.
  After correction, the same 133 focused backend tests passed before and
  after. Compared 43 byte-identical JSON responses across all three bundled
  databases, including search, filter, paging, reveal, type-ahead, and five
  incremental row responses. All 224 Python tests passed.
- Moved the Analysis explorer to `AnalysisExplorer.vue`. Six browser
  scenarios passed before extraction and again in the full suite, covering
  search, focus, guarded navigation, and refreshed schedule results.
  The build passed and the full suite passed 91 tests with the opt-in
  performance test skipped.

## 2026-11-23 — Shared stylesheet consolidation and workbook writers

- Consolidated 17 repeated ribbon, table and dialog selectors and removed
  the unused compact ribbon rules. The 24 before/after browser screenshots
  were byte-identical across dark/light themes at 1,600 and 700 px. They
  cover four ribbons, the analysis table and the custom resource dialog.
- Moved six writers into `workbook_export.py`. The writer bodies match the
  original ASTs after accounting for the database receiver and imports.
  The remaining schedule engine code matched after normalizing import order
  and formatter-only docstring whitespace.
- Exported and reopened eight workbooks before and after, with the entire
  DSR2025HORTI catalog, sample analyses from DSR2023 and DSREM2025, and a
  project with linked measurements and multiline descriptions. Both
  description wrapping modes produced identical workbook package parts
  after removing document timestamps. Progress messages and source bytes
  also matched.
- All 224 Python tests passed. The rebuilt Linux sidecar ran from a
  disposable directory and passed table search, analysis edit and undo,
  linked-measurement workbook export and shutdown. The packaged workbook
  matched the source baseline. The production build passed with the
  existing Vite large-chunk warning (1.27 MB, 329 KB gzip).
- The first full browser run passed 90 tests, skipped the performance test
  and failed the schedule keyboard selection scenario. The scenario pressed
  Home as soon as the table mounted. A temporary response gate reproduced
  ignored input before the first rows arrived and verified selection once
  the grid was ready. The scenario now waits for the fixture row and the
  grid's idle state before testing the same keyboard sequence.

## 2026-11-23 — On-demand help and settings

- Moved the in-app manual and About, Program Settings and Project Settings
  into three local split chunks. Help remains mounted after its first open
  so close and focus behavior can complete as before.
- Seven fresh headless Chromium contexts per build ran against the production
  preview with the Python bridge. JavaScript fetched before the window
  reveal decreased from 328,581 to 312,118 compressed bytes (5.0%).
  Observed median reveal time was 168.8 ms before and 160.7 ms after. These
  development previews do not establish installed WebView timings.
- The production preview opened all four dialogs with external origins
  blocked. The help chunk loaded on first use and was reused for About.
  The build passed with the existing Vite warning at 1.22 MB (312 KB gzip).
- The final full browser run, with the schedule keyboard readiness
  correction and the split chunks, passed 91 tests and skipped the
  opt-in performance scenario. Formatting, documentation checks and
  `git diff --check` passed.

## 2026-11-23 — Schedule database lifecycle and migration

- Extracted file and in-memory database creation, binding, closing and
  version validation into `database_lifecycle.py`. The schedule database
  retains its existing entry points. The validation path closes all
  connections and commits the version-one colour column with its version
  marker in one transaction.
- The ten focused migration, persistence, round-trip and recovery tests
  passed before the extraction. Afterward, those tests and two new lifecycle
  tests passed. A trigger that rejects the marker update proves that the
  colour column rolls back and the migration can be retried.
- All 226 Python tests passed. Eight workbook exports again matched the
  pre-refactor package contents and progress signatures. The rebuilt Linux
  sidecar migrated and attached a version-one project outside the checkout,
  rejected a failed migration while retaining the active project, and
  completed Save Copy, reopen and workbook export. The original files
  matched byte for byte, the new project passed SQLite integrity and foreign
  key checks, and its workbook matched the baseline. The production build
  passed with the existing 1.22 MB entry chunk warning (312 KB gzip).
- The final full Linux browser suite passed 91 tests and skipped its opt-in
  profile by default. The separate `GESTIMATOR_PERF=1` large-project profile
  passed against a disposable copy of DSR2021_12GST. Ruff, Prettier,
  documentation checks and `git diff --check` passed.

## 2026-11-23 — Selection-aware insertion and table editing

- Compared category and item placement with the original GTK views.
  Schedule and Resources now place a new category after the selected
  category block. Measurement add and paste use the same row anchor,
  and new headings preserve the boundaries of existing groups. The existing
  ProjectViews command boundary continues to pass selection and restore it
  after the authoritative refresh. The insertion rules remain in Python.
- Light is the default for new preferences. Enter keeps focus on the
  committed cell unless the user enables vertical editing in Program
  Settings. The Schedule renders a full page of rows to avoid gaps from
  estimated heights during rapid scrolling.
- `python -m unittest discover -s tests` passed 229 tests. The bundled
  DSR 2023 carriage item 1.1.18 retained its stored multiplier and
  calculated rate through clipboard transfer. Undo removed the transferred
  item. Formatting, documentation and diff checks passed. The production
  build passed with the existing Vite large-chunk warning.
- The full Chromium run passed 91 workflows and skipped the opt-in
  performance profile. The new insertion test initially expected the
  fixture's existing empty category at the end. After correcting that
  expectation to match the fixture's top insertion, the targeted test
  passed across all three views. The fast-scroll test covered wide and
  narrow layouts, jumps between both ends and row-by-row keyboard
  navigation. The separate large-project performance profile also passed.
  Browser verification used the Python bridge. Installed WebView
  scrolling and native clipboard behavior remain unverified.

## 2026-11-23 — Keyboard focus after row paste

- A successful row paste replaced the focused cell during table refresh,
  leaving subsequent arrow keys outside the grid. The shared navigation
  controller now moves focus from that cell to the grid before replacement.
  The existing refresh logic restores the cell coordinates and selection.
- Focused Chromium coverage passed for Schedule, Resources, Analysis,
  Measurements and measurement records. The new assertions reproduced the
  focus loss in the first four views before the fix. The browser tests use the
  Python bridge and simulate native clipboard delivery for project grids.
- The Python suite passed 229 tests. Formatting, documentation and diff checks
  passed. The production build passed with the existing Vite chunk-size warning.
- The full Chromium suite passed 95 tests and skipped the opt-in performance
  profile. Native clipboard behavior in the installed WebView remains
  unverified.

## 2026-11-23 — Advisory CI formatting and blocking correctness validation

- Fixed I001 import formatting violation in `estimator/undo.py` where an
  unnecessary blank line existed between `import contextlib` and
  `from collections import deque`.
- Separated CI checks in `.github/workflows/quality.yml` into two independent
  jobs: an advisory `formatting` job running on `ubuntu-latest` and a blocking
  `app` job running on `windows-latest`.
- Extended `tools/check_quality.py` with `--mode {all,formatting,correctness}`
  and `--advisory` flags. In correctness mode, high-confidence syntax and
  undefined-name checks (`E9,F63,F7,F82`) are enforced on changed Python files
  without running cosmetic formatting checks or modifying source files. In
  advisory mode, formatting violations print diagnostics, emit GitHub Actions
  workflow warning annotations and a step summary, and exit 0 without failing CI.
  Strict local runs without `--advisory` continue to return nonzero on formatting
  violations. Handled invalid base references clearly with `SystemExit`.
- Removed blocking `cargo fmt` check from the `app` job's native Rust step so
  rustfmt differences do not fail functional application validation. Rust
  formatting is checked in the advisory formatting job when Rust files change.
- Added comprehensive unit tests in `tests/test_check_quality.py` covering
  correctness linting, strict formatting failures, advisory formatting summaries,
  invalid base references, argument validation, and `--fix` auto-formatting.
- All 238 Python tests passed (229 regression tests + 9 quality check tests).
  Documentation link/anchor check passed (`tools/check_docs.py`).
  Local quality checks (`tools/check_quality.py --fix` and `tools/check_quality.py`) passed.

## 2026-11-24 — Document identity, project workflow extraction and Windows browser checks

- The [hosted run](https://github.com/manuvarkey/GEstimator/actions/runs/45245676671)
  passed formatting, backend and native jobs. Browser logs and screenshots
  showed three failures. The ribbon caption was visible on two lines, but the
  font's scroll box exceeded the test's tolerance. The measurement test text
  fit in five lines at the initial width on Windows. The tree marker moved
  1.328125 px between display and editing. The tests now count the ribbon's
  laid-out lines and use a measurement title that exceeds five lines. The
  editor aligns the same tree marker to its display position and retains the
  existing one-pixel geometry check.
- Browser regressions cover reselecting the active project from the dialog,
  reopening the last closed project from an OS request, and opening the
  current target of a moved directory alias. The alias fixture uses a junction
  on Windows and a directory symlink on POSIX. A SQLite trigger exercises
  failed resource category creation, resource insert and update rejection,
  and unchanged undo history.
- Extracted project file and report handlers, the schedule discrepancy panel,
  the shortcut reference and its styles, and the measurement selection
  operation. The file browser spec uses the same Python-backed harness as
  the editor workflows. The extracted bodies of seven file commands and
  three reports match the original Python syntax trees after accounting for
  imports, receivers and service-owned guards. The browser spec split kept
  every existing scenario and added two.
- `.venv/bin/python -m unittest discover -s tests` passed all 240 tests.
  `npm run --prefix modern test:e2e` passed 97 Chromium tests with the opt-in
  performance scenario skipped in that run. The separate large-project
  scenario passed with `GESTIMATOR_PERF=1`. A Linux system-font
  fallback run passed all three affected scenarios. A seven-scenario rerun
  with `CI=true` passed the affected browser, project-open, resource-edit and
  rate discrepancy checks on Linux. The subsequent full Linux run with
  `CI=true` also passed 97 scenarios and skipped the opt-in profile. The production build
  passed with the existing 1.22 MB entry chunk warning (313 kB gzip).
- DSR 2023 and DSR E&M 2025 rate discrepancies, resource usage and dependent
  analyses matched the pre-change baseline before and after Save Copy and
  reopen. Both original project files retained their hashes. The rebuilt
  frozen Linux sidecar ran outside the checkout and passed project open,
  reports, save, reopen and close. Rust formatting, locked offline tests
  (five tests), Clippy, changed-file quality checks, broad Python correctness,
  documentation links and diff checks passed. A hosted run of the revised
  code and installed Windows UI checks remain separate verification.

## 2026-11-24 — Database picker keyboard insertion, MCP measurements and lighting CU

- Schedule and Resources now import all selected items when Enter is pressed
  in the picker results grid. The regression first reproduced the Schedule
  dialog staying open with multiple selected items. The focused Chromium run
  then passed both pickers, the unmodified Ctrl+Enter path, and two existing
  double-click tests.
- MCP instructions and estimation skills now show how to place sheets under
  measurement categories and link multiple outputs from a single sheet. The
  HTTP regression checks two category blocks, both multi-output templates,
  a skipped link slot, undo/redo and the resulting schedule quantities. The
  server instruction text was shortened after the first run exceeded the
  existing discovery word budget. All 241 Python tests passed on the final
  run. An AST comparison confirmed that formatting the changed server file
  preserved its executable code outside the instructions.
- The lighting reference contains only the 70% ceiling, 50% wall and 20%
  effective floor-cavity reflectance series. All 66 values match the supplied
  exports after conversion to factors. Recomputing the office example gives
  about 622 lux. `npm run --prefix modern bundle:backend` passed. The frozen
  Linux sidecar served the reference through `resources/read` and
  `describe_source` outside the checkout, then shut down cleanly.
- Changed-file quality checks with and without `--fix`, documentation links
  and `git diff --check` passed. `npm run --prefix modern build` passed with
  the existing Vite warning for the 1.22 MB entry chunk (313 kB gzip).
  `npm run --prefix modern test:e2e` passed 100 Chromium scenarios and
  skipped the opt-in large-project performance profile.

## 2026-11-24 — Start page text rendering and database picker focus

- Mounted the current `ProjectLanding` component with the application styles
  in a native GTK 3/WebKitGTK 2.52.6 window through the X11 backend, using
  Iosevka 11 pt and the light theme. One recent project fit in the 620 px scroll
  area. Ten projects increased its scroll height to 867 px. The intro text then
  appeared heavier in the native display capture even though its computed
  weight stayed at 400 and its bounds stayed fixed. Setting
  `-webkit-font-smoothing: antialiased`
  on that same overflowing region restored the earlier appearance. Returning
  to `auto` reproduced the heavier crop pixel for pixel. This matches the
  [earlier database dialog rasterization issue](#native-scroll-layer-font-smoothing--2026-11-18).
  The Start page work was scoped to diagnosis.
- The picker focused its search field when opened with Ctrl+L. Arrow keys
  forwarded row selection without moving focus, leaving Enter routed to the
  search form. The updated picker hands focus to the results grid after a
  successful arrow selection. The regression opens each picker with Ctrl+L,
  verifies Enter still searches from the input, then uses Down, Shift+End
  and Enter to import the range. It also covers schedule Ctrl+Enter. The
  existing project-table search keeps its prior arrow-key behavior.
- Changed-file quality checks, documentation links and the diff check passed.
  All 241 Python tests and 100 Chromium scenarios passed. The opt-in
  performance profile was skipped. The production build passed with the
  existing Vite entry-chunk size warning.

## 2026-11-24 — Measurement schedule picker and installed Flatpak review

- The Chromium regression reproduced Down leaving focus in the measurement
  link search field. The updated picker keeps the results scrollable between
  the search and paging controls. The browser test scrolls and links an
  off-screen item in the record entry view, then uses Down, End, Up and Enter
  to stage a different link in Properties. In the installed Wayland app,
  scrolling the list moved from L00 to L09 and tapping the visible L14
  successfully changed and applied the measurement link.
- The offline x86_64 Flatpak build completed against GNOME 51. The first
  bundle failed installation on Flatpak 1.16.6 with `Invalid Exec argument @@`.
  Removed the manual forwarding markers from the build. The rebuilt bundle
  installed, and Flatpak generated `--file-forwarding` and the markers in the
  exported desktop entry. The installed package used its declared permissions
  without a filesystem override.
- Native review on xdg-desktop-portal 1.21.1 and its GNOME 50 backend passed
  chooser open, forwarding from the exported desktop launcher to a running
  instance, external library attachment and reattachment after restart, and
  workbook export both to a new file and after confirming replacement. Both
  workbooks reopened with all five expected sheets. The packaged Python
  sidecar created a project, listed eight measurement templates and three
  bundled databases, and shut down cleanly.
- **Release blocker.** In-place save rejected the correct folder after a
  chooser open. A direct test on the granted Documents mount showed
  `fcntl.flock` returning `ENOSYS`, which the UI presented as another window
  saving. The original test project remained intact and no backup was
  published. POSIX `lockf` succeeded but did not block a second sandbox in a
  separate-process probe, so it did not establish a safe replacement. Save
  Copy produced a valid new project after choosing a host folder manually.
  Its initial chooser displayed a warning for the forwarded project's
  sandbox-only `/run/flatpak/doc` starting path. See the
  [follow-up fix](#2026-11-24--flatpak-portal-save-and-packaging).
- All 241 Python tests and 101 Chromium scenarios passed. The opt-in
  performance profile was skipped. The production build passed with the
  existing Vite chunk-size warning. Changed-file quality, documentation links,
  desktop-entry and AppStream metadata validation, and diff checks passed.

## 2026-11-24 — Measurement link picker focus, clipping and scroll

- A controlled lookup in Chromium reproduced Down being dropped after the
  pointer opened the picker and before the results arrived. Native WebKitGTK
  2.52.6 confirmed that the search field had focus throughout the delay.
  The handler returned while loading. Mouse and keyboard activate the same
  picker command, so the result-reply timing explains why the failure depends
  on when the arrow is pressed. The earlier Schedule picker forwarded arrow
  selection without transferring browser focus from its search field.
- In the native probe, reopening with a lookup pending left the old 45
  results scrollable. Scrolling to 300 px and releasing the reply returned
  the list to zero. The picker now clears and resets the list when loading
  starts. The same probe found zero stale rows during reload and no delayed
  reset. Once loaded, successive scroll positions advanced to 200, 400 and
  600 px.
- Results now have 5 px of clearance for the current focus outline. The native
  probe verified the inset and replay of an early Down when the search field
  stayed focused. The Chromium regression checks outline clearance, wheel
  scrolling with a focused result, loading after reopening, and opening the
  nested picker by keyboard.
- An early focused run recorded one Resources picker autofocus miss before
  interaction. Eight targeted reruns and the full Chromium suite passed.
  The cause of the isolated miss remains unconfirmed.
- All 241 Python tests and 101 Chromium scenarios passed. The opt-in
  performance profile was skipped. The production build passed with the
  existing Vite chunk-size warning. Changed-file quality, documentation and
  diff checks passed.

## 2026-11-24 — Measurement picker focus outline and live search

- Mounted the measurement picker and its application styles in WebKitGTK
  2.52.6. Native GTK pointer and key events drove the same component through
  pointer opening, Tab into results and keyboard opening with Enter. After
  pointer opening, Down moved DOM focus through L0, L1 and L2. WebKit kept
  `:focus-visible` false and the computed outline style stayed `none`. Tab
  into the list and Enter on the launcher produced a visible outline during
  the same arrow navigation. The picker handles arrows in Vue and focuses
  ordinary result buttons inside a PrimeVue focus trap.
- The result style now draws the existing outline from actual button focus.
  The same GTK probe confirmed a solid 2 px outline on intermediate and
  boundary results after pointer opening, even with `:focus-visible` false.
  Tab entry and keyboard opening also retained the outline.
- The picker now uses the existing debounced Search as you type helper.
  The new Chromium regression reproduced the missing live request before the
  change. It passed after the change, covering the setting off with Enter to
  submit, switching the setting on, typing again during a held request and
  retaining search focus after the most recent query loads.
- All 241 Python tests and 102 Chromium scenarios passed. The opt-in
  performance profile was skipped. The production build passed with the
  existing Vite chunk-size warning. Changed-file quality, documentation and
  diff checks passed.

## 2026-11-24 — Analysis Explorer search and project grid focus

- The focused baseline reproduced six failures. The Explorer omitted live
  search, Schedule and Resources stepped the selection with search still
  focused, and all three keyboard import paths restored the opener's focus
  instead of focusing the destination grid.
- Both Explorer tabs now use the workspace's shared debounced search.
  Chromium covers manual search with the setting off, filtering both tabs
  with it on, arrow focus, and Enter to open an analysis or insert a resource.
  The Explorer and measurement picker use the same result-button navigation.
- Schedule and Resources pass browser focus to the grid after an arrow
  selection from search. Successful library imports schedule grid focus after
  the modal closes. Chromium checks range selection after the search handoff,
  Enter import in both views and Ctrl+Enter in Schedule, starting each import
  with focus on the ribbon.
- A WebKitGTK 2.52.6 component probe used native GTK pointer and arrow events.
  Both Explorer lists drew a solid 2 px outline on the focused result even
  with `:focus-visible` false. The first Down from project search focused
  and outlined the grid, and the second focused and outlined the next cell.
- The first full suite passed 104 scenarios and exposed focus returning to
  the Properties dialog before Enter in the nested measurement picker.
  Extending the parent enter transition reproduced the issue in isolation.
  PrimeVue's end-of-transition autofocus now encounters an inert parent
  while the picker is open. The picker waits for the parent to become
  interactive before restoring focus to its opener, and the focus tracker
  retains the covered parent's focus record. The delayed-transition regression
  passed. The WebKitGTK probe also kept the second result focused across
  the animation and restored the Properties search button after Enter.
- A held Explorer response also reproduced a stale result when search text
  reverted to the previously displayed query. Recording the query at request
  start lets the shared debounce helper retry after the request completes.
  The focused regression passed.
- The final run passed all 241 Python tests and 105 Chromium scenarios. The
  opt-in performance scenario was skipped. Type checking and the production
  build passed with the existing Vite chunk-size warning. Changed-file quality,
  documentation and diff checks passed.

## 2026-11-24 — Insertion focus and initial Analysis Explorer results

- An isolated checkout of the prior commit reproduced missing grid focus after
  project category insertion in Schedule, Resources and Measurements and after
  adding an Analysis resource group. It also reproduced the empty Schedule
  Explorer after creating a project and adding its first schedule item.
- Existing command handlers continue to refresh data and reconcile selection.
  Successful insertions now queue focus after refresh and modal close through
  one helper shared by Analysis and the project views. The project view keeps
  its existing grid and command coordination and delegates focus timing and
  cancellation to the helper.
- Chromium covers item and category forms in the three project lists, schedule
  subitems, direct and batched measurement records, Analysis ribbon insertion
  and resources added from the Explorer or database picker. Existing tests
  also assert focus after custom resources and templates, workbook imports and
  keyboard database insertion into the project lists.
- The Explorer reloads the last submitted Schedule query when it becomes
  visible. An early full run showed that using the general command busy state
  during that load prevented Enter from submitting a search in a larger
  project. The automatic load now runs in the background and older responses
  are discarded if a newer query or project reset supersedes them. The real
  project flow and the held-response regression passed on the final code.
- A WebKitGTK 2.52.6 window running the development frontend and real Python
  backend verified Schedule item creation, the destination grid's focus and
  outline, Down navigation, the populated first Analysis visit and the
  Analysis grid's focus and outline after adding a resource group.
- The final Chromium run passed 111 scenarios and skipped the opt-in
  performance scenario. All 241 Python tests passed. Type checking and the
  production build passed with the existing Vite chunk-size warning.
  Changed-file quality, documentation and diff checks passed.

## 2026-11-24 — Analysis cell focus after Enter

- The keyboard regression reproduced focus loss after changing a resource
  quantity and pressing Enter. The rate updated and the expected cell retained
  its visual focus marker. Browser tracing showed that keyboard navigation
  focused the refreshed cell, then the queued Analysis layout redraw detached
  it and sent browser focus to the document body.
- The layout pass now restores the cell's focus if the redraw displaced it.
  The cross-editor keyboard regression commits changed values with both
  Analysis Enter settings and checks the default focus after the layout frame.
  It also retains coverage for Tab, Escape and other grids.
- A WebKitGTK 2.52.6 window using the development frontend and real Python
  backend verified that native Enter saved a changed rounding value, retained
  focus through layout and reopened the same cell on the next Enter.
- All 241 Python tests and 111 Chromium scenarios passed. The opt-in
  performance scenario was skipped. Type checking, the production build,
  changed-file quality and documentation checks passed. Vite retained its
  existing chunk-size warning.

## 2026-11-24 — Flatpak portal save and packaging

- Reproduced `flock` returning `ENOSYS` on a real Documents portal folder
  grant. Flatpak saves now coordinate through a lock in the shared app runtime
  directory. Different grants for the same host path share the lock. Save
  Copy gives the host chooser a suggested filename without a sandbox-only
  starting directory. The local build excludes its generated manifest and
  bundle from the source copy.
- Built and installed the x86_64 working-tree bundle with Flatpak 1.16.6,
  flatpak-builder 1.4.8 and GNOME 51. With the declared permissions and no
  filesystem overrides, the desktop opened a project through a real file
  grant. The packaged sidecar rejected a save while another sandbox held the
  lock through a different grant, then saved twice after release. Both
  numbered sibling backups matched the preceding versions byte for byte,
  SQLite integrity passed and the original file grant reopened the updated
  project. Flatpak generated file-forwarding arguments in the exported
  launcher. Authenticated host HTTP reached the opt-in MCP listener, and
  shutdown released the port.
- [Flathub PR #12](https://github.com/flathub/com.kavilgroup.gestimator/pull/12)
  built both architectures for its submitted manifest. Its permission review
  rejected the home-directory grant. The locally tested manifest uses the
  FileChooser portal and retains network sharing for the optional loopback
  MCP listener. The published listing still shows 2.7.0. The fixed candidate
  needs a new release tag and a fresh Flathub build and permission review.
- All 243 Python tests and 111 Chromium scenarios passed. The browser
  regression checked the suggested Save Copy name and folder cancellation.
  The opt-in performance scenario was skipped. Type checking, the production
  build, changed-file quality, documentation, desktop entry and AppStream
  checks passed. Vite retained its existing chunk-size warning.

## 2026-11-24 — Title bar Save project

- The title bar button now runs the same Save action as Ctrl+S. Save project
  copy remains available through the application menu and Ctrl+Shift+S.
- Chromium exercised the title bar against the real Python backend. The
  first save set the new project's source, in-place save kept the previous
  file as a backup, and the simulated Flatpak folder prompt preserved edits
  on cancellation before a subsequent save succeeded.
- All 243 Python tests and 111 Chromium scenarios passed. The opt-in
  performance scenario was skipped. The production build retained the
  existing Vite chunk-size warning. Changed-file quality, documentation and
  diff checks passed. The rebuilt x86_64 Flatpak installed and its packaged
  backend passed project creation, catalog and template discovery, and shutdown.

## 2026-11-24 — Flatpak clipboard, save and grid text

- Previously the grid's keyboard paste could use the WebKit paste event
  while the ribbon read through a separate native clipboard. Project row
  copy and paste now use GTK on Linux. Ribbon and keyboard paste share the
  grid's row and cell handling. The installed x86_64 Flatpak on an isolated
  X11 display pasted a Schedule row after keyboard Copy and a Resources row
  after ribbon Copy. The paste used the opposite entry point in each case.
  An independent GTK client also read the Resources payload.
- Read-only portal grants still ask for a folder. On the installed package
  without a filesystem override, a writable file grant saved twice without
  a folder, produced numbered app-data backups matching the prior versions,
  and reopened successfully. Save Copy rejected an unconfirmed overwrite and
  replaced the selected file after confirmation, preserving the old contents.
  Both saved files passed SQLite integrity checks.
- In WebKitGTK 2.52.6, captured the same scrolling Schedule cell editor
  with antialiasing, with automatic smoothing, and with antialiasing restored.
  The computed weight stayed 400. Automatic smoothing changed the displayed
  glyphs and introduced more color fringing. The two antialiased editor crops
  were identical. Chromium also checked font weight and smoothing while the
  grid overflowed.
- All 246 Python tests, 5 Rust tests and 111 Chromium scenarios passed. The
  opt-in performance scenario was skipped. Type checking, the production
  build, Rust formatting, Clippy, changed-file quality, documentation and
  diff checks passed. Vite retained its existing chunk-size warning.

## 2026-11-24 — Shared category placement

- Schedule and Resources use the same placement for Add Category and category
  paste. The new groups go after the last selected group in project order,
  or first with no selection. Category paste creates independent groups in
  source order and routes copied items to them. Both operations use a copy
  suffix when the requested name is already in use. Measurements already
  uses group boundaries and allows repeated heading names.
- Focused backend checks covered duplicate names, empty and populated copies,
  selected item and no-selection placement, schedule parent-child links,
  rollback and undo. Browser regressions copied populated Schedule and
  Resources categories and verified their position and contents.
- All 247 Python tests and 113 Chromium scenarios passed. The opt-in
  performance scenario was skipped. Type checking, the production build,
  changed-file quality, documentation and diff checks passed. Vite retained
  its existing chunk-size warning.

## Schedule wrapping and MCP estimating feedback (2026-11-24)

- Reproduced the Schedule issue with the supplied `6.eproj` in the revision 6
  folder. In Chromium, the demolition description cell initially measured
  309 px. Returning from another view reduced it to 289 px, with the first and
  last lines extending beyond the cell. Tabulator sized the attached child
  before restoring the tree indent. Remeasuring after that layout step retained
  309 px across Analysis, Resources and Measurements. A Chromium regression uses
  a generated estimate. It fails against the prior checkout with a 19 px loss
  and passes with the sizing fix.
  A separate WebKitGTK 2.52.6 harness used the real Python backend and the
  supplied project on an isolated X11 display. The cell stayed at 316 px
  with 5 px above and 6 px below the text in both themes across the three
  view changes. The X11 harness used software rendering after an EGL warning.
- **Revision 4 (lighting).** One heading held a multi-output sheet with four
  room/area records. The project retained 19 library-coded resources. The
  transcript shows an insertion-reference retry after the agent used
  `$ref:h_lighting`. MCP now accepts both `$name` and `$ref:name`.
- **Revision 5 (IFC).** In the saved flat list, 16 civil sheets precede the first
  heading. Eleven electrical sheets sit below the electrical heading, and the
  final civil heading is empty. The schedule has 11 work categories plus
  SUB ANALYSIS. Some civil records have element breakdowns, but flooring and
  several electrical counts are single aggregate rows. The supplied IFC has
  Ground Floor and Terrace storeys and spatial containment relationships, with
  no IFCSPACE or IFCELEMENTQUANTITY entities. The takeoff can retain storey and
  element evidence. A room breakdown requires an identifiable plan or a stated
  assumption. MCP now appends sheets to an explicit heading and reports each
  sheet's category in paged reads. The skills guide the agent toward separate
  records at the finest location the source supports.
- **Revision 6 (demolition).** The saved analysis uses 11 custom resources. The
  transcript shows that Antigravity displayed success summaries without their
  data, then used shell-driven requests and source inspection. The project does
  split the measured 2,000 m² by floor. Five in-process previews of 11 edits to
  the saved analysis took roughly 8 ms at the median. Ten equivalent requests
  over authenticated loopback HTTP had a median round trip of 8.70 ms. A first DSR2023 schedule
  search took about 0.8–0.95 s, with subsequent searches around 5–6 ms. The
  transcript has no server-side timings for the original session, so the
  end-to-end time cannot be apportioned. Successful tool text now contains the
  data, and the shared rate skill guides agents through relevant libraries and
  rate reuse. The HTTP regression finds bundled civil demolition items, imports
  one, adapts a copy and reuses a bundled excavator rate.
- Search evaluation over 60 existing bundled-database queries retained recall
  at five for both sources. With the dictionary active, mean reciprocal rank
  at five rose from 0.6144 to 0.6161 for DSR2023 and from 0.7500 to 0.7667
  for DSREM2025. Searching `demolishing rcc` now returns dotted R.C.C.
  items 15.3 and 15.58 first and second. Analysis preview outputs matched for
  11-edit and 100-edit runs. No financial engine calculation changed.
- Verification passed for all 248 Python tests and 115 Chromium scenarios.
  The opt-in browser performance profile was skipped. Type checking and the
  production build passed with the existing Vite chunk-size warning. The
  changed-file quality, documentation and diff checks passed. The read/write
  tool discovery response remains within 16 KiB at 16,380 bytes.
  The Antigravity sessions were reviewed from their saved transcripts. The
  revised transport was tested over HTTP without rerunning that client.

## Folder-based estimation skill libraries (2026-11-24)

- Generic, IN and Shared are folder-based packages with versioned
  `library.json` manifests. Program Settings uses discovered library IDs.
  The MCP ribbon opens a persistent per-user folder and refreshes the catalog.
  The settings dialog displays the active library and scan diagnostics.
- The backend publishes the selected library and Shared as one read-only
  snapshot. Library-qualified URIs distinguish same-named skills. Refresh
  applies to new HTTP and tool requests on a running listener. A missing
  selection serves Generic until the requested library returns or the user
  saves another one.
- All 248 Python tests passed. Skill tests covered manifest validation,
  duplicate and reserved IDs, symlink and traversal rejection, references,
  dynamic discovery and removal, fallback and restoration, and matching
  results through MCP tools and resource calls. The focused browser workflow
  covered opening the user directory through the desktop bridge, selecting IN,
  refreshing a user library, reporting a malformed manifest, restoring the
  preference after reload, and falling back to Generic after removing it.
- The production build and changed-file quality checks passed. Vite retained
  the existing large-chunk warning. Documentation and diff checks passed.
  A generated copy of the HTML manual included the new user-library workflow.
- The rebuilt Linux sidecar ran outside the source tree with isolated user
  data. It served bundled manifests and a qualified IN reference. The
  packaged workflow discovered a user library from disk, switched while
  the listener was running, and served independently qualified user and
  shared copies of the same skill ID before clean shutdown.
- The full Chromium run finished with 114 passes, one opt-in performance skip
  and one timeout in the existing Schedule category-insertion keyboard-focus
  scenario. After isolating the temporary user skill directory to the new
  workflow, that focus scenario passed five consecutive targeted reruns.
  The final focused run also passed the user-library workflow and ribbon
  layout checks from 700 to 1600 px and with enlarged text.

## 2026-11-24 — GEstimator 3.1.0 release preparation

- The candidate started at `e50f6324`, 12 commits ahead of `origin/master`
  (`541eb771`). The [hosted quality run for master](https://github.com/manuvarkey/GEstimator/actions/runs/45255556322)
  passed. GitHub Actions listed no run for the candidate source branch.
  GitHub Releases still listed 3.0.1 as latest, and the upstream refs had no
  3.1.0 tag. The x86_64 store queries showed Snap 3.0.1 on stable and edge
  and Flathub 2.7.0 on stable.
- Version metadata agrees across npm, Tauri, Cargo, Snap and AppStream.
  AppStream and desktop entry validation passed. The AppStream date uses the
  preparation date and needs confirmation before tagging. Snapcraft expanded
  the package configuration and resolved the 3.1.0 Debian input path.
- Changed-file checks passed with `tools/check_quality.py --fix` and
  `tools/check_quality.py`. The documentation checker passed on a clean export
  of the candidate files. The in-place check also scanned ignored Flatpak
  build output and reported links in the copied source and vendored packages.
  The branch correctness check against `origin/master` passed.
- Full Python suite passed 248 tests outside the restricted sandbox. The
  production frontend build passed with the existing large-chunk warning.
  Chromium passed 115 browser tests with one opt-in performance case skipped.
  Rust formatting, five unit tests and Clippy passed on Linux x86_64.
- Both screenshot scenarios passed. The prepared GitHub Pages site passed
  Chromium checks for navigation, manual anchors, images and narrow layout.
  The [latest successful Pages deployment](https://github.com/manuvarkey/GEstimator/actions/runs/45255552678/job/137976596274)
  used `master`, and the live `manual.html` returned HTTP 404. The site
  update sits on a task branch based on `gh-pages`. Its publication requires
  an updated Pages source or a deployment of that branch's files.
- The Linux PyInstaller sidecar, amd64 Debian bundle and AppImage built
  locally on Ubuntu 26.04. The extracted sidecars found the Generic and IN
  skill libraries under isolated user data and shut down cleanly. AppImage
  bundling completed on the longer verbose run after shorter runs were
  stopped. Its packaging tool reported library copyright-file, stripping
  and missing embedded AppStream metadata warnings.
- The GNOME 51 x86_64 Flatpak built and exported locally. Its backend loaded
  the same packaged libraries and shut down cleanly inside the build sandbox.
  The exported permissions include network access and omit filesystem
  grants. The installed-desktop FileChooser and clipboard review still needs
  to run.
- The [Flathub migration pull request](https://github.com/flathub/com.kavilgroup.gestimator/pull/12)
  is open following rejection of broad home access. The local external checkout
  has the portal-based manifest and verified matching offline dependency lists.
  Pin the external manifest to the commit of the final published tag and verify
  the new x86_64 and aarch64 test builds and permission review.
- Windows NSIS, the Ubuntu 22.04 release artifacts and the core22 Snap
  remain for the hosted build and clean-install checks. These local artifacts
  were built for verification before tagging.

## 2026-11-24 — Active skillset on the MCP ribbon

- The MCP ribbon shows the active backend skillset. Selection saves the same
  program preference used by Program Settings and applies it to the current
  MCP listener without restarting it.
- The focused Chromium skill-library scenario passed. It covers keyboard
  selection, retained focus, an unchanged listener port and token, and
  persistence after reload. It also checks the ribbon switches to Generic
  when the selected user library is removed and the catalog is refreshed.
- Inspected the ribbon in light theme and the open dropdown in dark theme
  at 700 px. The ribbon fit the narrow viewport.
- All 248 Python tests, the production frontend build, changed-file
  formatting and documentation checks passed. Vite retained its existing
  large-chunk warning.
- The full Chromium suite passed 115 tests with the opt-in performance case
  skipped.

## 2026-11-24 — Release workflow test dependencies

- The [v3.1.0 release run](https://github.com/manuvarkey/GEstimator/actions/runs/45378750386)
  failed its Ubuntu and Windows desktop test steps. The release workflow
  installed runtime requirements, but `test_check_quality` invokes Ruff.
  Both job logs reported a missing Ruff module.
- The shared desktop job now installs `requirements-dev.txt` before the
  unchanged test step. A fresh Linux virtual environment installed those
  requirements with the pinned PyInstaller and passed all 248 Python tests.
  A hosted run of the corrected workflow is still needed.

## 2026-11-24 — First-save browser assertion on Windows

- The [Windows browser job](https://github.com/manuvarkey/GEstimator/actions/runs/45380799474/job/138398998210)
  failed because the test expected a short temporary path and the backend
  reported its canonical spelling. The test now derives the expected path
  from the real temporary directory and still checks the saved SQLite header.
- The focused Chromium first-save test passed on Linux with both the default
  temporary directory and a symlinked `TMPDIR`. The Windows short-path case
  still needs a hosted run.
- All 248 Python tests, the frontend production build and changed-file
  formatting passed locally, as did documentation link and diff checks.
  Vite retained its existing large-chunk warning.
- The full Linux Chromium suite passed 115 tests, with the opt-in performance
  case skipped.

## 2026-11-24 — India building and infrastructure estimation skills

The IN catalogue exposes seven skills and the shared rate-analysis skill. New coverage includes roadworks, site water and drainage, external electrical takeoff and preliminary LV distribution. The updated building skills distinguish the adopted payment rules from the design basis. Standards registers identify the verified provisions and the decisions requiring local data.

- Through the public MCP tools, imported DSR 2023 item 16.79 and DSR (E&M) 2025 item 8.7.4 into a disposable project. Entered a 100 × 5 × 0.20 m WMM layer and two rows of three luminaires as linked measurements. Recalculation returned 100 m³ and six fittings. The project summary equalled the sum of the measured items at their imported rates, ₹309,202.00, including after saving and reopening the project.
- Local checks passed for all 248 Python tests, including skill discovery, resource links and compatibility. The frontend type/build check passed with the Vite chunk-size warning. The browser suite passed 115 tests and skipped the opt-in profiling test.
- Changed-file quality, documentation navigation and diff whitespace checks passed. Project-specific utility approvals, actual photometry, soil and fault measurements, and adoption of local schedules remain inputs to individual estimates.

## 2026-11-24 — Preliminary sizing and MCP reading cost

Added bounded decision references to the IN feeder, road and water skills. Each can be read for one trade without opening an entire standards register. The worked choices are preliminary and retain their installation, material, authority and site assumptions.

- A local MCP client read the skill entry and one relevant resource over HTTP for each task. With the o200k_base tokenizer the combined Markdown text measured 1342 tokens for the feeder, 803 for pressure water, 770 for foul sewer, 775 for storm drainage and 894 for access roads. These counts exclude catalogue discovery, tool schemas, transport envelopes and model output.
- Independent arithmetic checks used the installed feeder shortlist. A 50 m single circuit selected 10 mm². Increasing only the route to 150 m selected 16 mm² on voltage drop. Returning to 50 m and changing to three grouped circuits selected 16 mm² on corrected ampacity. Capacity, drop and device operating-current checks used unrounded values.
- Recomputed both pressure residual heads, six part-full gravity capacities and both road volumes. The full local Python suite passed (248 tests); the catalogue tests exercised MCP discovery and resource links. Changed-file quality, documentation navigation and whitespace checks passed.

## 2026-11-24 — LV distribution choices and lightning protection

Expanded the IN guide with IS 732 aluminium cable selection and practical selection of conduit, rising mains, room isolation, trays, external routes and streetlighting circuits. Distinguished CPWD wiring minima, CEA occupancy/height requirements and office preferences. Added an independently discoverable lightning protection guide with edition-specific risk assessment, interception, separation, earth termination, surge coordination and BOQ handoff.

- Checked all 15 aluminium shortlist ratings against IS 732:2019 Tables 24 and 32. Recalculated the 90 A underground-duct example: 50 mm² falls below the 100 A device setting; 70 mm² provides 120.90 A corrected capacity and 2.44% cumulative drop at the stated conditions.
- Recomputed the Class III rectangular-roof example: 150 m of roof conductor, eight down paths totalling 96 m, and a separately measured 108 m ring. The direct event frequency example is an input to the risk calculation; local density and the adopted protection class remain project inputs.
- Full local Python suite passed (248 tests), including MCP discovery and resource links. The skill-library browser test originally connected to another application on port 1420; rerunning against a dedicated GEstimator server on port 1437 passed. Documentation routing, changed-file quality and staged diff checks passed.

## 2026-11-24 — Offline preliminary sizing and cross-trade estimates

Extended the IN library from eight to eleven skills. Checked the masonry and insulated-wall routing and ratings against IS 732:2019 Tables 19, 21 and 23; the conduit counts against CPWD Internal 2023 Table 4.1; and the toilet-block inputs against SP 7:2026 Part E Sections 1 and 2. Recomputed the building, streetlighting, pressure loss, foundation options and backup supply examples.

- The full Python suite passed (249 tests). The MCP tests select the installed IN set, resolve resource links and run the sizing card's SQL through the read-only public query tool. Cases include an exact conduit limit, an exhausted shortlist and a missing correction factor. The frontend build and targeted skill-library browser test passed; Vite reported its large-chunk warning.
- The two-storey example returns six room boards, twelve final circuits, a 25 mm bent conduit for three 4 mm² wires, and a first overload-qualified Al candidate of 70 mm² at 120.90 A. The utility fault duty remains open.
- A local harness read the resources from the GEstimator HTTP listener and prompted the installed Ollama llama3.1:8b model. Client connections were restricted to loopback. The harness selected the cards and executed the example queries. In the final trial the model reproduced the board counts, Al size and pending fault status but reported 4 mm² for the 1.5 mm² lighting circuit and 20 mm for the 25 mm socket conduit. Preserve the keyed calculation rows for review. Autonomous model tool selection and packaged-desktop offline inference remain unverified.


## 2026-11-24 — Report rendering experiment (phase 1)

Added an isolated optional Jinja2 3.1.6 / WeasyPrint 70.0 prototype and a linked
report-module proposal. Default and locally overridden facing/abstract templates
support an embedded organization logo. Sample reports include selectable ordered
sections, contents page references, repeated schedule headings, page counts and
signoff. No desktop commands, project storage or application dependencies changed.

- Installed the pinned prototype requirements into the local virtual environment.
  The first logo render exposed a WeasyPrint 70 response API mismatch; replaced
  the old dictionary fetcher with URLFetcher/URLFetcherResponse and reran it.
- `.venv/bin/python -m unittest tools.report_prototype.test_render`: five tests
  passed, covering per-item Currency rounding, input preservation, escaping,
  section order/validation, custom templates, external asset denial and actual
  five-page PDF generation with an embedded logo.
- `.venv/bin/python -m tools.report_prototype.render
  /tmp/gestimator-report-prototype-final --logo /tmp/gestimator-report-logo.png`
  generated offline HTML and an 11-page A4 PDF. Poppler pdfinfo/pdftotext confirmed
  page count, abstract/schedule total 13641.16, and contents targets 3, 4 and 11.
  Poppler PNGs of facing, contents, abstract, schedule and signoff were visually
  inspected for alignment, logo, wrapping and page numbering. The sample uses
  Latin accents and m²; other script coverage remains unverified.
- Changed-file quality fix/check passed. Pinned Prettier formatted the HTML/CSS
  templates. Documentation links and `git diff --check` passed.
- Full app/backend/browser/native suites were not run: this is an isolated
  development experiment, with no app behavior changes. Real-project selection
  and parity, persistence compatibility, render limits/cancellation, Excel report
  rendering, UI workflows and installed Windows/Linux/Flatpak packaging remain
  future gates. This evidence does not establish production export support.


## 2026-11-24 — Windows WeasyPrint binary investigation

Verified the official Windows installation guidance and v70.0 GitHub release
API. The release supplies onedir (32,271,073 bytes) and onefile (31,510,667
bytes) ZIP assets. Updated the report proposal to evaluate bundling the official
onedir distribution rather than assuming native DLLs must be packaged into the
GEstimator Python sidecar. CLI asset restrictions, lifecycle and clean-Windows
execution remain unverified. This read-only investigation changed documentation
only; documentation links and diff whitespace checks passed.


## 2026-11-24 — Executable report renderer

Added an optional managed CLI adapter to the isolated report experiment. Native
WeasyPrint imports now live in a separate library renderer, loaded only for the
in-process route. CLI runs use UTF-8 stdin, data-only protocol access, scratch
output, a finite process deadline, diagnostics and PDF validation. There is no
application IPC, UI or package configuration change.

- Downloaded the official Windows v70.0 onedir archive in memory with a network
  timeout. SHA-256 matched the release digest
  ab1151f210b4e6bb7aa7a79e91a67e8ddb760094c107bfda55241b6aaefe7d53.
  ZIP inspection confirmed weasyprint.exe and Pango/HarfBuzz/Fontconfig DLLs.
  No Windows executable was executed or added to the repository.
- Ran the prototype with `--executable .venv/bin/weasyprint`, using the sample
  organization logo. Poppler confirmed 11 A4 pages; extracted text compared
  byte-for-byte equal to the library-rendered sample (including contents and totals).
- With `.venv/bin` on PATH, `python -m unittest
  tools.report_prototype.test_render tools.report_prototype.test_executable`
  passed all eight tests with no skips. Real CLI tests exercised PDF generation,
  denied file/HTTP images and timeout scratch cleanup.
- Changed-file quality fix/check, documentation routing and diff whitespace
  checks passed. Full app/browser/native suites were not run for this isolated
  development tool change. Clean Windows execution, packaged deployment, active
  cancellation and hard resource quotas remain unverified. The CLI policy permits
  data URI assets generally, while the library experiment permits raster logos.

## 2026-11-26 — Initial read-only report foundation

Added `modern/backend/reporting` with strict version-one specifications, frozen
section/document values, batched project reads, schedule/category filtering and
engine-rounded abstract totals. `report.document` is an internal Service read
requiring the current revision and clean analysis/measurement drafts. It ignores
discard intent and neither saves nor recalculates the working project. The
optional renderer accepts `--project` and renders those authoritative snapshot
amounts from an isolated source copy. Existing demonstration mode remains.

- `.venv/bin/python -m unittest discover -s tests`: 256 tests passed. Expected
  negative formatting-check fixture diagnostics appeared in the suite log; the
  suite exited successfully. After adding explicit preservation assertions for
  nonempty undo/redo histories, the seven focused report tests also passed.
- With `.venv/bin` on PATH, `python -m unittest
  tools.report_prototype.test_render tools.report_prototype.test_executable`:
  nine tests passed, including real-project snapshot-to-HTML/PDF rendering,
  escaped source text and byte-for-byte source preservation.
- Compared snapshot totals against `schedule.editor.state` for all three bundled
  databases and checked source SHA-256 preservation: DSR 2023, 3,945 rows,
  12,819,654.98; E&M 2025, 2,433 rows, 0.00; Horticulture 2025, 803 rows, 0.00.
  These are read comparisons, not newly assigned sample quantities.
- `npm run --prefix modern build`: passed, retaining Vite's existing large-chunk
  warning (main JavaScript approximately 1.23 MB before compression).
- `npm run --prefix modern test:e2e`: 115 Chromium scenarios passed against
  the real Python bridge; the opt-in large-project performance profile was
  skipped because GESTIMATOR_PERF was not enabled. These cover existing app
  regressions; no Report workspace UI is introduced in this change. The runner
  retained its existing NO_COLOR/FORCE_COLOR environment warning.
- Generated a DSR 2023 abstract/signoff report using the actual local WeasyPrint
  executable. Poppler confirmed five A4 pages; visually inspected all five page
  images, including contents targets, continued table headings, total and
  signature placement. The original project file was preserved.
- Changed-file quality fix/check, documentation links/anchors/routing and diff
  whitespace checks passed.

No runtime dependency or project schema changed. Production safe export/portal
publication, additional section datasets, Report workspace and persistence,
isolated worker cancellation and installed Windows/Linux renderer packaging
remain unimplemented or unverified. This evidence does not claim production
report export is complete.

## 2026-11-26 — Initial Reports workspace and export workflow

After committing the snapshot foundation as `6131b14d`, added the Reports view
for facing fields and ordered/enabled/renamed abstract, schedule and signoff
sections. Preview uses fixed Python-generated escaped HTML inside a sandboxed
iframe. Definition/revision changes visibly invalidate the preview. Settings and
preview survive view/project-tab switches through the existing memory lifetime;
project replacement resets them. Settings are explicitly not persisted yet.

Added `report.preview`/`report.export`, fixed offline HTML and Excel renderers,
and promoted the managed WeasyPrint CLI adapter from the prototype with a
compatibility import. All formats reuse authoritative immutable values. Excel
uses literal user-text cells and numeric amounts, linked contents and print
settings. Export requests revalidate revisions/drafts after native selection
and reuse the existing safe publication/portal boundary. No runtime dependency,
project schema, native Rust code or public MCP operation changed.

- Full Python suite: 262 tests passed. Expected negative formatting-fixture
  diagnostics appeared in the log; the overall suite returned success. A final
  six-test export rerun also passed after using Excel General format for
  quantities so display does not impose a three-place rounding limit.
- Explicit prototype suite with `.venv/bin` on PATH: nine tests passed, including
  the shared CLI's real rendering, denied external assets and timeout cleanup.
- Focused `npm run test:e2e -- reports.spec.ts`: all three workflows passed.
  Exercised section ordering/toggling, keyboard activation, real HTML/Excel/PDF
  exports, stale definition/project revisions, busy inputs, cancellation,
  failure preservation and tab memory. PDF was available through the local CLI.
- Full `npm run --prefix modern test:e2e`: 118 scenarios passed, with the
  opt-in GESTIMATOR_PERF large-project profile skipped (119 discovered). The
  runner retained its existing NO_COLOR/FORCE_COLOR environment warning.
- Frontend production build/type check passed with the existing large-chunk
  warning (main JavaScript approximately 1.24 MB before compression).
- Inspected browser screenshots in light/wide and dark/narrow layouts. Generated
  an actual DSR 2023 abstract/signoff PDF through `report.export`, confirmed five
  A4 pages with Poppler and visually reviewed every page. Contents page targets,
  repeated abstract headings, total 12,819,654.98 and signatures rendered clearly.
- Changed-file Ruff/Prettier quality checks, documentation navigation/link checks
  and diff whitespace checks passed.

HTML/Excel do not need WeasyPrint. PDF availability is based on a trusted local
CLI reporting version 70 or newer, never a project/request executable path.
The renderer is deadline-limited and post-validates output, but hard resource
quotas, active cancellation/process-tree control, custom templates, further
section datasets, report-definition persistence and installed Windows/Linux
packaged renderer verification remain open. Native chooser/portal behavior was
covered by existing adapters and backend failure tests, not an installed desktop
or Flatpak interaction in this turn.

## 2026-11-26 — Core analysis, resource and usage report sections

Committed the workspace/export milestone as `72e3fd4f`, then added optional
analyses, resource catalog and direct resource-usage sections to the same
workspace and HTML/Excel/PDF document model. They start disabled so the default
report is unchanged. The accepted-project adapter batches sequence/resource
reads, evaluates detached engine models and freezes all nested values. Stored
schedule rates and calculated analysis rates are shown separately; no rates,
revision, undo history or source files are changed by generation.

Extended `ScheduleDatabase.get_res_usage(codes=None)` with an optional schedule
selection and joined schedule quantities. Its existing whole-project default,
last-Multiply rule, direct-resource semantics and per-entry quantity rounding
are retained. Explicit empty selection returns no usage. The report excludes
headings/SUB ANALYSIS quantities and does not expand dependency resources.

Reviewed the user-supplied GElectrical `gelectrical/templates/report.html` and
`report.css`. Adapted the layout patterns into GEstimator's own escaped fixed
renderer: nested per-analysis contents links, running section headers, repeated
headings, caption break controls and landscape resource/usage pages. No source
templates or stylesheets are loaded from that repository at runtime.

- Full `.venv/bin/python -m unittest discover -s tests`: 266 tests passed.
  Expected negative formatter-fixture diagnostics remain part of that suite.
  After the final rendering/layout changes, the ten focused dataset/export
  tests passed again. They cover all row kinds and adjusted rates, stored-rate
  preservation, selections, unused resources, literal spreadsheet text, immutable
  nested snapshots and skipped reads for disabled datasets.
- Explicit prototype/CLI suite: nine tests passed with `.venv/bin` on PATH.
- A trusted pre-change copy of the engine usage method was captured from Git
  before editing. Its complete usage result matched the changed default for
  every bundled database. Compared every analysis row amount and final calculated
  rate against `db.get_item(...).evaluate_results` for all 2,124 E&M 2025 analyses
  and 3,208 DSR 2023 analyses; Horticulture has no analysis/resource rows.
  SQL dumps and source SHA-256 values remained unchanged.
- Measured snapshot assembly for the three new datasets: approximately 0.014 s
  (Horticulture), 0.891 s (E&M) and 1.329 s (DSR 2023) on this host. A separate
  instrumented usage comparison measured baseline/new SQL statement counts of
  3/3, 9,186/77 and 22,713/9 respectively, with identical output. Corresponding
  baseline/new usage times were approximately 0/0, 1.374/0.250 and 3.457/0.855 s.
  These are local observations, not performance guarantees.
- Focused browser suite: four report scenarios passed after correcting an
  intermediate template-quoting compile error. Full Chromium suite: 119 passed,
  one opt-in GESTIMATOR_PERF scenario skipped. After final pagination/style
  adjustments, all four report scenarios passed again. The new case exercises
  enabling the extra sections, preview values and HTML/Excel export order.
- Final frontend build/type check passed with the retained large-chunk warning.
  Inspected the application analysis preview and all nine pages of the mixed
  portrait/landscape sample PDF. Fixed narrow analysis column headings before
  accepting the final layout. Nested contents correctly reference analyses on
  different pages; small analyses stay together.
- A separate 61-entry analysis fixture generated a ten-page report. Extraction
  confirmed repeated column headings on every page containing resource entries;
  visual inspection confirmed the first table shares its section-title page.
  Large analysis blocks remain splittable rather than forcing an empty title
  page. Small-block keep-together rules are layout heuristics, not hard quotas.
- Changed-file Ruff/Prettier, documentation links/navigation and diff whitespace
  checks passed. Existing NO_COLOR/FORCE_COLOR runner warnings remain visible.

No project schema, runtime dependency, public MCP operation or native Rust code
changed. Persisted report definitions, measurement/narrative sections, further
customization and isolated/cancellable packaged renderer verification remain
future work. Installed Windows/Flatpak behavior and broad font coverage were
not verified by these local browser/PDF checks.


## 2026-11-26 — Measurement and narrative report sections

Continued the report plan on `feature/report-rendering-prototype` with optional
measurement and narrative sections. Measurement snapshots use accepted engine
models, existing column/output metadata, rendered records and template constants.
Outputs retain separate labels, links, units and quantities. Schedule filters
select whole matching sheets and preserve all outputs; unfiltered reports also
include unlinked sheets. Reads do not activate drafts or allocate editor IDs.
Narrative bodies are bounded plain text per section, escaped in HTML and literal
in Excel. The workspace retains the existing stale-preview and open-tab lifetime.
No engine arithmetic, database schema, runtime dependency or native code changed.

- Full `.venv/bin/python -m unittest discover -s tests`: 270 tests passed.
  This includes four new tests for multi-output selection, template constants,
  snapshot/source/history preservation, disabled loading, literal text and dirty
  draft protection. Expected negative formatting-fixture diagnostics appeared;
  the overall suite returned success.
- `npm run --prefix modern build` passed, including frontend type checking,
  with the existing large-chunk warning (main bundle about 1.24 MB).
- Generated a real six-page PDF through the managed WeasyPrint 70 CLI, with no
  renderer diagnostics. Visually checked the landscape measurement pages and
  portrait notes, including separate m/m2 quantities, literal script-like text,
  preserved line breaks and complete short-sheet grouping across page breaks.
- Changed-file `tools/check_quality.py` and `tools/check_docs.py` passed, as did
  `git diff --check`.

The first browser verification overlapped full and focused Playwright runs,
causing shared trace-directory ENOENT cleanup errors. This was a test invocation
collision, not a product assertion failure; the contaminated full run was stopped.
The subsequent standalone `npm run --prefix modern test:e2e` passed all 120
scenarios with one opt-in performance profile skipped (121 discovered). All five
report workflows passed, including populated template data, multiline notes,
stale-preview protection, view memory and export. Light/wide and dark/narrow
screenshots were visually reviewed. The runner retained the existing
NO_COLOR/FORCE_COLOR environment warning. Browser coverage
uses the real Python bridge with substituted native chooser/transport; installed
WebView, Flatpak portal and Windows package behavior remain unverified. Persisted
report definitions, custom templates/layouts and renderer release hardening
remain separate plan items.


## 2026-11-26 — Report columns and mixed page orientation

Continued customization on `feature/report-rendering-prototype`. Fixed abstract,
schedule, resource and usage tables accept a validated ordered nonempty column
subset. A shared catalog/projection helper feeds both renderers. Default output
retains existing differences (Excel schedule remarks, HTML/PDF omission); explicit
selections agree across formats. Totals remain separate and unchanged even when
Amount is omitted or moved first. Heading numeric cells stay blank, quantities
retain General precision, and author text remains literal/escaped.

Every section accepts Auto/Portrait/Landscape. Explicit settings override named
PDF pages and worksheet print orientation, retaining existing Auto defaults.
ReportSectionLayout owns the controls under each section, sharing parent locking,
open-tab lifetime and stale-preview behavior. No engine arithmetic, project
schema, native code, runtime dependency or public MCP surface changed.

- Full `.venv/bin/python -m unittest discover -s tests`: 274 tests passed,
  including four added layout tests. Expected negative formatting-fixture
  diagnostics appeared; the suite returned success. Focused report run: 25 passed.
- `npm run --prefix modern build` passed, including type checking. The existing
  large-chunk warning remains; the main bundle is approximately 1.24 MB.
- Generated a six-page PDF through the managed WeasyPrint 70 CLI with no
  diagnostics. Poppler confirmed A4 portrait cover/contents, landscape schedule,
  portrait resources, landscape abstract and portrait signoff. Visually reviewed
  all four section pages for column projection, values, headings and summaries.
- Changed-file `tools/check_quality.py`, `tools/check_docs.py` and
  `git diff --check` passed.

- Focused `PLAYWRIGHT_PORT=1421 npm run test:e2e -- reports.spec.ts`: all six
  workflows passed. Exercised keyboard column reordering, include/reset controls,
  matching Excel headings/numeric cells/orientation, stale previews and settings
  retention across views. Visually reviewed wide/light and narrow/dark controls.
  The initial full run was interrupted to correct the new test's relative locator;
  the focused rerun passed before starting the final full suite.

- Final full `PLAYWRIGHT_PORT=1421 npm run test:e2e`: 121 scenarios passed,
  with one opt-in performance test skipped (122 discovered). Both independent
  browser-context clipboard scenarios passed on the alternate port. The existing
  NO_COLOR/FORCE_COLOR runner warning remains. The test server exited and port
  1421 was confirmed free after completion.

Browser verification uses PLAYWRIGHT_PORT=1421, which now configures the runner
and the two secondary browser contexts. This leaves the desktop's 1420 port
available and avoids the earlier test/dev-server collision. Native installed
WebView, portal and packaged Windows/Linux behavior remain unverified. Saved
project definitions, office/custom templates and renderer release hardening
remain future work.


## 2026-11-27 — Optional saved report definitions

First committed column/page customization as `fec24493`. Continued the plan with
an optional `project_report_specification` JSON setting and explicit Apply/Reload
controls. Apply is revision-checked and uses ProjectEditor.mutate for one undoable
working-copy edit; normal project Save/Save Copy publishes it. Preview/export
remain read-only and local composition is not implicitly applied. Identical
normalized Apply is idempotent. Malformed/oversized/future definitions are ignored
with a warning and preserved unchanged until explicitly replaced.

Compatibility gate was exercised before implementation: loaded the actual
archived ScheduleDatabase module from `archive/gtk` commit
`0927aa789f18403ea01fcdf5bf6765f9ae0ffde8` against disposable data. Its settings and
measurement writers retained the unknown report JSON exactly. A subsequent modern
Save Copy/reopen retained it with SQLite integrity_check=ok, no foreign-key
violations and the original source bytes unchanged. This tested archived engine
read/write behavior, not an installed GTK UI. Forward path is an additive optional
key with no table/version change; rollback readers ignore/retain it, with no
contraction/deletion. Row filters are deliberately excluded from persistence
until deletion/key-reuse invalidation is covered. Transient report filters remain
available.

- Full `.venv/bin/python -m unittest discover -s tests`: 280 passed. Six added
  settings tests cover read-only absence, idempotency, undo/redo, save/reopen,
  original source preservation, recovery, future/invalid data through unrelated
  edits and saves, failure rollback, stale/invalid revisions, size/filter bounds,
  and dirty-draft protection even with discard=true. Expected negative formatting
  fixture diagnostics appeared; the suite returned success.
- Focused `PLAYWRIGHT_PORT=1421 npm run --prefix modern test:e2e -- reports.spec.ts`:
  eight workflows passed. Verified Apply busy locking and revision invalidation,
  no source-file change before Save, file Save, reload and close/reopen restoring
  notes/columns/orientation, and preservation/replacement of future definitions.
- Full `PLAYWRIGHT_PORT=1421 npm run --prefix modern test:e2e`: 123 scenarios
  passed, with one opt-in performance profile skipped (124 discovered). The
  existing NO_COLOR/FORCE_COLOR warning remains. Test server exited and port 1421
  was confirmed free. Visually reviewed the reopened report/settings screenshot.
- Frontend production build/type check passed, retaining the existing main-chunk
  warning (approximately 1.24 MB).
- Changed-file `tools/check_quality.py`, documentation checks and diff whitespace
  checks passed.

No engine arithmetic, native code, runtime dependency, public MCP operation,
project table or file-version marker changed. Office/template bundles, persisted
row-selection lifecycle and renderer release hardening remain open. Installed
WebView, Windows/Linux packaged apps and portal interactions were not exercised.


## 2026-11-27 — Report settings and presentation

Implemented the requested presentation changes using Open Planner Studio's
Gantt report studio as a settings reference and GElectrical's report stylesheet
as a running-header reference. The application keeps its own Vue components and
fixed escaped renderer; no external template is loaded at runtime.

- Numbered disclosure groups separate report details, page/typography and section
  settings. Opening a section closes the previously open section settings;
  inclusion/order controls remain accessible while collapsed. Replaced the old
  nested Columns and page disclosure with inputs inside each section panel.
- ReportAppearance reuses `program.fonts` for installed families, retaining a saved
  unavailable family and default fallback. Python validates additive `font_family`
  and `font_scale` fields (60–200%); saved definitions, Undo/Redo and read-only
  preview/export use the existing boundaries. CSS family strings cannot introduce
  markup or style declarations.
- A4 portrait/landscape pages and every Excel sheet use 20 mm margins on all four
  sides. Font scale affects headings, tables and running text. HTML/PDF have a
  page-number tab, running section heading and ruled organization/page-count
  footer, with the cover suppressed. Excel has corresponding text furniture.
- Shared field-based proportions give descriptions more space and keep code/unit,
  financial and ancillary fields distinct. Projection/reordering redistributes
  proportions; values and financial calculations are unchanged.

Validation:

- Full `.venv/bin/python -m unittest discover -s tests`: 282 passed. Expected
  negative formatting-fixture diagnostics appeared; the suite returned success.
  Final focused layout/settings/export rerun: 18 passed after width/footer fixes.
  Coverage includes typography persistence through Save/reopen and Undo/Redo,
  malformed scale/family rejection, CSS/HTML injection resistance, worksheet
  margins/font roles, literal header text, numeric cell values and widths.
- Focused `PLAYWRIGHT_PORT=1421 npm run --prefix modern test:e2e -- reports.spec.ts`:
  nine workflows passed, including real installed-font selection, scale changes,
  preview invalidation, Apply/Reload and keyboard disclosure operation. Existing
  report tests now open the appropriate section panel explicitly.
- Full `PLAYWRIGHT_PORT=1421 npm run --prefix modern test:e2e`: 124 scenarios
  passed; one opt-in performance profile was skipped (125 discovered). The
  runner retained the existing NO_COLOR/FORCE_COLOR warning. A subsequent focused
  report browser rerun passed all nine workflows after presentation adjustments.
- Frontend production build/type check, changed-file quality checks, documentation
  links and diff whitespace checks passed. Vite retains the existing large-chunk
  warning (main JavaScript approximately 1.25 MB).
- Generated and visually inspected an eight-page PDF spanning contents, abstract,
  schedule, analyses, landscape resource/usage tables and signoff. WeasyPrint's
  page layout confirms all four margins are 20 mm on every portrait/landscape
  page. `pdffonts` confirms embedded DejaVu Serif regular/bold/italic faces.
  Also rendered 30 real DSR 2023 schedule rows (total 47,914.65) to check longer
  descriptions/codes/units and repeated table headings, plus 200% scaling.
- Visually reviewed browser screenshots in light/wide and dark/narrow layouts.

No native code, runtime dependency, project table/version or calculation changed.
Installed Windows/Linux WebView, renderer/font packaging and portal checks remain
release gates. Font availability on another computer can change local fallback.


## 2026-11-27 — Estimate report composition, defaults and bundled Iosevka

Committed the preceding saved-definition/presentation work as `39e9f1ab`, then
implemented the requested report extensions:

- Bundled upstream Iosevka v34.9.2 Regular/Bold (lossless WOFF2 conversion), OFL
  license and provenance. Verified the upstream TTF ZIP SHA-256 before conversion:
  `76620515a293be7f7ea389d2e95c7d88c8ff3bebeb32222a8390867f338ac37a`.
  Default HTML/PDF embeds both faces offline; system font selection remains.
  XLSX stores the family name and requires installation in its viewer.
- Category-first analysis/measurement groups and nested category/item contents,
  measurement sheet anchors, normal-sized bold item captions and per-item PDF /
  worksheet row-break options. Existing accepted financial/measurement values
  remain unchanged.
- Default order places Notes before Abstract and Signoff after Schedule. Signoff
  continues on the preceding page/sheet by default, with an explicit separate-page
  option. Editable captions/multiline blocks and repeated independent signoff
  sections reuse stable section IDs. Inline signatures retain the schedule's
  columns/orientation; worksheet row heights account for multiline signatures.
- Number badges toggle inclusion, drag handles reorder with Alt+Up/Down keyboard
  support, and additional sections can be added/removed up to the existing limit.
- Program estimate defaults, project fields and per-field Use default controls
  reuse validated application preferences and ProjectEditor transactions. New
  projects copy defaults into optional `project_estimate_fields` JSON. Fresh
  report definitions populate from project values; accepted report overrides
  retain their explicit values.
- One to three notes editor pages with bounded Jinja2 substitution/conditions and
  text filters. AST allowlisting rejects calls, attributes, loops, imports and
  arithmetic; malformed/deep/unknown templates fail visibly. Captured primitive
  fields generate escaped HTML and literal Excel text. Long worksheet notes use
  short rows, avoiding Excel's cell-length and wrapped-row-height truncation.
  Added Jinja2/MarkupSafe runtime dependencies; no arbitrary office templates.
- Abstract/schedule options show the project name as Name of work.

Validation:

- Full Python suite: 288 tests passed. Expected negative formatting-check fixture
  diagnostics appeared; the suite returned success. Focused final report checks
  also passed. New coverage proves project/default persistence, grouped contents,
  per-item row breaks, editable inline/separate signatures, template field and
  rejection boundaries, bundled font embedding, and lossless 40,000-character
  notes export. Existing assertions were updated for the intentionally changed
  category layout, inline signoff behavior and expanded notes bounds.
- Focused real-backend Chromium report suite: 11 workflows passed, including
  actual handle dragging, badge toggles, repeated signoff pages, multiple Jinja
  notes pages, program/project default controls and report autofill. The PDF
  assertion now waits within the existing 60-second renderer budget because
  decoding embedded Iosevka adds real rendering work.
- Full Chromium suite: 126 scenarios passed, one optional performance profile
  skipped (127 discovered). Existing NO_COLOR/FORCE_COLOR warnings remain.
- Production Vue type/build check and changed-file formatting, documentation
  links and diff whitespace checks passed. Vite's existing large-chunk warning
  remains (main JavaScript approximately 1.25 MB).
- Built the native Linux PyInstaller sidecar with packaged font assets/license
  and Jinja dependencies. JSON Lines smoke test of the frozen executable created
  a project and rendered a Jinja notes preview containing both bundled font data
  URLs. This verifies local frozen execution, not an installed package/portal.
- Ran the actual archived GTK ScheduleDatabase against a disposable modern
  project: legacy settings and measurement saves preserved the estimate JSON
  byte-for-byte. Modern reopen retained organization/notes; SQLite integrity and
  foreign keys passed. No table/version change or user source file was involved.
- Rendered and visually reviewed a 14-page sample including two notes pages,
  nested contents, inline signoff, category/item pages in both orientations and
  an independent final approval. `pdffonts` confirms embedded Iosevka regular,
  bold and italic output faces. Browser screenshots cover the new composition.

Initial checks caught an uninitialized signature form during first mount and
inline signatures resetting worksheet geometry; both were corrected before the
successful runs. Office template bundles, full renderer cancellation/quotas,
installed Windows/Linux packages, font discovery on clean Windows and Flatpak
portal interactions remain release gates.

## 2026-11-27 — Windows PDF report font timeout

Reproduced the 60-second timeout with the real report export test on Windows
and traced it to WeasyPrint's reconstruction of transformed WOFF2 glyph outlines.
Re-encoded the two bundled Iosevka faces as WOFF2 without table transforms.
The same faces still load offline in HTML and PDF, with approximately 5.38 MB of
embedded font data per report. The 10 MB HTML limit and 60-second PDF deadline
are unchanged. The HTML parity test now reads the UTF-8 export explicitly.

- The Windows WeasyPrint 70.0 renderer exported the test report in about eight
  seconds and a 30-item DSR 2023 schedule/abstract/signoff report in 10.5 seconds.
  `pdffonts` confirmed embedded Iosevka; the DSR source hash was unchanged.
  Chromium also loaded both bundled font weights from their embedded data URLs.
- The full Python suite passed (288 discovered, two skipped) with inherited Git
  config injection disabled for that command. The first run hit an unrelated
  missing Git config value in the invalid-ref check. Changed-file formatting,
  documentation links and diff whitespace passed.
- The frontend type/build check passed in an isolated checkout after an active
  esbuild process prevented `npm ci` in the working checkout. Vite kept its
  existing large-chunk warning.
- Built the Windows PyInstaller sidecar and exported a PDF through its JSON
  Lines interface outside the checkout in about 11 seconds including startup.
  The first smoke run missed the renderer's three-second version-probe deadline;
  starting the copied renderer once took 3.3 seconds and the next run succeeded.
  This check did not install a desktop package.
- The full Chromium suite passed (126 passed, one skipped), including report
  export and typography. The existing NO_COLOR/FORCE_COLOR warning remained.

## 2026-11-27 — Report settings, measurement abstract and workbook formulas

Added office details, embedded logos, section heading defaults, tabbed notes
and signoff editors, and the optional measurement abstract. Preview and export
controls now stay below the scrolling report settings. Background rendering
uses a detached snapshot and gives the PDF renderer 120 seconds.

- The full Python suite passed (291 discovered, two skips). The report-specific
  rerun passed 42 tests. These include embedded logo persistence, bounded
  templates, worksheet references and background export snapshot isolation.
  Inherited Git config injection was disabled for the local checks.
- The initial full Chromium run discovered 128 scenarios, with 122 passes,
  one optional performance skip and five failures. Four report scenarios
  passed in the follow-up run of all 12 report tests after correcting narrow
  sidebar overflow and updating assertions for the new workflows. The
  independent editor Escape scenario timed out in the full run and passed
  in isolation. A final three-scenario rerun covered estimate defaults,
  repeated sections and background export. The test-owned servers exited.
- Frontend type/build, changed-file Ruff and Prettier, documentation and
  whitespace checks passed. Vite retained its existing large-chunk warning.
- Local Windows Rust formatting, five native tests and Clippy passed. Rebuilt
  the Windows PyInstaller sidecar and exercised it via JSON Lines outside
  the checkout. It rendered office text and an embedded SVG with the bundled
  fonts, exported Excel in the background and shut down cleanly.
- The Windows WeasyPrint 70.0 renderer produced a nine-page A4 sample without
  diagnostics. Poppler PNGs confirmed the facing page, contents alignment,
  schedule subtotals, inline signoff and compact measurement totals.
  Text extraction confirmed printed page targets in both directions.
- LibreOffice recalculation matched the accepted snapshot for 30 analysis
  rates, 30 schedule rates and amounts, and 82 resource usage rates and
  amounts sampled from the bundled DSREM2025 project. Separate fixtures
  confirmed stored overrides, linked resource rates and multi-unit
  measurement totals of 0.333 m and 2.346 m². All source projects were
  read through disposable working copies.

Windows evidence covers the frozen backend and PDF renderer. Installed desktop
WebView, packaged distribution and Flatpak portal workflows remain unverified.

## 2026-11-29 — Required bundled PDF renderer policy

Recorded WeasyPrint 70+ as a required, bundled application dependency in the
report contract, development setup, release gates and roadmap. Windows may bundle
the standalone executable with its supporting files when Python/native packaging
is too complex. Removed contradictory optional-dependency language from the report
proposal and prototype notes. Dependency manifests and distribution packaging
were not changed; clean-target installed PDF export remains a required release gate.

- `.venv/bin/python -B tools/check_docs.py` passed (40 Markdown files).
- `git diff --check` passed.
- Documentation-only change; no application or package tests were run.

## 2026-11-29 — Settings, report layout and export feedback

Aligned estimate settings fields and actions, replaced native logo pickers with
bounded themed controls, and added themed logo wells and removal buttons. Signature
Add/Remove, report Apply/Reload and format/Export controls share rows. Section and
column dragging now shows the insertion edge. New sections show the name of work;
analyses default to separate item pages. Explicit saved choices remain unchanged.

Report previews keep fragment links inside their sandboxed document. SVG editor
metadata/doctypes are normalized while active/external content remains rejected.
Chooser-confirmed exports stage replacements on all platforms and preserve the old
file on failure. The facing page places organization/office at the bottom left;
consecutive analyses gain space. Grouped resource tables omit redundant category
columns. Measurement abstracts retain parent context and omit units on
quantity-free description rows. Numeric fields align right; output sums and italic
abstract/schedule references align under the corresponding columns in HTML/PDF
and Excel. Direct table interaction restores that view's ribbon tools without
letting automatic focus restoration steal the Databases/MCP ribbon.

- Full Python suite: 297 tests passed. Final focused report suite: 48 passed,
  including six new regressions for SVG validation, defaults, parent context,
  aligned measurement references, worksheet links and atomic replacement.
- `PLAYWRIGHT_PORT=1421 npm run test:e2e`: 131 passed, one optional performance
  scenario skipped. All 16 report/settings scenarios passed. An initial run
  exposed ribbon switching during automatic focus restoration; this was corrected
  before the successful full run. The existing drag test now explicitly drops
  after its target to match the new before/after insertion behavior.
- `npm run --prefix modern build`, changed-file quality checks,
  `tools/check_docs.py` and `git diff --check` passed. Vite's existing large-chunk
  warning and the inherited NO_COLOR/FORCE_COLOR warning remain visible.
- Inspected settings/report screenshots in light and dark themes, including
  narrow report layouts. Rendered NLBH and NNNNNNNN PDFs with WeasyPrint 70.0;
  Poppler images/text confirmed the cover position, column-aligned totals,
  italic references, linked page numbers and schedule item labels.
- Native installed WebView, Windows and packaged-distribution checks were not
  run. Renderer bundling remains the separately recorded release gate above.

## 2026-11-29 — Measurement descriptions and settings layout follow-up

Measurement details now show linked subitems as well as their parents. The
measurement abstract prints each shared parent only before its first measured
subitem. Measurements defaults to hiding the name of work; explicit saved values
remain unchanged. Measurement captions and linked descriptions accept the same
word/line limits as the abstract in HTML/PDF and Excel, preserving record values
and quantities. Analysis/measurement item gaps apply only to continuous layouts;
separate item pages omit the added margin and Excel spacer rows. The facing-page
logo retains its natural aspect ratio at the top left, with organization/office
still at the bottom left.

Notes and signatures share equal-width Add/Remove controls and icons in all
settings hosts. Explicit inner wrappers space expanded default-heading groups
reliably. Project settings adds spacing above its content and notes switcher;
all program-default actions use themed buttons and consistent gaps. Reports uses
an Add icon beside its dropdown and a joined, full-width Apply/Reload group.

- Full Python suite passed: 299 tests. The focused report suite passed 50 tests,
  including parent deduplication, complete context and description truncation.
- The full Chromium run finished with 132 passed, one optional performance skip
  and one `write after end` error in the busy-preview/project-tab scenario. Its
  stack points to the test harness writing after backend stdin was ended. The
  complete report/settings rerun passed all 18 scenarios, including that case;
  this is targeted rerun evidence, not a clean full-suite result. The harness
  teardown limitation is recorded in the quality audit.
- Frontend type/build, changed-file quality checks, documentation checks and
  `git diff --check` passed. Existing Vite chunk-size and NO_COLOR/FORCE_COLOR
  warnings remain visible.
- Inspected settings/action screenshots and continuous/separate-page PDFs with
  Poppler. Confirmed child context, measurement item gaps and the top-left logo.
- Native installed WebView, Windows and packaged-distribution checks were not run.

## 2026-11-29 — Compact measurement tables

HTML/PDF measurement detail tables now share analysis tables' compact cell
padding (2 px vertically, 4 px horizontally). Existing item spacing and page
break settings still apply.

- All 50 report Python tests and the focused Chromium measurement layout
  scenario passed. Rendered and inspected the measurement PDF with Poppler.
- Changed-file quality, documentation and whitespace checks passed. The broader
  suite results and browser teardown limitation are recorded above.

## 2026-11-29 — Measurement hierarchy and XLSX presentation

Measurement parents no longer inherit the smaller analysis-context font. Both
parent and subitem descriptions use the same measurement style. Measurement
numbers follow category/item positions (1.1, 1.2, 2.1); leading uncategorised
items use plain serials. Filtering preserves positions and repeated category
names retain separate group identities. New report defaults place inline
signoff after the schedule abstract; explicit saved compositions keep their order.

XLSX section headings span the visible table width and analysis/measurement
context descriptions merge through the final table column with left alignment.
Merged rows expand for wrapped descriptions. Notes, measurements and analyses
have no frozen rows. Tabs use sanitized section titles with bounded unique
suffixes, and worksheet links quote apostrophes. Measurement totals now calculate
directly in their template summary columns; the duplicate output table is
removed while schedule links, abstract formulas and output remarks remain.
Notes print without horizontal centering to avoid left-edge clipping in Calc.

- Full Python suite: 302 passed; focused report suite: 53 passed.
- Full Chromium suite: 132 passed, one optional performance skip and one report
  composition test failure. The test's second global keypress lost its target
  after reordering across the newly positioned signoff. Targeted handle presses
  fix the test; its rerun and the measurement layout rerun both passed. This is
  focused rerun evidence, not a clean full-suite result.
- Frontend type/build, changed-file quality, documentation and whitespace checks
  passed. Existing Vite chunk-size and terminal color warnings remain.
- Inspected WeasyPrint measurement output and LibreOffice-rendered XLSX analysis,
  measurement and notes pages. Confirmed merged descriptions, multiline row
  heights, matching parent/child sizes and notes alignment. LibreOffice
  recalculation retained the linked measurement quantities 0.333 and 2.346.
- Native installed WebView, Microsoft Excel and Windows package checks were not run.

## 2026-11-29 — Report release-readiness verification

XLSX analyses no longer emit Stored schedule rate or Calculated analysis rate
summary lines. Their final table totals still supply linked analysis rates.
Continuous items retain exactly two blank rows; separate item pages add no gap.
Added a regression covering both layouts and retained override/formula checks.
Visual review also found the wide steel template's PDF total splitting across
lines; numeric measurement totals now remain on one line.

- Full Python suite passed: 303 tests. Focused report suite passed: 54 tests.
- Full Chromium suite passed: 133 scenarios, with one optional performance skip;
  all 18 report scenarios passed. This is a clean full run, superseding the
  earlier composition-test failure for the current source state. The final
  numeric-total CSS adjustment also has direct rendered PDF evidence below.
- Nine additional real renderer/prototype tests passed, covering embedded assets,
  denied file/network resources, deadlines, scratch cleanup and PDF output.
- Frontend type/build, changed-file formatting/quality, documentation links and
  `git diff --check` passed. Existing chunk-size and terminal color warnings remain.
- Built the production Linux PyInstaller sidecar and ran it from a temporary
  directory outside the checkout with isolated config/data directories and PATH.
  All eight installed measurement templates and both embedded font faces were
  present; HTML/XLSX export and orderly shutdown passed.
- Exported an all-section production fixture with every installed measurement
  template to HTML, PDF and XLSX without diagnostics or source-file changes.
  LibreOffice recalculation matched all 19 independent measurement outputs,
  including nonzero duct quantities, with no spreadsheet error cells. Checked
  all generated sheet-reference names, 91 HTML links and 163 PDF links to 51
  destinations across 16 pages. Inspected facing, analysis and wide measurement
  pages with Poppler and LibreOffice, including the two-row XLSX spacing.
- Release blocker confirmed: with no external renderer, the rebuilt frozen
  backend reports PDF unavailable and rejects PDF export. Supplying the venv's
  WeasyPrint 70 executable enables successful PDF export. Current packaging does
  not bundle that renderer or its native libraries; see the
  [audit finding](../code-quality-audit.md#2026-11-29-report-release-packaging-blocker)
  and [required renderer gate](../releasing.md#required-pdf-renderer-gate).
- Clean installed Linux/Windows packages, Microsoft Excel and native WebView
  were not verified. Source/runtime checks do not close those release gates.

## 2026-11-29 — Embed the required report renderer

Committed the preceding report/layout and release-audit work as `818a93d`, then
implemented the renderer packaging fix. Runtime requirements now pin WeasyPrint
70 and its full Python dependency closure. Packaged Linux backends expose a
renderer-only child mode; PyInstaller collects the native rendering libraries
and Python license metadata without loading the native PDF stack during normal
backend startup. Windows builds download the immutable upstream onedir release,
verify its pinned SHA-256 and embed the executable, support files and license.
PDF discovery prefers packaged resources before development/OS-managed CLIs.

Sidecar builds verify that Linux archives contain Pango, PangoFT2, HarfBuzz,
HarfBuzz Subset and Fontconfig, then export a PDF with no renderer on PATH.
The smoke test has bounded process-tree cleanup and isolated configuration.
Flatpak retains the CLI and now downloads the complete pinned runtime/build
closure, installs build tools separately, ignores SDK-installed package matches,
and checks native imports/PDF generation before building the application.
Release CI installs the required Linux rendering libraries before freezing.

- Full Python suite passed: 307 tests. The report suite passed 58 tests, including
  packaged command selection, Windows resource preference, version rejection,
  checksum failures, support-tree/license retention and cached archive reuse.
- Full Chromium suite passed: 133 scenarios and one optional performance skip.
  Frontend type/build, changed-file quality, docs and whitespace checks passed.
- `npm run bundle:backend` passed with no renderer on PATH. Archive inspection
  verified the five native libraries; loader diagnostics confirmed all five
  loaded from the extracted bundle. Frozen CLI checks rejected file/network
  assets. A real nested-process test confirmed build-check timeout cleanup.
- Built a local Linux `.deb` (45.75 MiB). Its extracted backend matched the final
  sidecar SHA-256 and independently passed PDF export with an empty PATH. This
  is extracted-package evidence on the development host, not a clean Ubuntu
  installation or proof of old-glibc compatibility.
- Downloaded and checked the upstream Windows archive against SHA-256
  `ab1151f210b4e6bb7aa7a79e91a67e8ddb760094c107bfda55241b6aaefe7d53`.
  Verified the complete 225-file executable/support/license payload. Windows
  execution and NSIS installation were not available locally; the native CI
  build now must pass the same isolated PDF-export check on Windows.
- Regenerated all offline source lists; Python inputs contain 28 checksum-pinned
  archives. Built the runtime C extensions without package-index access, first
  locally and then using the installed GNOME 51 SDK. A host-built Pillow copy
  could not load the GNOME runtime's different JPEG ABI; rebuilding in its SDK
  resolved that cross-environment verification failure, matching the manifest's
  intended build environment.
- Used the SDK-built dependencies in GNOME Platform 51 with network access
  disabled to render the all-section/eight-template fixture: 16 pages, no
  renderer diagnostics and 163 valid internal PDF links. Inspected the wide
  measurement output with Poppler. The whole Flatpak application/package and
  clean installed Windows/Linux desktops still need target-platform checks.
- Retained warnings: existing Vite chunk-size/terminal color notices and
  PyInstaller's cross-platform ctypes/obsolete pycparser table diagnostics.
  These did not prevent the frozen export or native-library loading checks.

## Formatted notes and custom facing templates — 2026-11-29

Added opt-in formatted HTML notes, reusable formatting controls and an editable
history-sheet starter based on the supplied structure. The reference document
was treated as formatting data, not instructions or program defaults. Existing
notes stay plain text. Custom facing HTML/CSS lives in program/project defaults
and saved report definitions, with escaped estimate placeholders and an embedded
logo field. One validator owns allowed markup, CSS scoping and offline assets;
Excel projects the same captured content into paragraphs, lists and tables.

Local verification on Linux:

- `.venv/bin/python -m unittest discover -s tests`: 312 tests passed. The quality
  checker regression intentionally prints a formatting failure for its invalid
  fixture; the suite itself passed.
- Focused report suite: 63 passed. After the final Excel table-order adjustment,
  `test_report_templates.py` passed its five focused cases again.
- Existing report settings tests now include custom facing source/CSS and an
  HTML notes section through Apply, no-op reapply, Undo/Redo and Save Copy/reopen.
- `npm run --prefix modern build` passed, including type checks. Vite's existing
  large-chunk advisory remains visible.
- Changed-file formatter/checker, documentation links/anchors and `git diff
  --check` passed.
- Generated a four-page custom-cover/history-notes/schedule PDF using the managed
  WeasyPrint CLI with no diagnostics. Inspected all four rendered pages. Adjusted
  the starter to prevent a collapsing first-heading margin from pushing the
  office block outside the printable page. Preview/browser checks cover both
  themes and a 700px viewport.
- Inspected exported Excel values, merged layout and unfrozen notes/cover sheets.
  Focused regressions cover literal formula-like text, inline emphasis, nested
  lists, oversized text continuation, unchanged snapshots, rejected active markup,
  invalid table/list structures, external assets and unsupported CSS.

The full Chromium run (`PLAYWRIGHT_PORT=1431 npm run test:e2e`) completed with
133 passes, one optional performance skip and one failure. The failure was a
strict test locator that matched both the existing Report details summary and
the newly nested custom-template summary. It now selects the direct summary.
An isolated rerun on port 1432 with a separate output directory passed both the
save/reopen scenario and the new author-template workflow (two tests). A final
single-workflow rerun also passed after waiting for generation to finish before
capturing the light/dark screenshots. This is a full run plus corrected targeted
reruns, not a clean full-suite rerun.

Installed native WebView, Windows and packaged application execution were not
exercised for this change.
XLSX intentionally preserves structure and text rather than browser CSS,
positioning or author-template images. The implementation remains uncommitted
pending the user's requested review.

## Markdown history notes follow-up — 2026-11-29

Following review, history notes now default to Markdown while the approved
facing-page HTML/CSS path remains in place. New notes/defaults choose Markdown;
nonempty older notes without a format stay plain text, and saved HTML remains
HTML. The optional history starter is editable Markdown. Toolbar controls insert
headings, emphasis, numbered/bullet lists, pipe tables and explicit center/right
blocks. Page tabs retain explicit print breaks.

The Markdown parser emits the existing presentation tree and passes through its
bounds/validation. Estimate expression output is protected during Markdown syntax
recognition, so work names containing newlines, pipes, stars, HTML or heading
markers remain literal. No new dependency or project schema migration is needed.
Excel consumes the same presentation and preserves block/table alignment.

Local evidence:

- Focused report suite passed 68 tests before the final loose-list numbering
  regression was added. The Markdown tests cover raw HTML as text, literal
  estimate fields, filters/conditionals, tables, alignment, lists, source round
  trips, old defaults, visible invalid-input errors and literal Excel formulas.
- Final complete Python suite: 318 passed, including blank-line list continuity
  and explicit starting numbers. A final focused Markdown run passed all six
  cases after strengthening the Excel starting-number assertion.
- Frontend type/build checks passed; the existing Vite large-chunk warning remains.
- The new real-backend browser workflow passed with Markdown notes, HTML/CSS
  facing source, preview, Apply/Reload, export, error recovery, dark theme and a
  narrow viewport. The final complete browser run on port 1431 passed 134 tests
  with one optional performance skip and no failures (7.6 minutes).
- Re-rendered the four-page example with the managed WeasyPrint CLI, with no
  diagnostics, and visually inspected all four pages. The Markdown-only table
  spacing keeps the history starter and signature on one page. Facing-page styles
  and source remain unchanged.
- Formatter, local documentation links and diff whitespace checks passed.

The supported syntax is a bounded notes subset rather than all CommonMark
extensions. Raw HTML is literal in Markdown; advanced HTML notes remain available.
Installed native WebView/Windows/package verification remains outside these local
checks. Changes remain uncommitted for the requested final review.


## Report templates commit and outstanding review — 2026-11-30

The owner authorized committing the implementation while explicitly retaining
review of default notes handling and Markdown. Facing-sheet implementation is
accepted. The [audit review scope](../code-quality-audit.md#pending-notes-review--2026-11-30)
and [roadmap](../roadmap.md#remaining-product-and-structural-work) track those open
items; the earlier successful test results do not imply owner acceptance.
Only review documentation changed during commit preparation. Documentation links,
changed-file quality and diff whitespace checks were rerun; app suites were not
repeated, and no development/test server was started.


## Report settings consolidation (2026-11-30)

Reports is the editor for the saved report definition. Project settings opens
Reports from a shortcut, and new projects seed the first edited definition from
program defaults. Existing saved definitions take priority. Projects with no
saved definition can still seed one from readable legacy estimate fields.
Validated edits use project undo and the working copy. Save publishes the file.

Local evidence:

- The full Python suite ran 318 tests successfully with two skips after setting
  `GIT_CONFIG_COUNT=0` for the test process. The first run inherited Git config
  overrides that caused a Git subprocess in `test_check_quality` to fail. The
  report cases cover legacy fallback, frozen saved values, explicit replacement
  of unreadable definitions, invalid template rollback and undo/save/reopen.
- Frontend type checking and the production build passed. Vite retained its
  large-chunk warning. The pinned Node dependency install ran in a temporary
  directory after an existing development server locked the workspace esbuild
  executable. Installed dependencies were restored from that staging directory.
- The first report-only Chromium run passed 18 of 19 cases. The stale-preview
  test used an ambiguous status locator after the edit status was added. The
  assertion now targets the preview status specifically.
- The full Chromium run on port 1426 passed 132 cases, including all 19 report
  cases, with one optional performance skip and two failures. The project-folder
  save case hit the documented backend stdin teardown race and passed on retry.
  The new-project settings case exposed the opening dialog moving focus out of
  Database notes. Project settings now focuses without the delayed entrance
  transition and waits for loaded values before enabling the fields. That case
  passed three consecutive reruns. The report shortcut and project notes layout
  tests passed again after the dialog fix.
- A focused Chromium run also verified that navigating between Schedule and
  Reports after returning to a project tab retains the preview.
- Changed-file quality, documentation links and diff whitespace checks passed.


## Measurement and notes layout (2026-11-30)

Measurement previews and exports put italic item remarks under their output
captions. For templates without a dedicated output column, remarks follow
the existing final-column total placement. The Measurements section can hide
its linked schedule descriptions while retaining records and links. Existing
definitions default to showing descriptions. Notes support separator-first
tables with ordinary body cells and per-column alignment.

The Python suite ran 319 tests with two skips, covering italic Excel runs,
linked description visibility and headerless Markdown alignment. Frontend type
checking/build, formatting and documentation checks passed. The layout and
reorder changes were also tested together in Chromium.


## Report reordering (2026-11-30)

The existing Chromium mouse-drag cases passed on both `b75838f` and `9dada3b`.
The autosave commit kept the drag handlers and native file-drop configuration
and introduced revision-driven settings reloads. A focused reproduction on
`9dada3b` showed that Undo reloads the report and clears a focused column
handle. The updated test uses real pointer gestures for both lists, then checks
that the handle still accepts keyboard reordering after Undo refreshes it.
The pointer implementation uses capture within each list and scrolls near the
pane edges.

A Windows WebView2 development shell reproduced the failed section gesture
with frontend checkouts at `86b0f16`, `b75838f` and `9dada3b`, using the same
native shell and separate disposable projects. The updated frontend accepted
a Schedule section drag, an Amount column drag, and Alt+Down immediately after
Undo in the same shell. This establishes the WebView failure before autosave
and the separate settings-refresh focus regression. The comparison did not
isolate which Windows drag event dropped the gesture.

All five focused Chromium cases passed, covering reorder, focus, and the
measurement and notes changes. The full Chromium run on port 1426 passed 134
tests with one optional performance skip (two workers, 12.2 minutes). The
frontend build retained its existing Vite large-chunk warning.


## On-demand report preview and PDF launch (2026-11-30)

**Generate preview** is the entry point for generating a preview. Browser tests
count preview requests across opening the view, editing settings, updating the
estimate, and returning to Reports. A current preview enables export for HTML,
Excel and PDF. PDF export finds and launches the distribution's renderer in the
export worker. Missing and unlaunchable renderers surface export errors and
preserve the destination.

- On a disposable copy of the supplied estimate, the median of five backend
  previews was 126 ms. Adding the former WeasyPrint version command to those
  same samples brought the median to 1.31 s. The generated HTML stayed 5.69 MB.
  Timing excludes desktop transport and iframe loading. The source file
  checksum matched before and after the test.
- A Chromium run with the same estimate and real Python backend measured
  2.30 s to load the initial iframe and 1.70 s on a repeat preview with a title
  change. The corresponding bridge requests took 307 ms and 194 ms.
- The Python suite ran 319 tests with two skips. The report export tests exercise
  successful PDF output, a missing renderer in the export worker, and renderer
  launch failure. Frontend type checking/build, changed-file quality, document
  links and diff checks passed. Vite retained its existing large-chunk warning.


## Visual report editing and wider settings (2026-11-30)

SunEditor 3.4.3 supplies the visual toolbar for the facing page and HTML notes.
Rich text and advanced HTML share the same source. Python prepares previously
saved basic markup through the report validator. CSS layouts, tables and complex
template syntax stay in the source editor. New shipped notes use rich text, and
saved notes retain their format. The sidebar expands beside preview and gives
the settings more height in narrow windows.

- On Windows, the full Python suite ran 320 tests with two skips. The test
  process excluded inherited `GIT_CONFIG_*` overrides after those overrides
  broke a Git subprocess in the first run. The focused Python test covers
  canonical markup, simple estimate fields, and source-only content.
- `npm ci --prefix modern`, the production build, changed-file quality checks,
  documentation link checks and `git diff --check` passed. The separate visual
  editor chunk is approximately 155 kB gzip. Vite flags it and the main app
  chunk under its existing size check. The offline Flathub npm source list was
  regenerated from the lockfile.
- The frozen Windows backend passed `bundle:backend`, including rich-text
  preparation, embedded fonts and a real PDF export without a host renderer
  on PATH. The first smoke run exposed an obsolete `pdf_available` lookup from
  before on-demand previews. The check now verifies the actual export.
- The Chromium report scenarios verified visual formatting, toggling HTML
  source without rewriting it, notes pagination and field substitution,
  advanced facing CSS, and the expanded layout in light and narrow dark views.
  The history-sheet test now checks the sample already shipped at branch head.
  The full Chromium run on port 1425 passed 134 tests with one skip and one
  failure. The plain-text notes case clicked Generate preview as autosave
  started. It passed on port 1427 after waiting for the visible autosave
  completion status. All 20 report cases passed across the two runs.
- Installed WebView and Flatpak runs were outside this verification.


## SunEditor formatting and table controls (2026-11-30)

The facing page and notes use SunEditor's built-in typography, paragraph,
table and horizontal-rule controls. The editor adapter translates table
wrappers and rule markers into report HTML. The backend normalizes literal RGB
colors and validates the table grid before preview or export. Excel maps text
size, color and emphasis, cell spans, fills, alignment and common borders.
Per-word highlights are retained in HTML and PDF.

- The full Windows Python suite ran 321 tests with two skips. The report
  template regression verifies color normalization, inline font attributes,
  worksheet rule borders, and merged, filled and bordered table cells.
- The focused Chromium scenario used the native font, color, highlight,
  rule and table menus. It set a 2 px colored border through Cell properties,
  reopened the source in the visual editor, edited another cell and checked
  that the border, rule and text formatting appeared in preview.
- The full Chromium run with three workers passed 131 tests, including all
  21 report scenarios. It skipped the optional performance case. Five workspace
  tests timed out while connecting the engine or switching to the database
  ribbon. All five passed on single-worker targeted reruns.
- The production build, changed-file quality checks, documentation links
  and diff checks passed. Vite retained its large-chunk warning. The lazy
  editor JavaScript is approximately 189 kB gzip with the additional plugins.
- The isolated Windows sidecar smoke passed with a styled facing page,
  embedded fonts and PDF export without a host renderer on PATH.

### Shared report rich-text editor (2026-11-30)

- The production frontend build passed with the existing Vite chunk-size
  warning. All 321 Python tests, changed-file formatting checks, and
  documentation link checks passed.
- Focused Chromium coverage verified aligned default-heading captions, the
  shared editors in Program Settings and Reports, direct Advanced HTML entry,
  the rich-text history-sheet starter, notes pagination, legacy Markdown
  editing, and report preview and save/reopen behavior. Reviewed the report
  editor in desktop light and narrow dark layouts.
- The full Chromium run passed 136 tests and skipped the opt-in performance
  case. The legacy Markdown regression was added after that run started and
  passed separately alongside the templated notes workflow.

### HTML-only report notes and sidebar expansion (2026-11-30)

- All 314 Python tests and all 21 focused report browser tests passed. The
  regressions cover the HTML preview and Excel path, preservation of unsupported
  report definitions through unrelated saves, click-to-expand for facing and
  notes fields, and manual narrowing.
- The production build, changed-file formatting checks and documentation link
  checks passed. Vite retained its existing chunk-size warning.
- The full Chromium run passed 135 tests and skipped the opt-in performance
  case. The measurement properties workflow timed out waiting for its numeric
  validation alert and then passed three consecutive focused reruns.

### Report section inclusion styling (2026-11-30)

The report browser suite passed 20 tests. The new styling assertion initially
failed because its locator could not find the heading, then passed on a focused
rerun with the corrected locator. It verifies that toggling inclusion changes
the heading styling in light and dark themes. Reviewed both themes, including
the narrow dark layout. The production build, changed-file formatting checks
and documentation checks passed. Vite retained its existing chunk-size warning.

The text-only styling follow-up passed the production build and the focused
light and dark theme toggle test. The initial browser attempt timed out
while connecting the calculation engine. The test passed on rerun.

The number badge follow-up adds an accent fill and border for included
sections. The focused light and dark theme test and formatting checks passed.

## Estimate adjustments (2026-11-30)

- The full Python suite passed all 315 tests. The adjustment regression covers
  chained percentages and subtotals, multiplication, rounding, invalid input,
  undo/redo, save/reopen, and the report and Schedule workbook exports.
- The production Vue build and changed-file quality checks passed. Vite
  retained its chunk-size warning. Chromium passed 137 workflows with the
  opt-in performance profile skipped. The browser suite used the Python bridge.
- The shared accumulator produced matching analysis rows and rates for 3,208
  DSR2023 and 2,124 DSREM2025 analyses compared with the branch baseline.
  Schedule and report totals agreed on all three bundled databases, including
  DSR2025HORTI, which has no analyses.
- Headless LibreOffice recalculated a 14.28 schedule subtotal to an adjusted
  estimate total of 36.00 in the report Abstract and Schedule worksheets and
  the Schedule workbook export. Installed native WebView testing was outside
  this run.

## Report subtotal and signoff layout (2026-11-30)

- The full Python suite passed all 316 tests. Coverage includes title
  visibility in HTML and Excel, default signoff order, saved heading
  compatibility, and right-aligned subtotal markup.
- Chromium passed 136 workflows with one opt-in performance profile skipped.
  The original reorder test assumed absolute section positions. Its corrected
  relative-order assertions passed in a targeted rerun alongside the Notes
  and Signoff composition workflow.
- Production Vue build, changed-file formatting and documentation checks
  passed. Vite retained its chunk-size warning.
- A locally rendered PDF confirmed right-aligned totals and inline signatures
  after Notes and after Abstract. Desktop and narrow Chromium report previews
  were inspected. Installed native WebView testing was outside this run.

## Shared Auto orientation and print preview (2026-11-30)

- The full Python suite passed 317 tests. A mixed-orientation PDF confirmed
  portrait and landscape page sizes and that the inline Signoff shared its
  landscape Schedule page. Excel tests covered the same Auto and explicit rules.
- Chromium passed 134 workflows before the initial run was interrupted. The
  remaining four workflows passed in a separate batch, with the opt-in
  performance profile skipped. The final print-preview workflow also passed
  against the production assets with the desktop content security policy.
  It covered the narrow layout, section navigation, zoom, reopen in dark mode,
  and PDF export directly after reviewing the print preview.
- Production Vue build, format and documentation checks passed. Vite reported
  its chunk-size warning. The regenerated Flatpak npm source list matched the
  package lock. Installed native WebView and Flatpak package checks were outside
  this run.

### Portrait defaults and print preview controls

- The shared Auto default now resolves to portrait for every section in both
  formats. The full Python suite passed 317 tests, and a rendered PDF confirmed
  portrait Schedule and Analyses pages and landscape inheritance for an
  inline signoff after an explicitly landscape section.
- Chromium verified the dedicated Print preview row, the page outline, and
  explicit orientation controls. The Reports suite passed 21 workflows.
  The typography workflow timed out waiting for autosave during that run
  and passed in its focused rerun. The production build and documentation
  checks passed.

## Scrolling report pages (2026-12-01)

- Generate preview now opens the PDF page stack in Reports. Chromium verified
  visible page borders, lazy canvas rendering, Fit page, zoom, section jumps,
  PDF contents links, and export from the in-pane preview.
- The full Python suite passed 318 tests, including the HTML fallback when the
  PDF renderer is unavailable. All 22 Reports workflows passed against the
  production assets with the desktop content security policy. The remaining
  116 Chromium workflows passed in a separate batch, with the opt-in
  performance profile skipped. The final Fit page default passed targeted
  browser checks and desktop and narrow previews were inspected.
- The production build, changed-file formatting and documentation checks
  passed. Vite emitted its chunk-size warning. Installed native WebView
  verification remains open.

## Schedule totals and regional template amounts (2026-12-01)

- The full Python suite passed 319 tests. Coverage verifies right-aligned
  adjustment headings and the same localized template amounts in preview,
  HTML, Excel and PDF. A rendered PDF confirmed 1.426.000,00 on the cover
  and in Notes under the German regional format.
- Chromium passed all 22 Reports workflows and 116 other workspace workflows.
  The opt-in performance profile was skipped. The Schedule adjustment
  workflow verifies left-to-right footer placement and undo/redo.
- The production build, changed-file formatting and documentation checks
  passed. Vite retained its chunk-size warning.

## Report row pagination (2026-12-01)

- A rendered schedule reproduced a long row starting on page 4 when
  page 3 had space. The regression confirms that the row now starts on
  page 3 and continues under the repeated table heading on page 4.
- All 320 Python tests passed, including the PDF pagination regression.
  Both focused Chromium preview and export workflows passed. Changed-file
  formatting and documentation checks passed.

## Windows Reports CI follow-up (2026-12-01)

- Windows CI now installs the pinned release PDF renderer for the backend and
  browser jobs. The renderer discovery assertions use resolved paths, and the
  PDF row test asks pdftotext for UTF-8. Windows backend, formatting and native
  checks passed on the subsequent run.
- Browser fixtures use resolved paths for export notices. The follow-up fixes
  wait for the new Schedule workspace before opening Databases and use the
  existing report render deadline for two preview assertions. The custom
  resource dialog uses the persistent dialog to avoid refocusing Description
  after the user starts editing a different field.
- All six focused Chromium workflows passed locally, covering the three picker
  keyboard paths, two report flows and custom resource entry. The production
  frontend build, changed-file formatting and documentation checks passed.
- The next Windows run cleared the previous browser failures and found two
  remaining test issues. The project navigation check now waits for the
  opened tab before returning to the original draft, and the GTK shortcut
  check uses the custom resource dialog's accessible close label. Both
  focused Chromium workflows passed locally.

## Installed report templates (2026-12-01)

- Moved application HTML/PDF markup and CSS into installed Jinja2 assets,
  including standard/custom-cover wrappers, contents, tables, analyses,
  measurements, notes, signatures and internal links. The Excel standard cover
  uses a JSON Jinja template for its literal rows. Formulas and typed cells keep
  their existing Python owners. Facing/history starters are raw imports of the
  same installed sources, preserving opt-in insertion and saved project content.
- Added the [developer editing guide](../features/report-templates.md) and a
  bounded [maintainability review](../code-quality-audit.md#2026-12-01-report-template-maintainability).
  Regression coverage checks starter compatibility with the bounded author
  renderer, escaping, undefined fields, reloads and loader path confinement.
- `.venv/Scripts/python.exe -m pip install -r requirements-dev.txt` succeeded.
  `npm.cmd ci --prefix modern` failed with Windows EPERM on a locked esbuild
  executable. `npm.cmd install --prefix modern --ignore-scripts --package-lock=false`
  restored the dependencies without changing manifests; it reported cleanup
  warnings for locked build-tool binaries and no dependency vulnerabilities.
- The final full Python command, `.venv/Scripts/python.exe -m unittest discover -s tests`,
  passed 325 tests with three symlink-privilege skips. Its process used
  `GIT_CONFIG_COUNT=0`: the initial run exposed missing empty Git config values
  inherited by Python subprocesses in the quality-tool test. That initial run
  also found a whitespace-specific CSS assertion after Prettier formatted the
  extracted stylesheet. Margin/footer checks now tolerate declaration spacing
  while retaining the same expected values. The focused author-template suite
  passed 11 tests with one of those symlink skips.
- Four pre-refactor captures (standard cover, custom cover/notes and single-/multi-output
  measurement reports) match the new report bodies after normalizing inter-tag
  whitespace and equivalent quote entities. CSS component tokens match after
  ignoring formatting whitespace. No estimate arithmetic changed.
- `npm.cmd run --prefix modern build` passed type checking and production build;
  Vite retained its large-chunk warning. `tools/check_quality.py --fix`, the
  subsequent check, `tools/check_docs.py` and `git diff --check` passed.
- `npm.cmd run --prefix modern bundle:backend` passed on Windows. The expanded
  isolated smoke check verified standard HTML and Excel covers, bundled fonts,
  custom-cover PDF export, and shutdown with no renderer on PATH. PyInstaller
  retained warnings about macOS framework imports in the cross-platform font
  inventory; no native Rust source changed. Clean installed packages, Linux
  builds and native WebView verification were not performed.
- `PLAYWRIGHT_PORT=1423 npm.cmd run test:e2e` from `modern/` completed with
  135 passes, one opt-in performance skip and three Reports failures: the PDF
  file poll and future-settings preview used five-second assertion defaults;
  the busy-preview case exceeded its 25-second wait. The history starter,
  custom cover, notes, measurement and other report workflows passed. Light
  and narrow dark report screenshots were inspected.
- An initial targeted rerun passed busy preview, reproduced the PDF file-poll
  timeout and hit the harness's five-second backend-startup wait in the
  future-settings case. Failed PDF teardown also reported the already tracked
  `write after end` race and a Windows locked `renderer.log` cleanup error.
  Failure artifacts were retained; application cleanup behavior was not changed.
- The PDF page-stack test now uses the existing PDF export scenario's 60-second
  completion wait and 90-second scenario allowance. The future-settings preview
  uses the same 25-second wait as other report previews. Their content, PDF
  signature, persistence and protection assertions remain intact.
- The final targeted command from `modern/`, with `PLAYWRIGHT_PORT=1423` and
  `GESTIMATOR_LOG_LEVEL=WARNING`, was
  `node node_modules/@playwright/test/cli.js test e2e/reports.spec.ts --grep 'scrolls through bordered|handle busy previews|preserve unreadable future' --output test-results/jinja-final-rerun --reporter=list`.
  All three cases passed in 47.2 seconds. This is targeted rerun evidence; the
  full browser suite was not repeated after the two wait adjustments. Final
  changed-file quality, documentation and diff checks passed.

## Estimate adjustment and report editor corrections (2026-12-01)

- Estimate adjustments share operation insertion and row controls with the two
  analysis template settings. The Schedule entry and dialog controls use the
  workspace theme. Calculation and undo still use the project editor.
- Rich-text edits write indented source while retaining inline spaces. Switching
  views preserves authored source. Both source and rich-text editors insert the
  reusable logo field. SunEditor toolbar tooltips no longer extend the report
  settings scroll area.
- Changed-file quality checks, documentation links, and the diff check passed.
  The production build passed with the existing Vite large-chunk warning.
- The focused Python run passed 13 tests, including logo validation, visual
  markup, and estimate adjustment calculations. The full Python run executed
  326 tests with three skips and one pre-existing failure. The shipped history
  starter test expects a `History` heading while the checked-in starter uses
  `Design & Scope`. That mismatch is present on the branch before this change.
  The final run used a process-local environment without the injected
  `GIT_CONFIG_COUNT` setting, which caused a separate Git error on the first run.
- The full Chromium run on port 1421 finished with 138 passes, one opt-in
  performance skip and one history starter scenario failure on the older
  toolbar assertion. The finished run covered the themed estimate adjustments
  and the new logo case. The desktop light and narrow dark editor screenshots
  were inspected. Installed WebView verification remains open.
- A focused browser rerun of the history starter scenario reached its original
  table assertion after updating the toolbar assertion for **Insert logo**.
  The test expects one notes table and the shipped starter on the branch has
  two. The separate rich-text, formatting, and logo browser cases passed.
- After a separate edit to the facing starter, the final editor rerun passed
  all three cases for expanded settings, HTML source formatting and logo
  insertion. That rerun included the final change to insert the logo field as
  an inline text node. The production build passed again.

## Locked report logos and compact calculation rows (2026-12-01)

- Rich text shows an atomic logo image with the current selection or a placeholder.
  The source still uses the report field. The shared HTML renderer also accepts
  bare logo fields in body text and applies the existing image validation limits.
- Shared analysis template and estimate adjustment rows use in-field hints and
  line up the move and delete controls with the inputs.
- Five focused Chromium cases passed. They covered logo insertion, undo and redo,
  source round trips, bare-field rendering, the default settings and compact
  adjustments. The production build passed with its usual Vite chunk warning.
  Changed-file quality, documentation and diff checks passed.
- Three focused Python tests passed. The final full Python run executed 327 tests
  with three skips and the existing history-starter heading assertion failure.
- The earlier three-worker browser run recorded 131 passes, one opt-in skip,
  the existing history-starter table-count failure and seven engine-startup
  timeouts. All seven startup cases passed on the single-worker rerun.

## Weighted inputs, live adjustment amounts and logo sizing (2026-12-01)

- Weighted additions accept fractions and explicit percent input. The estimate
  operation stores fractions directly. Report HTML and PDF format the fraction
  as a percentage, and Excel stores the numeric fraction with its percentage
  format. Existing stored estimate weights are interpreted as fractions.
- The wider adjustment dialog shows aligned draft amounts. Its read-only
  request checks the captured revision and runs the shared analysis
  accumulator. It returns amounts up to the first invalid or incomplete row.
- Fresh and reloaded rich-text logos share the same aspect-preserving size
  constraints. The editor discards widget-generated dimensions for locked logos.
- The frontend type and production build, changed-file quality, documentation
  links and diff checks passed. The build retained its usual Vite chunk warning.
  Regression coverage was updated for draft preview, report percentage output,
  aligned amounts and logo sizing. Test execution stayed paused at the user's request.

## Logo fields in rich text (2026-12-01)

- Rich text inserts and shows the editable logo field. It presents basic saved
  logo image tags as the same field and keeps styled images in source mode.
  Report preview and exports still resolve the field to the validated logo.
- The production build, changed-file quality, documentation and diff checks
  passed. The build retained its usual Vite chunk warning. Regression coverage
  was updated for field insertion, switching modes and rendering both source
  forms. Test execution stayed paused.

## GEstimator 3.2.0 Windows release candidate (2026-12-02)

- Compared the candidate with the published `v3.1.1` and the default branch at
  `0632b34`. The baseline's hosted quality run failed in Python and Chromium.
  The updated tests check the two tables actually shipped in the History
  starter and measure the PDF sheet while its canvas is repainted.
- Schedule page controls share their component with Resources. The ribbon's
  icon-only mode uses the shared ribbon layout and action styles. Report
  reset applies the canonical defaults through project history. Button help
  shares one overlay and supports pointer and keyboard access in both themes.
- Windows Python ran 329 tests with three skips. A rerun used a clean Git
  command environment after an injected configuration key broke a Git fixture.
  Ruff and Prettier changed-file checks, documentation links, the production
  Vue/TypeScript build, Rust formatting, five locked Rust tests, and locked
  Clippy passed. Vite retained its existing chunk-size warning.
- The final single-worker Windows Chromium run passed 141 scenarios and
  skipped the opt-in performance scenario. It covered Schedule paging and
  totals, both ribbon modes, button tooltips without pointer interception,
  report reset and undo, and report preview and export.
- The user manual screenshots ran in Chromium against the bundled sample
  project. The website passed checks for 53 local references and 14 PNGs.
  Website download links point to the latest published release and stores.
- `npm run --prefix modern bundle:backend` and the Windows x64 NSIS build
  completed. 7-Zip verified the installer archive. The extracted sidecar
  also passed `modern/check_bundled_reports.py` from an isolated directory
  with no renderer on PATH. The installer SHA-256 is
  `e8b119476d830c9345510c71e4703fc01037c763bb030b7f18ce7191f6de6d62`.
  Clean-machine installation and desktop PDF export remain pending.
- Package preparation is local. The Flathub branch has the candidate tag and
  regenerated source lists. Resolve the external commit pin from the published
  tag. Linux package builds, installed checks and store verification are
  deferred to Linux. The release, tags and website remain unpublished.

## Release workflow PDF dependencies (2026-12-02)

- Windows release tests now use the pinned standalone WeasyPrint renderer.
  The installer helper and renderer version check passed in a fresh Windows
  virtual environment. The report suite ran 80 tests with one skip, including
  both PDF tests that errored in the release run. The complete Python suite ran
  329 tests with three skips after clearing the local shell's injected Git
  configuration count, which caused an unrelated error on the first run.
- The Windows sidecar build and its PDF export check with an empty PATH passed.
  The Windows x64 NSIS installer built successfully and passed a 7-Zip archive
  check. The frontend production build passed with the existing chunk-size
  warning.
- On a disposable Ubuntu 22.04 WSL instance, the pinned HarfBuzz archive
  passed its checksum check and built with Jammy's Meson and compiler. The
  workflow's runtime probe loaded HarfBuzz and HarfBuzz Subset by soname, and
  PangoFT2 loaded in the same environment. Linux packages and the hosted
  release workflow were not run for this correction.
- Workflow syntax (`actionlint`), changed-file quality, documentation links
  and `git diff --check` passed locally.

## Ubuntu 24.04 release baseline (2026-12-02)

- The Linux desktop and Snap jobs target Ubuntu 24.04. The Snap uses core24
  and retains the GNOME extension and the DEB input. The release workflow uses
  Ubuntu's PangoFT2 and HarfBuzz Subset packages instead of compiling HarfBuzz.
- Workflow syntax (`actionlint`), changed-file quality, documentation links
  and `git diff --check` passed locally.
- The [manual release workflow](https://github.com/manuvarkey/GEstimator/actions/runs/46879879954)
  passed and produced the DEB, AppImage, NSIS installer, Flatpak and Snap. The
  Linux Python suite ran 329 tests with one skip, and Windows passed all 329.
  Both desktop sidecars passed the bundled PDF export check.
- On disposable Ubuntu 24.04 WSL, the installed DEB and AppImage
  (extract-and-run) opened under Xvfb. Both artifact sidecars passed PDF
  export, and the installed Snap passed PDF export through its confined
  shell. WSL's headless display did not confirm the Snap's visible window.
  The project owner confirmed the Snap was running normally.

## GEstimator 3.2.1 release preparation (2026-12-02)

- Verified matching npm, Cargo, Tauri, Snap and AppStream versions, the
  Snap's DEB input name and the in-tree Flatpak tag. Regenerating the
  Flatpak source lists produced no changes to the pinned dependencies.
- The frontend production build passed with Vite's existing chunk-size
  warning. Locked offline Cargo metadata, AppStream and desktop file
  validation, changed-file quality, documentation links and
  `git diff --check` passed locally.

## Estimator and backend boundary (2026-12-02)

- The Schedule, Reports and MCP summary use the engine's billable schedule
  rules. The standard workbook retains SUB ANALYSIS detail and excludes it from
  its total. LibreOffice recalculated both workbook exports to 14.28 without
  adjustments and 15.71 with a 10% adjustment, using a fixture with a nonzero
  dependency amount.
- The engine's batch rate operation matched the previous backend operation on
  all 7,216 schedule rates and 4,768 resource rates from the three bundled
  databases after a test perturbation. The legacy rate update differed on one
  DSR2023 resource and keeps its existing undoable implementation.
- The full Python suite passed 332 tests, including the application import
  check and engine-only template, calculation and rollback smoke test. The
  frontend production build passed with the existing Vite chunk-size warning.
  Chromium passed 141 workflows and skipped the opt-in performance scenario.
  The Linux sidecar rebuilt and passed its isolated bundled report check. A
  separate frozen-sidecar run verified rate refresh, undo and standard workbook
  export from a temporary working directory.

## README, manual and published release notes (2026-12-03)

- Added Reports and estimate adjustments to the README. Confirmed the standard
  workbook change against `v3.2.1` and documented the version boundary in the manual.
- `tools/check_docs.py` passed across 61 Markdown files. Regenerating the website
  manual passed checks for 53 local links, anchors and assets. `git diff --check`
  passed in both worktrees. The website update is on a task branch for review.
- Updated the published v3.2.1 release notes with the packaging details and a
  working manual link. Verified the published text and the list of five installer assets.

## User manual simplification (2026-12-03)

- Shortened the guide from 4,481 to 2,711 words and removed manual line wrapping within paragraphs and list items. Kept the existing section headings and 13 screenshots.
- `tools/check_docs.py` passed across 61 Markdown files. The regenerated website manual had no hard line breaks and passed checks for 52 local links, anchors and assets. `git diff --check` passed in both worktrees.

## README as the website homepage (2026-12-03)

- GitHub Pages can publish the repository README directly from the root of `master`. The legacy `manual.html` URL opens the GitHub-rendered user manual. The previous Pages source is available on `gh-pages` if the source setting needs to be restored.
- `tools/check_docs.py` and `git diff --check` passed. Chromium verified the legacy redirect with and without JavaScript and verified that section links are forwarded with JavaScript.

## Program Settings tab switching on older WebKitGTK (2026-12-05)

- GEstimator Snap 3.2.1 revision 58 froze after switching Program Settings tabs.
  The main process and Python backend remained alive, while WebKitWebProcess
  aborted with SIGABRT. A temporary crash tracer located the abort in
  `WTF::WeakPtr<WebCore::RenderBox>::operator*()` during render-tree removal.
  The installed GNOME runtime revision 153 supplied WebKitGTK 2.50.4. Updating
  that runtime to revision 184 supplied 2.52.6, and the user confirmed that the
  installed Snap stayed responsive.
- Program Settings now keeps its six section panels mounted and uses `v-show`
  to change visibility. This avoids repeated subtree destruction and preserves
  expanded controls while editing. Cancel still discards the dialog draft;
  opening the dialog again starts from saved preferences. Font enumeration
  remains lazy on the first visit to Appearance.
- A temporary native GTK/WebKit harness loaded the actual Vue dialog through
  Vite and used the real Python backend. With WebKitGTK/JavaScriptCore 2.50.4
  libraries from the old Snap runtime, the original component crashed on the
  second cycle through the six sections. The patched component completed 30
  cycles (180 tab selections), then three full dialog unmount/reopen cycles.
  This ran outside Snap confinement with the older libraries, without graphics
  or JIT overrides; it is source-level native evidence, not verification of a
  rebuilt or published Snap package.
- Added `programSettingsTabs.spec.ts` to exercise repeated section changes,
  draft values and expanded controls, keyboard tab navigation, and Cancel/reopen
  isolation through the real Python browser bridge. Its focused Chromium run
  passed. `.venv/bin/python -m unittest discover -s tests` passed all 332 tests.
  `npm run --prefix modern build` passed type checking and production bundling;
  the existing warning about chunks over 500 kB remains.
- Installed `requirements-dev.txt` into `.venv` and ran `npm ci --prefix modern`.
  Changed-file quality checks passed after `tools/check_quality.py --fix`.
  `PLAYWRIGHT_PORT=1428 npm run test:e2e` from `modern/` completed with 142
  passed and one skipped large-project performance test. Documentation checks
  and `git diff --check` passed. No Rust code changed, and no Snap package was
  rebuilt, installed or published for this source patch.

## Other app areas checked for the WebKitGTK crash (2026-12-05)

Read-only follow-up to the Program Settings fix. A temporary native GTK/WebKit
harness loaded the actual application through Vite, used the real Python
backend, and operated disposable `.eproj` fixtures and isolated XDG directories.
The native chooser/window/clipboard transport was adapted as in the browser
harness. The older run used WebKitGTK/JavaScriptCore 2.50.4 from GNOME Snap
runtime revision 153 outside confinement; comparison runs used host WebKitGTK
2.52.6. No product source code changed for these checks.

| Area | Operations on 2.50.4 | Result |
| --- | --- | --- |
| Main workspaces | 20 cycles through Schedule, Resources, Measurements, Analysis and Reports (100 view selections) | Completed without a renderer crash |
| Project Settings | 15 dialog open/cancel cycles with nonempty Markdown notes; six Write/Preview pairs each (180 tab selections) | Completed without a renderer crash |
| Project document tabs | 20 cycles between a project with Reports loaded and an empty tab (40 selections/remounts) | Completed without a renderer crash |
| Notes/signature editors | Six notes pages and six signature blocks, 15 cycles through each; 15 Advanced HTML/Rich text pairs in Notes; Cancel | Completed without a renderer crash |
| Table refresh | 30 matching/nonmatching search refreshes each in Schedule and Resources | Completed without a renderer crash |
| Rate discrepancies | 25 show/expand/collapse/clear cycles | Completed without a renderer crash |
| Attached database notes | 20 Library Manager open/expand/collapse/close cycles with nonempty Markdown notes | Completed without a renderer crash |
| Help and MCP | 15 open/close cycles each for About, Application manual and MCP configuration; GPL/tools/skill-library disclosures toggled | Completed without a renderer crash |
| Reports settings accordions | Open Report details, Page and typography and the ten section accordions, then select Schedule | Renderer aborted on the first cycle when leaving Reports |
| Reports facing-page editor | Repeated open, Advanced HTML, Rich text and close actions | Renderer aborted on the eighth iteration in this run |
| Program Settings facing-page editor | The same nested editor actions under Estimate defaults, with the outer-tab fix present | Renderer aborted on the second iteration in this run |

The Reports accordion and both facing-editor failures captured SIGABRT traces
with the same `RenderBox` weak-pointer assertion and upper render-tree frames
as the original Program Settings freeze. The repeated counts are observations,
not deterministic failure thresholds. A comparison run on 2.52.6 completed 12
Reports accordion/leave/return cycles and 15 facing-editor cycles in each of
Reports and Program Settings without a renderer crash.

Rapid rich-text editor replacement produced a nonfatal SunEditor warning that
an instance was destroyed before initialization completed. This also occurred
on 2.52.6 and is distinct from the captured WebKit abort. These checks do not
cover every project input, workbook chooser, PDF preview or export path, or a
rebuilt Snap under confinement. Temporary test pages and processes were removed.
Remaining compatibility findings are recorded in the
[quality audit](../code-quality-audit.md#2026-12-05-remaining-crashes-with-webkitgtk-2504).

## Report and facing-editor disclosure patch (2026-12-05)

- Added a shared CSS guard for `details` within Reports and Program Settings.
  It makes `::details-content` visible and hides closed body elements with
  `display: none`, behind a selector-support check. This avoids the older
  renderer's `content-visibility` path while retaining native summary keyboard
  behavior, the exclusive Reports accordion group, existing editor lifetimes,
  source conversion and persistence.
- A guard limited to the facing editor and Reports passed the editing loops
  but still crashed when cancelling Program Settings after facing edits. The
  final guard covers every disclosure in both affected containers. The actual
  source patch, without injected test CSS, completed 20 Reports accordion and
  Schedule/Reports navigation cycles and 25 facing-editor open/HTML/rich-text/
  close cycles in each host, including Program Settings Cancel. All three
  scenarios passed with both WebKitGTK 2.50.4 and 2.52.6. Native harness limits
  are the same as the preceding audit: actual application/real Python backend,
  disposable fixtures and isolated XDG state, outside Snap confinement.
- Added `reportDisclosureLifecycle.spec.ts`: three browser workflows exercise
  accordion exclusivity, repeated view changes, native Enter disclosure control,
  hidden body fields, facing source retention through editing-mode and close/
  reopen cycles, and Cancel isolation. A first run exposed an ambiguous test
  locator for nested summaries; the direct-child locator was corrected and the
  focused rerun passed all three tests. Inspected light/compact and dark desktop
  screenshots with the rich-text field in view; controls wrap and scroll within
  their owning panels.
- `.venv/bin/python -m unittest discover -s tests` passed all 332 tests.
  `npm run --prefix modern build` passed type checking and production bundling,
  retaining the existing warning about chunks over 500 kB. Changed-file quality
  checks passed after `tools/check_quality.py --fix`. An initial full Chromium
  run was interrupted by SIGTERM without a reported test failure. The clean
  rerun (`PLAYWRIGHT_PORT=1428 npm run test:e2e`, from `modern/`, in a managed
  user process) completed with 145 passed and one skipped large-project
  performance test. Documentation checks and `git diff --check` passed.
- No Rust/backend behavior changed and no patched Snap was rebuilt or published.

## Prepare GEstimator 3.2.2 (2026-12-05)

- Prepared the point release on `release/v3.2.2` from `ce099de`. Synchronized
  npm/root lock metadata, the Cargo package/lock, Tauri, Snap version and DEB
  filename, the in-tree Flathub tag and AppStream release date. Added release
  notes and linked them from the README and manual. The notes also cover the
  workbook subtotal correction in `f235c6d`, which is new since `v3.2.1`.
- Version-consistency checks and `cargo metadata --locked --offline --no-deps`
  passed. Regenerated the Flatpak source lists (1,039 Cargo, 142 npm, 28 Python
  sources); all remained unchanged because no dependency versions changed.
- Installed the pinned Python/build requirements and ran `npm ci --prefix modern`.
  The frontend build initially found stale dependencies in this checkout;
  after installing from the lock file, type checking and production bundling
  passed. The existing large-chunk warning remains. The Python suite passed
  all 332 tests. Changed-file formatting, documentation links, AppStream
  validation without network access, desktop-file validation and diff checks
  passed.
- `npm run --prefix modern bundle:backend` rebuilt the Linux frozen backend and
  passed its report smoke test with no renderer on PATH, including PDF export.
  This is a build-tree check on Ubuntu 26.04, not a clean installed-package test.
  Distribution Linux binaries continue to be built on Ubuntu 24.04 by CI.
- The already tested fix includes 145 passing browser workflows (one skipped
  performance test) and the native 2.50.4/2.52.6 checks recorded above. Hosted
  candidate quality checks and release package builds will be followed before
  reporting store publication. No new Windows installer or store revision has
  been verified at this preparation checkpoint.

- Candidate quality run `47514461068` found a Windows-only timing failure in
  the installed-template reload test: two immediate fixture writes could share
  the modification time used by Jinja's cache. The test now advances the edited
  file's timestamp explicitly; it retains the reload and path-rejection
  assertions and changes no application loader behavior. The tag was held while
  correcting this release-check failure.

## GEstimator 3.2.2 publication checks (2026-12-05)

- Tagged `v3.2.2` at `505d7df`. Hosted quality run `47515048206` passed all
  backend, browser, formatting and native jobs. Release run `47521028347`
  successfully built Windows NSIS, Linux DEB/AppImage, Flatpak and Snap.
- Verified the Snap Store reports `latest/edge` as 3.2.2, revision 59. Stable
  remains 3.0.1, revision 56; no stable promotion was performed. The GitHub
  draft contains all five distribution assets and the 3.2.2 release notes.
- Downloaded the CI-built Linux packages. The DEB metadata reports version
  3.2.2 and amd64. Its extracted frozen backend passed bundled PDF export with
  no renderer on PATH on Ubuntu 26.04. This is an extracted-package check,
  not a clean installed-target test.
- Launched the extracted packaged application with isolated settings and a
  disposable project against WebKitGTK 2.50.4. Its About dialog reports 3.2.2;
  60 Program Settings tab selections followed by Cancel passed. Five Reports
  facing-editor cycles and one full Reports accordion/navigation cycle passed.
  Further automation stopped on a stale AT-SPI application reference while the
  application and renderer processes remained alive; no additional cycles are
  counted. The broader source-level native checks are recorded above.
- The GitHub release remains a draft pending the clean-target installation
  and PDF export checks required by the release guide, including Windows.
  No installed Snap smoke test or external Flathub update was performed.

## DSR 2023 OM 02-E release fixes (2026-12-23)

- Regenerated the bundled database from the R1 archive. SQLite integrity and
  foreign-key checks passed for the bundle and both archives. Verified 3,229
  adjusted rates against the rounded OM 02-E factor and checked the 53
  analysis differences above ₹1. Item 5.48.3 was the only stored rate that
  changed compared with the previous bundle.
- The focused sub-analysis import suite passed. It covers the stored default,
  explicit recalculation and selected dependency placement for items 6.1.1
  and 19.7.1.1. It also verifies that 5.48.3 imports at ₹646.90 and that
  22.27A.2 retains its published-rate adjustment alongside its calculated rate.
- The HTTP reference estimate passed with explicit calculated-rate imports,
  preserving its original fixture total. A fresh conversion reproduced the
  bundled database byte for byte.
- A locally frozen Linux backend, run outside the checkout, passed DSR 2023
  schedule imports in both pricing modes and post-import rate recalculation.
  The bundle built with system Python 3.13 included the required renderer
  libraries and exported PDF with no renderer on PATH.
- All 342 Python tests passed on an isolated run. Changed-file quality checks,
  documentation checks and the production frontend build also passed. Vite
  reported its chunk-size advisory.
- The parallel Chromium run was stopped after four report tests timed out.
  A serial rerun passed the three database picker scenarios, the project
  navigation scenario and three of the four report scenarios. The remaining
  report-editor scenario passed when run on its own, both on the original
  commit and on the fixes branch. A complete hosted browser run remains
  pending.

## Prepare GEstimator 3.3.0 (2026-12-23)

- Used `cb6c98b` as the candidate base. It is nine commits ahead of
  `v3.2.2`, including the shared MCP estimating skills and the DSR 2023
  update. Hosted quality run `51395532240` passed all four jobs on the base.
- Updated the version metadata, release notes, AppStream and Flathub source
  tag. Regenerated 1,039 Cargo, 142 npm and 28 Python Flatpak source entries.
  The checked-in source lists matched the new output.
- The local production frontend build, documentation checks, desktop-file
  validation and Flatpak manifest generation passed. Vite retained its
  existing chunk-size advisory. The release workflow checks AppStream and
  runs PDF export using the installed DEB and Windows NSIS backends on
  separate runners.
- Candidate quality run `51400917692` passed. The DEB and AppImage passed
  packaged DSR 2023 pricing and PDF checks locally. Candidate release run
  `51400911931` passed the installed DEB checks. Its Windows installer exited
  successfully, but the smoke test looked in a caller-selected directory.
  The Windows check now uses the versioned uninstall registration to find
  the installed application before running the PDF check.
