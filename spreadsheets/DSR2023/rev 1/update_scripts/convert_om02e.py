"""Convert a DSR 2023 .eproj database to the uniform OM 02-E (08.08.2024) GST pattern (Option B).

For all 3,228 eligible items (those on the original 0.2127 GST-first cascade):
1. Rebuilds sequencetable to the OM 02-E GST-at-end cascade:
       W -> [+1% WC] -> +15% CP&OH -> +1% Cess -> +18% GST -> TOTAL
   so analyses remain live and editable in GEstimator without jumping +2.77%.
2. Sets scheduletable.rate = round_to_0.05(amended_rate * 0.973), matching OM 02-E literally.
   Propagates updated rates to SUB ANALYSIS resources in topological dependency order.
3. Appends a concise item remark where |rate - ana_rate| > Rs 1.00 (matching build_dsr2023.py).

Excludes CS 04/CS 06 (already on OM 02-E), percentage items (2.24.1, 2.24.2, 5.9.14),
bare MORTARS, and bare SUB ANALYSIS items.

Usage:
    python convert_om02e.py [--src DSR2023.eproj] [--dst DSR2023_OM02E.eproj]
"""
import argparse
from collections import defaultdict, deque
from decimal import Decimal as D, ROUND_HALF_UP
import os
import shutil
import sqlite3
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)
GESTIMATOR_REPO = r"C:\Users\HP\Documents\GitHub\GEstimator"
if GESTIMATOR_REPO not in sys.path:
    sys.path.insert(0, GESTIMATOR_REPO)

from estimator.data.schedule import ScheduleDatabase  # noqa: E402
from estimator.undo import Stack  # noqa: E402
from update_metadata import apply_metadata_updates  # noqa: E402

DEFAULT_SRC = r"c:\Users\HP\Documents\Antigravity\DSR update\DSR2023.eproj"
DEFAULT_DST = r"c:\Users\HP\Documents\Antigravity\DSR update\DSR2023_OM02E.eproj"
OM02E_FACTOR = D("0.973")


def round_to_05(value: D) -> D:
    """Round Decimal value to nearest 0.05 (CPWD 'Say' rule)."""
    return (value / D("0.05")).quantize(D("1"), rounding=ROUND_HALF_UP) * D("0.05")


def convert_sequence_rows(db_path: str) -> set[str]:
    """Rewrite old GST-first cascade steps in sequencetable to OM 02-E GST-at-end order."""
    con = sqlite3.connect(db_path)
    cur = con.cursor()

    old_gst_ids = [
        r[0] for r in cur.execute(
            "SELECT DISTINCT id_sch_id FROM sequencetable "
            "WHERE lower(description) LIKE '%gst%' AND abs(value - 0.2127) < 0.0001"
        )
    ]
    modified_codes = set()
    skipped = []

    for sch_id in old_gst_ids:
        code = cur.execute("SELECT code FROM scheduletable WHERE id=?", (sch_id,)).fetchone()[0]
        seq = cur.execute(
            "SELECT id, id_seq, itemtype, value, code, description FROM sequencetable WHERE id_sch_id=? ORDER BY id_seq",
            (sch_id,),
        ).fetchall()

        idx = None
        for i, row in enumerate(seq):
            desc_l = (row[5] or "").lower()
            val = row[3]
            if "gst" in desc_l and val is not None and abs(float(val) - 0.2127) < 1e-4:
                idx = i
                break

        if idx is None or idx + 5 >= len(seq):
            skipped.append((code, f"idx={idx}, len={len(seq)}"))
            continue

        s0, s1, s2, s3, s4, _s5 = seq[idx:idx + 6]
        ok = (
            s0[2] == 2 and s1[2] == 1 and s2[2] == 2 and s3[2] == 1 and s4[2] == 2 and _s5[2] == 1
            and abs(float(s2[3] or 0) - 0.15) < 1e-4
            and abs(float(s4[3] or 0) - 0.01) < 1e-4
        )
        if not ok:
            skipped.append((code, f"unexpected block types={[r[2] for r in seq[idx:idx+6]]}"))
            continue

        prev_desc = (seq[idx - 1][5] or "") if idx > 0 else ""
        base_lbl = "X" if '"X"' in s0[5] or "(X)" in prev_desc else ("W-A" if "W-A" in prev_desc else "W")

        cur.execute("UPDATE sequencetable SET value=?, description=? WHERE id=?",
                    (0.15, f'Add 15 % CP & OH on "{base_lbl}"', s0[0]))
        cur.execute("UPDATE sequencetable SET description=? WHERE id=?",
                    ("TOTAL (Y)", s1[0]))
        cur.execute("UPDATE sequencetable SET value=?, description=? WHERE id=?",
                    (0.01, 'Add cess @ 1 % on "Y"', s2[0]))
        cur.execute("UPDATE sequencetable SET description=? WHERE id=?",
                    ("TOTAL (Z)", s3[0]))
        cur.execute("UPDATE sequencetable SET value=?, description=? WHERE id=?",
                    (0.18, 'Add GST @ 18 % on "Z"', s4[0]))
        modified_codes.add(code)

    con.commit()
    con.close()

    print(f"Cascade rows converted: {len(modified_codes)}  |  skipped: {len(skipped)}")
    if skipped:
        for c, reason in skipped[:10]:
            print(f"  SKIP {c}: {reason}")
        raise RuntimeError(f"Aborted: {len(skipped)} items had unexpected GST block layouts")
    return modified_codes


def build_dependency_order(db_path: str) -> tuple[list[str], set[str]]:
    """Topologically sort schedule items referencing other schedule items via SUB ANALYSIS."""
    con = sqlite3.connect(db_path)
    cur = con.cursor()
    all_codes = {r[0] for r in cur.execute("SELECT code FROM scheduletable WHERE unit != ''")}
    sub_res_codes = {
        r[0] for r in cur.execute("""
            SELECT r.code FROM resourcetable r
            JOIN resourcecategorytable rc ON r.category_id = rc.id
            WHERE rc.description = 'SUB ANALYSIS'
        """)
    } & all_codes

    deps = defaultdict(set)
    rdeps = defaultdict(set)
    for parent_code, child_code in cur.execute("""
        SELECT DISTINCT s.code, r.code
        FROM resourceitemtable ri
        JOIN scheduletable s ON ri.id_sch_id = s.id
        JOIN resourcetable r ON ri.id_res_id = r.id
        JOIN resourcecategorytable rc ON r.category_id = rc.id
        WHERE rc.description = 'SUB ANALYSIS' AND s.unit != ''
    """):
        if child_code in all_codes and child_code != parent_code:
            deps[parent_code].add(child_code)
            rdeps[child_code].add(parent_code)
    con.close()

    indeg = {c: len(deps[c]) for c in all_codes}
    q = deque(sorted(c for c, d in indeg.items() if d == 0))
    order = []
    while q:
        c = q.popleft()
        order.append(c)
        for p in sorted(rdeps[c]):
            indeg[p] -= 1
            if indeg[p] == 0:
                q.append(p)

    if len(order) != len(all_codes):
        remaining = sorted(all_codes - set(order))[:10]
        raise RuntimeError(f"Cycle detected in schedule dependencies: {remaining}")
    return order, sub_res_codes


def apply_option_b_rates(db_path: str, src_rates: dict[str, D], eligible_codes: set[str]):
    """Set rate = round_to_0.05(old_rate * 0.973) for eligible items and check against live analysis."""
    order, sub_res_codes = build_dependency_order(db_path)

    # First pass: set exact Option B schedule rates & propagate to SUB ANALYSIS resources
    db = ScheduleDatabase(Stack())
    db.open_database(db_path)
    R, T = db.ResourceTable, db.ScheduleTable
    sub_updated = 0
    for code in order:
        if code not in eligible_codes:
            continue
        new_rate = round_to_05(src_rates[code] * OM02E_FACTOR)
        T.update(rate=float(new_rate)).where(T.code == code).execute()
        if code in sub_res_codes:
            R.update(rate=float(new_rate)).where(R.code == code).execute()
            sub_updated += 1

    # Second pass: evaluate live OM 02-E analyses and annotate items where |rate - ana_rate| > Rs 1.00
    over_1 = []
    exact = 0
    le_1 = 0
    for code in order:
        if code not in eligible_codes:
            continue
        m = db.get_item(code, modify_res_code=False)
        if not m.ana_items:
            continue
        m.evaluate_results()
        ana_rate = D(str(m.get_ana_rate())).quantize(D("0.01"))
        sched_rate = D(str(m.rate)).quantize(D("0.01"))
        diff = ana_rate - sched_rate
        if diff == 0:
            exact += 1
        elif abs(diff) <= D("1.00"):
            le_1 += 1
        else:
            over_1.append((code, sched_rate, ana_rate, diff))
            rem = (m.remarks or "").strip()
            note = f"The analysis gives Rs {ana_rate:.2f}; schedule rate is amended DSR 2023 x 0.973 (OM 02-E)."
            if "The analysis gives Rs" not in rem:
                rem = f"{rem}\n{note}".strip()
                T.update(remarks=rem).where(T.code == code).execute()

    db.close_database()

    over_1.sort(key=lambda x: abs(x[3]), reverse=True)
    print(f"Option B rates applied: {len(eligible_codes)}  |  SUB ANALYSIS propagated: {sub_updated}")
    print(f"vs live OM 02-E analysis: exact={exact}  |  |diff|<=1.00: {le_1}  |  |diff|>1.00: {len(over_1)}")
    for code, sr, ar, d in over_1[:10]:
        print(f"  DIFF>1  {code:12s}  sched={sr:>10.2f}  ana={ar:>10.2f}  diff={d:+.2f}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--src", default=DEFAULT_SRC)
    parser.add_argument("--dst", default=DEFAULT_DST)
    args = parser.parse_args()

    con = sqlite3.connect(args.src)
    src_rates = {
        r[0]: D(str(r[1]))
        for r in con.execute("SELECT code, rate FROM scheduletable WHERE unit != ''")
    }
    con.close()

    shutil.copy2(args.src, args.dst)
    print(f"Copied {args.src} -> {args.dst}")

    eligible_codes = convert_sequence_rows(args.dst)
    apply_option_b_rates(args.dst, src_rates, eligible_codes)
    apply_metadata_updates(args.dst, variant="om02e")
    print("Updated project_metadata (om02e variant, project_name='DSR 2023').")


if __name__ == "__main__":
    main()
