# Editing report layouts

Current developer guide, 2026-12-01. Navigation: [index](../README.md) ·
[report contract](report-documents.md) · [development workflow](../development-guidelines.md).

Report HTML and PDF share the installed Jinja2 layouts in
[`modern/backend/reporting/templates/`](../../modern/backend/reporting/templates).
Start here to change printed text, markup, spacing or the editable starter pages.
Financial calculations, selections and validation remain in Python.

## Find the right file

| Change | Template or owner |
| --- | --- |
| Document metadata, footer and section wrapper | [`document.html.j2`](../../modern/backend/reporting/templates/document.html.j2) |
| Standard cover and custom-cover wrapper | [`cover.html.j2`](../../modern/backend/reporting/templates/cover.html.j2) |
| Contents and nested analysis/measurement links | [`contents.html.j2`](../../modern/backend/reporting/templates/contents.html.j2) |
| Page margins, colors, table spacing and print rules | [`report.css`](../../modern/backend/reporting/templates/report.css) |
| Font family and scale | [`presentation.css.j2`](../../modern/backend/reporting/templates/presentation.css.j2) |
| Fixed tables, headings, subtotals and column notes | [`table.html.j2`](../../modern/backend/reporting/templates/table.html.j2) |
| Fixed-section estimate total and adjustment breakdown | [`fixed_section.html.j2`](../../modern/backend/reporting/templates/fixed_section.html.j2), [`estimate_breakdown.html.j2`](../../modern/backend/reporting/templates/estimate_breakdown.html.j2) |
| Analysis captions and stored/calculated rate labels | [`analysis.html.j2`](../../modern/backend/reporting/templates/analysis.html.j2) |
| Category headings and per-item page breaks | [`item_groups.html.j2`](../../modern/backend/reporting/templates/item_groups.html.j2) |
| Measurement captions, properties, records and empty abstract | [`measurement.html.j2`](../../modern/backend/reporting/templates/measurement.html.j2), [`measurement_abstract.html.j2`](../../modern/backend/reporting/templates/measurement_abstract.html.j2) |
| Notes page wrapper and signature layout | [`notes.html.j2`](../../modern/backend/reporting/templates/notes.html.j2), [`signoff.html.j2`](../../modern/backend/reporting/templates/signoff.html.j2) |
| Internal item/page links and anchor markup | [`links.html.j2`](../../modern/backend/reporting/templates/links.html.j2) |
| Excel standard-cover row text and order | [`cover.xlsx.json.j2`](../../modern/backend/reporting/templates/cover.xlsx.json.j2) |
| Insert history structure | [`starters/history.html.j2`](../../modern/backend/reporting/templates/starters/history.html.j2) |
| Start from standard fields in the facing editor | [`starters/facing.html.j2`](../../modern/backend/reporting/templates/starters/facing.html.j2) |

The starters are imported as raw source by Vite through
[`reportNoteExamples.ts`](../../modern/src/reportNoteExamples.ts). Editing either
file updates the corresponding editor action without maintaining a second copy
in Vue or TypeScript. Starters are inserted only when requested. Changing one
does not replace existing project notes or custom covers. The facing starter
keeps its editable centered layout; the standard cover has its own print layout.

## Template inputs and rendering boundaries

[`html.py`](../../modern/backend/reporting/html.py) prepares the document shell,
section classes, formatted totals, analysis rows and contents labels.
[`html_measurements.py`](../../modern/backend/reporting/html_measurements.py)
prepares measurement records and cross-references.
[`html_tables.py`](../../modern/backend/reporting/html_tables.py) converts row
types into presentation cells. These adapters are the place to add a named value
when a layout needs more data. They consume the immutable snapshot described in
the [report contract](report-documents.md#ownership-and-preservation).

The shell receives `document`, its `spec`, and `sections`. Each section view has
`section`, `css`, `item_pages`, `body`, `contents_kind` and `contents`.
Table templates receive headings, prepared rows, numeric/description column
indexes, widths, totals and heading notes. Amounts are already regionally
formatted strings. Templates display these values; they do not calculate them.

Installed layouts are developer-owned code. Their loader supports includes,
macros and loops, rejects paths outside the installed directory, and fails on
undefined fields. HTML text and attributes are automatically escaped. Only
generated table/section fragments, validated author HTML and prepared CSS are
marked as trusted in the Python adapters. Do not mark project strings as trusted
or add `safe` filters to fix escaping problems.

Project-authored cover, notes and signoff sources still use the bounded renderer
in [`narrative.py`](../../modern/backend/reporting/narrative.py), followed by the
existing presentation validator where appropriate. They cannot include installed
files, call functions or use loops. Keep starter templates within that same
[author syntax](report-documents.md#formatted-notes-and-custom-facing-pages).
Project text containing Jinja syntax is rendered as text, never compiled again.

The Excel cover template emits a JSON list of literal row strings. Use `tojson`
for every substituted field so quotes and newlines survive. The workbook writer
stores those strings as literal cells. Other Excel sections retain their typed
cell layouts, formulas, links and print settings in
[`workbook.py`](../../modern/backend/reporting/workbook.py) and
[`workbook_formulas.py`](../../modern/backend/reporting/workbook_formulas.py).
HTML layouts do not define spreadsheet formulas. Custom cover/notes content
continues through the shared validated markup-to-cell adapter.

## Edit and verify

1. Change the smallest relevant template or stylesheet. Preserve IDs and link
   targets used by contents and printable cross-references. Be careful with
   whitespace inside descriptions and notes: their CSS preserves line breaks.
2. Preview a representative project, including long descriptions and both page
   orientations. For shared table or measurement changes, inspect totals and
   cross-references as well as captions. Use the existing report regression
   tests for layout extraction; add focused coverage when behavior changes.
3. Follow the [testing guide](../testing.md). The pinned Prettier formats
   `report.css`; Jinja files use readable markup and explicit whitespace control
   because the repository has no Jinja formatter dependency.
4. Rebuild the frontend for starter changes and the sidecar for all installed
   asset changes. [`bundle_backend.py`](../../modern/bundle_backend.py) includes
   the complete directory. Its isolated PDF smoke check exercises template
   discovery outside the checkout. Installed-platform checks remain release work.

Source-mode backend rendering reloads changed template files on the next render.
The frontend dev server watches raw starter imports. Packaged applications use
their bundled copy; editing source does not modify an already built executable.

## Other developer adjustment points

| Intent | Start here |
| --- | --- |
| Initial report section order, headings, inclusion and signature defaults | [`estimate_fields.py`](../../modern/backend/reporting/estimate_fields.py) |
| Section choices and labels in the report editor | [`ReportSections.vue`](../../modern/src/components/ReportSections.vue), [`reportTypes.ts`](../../modern/src/reportTypes.ts) |
| Supported report fields, bounds and per-section defaults | [`specification.py`](../../modern/backend/reporting/specification.py) |
| Available columns, labels and proportional widths | [`tables.py`](../../modern/backend/reporting/tables.py) |
| Orientation and inline signoff behavior | [`layout.py`](../../modern/backend/reporting/layout.py) |
| Report input controls and editor behavior | [Report workspace ownership](report-documents.md#desktop-workspace-lifetime) |
| App colors, type sizes and spacing tokens | [`theme.css`](../../modern/src/theme.css), [UI guidelines](../ui-guidelines.md) |
| Reusable UI styling and controls | [`style.css`](../../modern/src/style.css), [frontend ownership map](../architecture/frontend.md#ownership-and-module-map) |
| App behavior, commands, defaults and validation | [Backend ownership map](../architecture/backend.md#ownership-and-module-map) |

Keep follow-up refactors focused on one owner. The remaining opportunities and
limits are recorded in the [quality audit](../code-quality-audit.md#2026-12-01-report-template-maintainability).
