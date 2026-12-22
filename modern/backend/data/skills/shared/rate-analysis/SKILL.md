---
name: rate-analysis
description: Prepare or adapt a rate analysis by finding suitable project items, schedule analyses and library resources before creating custom rates.
---

# Rate analysis

1. Read `get_state` and use the project, attached `sources` and relevant `available_sources`. Use an attached ID or the returned library `path` as `source`. Read the source overview and relevant category notes with `describe_source`.
2. For unknown codes, use a focused `search_items kind=schedule` query for the work or significant component. Select the matching item by description, parent, unit, specification, inclusions, source date and rate basis. For building demolition, for example, check concrete, masonry, handling and disposal separately. Once selected, request only the details needed through `get_items`. Use `include=["analysis"]` for the calculation and add `"resources"` only when resource definitions are needed.
3. Adapt a suitable project analysis with `upsert_items` and `duplicate_from` if the original item must remain available. For a library item use `import_items` and read its `code_map`. Update the imported or duplicated analysis with `edit_analysis`. When copying criteria or prices, record what changed and why. Retain distinct compatible components as measured items when the estimate calls for separate items.
4. When creating a fresh rate analysis, use the user-configured default analysis template. Preserve its resource groups, calculation sequence, multipliers, overheads and rounding rules. Populate the appropriate groups with resources and their consumption quantities. Modify the default structure only when explicitly requested or justified by the adopted specification. Do not apply additional multipliers already included in the template.
5. Search `kind=resource` for labour, plant and materials in the project and relevant rate libraries. Add accepted resources to an analysis with their code, source and quantity, omitting `rate` so GEstimator resolves the existing definition. Create custom resources for remaining gaps. Record each assumed price with its currency, unit and basis. Match quantity units to each resource's rate unit.
6. State the quantity basis of the analysis and how it converts to the schedule unit. Use one `edit_analysis` with ordered `ops` per item. Address existing rows and resource lines with `r0` and `r0:0`. For new groups, add a `ref` and use it as the resource insertion ID. Add allowances, overheads, taxes or credits only where the adopted basis calls for them and avoid counting included costs twice.
7. Present the proposed analysis and assumptions for review. Use `preview: true` to check the rate before applying if needed. Group related edits in one `batch` where appropriate. Verify totals with `get_summary` and save the project separately.

The MCP text result includes the response data for clients that only display text. Read tool errors and their hints before retrying. Use typed reads for discovery and inspection.
