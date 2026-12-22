---
name: measurement
description: Record traceable quantities by location and work item, choose a measurement template, group related outputs and verify links to payable schedule items.
---

# Measure identifiable work

Use one record per identifiable location and work type at the finest level the source supports. Count fixtures by room, doors and windows by wing and opening type, and runs by circuit and endpoints. Keep separate records even when they feed the same schedule code. If only a floor total is known, retain that basis and flag missing detail. Never invent a room split.

Keep each description simple. If the floor has its own sheet or heading, write `Room 204`. Omit the item name already shown by the linked item. Record common sources and provisional assumptions once in the link remarks or takeoff notes. Identify exceptions where they occur.

Show useful breakups in editable numeric fields. For a circuit, write `DB to SB1 in Room 203` and enter `(1.5+6+1.5)` in the length field. Explain the rise, run and drop in the description only if the components are unclear. Leave calculated Breakup and Total fields to GEstimator.

Keep the dimensions, counts and deductions in linked GEstimator records so the total can be checked. For IFC, check units and storey containment, count placed instances and retain element IDs or identifiable ranges. Account for openings and junctions once.

## Numeric expressions

Send expressions as strings in editable numeric record fields. Keep useful calculations visible and use separate dimensional columns where available. Use parentheses, `+`, `-`, `*`, `/`, `//` (floor division), `%` (remainder) and `**` (power). Avoid `^`. Constants include `pi` and `e`. Functions include `sqrt`, `sin`, `cos` and `radians`.

For example, use `2*(1.5+6+1.5)` for two identical runs in one length field, `pi*0.3**2/4` for circular area, `sqrt(3**2+4**2)` for an inclined length or `6/cos(radians(30))` for a slope given its horizontal projection. Expressions allow up to 200 characters and exponents from −12 to 12. The template applies its own rounding.

## Choose a sheet

Use `get_measurements section=templates fields=compact` to compare templates. If the code is known, go straight to `get_measurements section=templates template=_1_NLBH` with the chosen code for editable fields, units and outputs. Reuse the definition for similar sheets. Prefer one sheet for related items measured at the same locations. Keep separate payable totals distinct.

| Template | Use |
| --- | --- |
| NLBH (`_1_NLBH`) | One item with a count, a length breakup or a product of dimensions. |
| LLLLL (`_2_LLLLL`) | Up to five related lengths with separate breakups and totals, linked in L1–L5 order. |
| NNNNNNNN (`_3_NNNNNNNN`) | Up to eight related counts with separate totals, linked in N1–N8 order. |
| nnnnnT (`_4_nnnnnT`) | Five count columns added into one payable total. |
| Table of Points (`elec_tableofpoints`) | Use for electrical points. Lights, fans, exhaust fans, call bells and other points sum to one item. Use a separate table for each payable point code. |
| Table of Steel Bars (`civil_steel_table`) | Use for reinforcement measured by bar. Check diameters, lengths and unit weights. |
| Rectangular and round ducting (`elec_ac_rect_duct`, `elec_ac_round_duct`) | Duct surface area from the matching section dimensions and lengths in mm. |

## Measurement categories

Measurement categories are headings that group sheets by floor, work package or phase. They are independent of schedule categories. Check `get_measurements` and reuse a suitable heading. If needed, create a heading in `edit_measurements` with a description and `ref` but no template. Set each sheet's `category` to the heading ID or same-call reference such as `$lighting`.

## Link and verify

1. Link to payable schedule rows, using the returned `code_map` for imported items. Review the breakdown and assumptions before applying requested changes.
2. Link outputs in column order using project codes. Skip an internal slot with `{"code":""}` and omit unused trailing links. Check each sheet's `category_id`, links and records with `get_measurements`. Reconcile column totals to the takeoff, run `recalculate what=quantities` with explicit rounding and check the linked schedule quantities and `get_summary`.
