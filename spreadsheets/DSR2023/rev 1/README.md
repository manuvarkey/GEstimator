# DSR 2023 Database Update (CS 01 – CS 12 & OM 02-E)

Development notes for maintaining the amended CPWD **Delhi Schedule of Rates 2023 (Civil)** databases for GEstimator (mirroring the `spreadsheets/<DB>/README.md` convention in the GEstimator repository).

## Databases in This Folder

| File | `project_name` | Role | Rate Basis |
|---|---|---|---|
| `DSR2023.eproj.bak` | `DSR 2023` | Unmodified original backup | Base DSR 2023 (incl. CS 01 up to `10-11-2023`) |
| `DSR2023.eproj` | `DSR 2023` | **Archive / reference** | Amended up to CS 12 (`04-08-2026`); exact CPWD printed rates & PDF cascades (`3,228` old + `12` new) |
| `DSR2023_OM02E.eproj` | `DSR 2023` | **Active database for GEstimator** | Amended up to CS 12 (`04-08-2026`); **Option B**: `sequencetable` converted to uniform OM 02-E (`+1 % WC → +15 % CP&OH → +1 % cess → +18 % GST`), and `scheduletable.rate = round_to_0.05(amended_rate × 0.973)` for all `3,228` eligible items |

## Official Source Folders

- `01_Correction_Slips_and_Revision_OM/` — DSR 2023 Correction Slips No. 1–12 & Revision OM (`25.09.2026`)
- `02_Related_DSR_2023_OMs_and_Drafts/` — Consultation drafts & publication circulars (reference only)
- `03_Cross_Category_Inclusion_OMs/` — General non-schedule inclusion OMs (reference only)
- `04_DAR_2023_Correction_Slips/` — DAR 2023 Correction Slips No. 1–11 & **OM `158/SE(TAS)/GST/2024/02-E`** (`65294.pdf`)
- Detailed item-by-item notes, PDF typos, and resource mapping: [`DSR_2023_AMENDMENTS_NOTES.md`](DSR_2023_AMENDMENTS_NOTES.md)

## Rebuild Commands

Run using GEstimator's Python virtual environment (`C:\Users\HP\Documents\GitHub\GEstimator\.venv\Scripts\python.exe`):

```powershell
# 1. Rebuild archive/reference DSR2023.eproj from DSR2023.eproj.bak (CS 02 - CS 12)
python update_scripts/apply_amendments.py --from-bak

# 2. Build active DSR2023_OM02E.eproj from DSR2023.eproj (Option B: OM 02-E cascade + 0.973 factor)
python update_scripts/convert_om02e.py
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
- **OM 02-E (`08.08.2024`)** — GST shifted to end (`+1 % WC → +15 % CP&OH → +1 % cess → +18 % GST`; factor `0.973`). Applied uniformly in `DSR2023_OM02E.eproj` only (excluding `CS 04`, `CS 06`, percentage items `2.24.1`/`2.24.2`/`5.9.14`, bare `MORTARS`, and bare `SUB ANALYSIS`).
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

- **Option B (`DSR2023_OM02E.eproj`):** `scheduletable.rate` is literally `round_to_0.05(amended_DSR_rate × 0.973)` while `sequencetable` uses the new `0.18` GST-at-end cascade. Because `138.4276 / 142.2637 = 0.973035` vs `0.973000`, high-value items differ from their live analysis rate by a few rupees (`~0.0035%`); items differing by `> ₹1.00` record a remark noting both figures.
- **`CS 05` numbering quirk:** CPWD skipped `DAR CS 05` and issued both `19.12.2024` (SH 27 Vol II) and `08.09.2025` (SH 12 Vol I) as `DAR CS 06`.
