# DSR 2023 Database Update (CS 01 – CS 12 & OM 02-E)

Development notes for maintaining the amended CPWD **Delhi Schedule of Rates 2023 (Civil)** databases for GEstimator (mirroring the `spreadsheets/<DB>/README.md` convention in the GEstimator repository).

## Database Files

| File | `project_name` | Role | Rate Basis |
|---|---|---|---|
| [DSR2023_R0.eproj](<../../../Other databases/DSR2023_R0.eproj>) | `DSR 2023` | Original archive | Base DSR 2023 through CS 01 (10 November 2023) |
| [DSR2023_R1.eproj](<../../../Other databases/DSR2023_R1.eproj>) | `DSR 2023` | Published-rate reference | Corrected through CS 12 (4 August 2026), with printed rates and the analysis sequences used in the correction slips |
| [DSR2023.eproj](../../../estimator/database/DSR2023.eproj) | `DSR 2023` | Bundled database | Corrected through CS 12. Applies OM 02-E to 3,228 items with the old GST sequence and to derived item 5.48.3. Stored rates use the 0.973 factor and round to ₹0.05. |

## Official Source Folders

- `01_Correction_Slips_and_Revision_OM/` — DSR 2023 Correction Slips No. 1–12 & Revision OM (`25.09.2026`)
- `02_Related_DSR_2023_OMs_and_Drafts/` — Consultation drafts & publication circulars (reference only)
- `03_Cross_Category_Inclusion_OMs/` — General non-schedule inclusion OMs (reference only)
- `04_DAR_2023_Correction_Slips/` — DAR 2023 Correction Slips No. 1–11 & **OM `158/SE(TAS)/GST/2024/02-E`** (`65294.pdf`)
- Detailed item-by-item notes, PDF typos, and resource mapping: [`DSR_2023_AMENDMENTS_NOTES.md`](DSR_2023_AMENDMENTS_NOTES.md)

## Rebuild Commands

Activate the project’s Python virtual environment and run from the repository root.
The converter reads the committed R1 archive by default.

```sh
python "spreadsheets/DSR2023/rev 1/update_scripts/convert_om02e.py" --dst estimator/database/DSR2023.eproj
```

## Scripts (`update_scripts/`)

| Script | Purpose |
|---|---|
| `dsr_builder.py` | Wrapper around `estimator.data.schedule.ScheduleDatabase` (both old and OM 02-E cascades, resource collision guards) |
| `amend_part1.py` | CS 03 (`12.52.4`), CS 04 (`9.162A.1–F.1`), CS 06 (`12.67–12.68`), CS 07 (`11.46` note), CS 09 (`16.97–16.102`) |
| `amend_cs05.py` | CS 05 — new SH 27 (`ENERGY EFFICIENT BUILDINGS AND TECHNIQUES`, `27.1.1–27.4.1`, resources `7262–7316`) |
| `amend_part2.py` | CS 02 (`22.27–22.28A`), CS 08 (`5.49`), CS 10 (`13.117–13.118`), CS 11 (`13.119–13.120`), CS 12 (`5.22.7`, `5.22A.7`) |
| `update_metadata.py` | Writes concise, MCP/user-facing `project_metadata` (mirrors `spreadsheets/DSR2023/database_notes.md`) |
| `apply_amendments.py` | Runner for `DSR2023.eproj` |
| `convert_om02e.py` | Converter for `DSR2023_OM02E.eproj` (Option B) |

## Summary of Amendments Applied

- **CS 01 (`10.11.2023`)** — Already incorporated in `DSR2023.eproj.bak`.
- **CS 02 (`07.03.2024`)** — Added `22.27.1`, `22.28.1`, `22.27A.1–2`, `22.28A.1–2` (SH 22). *PDF arithmetic typos preserved in published rate & flagged in remarks: `22.28.1` (cess `19.87` vs `215.88`) and `22.27A.2` (CP&OH `164.46` vs `3,491.34`).*
- **CS 03 (`07.05.2024`)** — Description edit on `12.52.4` (removed 50 mm glass wool backing).
- **OM 02-E (`08.08.2024`)** — The bundled database moves GST to the end of converted analyses (`+1 % WC → +15 % CP&OH → +1 % cess → +18 % GST`) and applies the `0.973` factor to the stored rates. The converter preserves the rates for CS 04, CS 06, percentage items, and bare MORTARS and SUB ANALYSIS entries.
- **CS 04 (`03.10.2024`)** — Added `9.162A.1–9.162F.1` (SH 9, metallic fire doors, OM 02-E cascade; `CS04.*` non-colliding resource codes).
- **CS 05 (`19.12.2024`)** — Added new SH 27 (`ENERGY EFFICIENT BUILDINGS AND TECHNIQUES`), 26 items `27.1.1–27.4.1`, 29 resources `7262–7316`.
- **CS 06 (`08.09.2025`)** — Added `12.67.1–12.67.5`, `12.68.1` (SH 12, polycarbonate roofing, OM 02-E cascade, resources `5002–5017`).
- **CS 07 (`28.10.2025`)** — Annotated `11.46` cement coefficient (`0.088 → 0.1044 qtl/sqm`).
- **CS 08 (`12.11.2025`)** — Updated `5.49` diaphragm wall (`₹20,460.45 → ₹20,870.40/cum`).
- **CS 09 (`02.12.2025`)** — Added `16.97–16.102` (SH 16, modular fencing, resources `8521–8544`).
- **CS 10 (`23.07.2026`)** — Added `13.117.1–13.117.3`, `13.118` (SH 13, ready-mix plaster, resource `0809`).
- **CS 11 (`23.07.2026`)** — Added `13.119.1–13.119.3`, `13.120` (SH 13, self-curing ready-mix plaster, resource `0807`).
- **CS 12 (`04.08.2026`)** — Added `5.22.7`, `5.22A.7` (SH 5, SS deformed bars Grade G 410L, resource `4003`).

## Known Methodological Notes

- **Stored and calculated rates.** Standard imports use the stored rate, rounded from the amended schedule rate multiplied by 0.973. Recalculation uses the analysis, including current resource rates and the GST-at-end sequence. The converter adds both figures to the remarks when an affected analysis differs by more than ₹1.00. For example, the published arithmetic discrepancy for 22.27A.2 yields ₹2,807.40 stored and ₹3,134.45 calculated.
- **`CS 05` numbering quirk:** CPWD skipped `DAR CS 05` and issued both `19.12.2024` (SH 27 Vol II) and `08.09.2025` (SH 12 Vol I) as `DAR CS 06`.
