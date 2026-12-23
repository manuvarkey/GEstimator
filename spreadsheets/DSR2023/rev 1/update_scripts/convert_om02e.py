"""Convert a DSR 2023 .eproj database to the uniform OM 02-E (08.08.2024) GST pattern (Option B).

1. Converts the 3,228 items on the original 0.2127 GST-first cascade:
       W -> [+1% WC] -> +15% CP&OH -> +1% Cess -> +18% GST -> TOTAL
   so analyses remain live and editable in GEstimator without jumping +2.77%.
2. Sets the rounded OM 02-E rate for those items and the derived item 5.48.3.
   Propagates updated rates to SUB ANALYSIS resources.
3. Checks the live analysis of every affected item and records differences over Rs 1.00.

Excludes CS 04/CS 06 (already on OM 02-E), percentage items (2.24.1, 2.24.2, 5.9.14),
bare MORTARS, and bare SUB ANALYSIS items.

Pass --dst for the generated database and optionally --src for a different published-rate source.
"""

import argparse
import shutil
import sqlite3
import sys
from collections import defaultdict, deque
from contextlib import closing
from decimal import ROUND_HALF_UP
from decimal import Decimal as D
from pathlib import Path
from tempfile import TemporaryDirectory

GESTIMATOR_REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(GESTIMATOR_REPO))

from update_metadata import apply_metadata_updates  # noqa: E402

from estimator.data.schedule import ScheduleDatabase  # noqa: E402
from estimator.undo import Stack  # noqa: E402

DEFAULT_SRC = GESTIMATOR_REPO / "Other databases" / "DSR2023_R1.eproj"
OM02E_FACTOR = D("0.973")
# The DAR prices this item as the difference between two converted sub-analyses.
DERIVED_RATE_CODE = "5.48.3"


def round_to_05(value: D) -> D:
    """Round Decimal value to nearest 0.05 (CPWD 'Say' rule)."""
    return (value / D("0.05")).quantize(D("1"), rounding=ROUND_HALF_UP) * D("0.05")


def convert_sequence_rows(db_path: Path) -> set[str]:
    """Rewrite old GST-first cascade steps in sequencetable to OM 02-E GST-at-end order."""
    con = sqlite3.connect(db_path)
    cur = con.cursor()

    old_gst_ids = [
        r[0]
        for r in cur.execute(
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

        s0, s1, s2, s3, s4, _s5 = seq[idx : idx + 6]
        ok = (
            s0[2] == 2
            and s1[2] == 1
            and s2[2] == 2
            and s3[2] == 1
            and s4[2] == 2
            and _s5[2] == 1
            and abs(float(s2[3] or 0) - 0.15) < 1e-4
            and abs(float(s4[3] or 0) - 0.01) < 1e-4
        )
        if not ok:
            skipped.append((code, f"unexpected block types={[r[2] for r in seq[idx : idx + 6]]}"))
            continue

        prev_desc = (seq[idx - 1][5] or "") if idx > 0 else ""
        base_lbl = "X" if '"X"' in s0[5] or "(X)" in prev_desc else ("W-A" if "W-A" in prev_desc else "W")

        cur.execute(
            "UPDATE sequencetable SET value=?, description=? WHERE id=?",
            (0.15, f'Add 15 % CP & OH on "{base_lbl}"', s0[0]),
        )
        cur.execute("UPDATE sequencetable SET description=? WHERE id=?", ("TOTAL (Y)", s1[0]))
        cur.execute(
            "UPDATE sequencetable SET value=?, description=? WHERE id=?", (0.01, 'Add cess @ 1 % on "Y"', s2[0])
        )
        cur.execute("UPDATE sequencetable SET description=? WHERE id=?", ("TOTAL (Z)", s3[0]))
        cur.execute(
            "UPDATE sequencetable SET value=?, description=? WHERE id=?", (0.18, 'Add GST @ 18 % on "Z"', s4[0])
        )
        modified_codes.add(code)

    con.commit()
    con.close()

    print(f"Cascade rows converted: {len(modified_codes)}  |  skipped: {len(skipped)}")
    if skipped:
        for c, reason in skipped[:10]:
            print(f"  SKIP {c}: {reason}")
        raise RuntimeError(f"Aborted: {len(skipped)} items had unexpected GST block layouts")
    return modified_codes


def build_dependency_order(db_path: Path) -> tuple[list[str], set[str], dict[str, set[str]]]:
    """Topologically sort schedule items referencing other schedule items via SUB ANALYSIS."""
    con = sqlite3.connect(db_path)
    cur = con.cursor()
    all_codes = {r[0] for r in cur.execute("SELECT code FROM scheduletable WHERE unit != ''")}
    sub_res_codes = {
        r[0]
        for r in cur.execute("""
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
    return order, sub_res_codes, deps


def apply_option_b_rates(db_path: Path, src_rates: dict[str, D], converted_codes: set[str]):
    """Set adjusted schedule rates and check every analysis affected by the conversion."""
    order, sub_res_codes, deps = build_dependency_order(db_path)
    derived_inputs = deps[DERIVED_RATE_CODE]
    if not derived_inputs or not derived_inputs <= converted_codes:
        raise ValueError(f"Expected converted sub-analyses for {DERIVED_RATE_CODE}")
    adjusted_codes = converted_codes | {DERIVED_RATE_CODE}

    # Set the published rates and their resource copies before evaluating analyses.
    db = ScheduleDatabase(Stack())
    db.open_database(db_path)
    R, T = db.ResourceTable, db.ScheduleTable
    updated_resources = adjusted_codes & sub_res_codes
    over_1 = []
    exact = near = 0
    try:
        with db.database.atomic():
            for code in order:
                if code in adjusted_codes:
                    new_rate = round_to_05(src_rates[code] * OM02E_FACTOR)
                    T.update(rate=new_rate).where(T.code == code).execute()
                    if code in updated_resources:
                        R.update(rate=new_rate).where(R.code == code).execute()

            # An item can depend on a converted rate without carrying a GST step itself.
            for code in order:
                if code not in adjusted_codes and not deps[code] & updated_resources:
                    continue
                item = db.get_item(code, modify_res_code=False)
                ana_rate = item.get_ana_rate()
                if ana_rate is None:
                    continue
                diff = ana_rate - item.rate
                if diff == 0:
                    exact += 1
                elif abs(diff) <= D("1.00"):
                    near += 1
                else:
                    over_1.append((code, item.rate, ana_rate, diff))
                    note = f"The analysis gives Rs {ana_rate:.2f}; the stored schedule rate is Rs {item.rate:.2f}."
                    remarks = (item.remarks or "").strip()
                    T.update(remarks=f"{remarks}\n{note}".strip()).where(T.code == code).execute()
    finally:
        db.close_database()

    over_1.sort(key=lambda x: abs(x[3]), reverse=True)
    print(f"Option B rates applied: {len(adjusted_codes)}  |  SUB ANALYSIS propagated: {len(updated_resources)}")
    print(f"vs live OM 02-E analysis: exact={exact}  |  |diff|<=1.00: {near}  |  |diff|>1.00: {len(over_1)}")
    for code, sr, ar, d in over_1[:10]:
        print(f"  DIFF>1  {code:12s}  sched={sr:>10.2f}  ana={ar:>10.2f}  diff={d:+.2f}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--src", type=Path, default=DEFAULT_SRC)
    parser.add_argument("--dst", type=Path, required=True)
    args = parser.parse_args()
    if args.src.resolve() == args.dst.resolve():
        parser.error("The source and destination must be different files")

    with closing(sqlite3.connect(args.src.resolve().as_uri() + "?mode=ro", uri=True)) as con:
        src_rates = {
            code: D(str(rate)) for code, rate in con.execute("SELECT code, rate FROM scheduletable WHERE unit != ''")
        }

    # Publish only the finished database so a failed rebuild leaves the previous output usable.
    with TemporaryDirectory(dir=args.dst.parent) as directory:
        output = Path(directory) / args.dst.name
        shutil.copy2(args.src, output)
        converted_codes = convert_sequence_rows(output)
        apply_option_b_rates(output, src_rates, converted_codes)
        apply_metadata_updates(output, variant="om02e")
        output.replace(args.dst)
    print(f"Wrote the OM 02-E database to {args.dst}")


if __name__ == "__main__":
    main()
