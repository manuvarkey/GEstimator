---
name: electrical-measurement-estimation
description: Electrical installation takeoff for a GEstimator estimate (point wiring, circuit and submain wiring, sockets, switchgear and distribution boards, luminaires, fans, cables, earthing). Read before counting points or equipment, measuring wiring runs, matching DSR (E&M)/SOR items, or writing electrical measurements and BOQ items.
---

# Electrical measurement estimation

Follow the [Indian estimate basis](gestimator://skills/in/estimate-basis) and its shared estimate and measurement guides.

Use this skill to turn electrical layouts, schedules or model quantities into measurement lines and proposed schedule items. The project specification, the electrical specification the schedule follows and the full description of the adopted item decide what each item includes and how it is counted.

For a building lightning protection design or class-based takeoff, use [preliminary lightning protection](gestimator://skills/in/preliminary-lightning-protection-design). For design from loads, use [preliminary-lv-distribution-design](gestimator://skills/in/preliminary-lv-distribution-design). For a site route, use [external-electrical-estimation](gestimator://skills/in/external-electrical-estimation). Keep the single-line diagram revision, board, circuit, phase and destination in the takeoff notes. Reconcile outgoing ways to the board schedule and fixture counts to the room schedule. A 20 m multicore cable is 20 cable metres. Three separate single-core runs along the same path are 60 conductor metres. Apply that multiplier only to items paid per conductor.

## 1. Establish the basis

DSR (E&M) 2025 follows the CPWD General Specifications for Electrical Works Part I Internal 2023, Part II External 2023 and the other parts its notes list.
Read the WIRING notes on point classification, groups and twin control before counting points.
Record the project specification clauses that change counting or inclusions (wire size, conduit type, switch type, earthing).

## 2. Take off the quantities

Work location by location (block, floor, room or area):

- **Points (unit Point).** Count from the layout. A point is counted, not measured. Count by point type (light, fan, exhaust fan, call bell, socket where the schedule counts sockets as points) and by control arrangement. Under the CPWD Electrical Part I Internal 2023 specification (3.4.3 to 3.4.8), a group-controlled light, a twin-controlled light and a multi-push bell are counted differently, and socket wiring is measured per metre. Apply the rules in the [wiring reference](gestimator://skills/in/electrical-measurement-estimation/references/wiring.md).
- **Equipment (unit Each or Set).** Count luminaires, fans, switches, distribution boards, MCBs, isolators, RCCBs, sensors and earth electrodes from the layout and the schedules. Record the type and rating of each: wattage or efficacy band, sweep, current rating and poles, number of ways.
- **Runs (unit Metre).** Measure circuit wiring, submain wiring, socket wiring, cables and trays only where the item is per metre. Take the length along the conduit or cable route on the drawing, including drops and rises to the switchboard or equipment. Under the CPWD specification, exclude interconnections inside switchboards and any allowance for diversion or slack (3.3.2). State the route you assumed when no routing drawing exists.
- **Capacity units.** For an item "Per TR" or "Per HP", the quantity is capacity × number of units.

Before you add a line, read the item description and check what it includes. In the DSR (E&M), point wiring includes conduit, switch box, switch, cover and loop earthing. An SITC luminaire item includes installing and connecting the fitting. An "installation only" item excludes the equipment. A DB item is the empty board, and each MCB is a separate item. Give each excluded component its own line and never count an included one again.

Category references:

- [Wiring, points and sockets](gestimator://skills/in/electrical-measurement-estimation/references/wiring.md)
- [Distribution, cables and earthing](gestimator://skills/in/electrical-measurement-estimation/references/distribution.md)
- [Luminaires, fans and lighting controls](gestimator://skills/in/electrical-measurement-estimation/references/luminaires.md)
- [Standards register and verification status](gestimator://skills/in/electrical-measurement-estimation/references/standards.md)

When the user explicitly asks for a preliminary lighting design (no lighting layout exists), read the `preliminary-lighting-design` skill. Treat its fixture counts and layout as provisional inputs to this skill.

## 3. Design inputs and checks

Collect these inputs before measuring. If one is missing, name the quantity or item match it blocks. Continue with the quantities you can establish and list the gap in the draft.

| Input | What it decides |
|---|---|
| Lighting and power layouts | Point counts by type and room, socket positions, fan positions |
| Building type | The point wiring group in the DSR (E&M) (Group A, B or C) |
| Luminaire schedule | Fixture type, wattage, efficacy band, mounting, and whether supply is in the electrical item |
| Switching and control arrangement | Single, twin or group control; sensors and dimming; the number of normal and looped points |
| Wiring specification | Conductor size, conduit type (steel or PVC), surface or recessed, switch type (piano or modular) |
| DB and circuit schedules, single-line diagram | DB type and ways, MCB ratings and poles, RCCBs, circuit and submain sizes |
| Circuit capacity rule | Number of lighting and power circuits, so the number of circuit runs and MCB ways (NBCS 2026 Part D Section 2, 5.4.4.3; CPWD 3.10: a light circuit at most 800 W or 20 points) |
| Routing (conduit, cable, tray) | Lengths of circuit, submain, socket and cable runs |
| Equipment ratings | Fan sweep, exhaust fan size, sensor type, earth electrode type |

Checks before you present the draft:

- Point totals per room match the layout; group, twin and bell points follow the counting rules.
- Each lighting circuit stays within the adopted capacity limit; the circuit count matches the MCB ways.
- Every metre-based quantity states its route or its assumption.
- Supply and installation are neither missing nor counted twice (SITC against installation-only items).
- Each DB has its MCBs, RCCBs and isolators counted.
- Units match the proposed item, and the arithmetic in each line is shown.

## 4. Record measurement lines

Use these fields in the draft takeoff. Keep the measurement record description to the location or route needed within its sheet.

| Field | Content |
|---|---|
| Work | Short description ("light point, PVC conduit, modular switch") |
| Location | Block, floor, room or area |
| Count / dimensions | Number of points or items, or the run length breakdown |
| Unit | Unit of the proposed item |
| Calculation | The arithmetic, for example `2 + 4 = 6` or `3.5 + 12.0 + 2.5 = 18.0` |
| Deduction | Rarely needed; record any adjustment with its reason |
| Source | Drawing number and revision, schedule row, model element ID, design output or user statement |
| Assumptions | Any value not taken from a source, marked provisional |

The source field is independent of how the quantity was obtained. A layout count, a schedule row and a model export all enter the same line format. Use a Table of Points for each payable point type, such as normal or group-controlled points.

## 5. Match schedule items

1. For unknown codes, search with `search_items` using the work and its variant ("light point PVC conduit modular switch", "SPN MCB distribution board 8 way"). Children carry only the variant ("Group C", "36 watt"); the heading holds the specification.
2. Read candidates with `get_items`. Compare heading + child description, unit, specification and inclusions with the measured work.
3. Propose one payable item per measurement line and say why it fits. Mark it **ambiguous** when an input (building type, efficacy band, conduit type) decides between items. Mark it **unmatched** when no item fits. Never use a heading or a resource (basic rate) as a BOQ item.
4. Do not add GST, overheads, cartage or cess on top of a complete schedule rate.

## 6. Present, then apply on request

Present the draft for review as set out in the Indian estimate basis. Mark preliminary design quantities provisional.
