"""Update project_metadata (database notes) concisely for MCP AI agents and users.

Follows GEstimator's spreadsheets/DSR2023/database_notes.md style:
- Operational overview only (no amendment audit logs, script paths, or PDF typo histories).
- Those development details live in the workspace README.md and DSR_2023_AMENDMENTS_NOTES.md.
- Keeps project_name = 'DSR 2023' on both variants (per user decision).
"""

import sqlite3

NEW_SH27_SECTION = """
## Category: ENERGY EFFICIENT BUILDINGS AND TECHNIQUES

Thermal insulation and ECBC-2017 glazing systems.

- **27.1 Under-deck ceiling insulation** (`27.1.1`–`27.1.10`, sqm): closed-cell XLPE Class-O self-adhesive foam slabs with factory aluminium foil facing (density >= 25 kg/m3), 9 mm to 150 mm.
- **27.2 Cavity wall insulation** (`27.2.1`–`27.2.9`, sqm): closed-cell XLPE Class-O foam slabs with both-sides aluminium foil facing, 9 mm to 125 mm.
- **27.3 Double glazing units** (`27.3.1`–`27.3.6`, sqm): hermetically sealed 6 mm reflective toughened + 12 mm air gap + 6 mm clear toughened glass, selected by ECBC-2017 climate zone and latitude band.
- **27.4 Vision glass panels** (`27.4.1`, sqm): 6 mm heat-strengthened reflective soft-coated glass (VLT 30–50 %, SHGC 0.35–0.50, U 3.9–5 W/m2K).
"""


def _replace_once(text: str, target: str, replacement: str) -> str:
    return text.replace(target, replacement, 1) if target in text else text


def apply_metadata_updates(db_path: str, variant: str = "published"):
    """Update project_metadata concisely for 'published' or 'om02e' variant."""
    con = sqlite3.connect(db_path)
    cur = con.cursor()
    row = cur.execute("SELECT value FROM projecttable WHERE key='project_metadata'").fetchone()
    text = (row[0] if row else "").replace("\r\n", "\n")

    # Strip any earlier Amendments Applied footer (moved to workspace README.md)
    for marker in (
        "## Amendments Applied (DSR 2023 / DAR 2023 Correction Slips",
        "## Amendments Applied — Published / Reference Variant",
        "## Amendments Applied — Uniform OM 02-E Variant",
    ):
        if marker in text:
            text = text.split(marker)[0].rstrip()

    # 1. About section — concise & MCP-ready
    for old_book in (
        "Effective from 16-10-2023, including corrections up to 10-11-2023.",
        "Effective from 16-10-2023; **amended with all CPWD DSR/DAR 2023 Correction Slips up to CS 12 / DAR CS 11 (04-08-2026)**. "
        "**Published / Reference Variant:** keeps printed DSR 2023 book rates (see `DSR2023_OM02E.eproj` for the uniform OM 02-E GST-at-end variant).",
        "Effective from 16-10-2023; **amended with all CPWD DSR/DAR 2023 Correction Slips up to CS 12 / DAR CS 11 (04-08-2026)**. "
        "**OM 02-E Variant:** all rate analyses converted to the uniform OM 02-E (08-08-2024) GST-at-end cascade (~0.973 × original rates).",
    ):
        text = _replace_once(text, old_book, "Effective from 16-10-2023, amended up to CS 12 (04-08-2026).")

    old_rates_lines = (
        "- **Rates as printed:** codes, units and schedule rates are those of the printed DSR 2023.",
        "- **Rates as printed:** codes, units and schedule rates are those of the printed DSR 2023 and its issued correction slips.",
        "- **Rates basis (OM 02-E variant):** codes and units follow DSR 2023 (as amended up to CS 12); schedule rates are calculated live from the OM 02-E cascade (`+1 % WC -> +15 % CP & OH -> +1 % Cess -> +18 % GST`). See `DSR2023.eproj` for original printed book rates.",
    )
    new_rates_line = (
        "- **0.973 factor applied (OM 02-E):** Schedule rates of eligible items (original DSR 2023 and amendments published on the old GST-first cascade) have been multiplied by **0.973** (rounded to 0.05) per CPWD OM `158/SE(TAS)/GST/2024/02-E` (08-08-2024). Items already published on the new cascade (`9.162A.1–F.1`, `12.67–12.68`), percentage items, `MORTARS`, and bare `SUB ANALYSIS` items are unchanged."
        if variant == "om02e"
        else "- **Rates as printed:** codes, units and schedule rates are those of the printed DSR 2023 and its issued correction slips."
    )
    for old_r in old_rates_lines:
        text = _replace_once(text, old_r, new_rates_line)

    # 2. Analysis structure — match the active cascade in this database
    new_ana_line = (
        '- **Analysis structure** (OM 02-E, 08-08-2024): materials and labour (W), add 1 % water charges (X), add 15 % CP & OH (Y), add 1 % cess (Z), add 18 % GST, round to 0.05 ("Say").'
        if variant == "om02e"
        else '- **Analysis structure** (DAR 2023): materials and labour (W), add 1 % water charges (X), add GST on works contract by the multiplying factor 0.2127 (Y), add 15 % CP & OH (Z), add 1 % cess, round to 0.05 ("Say"). (Correction slips `9.162A.1–F.1` and `12.67–12.68` follow the OM 02-E order: `+15 % CP & OH -> +1 % cess -> +18 % GST`.)'
    )
    for old_a in (
        '- **Analysis structure** (DAR 2023): materials and labour (W), add 1 % water charges (X), add GST on works contract by the multiplying factor 0.2127 (Y), add 15 % CP & OH (Z), add 1 % cess, round to 0.05 ("Say").',
        '- **Analysis structure** (DAR 2023, published reference): original DAR 2023 uses materials and labour (W), add 1 % water charges (X), add GST multiplying factor 0.2127 (Y), add 15 % CP & OH (Z), add 1 % cess, round to 0.05 ("Say"). Under OM 02-E (08-08-2024), CPWD moved 18 % GST to the end (`factor ~0.973`); **CS 04** and **CS 06** PDFs use the new order, while base DSR 2023 and **CS 02, 05, 08–12** use the original order.',
        '- **Analysis structure** (OM 02-E, 08-08-2024): materials and labour (W), add 1 % water charges (X), add 15 % CP & OH (Y), add 1 % labour cess (Z), add 18 % GST, round to 0.05 ("Say"). This supersedes the original DAR 2023 order (`+0.2127 GST -> +15 % CP & OH -> +1 % cess`, ~1.028 × higher).',
    ):
        text = _replace_once(text, old_a, new_ana_line)

    text = _replace_once(
        text,
        "- **Analysis differences.** Every analysis gives the book rate to within Rs 1. About 60 differ by up to Rs 0.80 (rounding, mostly the per-unit rounding of the carriage analyses for pipes); the rate is the book rate.",
        "- **Stored and calculated rates.** Standard imports use the stored schedule rate. Explicit recalculation uses the live analysis. Rounding, updated sub-analysis rates, and arithmetic discrepancies in the published correction slips can make the figures differ. Read the item remarks for material differences."
        if variant == "om02e"
        else "- **Stored and calculated rates.** This version retains the published schedule rates. Live analysis can produce a different rate, including for correction-slip items 22.27A.2 and 22.28.1. Read their remarks for the published and calculated figures.",
    )

    # 3. Clean, minimal category item-code updates (no CS dates/audit noise)
    text = _replace_once(
        text,
        "hot-rolled stainless steel deformed bars Grade G (410L, IS 16651) 5.22.7 and 5.22A.7 (CS 12, 04-08-2026).",
        "stainless steel deformed bars Grade G (410L, IS 16651) 5.22.7, 5.22A.7.",
    )
    if "5.22.7" not in text:
        text = _replace_once(
            text,
            "TMT bars 5.22.6.",
            "TMT bars 5.22.6, stainless steel deformed bars Grade G (410L, IS 16651) 5.22.7, 5.22A.7.",
        )

    text = _replace_once(
        text,
        "diaphragm wall 5.49 (updated by CS 08 / DAR CS 07, 12-11-2025: M-30 min 350 kg cement, guide wall RCC M-25).",
        "diaphragm wall 5.49 (M-30 min 350 kg cement, guide wall RCC M-25).",
    )
    text = _replace_once(
        text,
        "metallic fire-rated doorsets (FD 120 UD / FD 120 PI, IS 3614:2021) 9.162A.1–9.162F.1 (CS 04, 03-10-2024),",
        "metallic fire-rated doorsets (FD 120 UD / FD 120 PI, IS 3614:2021) 9.162A.1–9.162F.1,",
    )
    if "9.162A" not in text:
        text = _replace_once(
            text,
            "shutters 9.137, 9.162,",
            "shutters 9.137, 9.162, metallic fire-rated doorsets (FD 120 UD / FD 120 PI, IS 3614:2021) 9.162A.1–9.162F.1,",
        )

    text = _replace_once(
        text,
        "11.46 (CS 07, 28-10-2025: cement coeff. revised 0.088 -> 0.1044 qtl/sqm),",
        "11.46 (cement coeff. 0.1044 qtl/sqm),",
    )
    text = _replace_once(
        text,
        "multiwall polycarbonate sheet roofing 12.67.1–12.67.5 (standing seam, 12–22 mm) and 12.68.1 (10 mm without standing seam, CS 06, 08-09-2025).",
        "multiwall polycarbonate sheet roofing 12.67.1–12.67.5 (standing seam, 12–22 mm) and 12.68.1 (10 mm).",
    )
    if "12.67" not in text:
        text = _replace_once(
            text,
            "aluminium roofing 12.64–12.66.",
            "aluminium roofing 12.64–12.66; multiwall polycarbonate sheet roofing 12.67.1–12.67.5 (standing seam, 12–22 mm) and 12.68.1 (10 mm).",
        )
    text = _replace_once(
        text,
        "tiled false ceilings 12.52 (12.52.4 updated by CS 03, 07-05-2024: glass wool backing removed), 12.58,",
        "tiled false ceilings 12.52, 12.58,",
    )
    text = _replace_once(
        text,
        "ready-mix plaster 13.117.1–13.117.3 (6/12/15 mm) and 13.118 (18 mm two-coat, CS 10, 23-07-2026); self-curing/curing-free ready-mix plaster 13.119.1–13.119.3 and 13.120 (CS 11, 23-07-2026).",
        "ready-mix plaster 13.117.1–13.117.3, 13.118; self-curing/curing-free ready-mix plaster 13.119.1–13.119.3, 13.120.",
    )
    if "13.117" not in text:
        text = _replace_once(
            text,
            "white cement putty 13.80.",
            "white cement putty 13.80; ready-mix plaster 13.117.1–13.117.3, 13.118; self-curing/curing-free ready-mix plaster 13.119.1–13.119.3, 13.120.",
        )
    text = _replace_once(
        text,
        "modular high-security fencing (CHS posts, welded mesh, Y-arms & razor wire) 16.97–16.102 (CS 09, 02-12-2025).",
        "modular high-security fencing (CHS posts, welded mesh, Y-arms and razor wire) 16.97–16.102.",
    )
    if "16.97" not in text:
        text = _replace_once(
            text,
            "temporary barricading 16.81.",
            "temporary barricading 16.81, modular high-security fencing (CHS posts, welded mesh, Y-arms and razor wire) 16.97–16.102.",
        )
    text = _replace_once(
        text,
        "Hybrid polyurea polyurethane podium garden waterproofing: new work 22.27.1 (horizontal), 22.28.1 (vertical), old work 22.27A.1–2, 22.28A.1–2 (CS 02, 07-03-2024).",
        "Hybrid polyurea podium garden waterproofing: new work 22.27.1, 22.28.1; old work 22.27A.1–2, 22.28A.1–2.",
    )
    if "22.27" not in text:
        text = _replace_once(
            text,
            "swellable water stop tape 22.26.",
            "swellable water stop tape 22.26. Hybrid polyurea podium garden waterproofing: new work 22.27.1, 22.28.1; old work 22.27A.1–2, 22.28A.1–2.",
        )

    # 4. Replace or insert concise SH 27 section
    sh27_marker = "## Category: ENERGY EFFICIENT BUILDINGS AND TECHNIQUES"
    sub_marker = "## Category: SUB ANALYSIS"
    if sh27_marker in text and sub_marker in text:
        before = text.split(sh27_marker)[0].rstrip()
        after = sub_marker + text.split(sub_marker, 1)[1]
        text = before + "\n\n" + NEW_SH27_SECTION.strip() + "\n\n" + after
    elif sh27_marker not in text and sub_marker in text:
        text = text.replace(sub_marker, NEW_SH27_SECTION.strip() + "\n\n" + sub_marker, 1)

    # Keep project_name clean as 'DSR 2023' on both variants
    cur.execute("UPDATE projecttable SET value=? WHERE key='project_name'", ("DSR 2023",))
    cur.execute("UPDATE projecttable SET value=? WHERE key='project_metadata'", (text.strip() + "\n",))
    con.commit()
    con.close()
