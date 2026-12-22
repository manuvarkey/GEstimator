---
name: estimate-preparation
description: Prepare a GEstimator schedule from database items. Preserve source categories, parent and child rows, and references in Remarks when importing or reusing items.
---

# Prepare an estimate from a database

## Match the work

Identify the adopted source in `get_state`. Use `get_state fields=compact` for later status checks. Read the overview and relevant category notes with `describe_source` once per attached database. Reuse these rules across items. Cite the book and edition from the overview.

- If the code is known, check it directly with `get_items`. Reuse an existing project item when its source and scope agree.
- Otherwise use a focused `search_items kind=schedule` query with the relevant category if known. Start with the default five results. If none fits, refine the query or try `limit=10`. Use the returned categories, parent codes and headings to shortlist variants.
- Compare shortlisted descriptions, units and inclusions with `get_items`, using `include=["parent"]` when needed. Only request `analysis` or `resources` for a selected code when the task requires its rate breakdown. Importing a matched item does not require fetching either first.
- Use `browse under=<parent code>` only if related variants remain unclear. Avoid scanning entire categories or repeating searches across sources.

## Preserve the schedule structure

- Follow the database categories unless the estimate needs a different grouping, such as separate contract packages. Keep each parent with its children under the chosen category.
- A standalone payable item stays a single row. For a parent with variants, keep the common description on the parent and each selected variant on its own child row, even when only one variant is needed. Never merge the parent and child into one item. Assign quantities and measurement links only to payable rows.
- When adding only 25 mm pipe to the estimate, include the “Pipework” parent and its “25 mm” child. If 40 mm pipe is also required, add “40 mm” as a second child of the same parent.

## Apply and check

For each write, pass the latest `if_revision`. Group related writes in `batch` and preview large changes where supported.

1. Present matches, quantities, assumptions and gaps for review. Apply when requested. Use `import_items kind=schedule` with `include_parents=true` for matched database codes. Import siblings together. Check existing parents before a later import to avoid duplicates. Use source codes for `qty` and the returned `code_map` for project links.
2. Check the imported category, parent links and Remarks against the source. Keep the reference written by Add from Database, the database project code followed by the original item code, even if the destination code changed. For a missing reference, add it once without erasing other remarks. If the database has no project code, use the original item code.
3. Use [measurement](gestimator://skills/shared/measurement) for measured quantities and [rate analysis](gestimator://skills/shared/rate-analysis) for requested custom rates. Keep unmatched work visible for review.
4. Check `get_summary` against the reviewed estimate and resolve discrepancies before saving. Use `project action=save_copy` for a new project and `save` for subsequent changes. Export a workbook only on request with `project action=export_xlsx`. Leave the export intact and report discrepancies. Imported SUB ANALYSIS dependencies have zero schedule quantity.
