---
name: civil-measurement-estimation
description: Civil building takeoff for a GEstimator estimate (earthwork, concrete, formwork, reinforcement, masonry, plaster and finishes). Read before measuring civil quantities from drawings or schedules, matching them to DSR/SOR items, or writing civil measurements and BOQ items.
---

# Civil measurement estimation

Follow the [Indian estimate basis](gestimator://skills/in/estimate-basis) and its shared estimate and measurement guides.

Use this skill to turn civil drawings, schedules or model quantities into measurement lines and proposed schedule items. Measure to the applicable part of IS 1200, the project specification and the full description of the adopted schedule item. Record the contract’s order of precedence. If two payment rules conflict and the contract does not resolve them, show both quantities and flag the disputed item. Establish statutory and local design requirements separately.

## 1. Establish the basis

For DSR 2023 the specification is CPWD Specifications 2019 Vol. I and II.

Record the project specification clauses that change measurement or inclusions (for example "plaster measured both faces", "formwork included in RCC rate").

## 2. Take off the quantities

Work drawing by drawing, location by location (block, floor, grid, room). For each work item:

- **Unit.** Use the unit of the adopted item. It normally follows IS 1200: cum for concrete and full-brick or thicker masonry, sqm for half-brick walls, formwork and plaster, kg for reinforcement. A compound unit ("cum per metre depth", "per bag of cement") means the quantity is that product.
- **Dimensions.** Measure net as fixed in place. Book length, breadth or width, then height, depth or thickness. Use the adopted trade rule for precision. For concrete, dimensions generally go to 0.01 m, areas to 0.01 sqm, volumes to 0.01 cum and slab thickness to 0.005 m (IS 1200 Part 2, 2.4.1).
- **Gross quantity first, then deductions.** Measure the gross element, then list each deduction as its own line with the rule that requires it. Record openings that fall below a deduction threshold too, marked "not deducted (threshold)", so a reviewer can check them.
- **Stages and conditions.** Keep work below and above ground or datum level separate where the item or specification requires it (IS 1200 Parts 2, 3 and 5, measurement in stages). Measure work in or under water, in liquid mud or in foul positions separately. Floor-level extras (for example DSR "above floor five level, for each four floors") are separate items for the same quantity.
- **Included or separately payable.** Before you add a line, check whether the item already includes the work. Use the item text, the specification and the category notes. Examples: a DSR RCC item excludes formwork, reinforcement and finishing. Brickwork includes raking out joints for plaster and building in lintel ends (IS 1200 Part 3, 3.1.1). Give each excluded component its own line. Never measure an included component again.

Work-category rules and their checks are in the references:

- [Concrete, formwork and reinforcement](gestimator://skills/in/civil-measurement-estimation/references/concrete.md)
- [Masonry](gestimator://skills/in/civil-measurement-estimation/references/masonry.md)
- [Plaster, pointing and finishes](gestimator://skills/in/civil-measurement-estimation/references/finishes.md)
- [Floor and roof layers, openings and bar schedules](gestimator://skills/in/civil-measurement-estimation/references/building-assemblies.md)
- [Earthwork](gestimator://skills/in/civil-measurement-estimation/references/earthwork.md)
- [Standards register and verification status](gestimator://skills/in/civil-measurement-estimation/references/standards.md)

## 3. Design inputs and checks

Collect these inputs before measuring. If one is missing, name the quantity or item match it blocks. Continue with the quantities you can establish and list the gap in the draft.

| Work | Inputs that set quantity or item choice |
|---|---|
| Masonry | Wall type and material (brick class, block), thickness, mortar mix, location (foundation, plinth, superstructure, floor level), wall lengths and heights, opening sizes and lintel or sill details, finish scope (plaster, pointing, exposed face) |
| Concrete | Element type (footing, column, beam, slab, chajja, stair), grade or nominal mix, design or nominal mix, location (up to plinth, above plinth up to floor five, higher), element dimensions, openings and embedded items, finish |
| Formwork | Contact faces of each element, slab thickness over 200 mm, beam depth 1 m and over, sloping or curved surfaces, exposed-finish requirement |
| Reinforcement | Bar bending schedule or detailing drawings, steel grade (Fe 500 TMT and so on), lap and chair rules of the specification |
| Plaster and finishes | Surfaces to be finished, plaster type, thickness and mix, both or one face, height above 10 m, ceiling or wall, paint system |
| Earthwork | Soil or rock classification, foundation plan and bottom levels, authorised working space, lift and lead, disposal location, filling material |

Checks before you present the draft:

- Every quantity can be traced to a drawing, schedule or stated assumption.
- Units match the proposed item, and the arithmetic in each line is shown.
- Deductions follow the threshold rules of the governing part. Openings below a threshold are listed and not deducted.
- Junctions are measured once (for example a column through a beam, or a slab over a wall).
- Each separately payable component has its own line (formwork, reinforcement, finishes, extras).

## 4. Record measurement lines

Use these fields in the draft takeoff. Keep the measurement record description to the location or route needed within its sheet.

| Field | Content |
|---|---|
| Work | Short description of the work ("230 mm brick wall, 1:6, superstructure") |
| Location | Block, floor, grid or room |
| Count / dimensions | No × L × B × H, as booked |
| Unit | Unit of the proposed item |
| Calculation | The arithmetic, for example `2 × 4.20 × 0.23 × 3.00 = 5.80` |
| Deduction | Negative lines with the reason and rule ("D1 1.0 × 2.1 opening > 0.1 sqm, IS 1200 Part 3, 4.1.4(b)") |
| Source | Drawing number and revision, schedule row, model element ID or user statement |
| Assumptions | Any value not taken from a source, marked provisional |

The source field is independent of how the quantity was obtained. A manual takeoff, a schedule row and a model export all enter the same line format. In the `_1_NLBH` template each record is No, L, B, H. Its total is the product of the non-empty fields. Enter a deduction as a record with a negative No.

## 5. Match schedule items

1. For unknown codes, search with `search_items` using the work, material, mix and location words ("brick work superstructure 1:6", "centering shuttering slab"). Results give the parent heading; children add only the variant.
2. Read the candidates with `get_items`. Compare the heading and child description, unit, specification reference and inclusions with the measured work.
3. Propose one payable item per measurement line. Say why it fits. Mark it **ambiguous** when two items fit or an input decides between them. Mark it **unmatched** when no item fits. Never use a heading, a resource (basic rate), a mortar or a sub-analysis as a BOQ item.
4. Do not add GST, overheads, water charges or cess on top of a complete schedule rate.

## 6. Present, then apply on request

Present the draft for review as set out in the Indian estimate basis.

For an early brief without structural drawings, use [concept quantities](gestimator://skills/in/civil-measurement-estimation/references/concept.md). Reconcile [shared building and site items](gestimator://skills/in/civil-measurement-estimation/references/package-interfaces.md) before combining BOQs.
