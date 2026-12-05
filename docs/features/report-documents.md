# Read-only report documents

Current workspace, saved definitions and export workflow, 2026-11-29. Navigation: [index](../README.md) ·
[backend](../architecture/backend.md) · [report proposal](../report-module-plan.md).

The Reports workspace composes abstract, schedule, analyses, resources, resource
usage, measurement abstracts, measurements, notes and signoff sections from immutable accepted-project snapshots. It previews and exports
standalone HTML, Excel and PDF with the bundled renderer. Custom facing-page
HTML/CSS and formatted notes are supported; Word template import remains future work.

Developer-owned layouts, styles, default covers and editable history/facing-page
starters live in the installed reporting template directory. See the
[template developer guide](report-templates.md) for file ownership, context values,
editing and packaging. User-authored sources retain the bounded syntax below.

## Request and response

`Service.call("report.document", params)` requires an open project and the current
integer `revision`. `specification` is optional and defaults to an empty object.
A stale/missing revision or a dirty analysis/measurement draft fails without
changing state. A `discard` flag does not bypass this read's draft protection.
Accepted but unsaved project edits are included; no save or recalculation occurs.
This is an internal desktop operation, not an additional public MCP tool.

[`ReportAppearance.vue`](../../modern/src/components/ReportAppearance.vue) owns
the typography inputs. The version-one specification accepts only:

| Field | Meaning |
| --- | --- |
| `schema_version` | Integer `1`; omitted means version one |
| `sections` | Ordered list of up to 20 section objects; omitted means abstract, signoff, schedule |
| `item_ids`, `category_ids` | Lists of up to 10,000 unique positive decimal-string database IDs; omitted/null means all; empty means none |
| `title`, `organization`, `reference`, `issue_date`, `office` | Plain text. Office supports multiple lines. |
| `logo` | Embedded PNG, JPEG, GIF, WebP or static SVG of up to 384 KiB |
| `facing_template`, `facing_css` | Optional validated HTML fragment and scoped CSS, up to 10,000 characters each; empty HTML uses the standard cover |

Each section has a unique `id` matching `[A-Za-z][A-Za-z0-9_-]{0,63}`, a supported
`kind` (`abstract`, `schedule`, `analyses`, `resources`, `resource_usage`, `measurement_abstract`, `measurements`, `narrative`, `signoff`), optional plain-text `title`, and optional
boolean `enabled` (default true). Narrative sections accept a `body` with up to six HTML pages.
A nonempty body requires `body_format: "html"`. Signoff sections accept an optional Jinja2 `signoff_intro`
of up to 10,000 characters. Instances retain their IDs, order and enabled
state, including repeated kinds with distinct IDs. Notes and Signoff accept
`show_title` to control the printed heading. The title still labels the contents
entry and any standalone worksheet. Sections also accept the bounded column/orientation settings described below. Templates are restricted to the facing page, notes and signoff fields below.
Only the validated presentation HTML/CSS subset is accepted in facing templates
and explicitly formatted notes. Unknown layout fields are rejected. Unsupported fields/versions,
malformed selections and IDs absent from the current project fail explicitly.
Item and category filters intersect; they never reorder the project rows.
IDs are local to the current project, so callers must not reuse them across files.

The response contains `schema_version`, `revision`, `project`, the normalized
`specification`, `schedule`, `abstract`, `total`, `analyses`, `resources`,
`resource_usage`, `measurements`, `estimate_subtotal`, `estimate_adjustments`, resolved `narratives` and resolved `facing` HTML. Disabled optional datasets are empty lists. Financial values are decimal
strings. Schedule rows include stable item/category IDs, parent ID, category,
code, description, unit, quantity, stored rate, amount and remarks. Parent code
and description are included for child context in measurement reports. Heading
amounts are null. Abstract rows contain category ID/name and amount.

Rows use project category and parent/child order. SUB ANALYSIS dependencies are
excluded from both sections, even if their stored quantity is nonzero. A heading
is included only when selected; selecting a child does not implicitly select its
parent. Headings have no amount. Each payable amount uses the engine's
`Currency(rate * quantity)` rounding, then the category totals and schedule subtotal sum those amounts. Stored schedule rates remain authoritative even if analysis results
differ. Categories with no selected payable rows have no abstract row.
Section visibility/order never changes the shared selected dataset or totals.

### Estimate adjustments

The project can apply an ordered series of analysis operations to its schedule
subtotal. The starting base and running total both equal the schedule subtotal.
The **Estimate adjustments** dialog shares the row editor used by **Default
analysis template** and **Library Modify & Add**. Use the operation buttons to
append rows. The inputs show in-field hints and the move and delete controls
sit on the same line as each row. A fixed amount column updates as you edit
the draft. The preview uses the schedule subtotal captured when the dialog
opened and applies the shared analysis calculations without saving. A dash
marks the first incomplete row and the rows after it.

| Operation | Effect |
| --- | --- |
| Weighted addition | Add a fraction of the current base to the running total. Enter `5%` or `0.05` for a 5% addition. Negative fractions deduct. |
| Subtotal | Use the running total as the base for subsequent percentages and multipliers. |
| Multiply | Multiply the current base and use the result as both the base and the running total. |
| Round | Round the running total using the analysis rounding convention. A later Subtotal uses the rounded amount as its base. |

For example, on a 1,000 subtotal, a 5% contingency adds 50. Insert a
Subtotal before an 18% tax to apply the tax to 1,050. The adjusted estimate
total is 1,239. A final percentage row contributes to the total even without
a following Subtotal.

The Schedule displays the adjusted total across the whole project in the same
bar as the adjustment editor, item count and page navigation. For a report
with an item or category selection, the same operations apply to the selected
schedule subtotal. Abstract and Schedule report sections show the adjustment
breakdown when rows exist. Report XLSX and the Schedule workbook export use
formulas linked to the applicable subtotal. The standard Schedule workbook
keeps SUB ANALYSIS rows visible and excludes their amounts from the total with
or without adjustments. The project stores weighted
additions as fractions. Reports label them **Percentage addition** and display
the fraction as a percentage in HTML, PDF and Excel. The `estimate_total`
template field uses the adjusted report total.


## Ownership and preservation

[`reporting/specification.py`](../../modern/backend/reporting/specification.py)
validates and freezes the definition.
[`reporting/document.py`](../../modern/backend/reporting/document.py) batch-reads
categories, schedule rows and project settings in one database transaction and
builds frozen dataclasses containing only immutable values. `to_dict()` returns
independent JSON containers. Later edits cannot alter an existing snapshot.
The runtime owner thread serializes this read with project operations.

No ORM models escape into the document. Generation never updates stored analyses, accepts drafts, changes quantities or
rates, creates identities, advances revisions, changes clipboard contents or adds
undo entries. The service retains its existing
draft/revision boundaries. Document generation never writes report settings;
explicit definition persistence is described below.

## Analyses, catalog and usage

The optional `analyses`, `resources` and `resource_usage` sections start disabled
in the desktop, preserving the original default report. Enable them through the
same section controls. The API's omitted `sections` default uses the
abstract/signoff/schedule list. Only enabled optional datasets are assembled.

[`datasets.py`](../../modern/backend/reporting/datasets.py) batches accepted
sequence/resource-entry/catalog reads and reconstructs detached engine models.
`ScheduleItemModel.evaluate_results` owns every analysis calculation. The report
preserves row order and group totals, Weight/Multiply factors, rounding, resource
adjustments/references, entry remarks and analysis notes. Each analysis includes
both `stored_rate` and `calculated_rate`; displaying a calculated rate never
updates its stored counterpart. Items without an analysis are omitted, as in
the existing analysis workbook. Headings and dependency-only schedule items do
not create analyses in this report.

Without item/category filters the resource section lists the complete stored
catalog in category/order sequence, including unused resources, matching the
existing resource workbook. With filters it lists resources directly referenced
by the selected payable analyses. Rows include basic rate, tax, discount,
reference and category. It does not replace basic rates with adjusted rates.

Resource usage always applies the selected payable schedule codes and excludes
SUB ANALYSIS quantities. It uses the engine's optional `get_res_usage(codes=...)`
selection, preserving the existing last-Multiply factor, rounding each entry's
quantity to four places before summing, and direct-resource semantics. It does
not recursively expand dependency resources or apply Weight rows to quantities.
Adjusted rates/amounts match the existing usage view. Usage amounts are not
promised to equal the estimate total, which can include analysis weights and
stored schedule rate overrides. No unrelated quantities are added together.

All values, including nested analysis rows, are frozen within the snapshot;
JSON output uses detached lists. The complete assembly runs inside one read
transaction on the runtime owner thread. Existing `get_res_usage()` callers keep
their whole-project behavior; an explicit empty code list returns no usage.

## Measurements and notes

Measurements are detached from accepted project data using the installed engine
and existing column/output labels. Sheets use category/item numbers such as
`1.1`, `1.2`, `2.1`; leading
uncategorised items use `1`, `2`, etc. Filtering preserves these project
positions, and repeated category names remain separate groups. Sheets retain their
category heading, description, template name, rendered record values, template
constants and independently labelled outputs with schedule code, description,
unit, quantity and link remarks. Quantities retain measurement-template rounding;
outputs with unlike units are never added together or applied to schedule quantities.

Without filters every sheet is included, including unlinked sheets. Item/category
filters include a whole sheet when at least one link targets a selected payable
schedule item. All outputs of that sheet remain visible, including other links,
so multi-output template records remain interpretable. Empty selections include
no sheets. Measurement models are loaded only when at least one of the two measurement
sections is enabled. Existing
report revision and dirty-draft guards also protect this read.

The **Measurement abstract** is initially excluded. It groups selected payable
items with linked measurements by schedule category. Each link contributes its
accepted quantity and unit, followed by a total for that schedule item.
`description_words` (0–500) and `description_lines` (0–50) retain both ends
of a shortened description. Lines are estimated using a fixed text width.
Zero leaves the corresponding limit off. Measurements accepts the same limits
for sheet captions and linked parent/item descriptions, including Excel output;
record descriptions and quantities remain unchanged.

PDF prints **Qty B/F** links to measurement sheets and italic **Qty C/o Page No.**
links back to abstract entries when the corresponding section is enabled.
Measurement sums and references occupy their corresponding template output columns;
an italic **Item No.** row links to the first enabled Schedule section.
Subitems retain their parent code/description even when only the child is selected.
Measurement details show each linked subitem beneath its parent. **Show item
descriptions** controls this schedule context and starts enabled, including in
older definitions. The measurement title, records, totals and links stay visible. The measurement
abstract prints a shared parent only before its first measured subitem.
The measurement abstract omits the unit on description-only rows, and numeric
measurement fields are right aligned even when their stored value is text. Repeated
sections link to the first enabled destination of the corresponding kind.
Continuous HTML uses measurement labels, and Excel uses worksheet links.
Measurement details show numbered records and separate output totals. Link remarks
appear in italics below their corresponding column captions in preview, PDF and
Excel. Where a template has no dedicated output column, remarks use the same
final column as the output summary.

Each narrative instance owns a bounded HTML and Jinja2 template in its section
`body`. Notes use the validated presentation subset described
[below](#formatted-notes-and-custom-facing-pages). HTML escapes
estimate values, and Excel writes literal cells. External assets are unavailable. Notes
and measurement settings follow the same project edit and stale-preview behavior
as other report fields.

## Report presentation

The report sidebar uses the analysis explorer's panel colors and heading style.
The **Expand settings** icon widens the editor beside the preview. In narrow windows it
gives the settings more height above the preview. Clicking inside a rich-text
field also expands the settings. Use **Narrow settings** to restore the compact
layout. The choice follows the open project tab.
Report details, typography and section settings share one accordion. Each section
keeps its inclusion badge and drag handle in the heading. Included headings use
the standard text color and an accent-filled number badge. Excluded headings use
muted text and a neutral badge. The section-kind
dropdown, Add section button, full-width **Reset report settings** button and edit status follow the list in the scrollable
area. Preview and export controls stay at the bottom of the sidebar.
Notes and signoff editors share equal-width Add/Remove actions in every host;
expandable default-heading groups have explicit spacing between fields.

[`ReportAppearance.vue`](../../modern/src/components/ReportAppearance.vue) owns
the typography inputs. The version-one specification accepts `font_family` (a plain family name up to
200 characters, default empty) and `font_scale` (a finite number from 0.6 to 2,
default 1). The desktop's **Report font** dropdown reuses `program.fonts`, the
existing system-font inventory. Empty selects bundled Iosevka with a monospace fallback. Saved unavailable families remain selectable and labelled; rendering
uses local fallback fonts when necessary. Fonts are not bundled in project files.
**Font scale (%)** scales body, tables, headings and running text together; it does
not change physical page margins. Values are validated in Python, and family
names are quoted as CSS strings so they cannot introduce markup/styles. Both
settings use the same project edit, Save, Undo/Redo and stale-preview boundaries
as other report settings.

All A4 print pages have **20 mm margins on all four sides**, including landscape
sections. HTML/PDF display the embedded logo at the top left of the facing page; organization
and office appear at the bottom left of the facing page. Consecutive analyses and measurement items
have additional space only when per-item pages are disabled. Separate item pages
omit the extra gap, including blank spacer rows in Excel. Grouped HTML/PDF resource
tables omit the redundant category column, including saved custom selections.
A ruled footer shows the organization or project name, GEstimator and page
count. PDF contents uses indented category and item entries with page numbers at
the right edge. The cover suppresses the running footer. The name of work is
one point larger than the base size on the cover and uses base size in the
sections. Schedule groups include category subtotals and the estimate total.
Resource and usage tables use category headings. Analyses show parent items
above sub-items. Analysis and measurement detail tables use the same compact
cell padding to conserve page space.
XLSX analyses end at their table total, without stored/calculated rate summary
lines. Continuous XLSX analysis items have two blank rows between them; separate
item pages omit that gap. Measurement totals remain on one line in HTML/PDF,
including the wide steel template.

HTML/PDF format monetary values using the selected regional number format or
system region. The desktop passes a numeric grouping profile, and Python
formats the captured Decimal strings without changing their values. Excel
retains numeric cells and uses the spreadsheet application's regional separators.

Column proportions follow field meaning across HTML/PDF and Excel: descriptions
receive most space, unit/code fields stay compact, amounts/quantities have room
for numeric values, and remarks/reference/category fields get intermediate
widths. Hiding or reordering columns redistributes their relative space. Variable
measurement tables use known field weights with equal fallback widths for
unrecognized template labels. No values or estimate calculations change.

## Columns and page orientation

Each section accepts `orientation`: `auto` (the default), `portrait` or
`landscape`. Explicit settings control that section's A4 PDF pages and Excel
worksheet orientation. Standalone HTML uses the same print CSS and a compact cover on screen. Cover and Contents
print in portrait. Auto uses portrait for all sections in both formats. Inline
signoff inherits the preceding included section's orientation in both formats.

The fixed tables accept `columns`, an ordered, nonempty list of unique keys:

| Section kind | Available keys, in default order |
| --- | --- |
| `abstract` | `category`, `amount` |
| `schedule` | `code`, `description`, `unit`, `quantity`, `rate`, `amount`, `remarks` |
| `resources` | `code`, `description`, `unit`, `rate`, `tax`, `discount`, `reference`, `category` |
| `resource_usage` | `code`, `description`, `unit`, `quantity`, `rate`, `amount`, `category` |

Omitted/null columns preserve existing defaults, including schedule remarks in
Excel and their omission in default HTML/PDF. Resource categories appear as
headings in HTML/PDF, with a category column available under Customize columns.
Explicit selections use exactly
the same chosen order in every format. Other section kinds reject non-null column
settings: analysis and measurement templates retain their complete structures.
Invalid, duplicate, unknown or empty selections fail before rendering.

[`tables.py`](../../modern/backend/reporting/tables.py) owns the validated column
catalog and shared projection of immutable row values. Column settings never
filter data or change totals. Schedule heading quantities/rates/amounts remain
blank. Excel retains numeric amounts and quantity precision after reordering;
a separate estimate summary remains visible even if Amount is omitted or moved
first. Literal text and existing escaping rules also apply to selected columns.

In Reports, expand a section header to configure its columns and page layout.
[`ReportSections.vue`](../../modern/src/components/ReportSections.vue) owns stable
instances, numbered enable buttons, keyboard/drag-handle ordering and adding/removing
sections (up to 20). A section's badge is a toggle button with `aria-pressed`;
there is no separate inclusion checkbox. Drag the handle or focus it and press
Alt+Up/Down. Customized columns use the same drag and keyboard controls.
Pointer dragging shows an insertion line before or after the target row and
scrolls near the edges of the settings pane. Keyboard focus follows the moved
handle and returns to it after a settings refresh when the row still exists.
**Add page or section** can repeat any section, including independent
signoff sections. Each instance retains its own title, body, columns, signatures
and pagination. [`ReportSectionLayout.vue`](../../modern/src/components/ReportSectionLayout.vue)
owns bounded column and orientation inputs. Save the project to persist edits.

## Estimate defaults, signature blocks and notes templates

**Program settings > Estimate defaults** sets the title, organization, reference,
office, logo, facing template, section headings, notes and signoff for new
reports. Set each estimate's issue date in Reports. **Open Reports** in Project
settings opens the report editor.

Reports loads the saved definition when present. Without one, it uses readable
legacy project defaults from `project_estimate_fields`, then program defaults.
The first valid edit stores the full definition, including the starting values.
Opening Reports or generating its initial preview leaves the file untouched.
The logo is embedded and independent of the source file. SVG logos support
static shapes, text and local paint references. The validator removes common
editor metadata and public doctypes and rejects scripts, external references
and entity declarations.

The initial order is Notes, Notes signoff, Abstract, Signoff, Schedule,
Analyses, Resources, Usage, Measurement abstract, Measurements. Notes and its
signoff are initially included when the default notes contain text. The default
Notes signoff follows the Notes inclusion toggle while the two sections are
adjacent and have the same inclusion state. Both signoffs continue from the
preceding section by default. Use **Start signoff on a separate page** to give a
signoff its own page or worksheet. **Show section title** defaults to on for
Notes and off for Signoff. **Show name of work** defaults to off for Signoff.
Existing saved signoff headings remain visible unless switched off. Inline
Excel signatures preserve the preceding table's geometry, orientation and
repeated rows. Each signoff supports one to six independent caption/body blocks.
Signoff introduction text renders using the notes template rules and appears above the blocks.

`each_item_page` applies only to analysis/measurement sections and defaults to
true for analyses and false for measurements.
Their items are grouped by category in first-occurrence order, with nested category
and item contents links in HTML/PDF. Measurement contents now has individual sheet
targets. Item captions use normal body size in bold. Per-item pagination inserts
PDF page breaks and Excel row breaks; a long item may continue beyond its first
page. Category captions stay with their first item. `show_name_of_work` defaults
to true except for Measurements, where it defaults to false, and adds the project
name below its heading. Explicit
saved values for these options are preserved.

Notes pages are edited in [`ReportNotesEditor.vue`](../../modern/src/components/ReportNotesEditor.vue).
Notes pages and signature blocks use numbered tabs. An editor can add up to six
of each and remove its current tab after the first. Form feed separates pages in
stored note text. Each starts a new printed page or Excel row break. Long text
can flow farther. Templates resolve once against the immutable captured
estimate. Fields include `project_name`, `name_of_work`, `title`, `organization`, `office`,
`reference`, `issue_date`, `estimate_total`, `item_count`, `category_count`.
Inserted `estimate_total` values use the selected regional digit grouping,
decimal separator and numerals in the facing page, notes and signoff.
Template comparisons still use the captured decimal string. The `logo` field
exposes the validated embedded image for HTML templates.
For example: `Work: {{ name_of_work }} — {{ estimate_total }}`. Jinja2 `if`
conditions and `upper`, `lower`, `title`, `trim`, `default` filters are supported.
The sandbox parser allowlists the AST before compilation; loops, calls, attributes,
imports, includes and arithmetic are rejected. Undefined fields/template errors
fail visibly. Note source is bounded to six pages, 120,005 characters total and 60,000
characters per page to retain older long pages. The editor caps new page input
at 20,000 characters. Templates allow 2,000 AST nodes and at most 100,000
resolved characters per signoff introduction. Signoff introductions are escaped in HTML and written literally in Excel. HTML-template substitutions are escaped before validating
the author markup; project values cannot introduce markup. Formatted output is
bounded to 1,000,000 characters per page to accommodate an embedded logo. Raw template
source stays in the saved definition. Project field values remain primitive text; only the allowlisted notes AST is compiled by Jinja.

### Formatted notes and custom facing pages

Notes and custom facing pages share the rich-text toolbar and an **Advanced HTML**
view in Reports and program estimate defaults. Both views edit the same HTML
source. Rich-text edits produce line breaks between blocks and indentation for
nested lists and tables. The advanced editor provides direct source entry and
keeps hand-edited whitespace when switching views. The facing page also provides
a separate CSS field.

New notes use rich text. **Insert history-sheet structure** inserts editable
headings, lists, a table and estimate placeholders on an empty rich-text page.
Saved report definitions with Markdown or plain-text notes are unsupported.
Reports preserves the stored definition until the user explicitly replaces it.

SunEditor provides headings, alignment, lists, emphasis, font size, color,
highlight, tables and horizontal rules. The table and cell menus provide border
styles, alignment, fill and cell merging. The editor pastes clipboard content
as plain text. Each HTML page must contain a complete fragment.

[`ReportFacingEditor.vue`](../../modern/src/components/ReportFacingEditor.vue)
provides rich text and an **Advanced HTML** view with separate HTML and CSS inputs
in Reports and program estimate defaults. The visual starter inserts common
estimate fields.
Empty content restores the standard cover. Project edits, undo and Save preserve
the source. The facing template replaces the cover only.

**Insert logo** places the reusable estimate logo field at the cursor in either
editor. Rich text inserts the editable text `{{ logo }}`. Advanced HTML inserts
`<img src="{{ logo }}" alt="Estimate logo">` and also accepts a standalone
`{{ logo }}` in the body. HTML and PDF resolve either form to the selected logo.
An empty logo omits the image. Excel retains the surrounding text.

The editor loads existing HTML through the read-only `report.editor.visual`
operation. Python uses the existing presentation validator and returns canonical
markup for the visual subset, presenting basic logo image tags as the editable
field. Custom markup, CSS and template logic open in source mode. Changing views
leaves stored source untouched. Preview and export resolve fields through the
existing report renderer.

[`markup.py`](../../modern/backend/reporting/markup.py) owns validation for
author HTML. Supported elements are layout containers, paragraphs, headings, emphasis,
line breaks, rules, nested lists, tables (up to twelve columns, with captions,
column widths, `colspan` and row-group-bounded `rowspan`)
and the validated estimate logo. Tags must balance, with valid table/list
structure, at most 32 nesting levels and 4,000 elements. Only class, validated
inline style, cell span, ordered-list start and logo image attributes are accepted. Scripts, event
handlers, links, frames, external assets and arbitrary image sources fail visibly.
Existing bounded Jinja fields, filters and conditionals apply to HTML source;
CSS is literal. Template errors do not change the project or publish output.

CSS accepts element/class descendant or child selectors, scoped to the custom
facing page. Its property allowlist covers typography, colors, spacing, borders,
tables, flex layout and static/relative/absolute positioning. Literal RGB and
RGBA colors in color and border declarations are normalized to hexadecimal.
At-rules, pseudo selectors, other CSS functions, URLs, escapes, `!important`
and fixed positioning are rejected.
Numeric CSS values are bounded to magnitude 10,000. The report's iframe CSP and
PDF data-only asset policy remain in force. The canonical property allowlist is
`PROPERTIES` in `markup.py`; unsupported properties fail rather than disappearing.

HTML and PDF share the validated layout. Excel maps headings, inline emphasis,
font size and color, paragraphs, nested lists, rules, and table cell spans,
fills, alignment and common borders to worksheets. Excel supports highlighting
whole cells. Per-word highlights appear in HTML and PDF. Long blocks continue
on subsequent worksheet rows.

Bundled Iosevka Regular/Bold faces and their OFL license live under
[`estimator/fonts/iosevka`](../../estimator/fonts/iosevka/README.md); the frozen
sidecar includes them. Default HTML/PDF embeds the WOFF2 faces as data URLs
for offline use. The bundled files omit WOFF2 table transforms to keep font
loading fast in the PDF renderer. Other selected families use the
system inventory. Excel stores the family name and needs that font installed in
its viewer; XLSX does not embed font binaries. Font assets count toward the
existing 10 MB standalone HTML bound. Jinja2/MarkupSafe are now runtime dependencies.

## Saved report definitions

`report.settings` requires an open project and the current integer `revision`.
It returns `{specification, defaults, warning, revision}`. An absent definition returns null
with no warning; invalid, oversized or unsupported optional data returns null
with a warning. Reads do not activate drafts or change data/history. They may
read the definition while a draft is open because no analysis/measurement data
is included. Unreadable definitions remain byte-for-byte unchanged on ordinary
open, unrelated edits, preview, Save and recovery.

`report.settings.apply` requires those same revision checks, a valid complete
`specification`, and no dirty analysis/measurement draft. A `discard` flag never
bypasses this protection. Python normalizes the version-one definition to JSON,
bounded to 1,000,000 UTF-8 bytes, and updates only the optional
`project_report_specification` project setting through `ProjectEditor.mutate`.
This creates one undo entry and marks the working project dirty. Writing the
identical normalized definition is a no-op. Failures roll back settings, revision
and history. The response returns the accepted definition and revision. Both
commands are internal desktop operations.

Saved definitions include facing fields and logo, section order/IDs/enabled state,
titles, notes, columns, orientation, font family, font scale, signoff text and
blocks, measurement description limits and pagination choices. Persisted `item_ids`/`category_ids` must be null
or omitted. Explicit lists, including empty lists, are rejected for persistence
until deletion/ID-reuse invalidation is implemented; transient report snapshots
still support their existing filters. The stored definition contains source settings and embedded logo bytes. Project format version/tables are unchanged.

Reports groups edits across a short idle interval into one project undo step.
Reset applies the canonical defaults for the project through the same write
path. The defaults come from the estimate defaults applicable to that project.
Undo restores the previous accepted settings. Reset replaces any pending
editor input with the defaults.
Save, navigation and preview generation flush pending edits. Validation failures
keep the input visible and the last accepted settings in the working project.
Correct the input or use **Discard pending edits**. Project Undo/Redo reloads
the accepted definition. A composition or project revision change makes the
previous preview stale. **Save project** (or Save Copy) publishes the accepted
definition through the normal project backup and conflict boundary.

Compatibility uses an optional key without a destructive migration. An
unreadable definition can be previewed using defaults. Choose **Replace
unreadable settings** and make a valid edit to replace the stored definition.
The backend requires explicit replacement permission for this write. See the
[project format](../architecture/database-format.md#project-settings-and-measurements)
and dated [validation evidence](../migration/validation.md) for preservation scope.

## Preview and export operations

`report.preview` returns the captured document and escaped standalone HTML
for callers that need HTML. **Generate preview** uses `report.preview.start`
to capture the current revision and render with the PDF export renderer.
Polling the background job returns the PDF, section destinations and diagnostic
warnings. The desktop loads the viewer on demand and rasterizes pages near the
scroll viewport. When the renderer is unavailable, the preview uses sandboxed
HTML so HTML and Excel exports remain available. Generated HTML has a 10 MB
limit. Changes to the report definition, project revision or number locale
mark the preview stale.

`report.export` accepts those inputs plus `format` (`html`, `xlsx`, `pdf`), a
native-selected `path` with matching extension, and the existing
`replace_selected` chooser flag. It captures a fresh snapshot and rejects stale
revisions/dirty drafts again after the chooser. It returns `saved`, `revision`
and a list of renderer diagnostic `warnings`. There is no cached-preview export
that could silently publish data from a different revision.

HTML and PDF share the same escaped layout. Excel uses numeric cells, literal
author text, worksheet links and internally generated formulas. Schedule
amounts and totals calculate from visible quantity/rate columns. The abstract
references corresponding schedule amounts when available. An analyzed
schedule rate links to its analysis when the calculated and accepted rates agree.
Stored overrides keep their accepted rates. Analysis resource rates reference
included catalog cells where available, including tax and discount. Analysis
rows follow the engine's previous-item and running-total rules. Measurements
sum captured record outputs, using visible quantities where they match engine
precision. Otherwise, the sheet includes editable input values beside the
print area. The measurement abstract references details and sums by billed item.
Measurement parents and subitems use the same font size. Excel main headings
span the visible report width, and analysis/measurement item descriptions span
the remaining table width with left alignment. Notes, analysis and measurement
worksheets have no frozen rows. Worksheet tabs use section titles, with invalid
characters replaced, names limited to 31 characters and duplicate names suffixed.
Measurement totals and references remain under their template columns; Excel
does not add a second measured-output table below each item.
The existing full-project workbook export remains available.

The desktop starts an export with `report.export.start`, which validates the
revision and draft guard and captures the snapshot on the project owner thread.
The renderer and file publication run separately using the captured values.
`report.export.status` returns progress or a terminal result. Project navigation
and editing remain available during rendering. PDF is offered alongside HTML
and Excel. Generating a current preview enables export.

Exports use the existing
[export publication boundary](../architecture/database-format.md#working-copies-save-and-recovery).
Chooser-confirmed replacement uses a staged sibling file on every platform,
so rendering failures preserve the previous destination. Requests without
`replace_selected: true` retain exclusive-create behavior. A selected project `.eproj` file cannot be an output destination because
its extension does not match any report format.

On PDF export, renderer discovery first checks the embedded Windows onedir renderer, then
the frozen backend's `--report-renderer` child mode. It also supports a trusted
`report-renderer/weasyprint[.exe]` beside the interpreter/backend, the interpreter's
sibling CLI and the system PATH for source-mode development and Flatpak.
Packaging supplies a compatible WeasyPrint version. The export worker launches
the renderer for the actual PDF render. It reports a clear export error if it
cannot locate or start WeasyPrint. Renderer paths come from the application and
development environment.

### Required renderer and bundling policy

WeasyPrint 70 or newer is a required application dependency for PDF reports and
must be bundled with every supported distribution, including its native libraries.
Users must not need a separate installation to export PDF. Development setup must
provide the renderer alongside the backend interpreter or through the system PATH.

Linux sidecars include WeasyPrint and the shared libraries collected by its
PyInstaller hook. A disposable renderer child uses the same sidecar executable;
normal backend startup avoids importing the native PDF stack. Windows builds
download the pinned upstream onedir archive, verify its SHA-256 and embed the
complete executable/support tree and license in the sidecar's `report-renderer/`
resource. No installer path or separate system renderer is required. Flatpak
installs the pinned Python closure offline, retains the CLI and uses its GNOME
runtime's Pango libraries. Its dependency build verifies native imports and a PDF.

Packaging is complete only after PDF export succeeds from the installed application
on a clean target without a separately installed WeasyPrint. Dependency manifests,
installer resources and offline package inputs must reflect the selected renderer
packaging route. `bundle:backend` now fails unless the resulting sidecar exports
a PDF from an isolated directory with no renderer on PATH. Clean installed
Windows/Linux package verification remains a release gate beyond this build check.

The shared managed CLI adapter receives UTF-8 HTML on stdin, permits only data
URLs, rejects redirects/failed assets, hides its Windows console and kills/reaps
the direct child after a 120-second timeout. It validates the completed PDF and
limits output to 50 MB and returned diagnostics to 16 KB. These are post-render
checks, not hard memory/disk quotas. Full cancellation/process-tree control and
installed renderer packaging still need release hardening.

## Desktop workspace lifetime

[`ReportWorkspace.vue`](../../modern/src/components/ReportWorkspace.vue) owns
composition, generation/export busy states and inline errors. Report requests
have explicit shapes in [`reportTypes.ts`](../../modern/src/reportTypes.ts).
The shell forwards Reports navigation through the existing draft guard and
retains native destination selection in the desktop adapter.

Users edit facing fields, enable/rename/reorder and repeat section instances and
manually generate a preview. The Reports pane shows bordered PDF pages in a
single scrolling stack. The initial **Fit page** setting fits every sheet at one scale. **Fit width**
fits the widest sheet, preserving the proportions of mixed orientations.
**Jump to section** and internal report links scroll to the PDF destination.
Generating a preview uses the PDF export renderer in the background and leaves
project files and export destinations untouched.
The standard or custom cover and the contents are always included. Analyses add per-item nested
contents links. The cover and contents use portrait pages. Repeated table headings and caption
break controls keep multi-page reports readable. A long data row can start in
the space after the previous row and continue below the repeated heading on
the next page.
Changing the definition or project revision visibly marks the preview stale and
disables export until regenerated. Section order controls both output order and
contents links. Python retains selection, rounding and validation authority.

KeepAlive retains settings/preview across view changes; document-local memory
retains them across project-tab switches. Replacing/closing a project clears
them. A fresh Reports workspace loads the saved definition from the working
project; an existing tab retains its unapplied composition until Reload
settings is chosen. Preview generation uses the existing shell busy state. Background export
shows an indeterminate indicator in the report sidebar and a completion notice. Cancellation of the native
save chooser leaves the composition intact and sends no export request.

Reports and Program Settings retain native `details`/`summary` controls. Their
scoped disclosure rules in [`style.css`](../../modern/src/style.css) hide closed
bodies with `display: none` instead of the native `content-visibility` behavior.
This avoids WebKitGTK 2.50.4 render-tree aborts when replacing rich-text editors,
closing settings or leaving Reports. Native keyboard operation and the Reports
accordion's exclusive `name` group remain intact. The rules are guarded by
support for `::details-content`; the author source and backend validation paths
are unchanged by this rendering workaround.

## Real-project rendering experiment

The optional [prototype](../report-module-plan.md#try-the-prototype) can consume
this snapshot using `--project /path/to/project.eproj`, optionally with
`--organization "Office name"`. It opens an isolated working copy through Service,
uses snapshot amounts directly, closes it, then renders the existing HTML/PDF
layout. Source files remain untouched. The CLI section chooser uses the initial
three section kinds; it does not yet expose the full specification editor.
The cover identifies accepted project data instead of demonstration quantities.

The older prototype template loader remains a development experiment; prototype
publication requires a fresh output directory. The application requires Jinja2
and the bundled WeasyPrint renderer under the
[renderer policy](#required-renderer-and-bundling-policy).
The application workflow has safe export/portal publication for its standard
layout and validated author templates. Cancellation, Word-template import and installed Windows renderer
verification remain gates in the proposal.

Regression coverage:
[`test_report_documents.py`](../../tests/test_report_documents.py) and
[`test_render.py`](../../tools/report_prototype/test_render.py),
[`test_report_exports.py`](../../tests/test_report_exports.py),
[`test_report_datasets.py`](../../tests/test_report_datasets.py),
[`test_report_customization.py`](../../tests/test_report_customization.py),
[`test_report_layout.py`](../../tests/test_report_layout.py),
[`test_report_templates.py`](../../tests/test_report_templates.py),
[`test_report_settings.py`](../../tests/test_report_settings.py) and
[`reports.spec.ts`](../../modern/e2e/reports.spec.ts).
