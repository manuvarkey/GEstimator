"""Apply all CPWD DSR 2023 & DAR 2023 amendments (CS 01 - CS 12) reproducibly.

Usage:
    python apply_amendments.py [--db PATH] [--from-bak]

By default updates: c:\\Users\\HP\\Documents\\Antigravity\\DSR update\\DSR2023.eproj
"""
import argparse
import os
import shutil
import sqlite3
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from amend_cs05 import apply_cs05  # noqa: E402
from amend_part1 import apply_cs03, apply_cs04, apply_cs06, apply_cs07, apply_cs09  # noqa: E402
from amend_part2 import apply_cs02, apply_cs08, apply_cs10, apply_cs11, apply_cs12  # noqa: E402
from dsr_builder import DSRUpdater  # noqa: E402
from update_metadata import apply_metadata_updates  # noqa: E402

DEFAULT_DB = r"c:\Users\HP\Documents\Antigravity\DSR update\DSR2023.eproj"


def update_metadata(db_path: str):
    apply_metadata_updates(db_path, variant="published")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", default=DEFAULT_DB)
    parser.add_argument("--from-bak", action="store_true", help="Reset DB from <db>.bak before applying")
    args = parser.parse_args()

    if args.from_bak:
        bak = args.db + ".bak"
        if not os.path.exists(bak):
            raise FileNotFoundError(f"Backup not found: {bak}")
        shutil.copy2(bak, args.db)
        print(f"Restored {args.db} from {bak}")

    u = DSRUpdater(args.db)
    try:
        apply_cs02(u)
        apply_cs03(u)
        apply_cs04(u)
        apply_cs05(u)
        apply_cs06(u)
        apply_cs07(u)
        apply_cs08(u)
        apply_cs09(u)
        apply_cs10(u)
        apply_cs11(u)
        apply_cs12(u)
        u.print_report()
    finally:
        u.close()

    update_metadata(args.db)
    print("\nUpdated project_metadata.")


if __name__ == "__main__":
    main()
