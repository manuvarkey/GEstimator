import sqlite3
import tempfile
import unittest
from contextlib import closing
from decimal import Decimal
from pathlib import Path

from openpyxl import load_workbook

from modern.backend.mcp_operations import execute
from modern.backend.service import Service

SOURCE = "bundled:DSR2023.eproj"


class SubAnalysisImports(unittest.TestCase):
    def setUp(self):
        self.s = Service()
        self.addCleanup(self.s.close)
        self.s.mcp.access = "read-write"
        execute(self.s, "project", dict(action="new"))
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.dir = Path(directory.name)

    def categories(self):
        return [
            row.get("name") or row.get("code")
            for row in execute(self.s, "browse", dict(kind="schedule"))["data"]["items"]
        ]

    def test_selected_item_used_by_another_selected_item_is_imported_as_schedule_item(self):
        # 19.7.1.1 (manhole) uses 6.1.1 (brick work) in its analysis.
        for options, brickwork, manhole in (
            ({}, "7171.65", "12425.75"),
            ({"rate_mode": "recalculate"}, "7171.90", "12426.30"),
        ):
            with self.subTest(rate_mode=options):
                execute(self.s, "project", dict(action="new", discard=True))
                args = dict(source=SOURCE, kind="schedule", codes=["6.1.1", "19.7.1.1"], **options)
                result = execute(self.s, "import_items", args)
                self.assertEqual(result["data"]["code_map"]["6.1.1"], "6.1.1")
                masonry = execute(self.s, "browse", dict(kind="schedule", under="MASONRY WORK", depth=3))["data"][
                    "items"
                ]
                self.assertEqual(
                    [(row["code"], Decimal(row["rate"])) for row in masonry],
                    [("6.1", Decimal(0)), ("6.1.1", Decimal(brickwork))],
                )
                self.assertEqual(self.s.db.get_item("DC23:6.1.1").qty, 0)
                self.assertEqual(self.s.db.get_item("6.1.1").qty, 1)
                self.assertEqual(self.s.db.get_item("19.7.1.1").rate, Decimal(manhole))
                warnings = {warning["code"]: warning for warning in result["warnings"]}
                self.assertEqual(Decimal(warnings["6.1.1"]["stored"]), Decimal("7171.65"))
                self.assertEqual(Decimal(warnings["6.1.1"]["recalculated"]), Decimal("7171.90"))

    def test_om02e_derived_rate_and_published_waterproofing_exception(self):
        execute(self.s, "import_items", dict(source=SOURCE, kind="schedule", codes=["5.48.3", "22.27A.2"]))
        concrete = self.s.db.get_item("5.48.3")
        self.assertEqual(concrete.rate, Decimal("646.90"))
        self.assertEqual(concrete.get_ana_rate(), Decimal("646.90"))

        waterproofing = self.s.db.get_item("22.27A.2")
        self.assertEqual(waterproofing.rate, Decimal("2807.40"))
        self.assertEqual(waterproofing.get_ana_rate(), Decimal("3134.45"))
        source = execute(self.s, "get_items", dict(source=SOURCE, kind="schedule", codes=["22.27A.2"]))
        self.assertIn("the stored schedule rate is Rs 2807.40", source["data"]["items"][0]["remarks"])

    def test_sub_analysis_category_stays_last_in_view_and_export(self):
        execute(self.s, "import_items", dict(source=SOURCE, kind="schedule", codes=["19.7.1.1"]))
        execute(self.s, "import_items", dict(source=SOURCE, kind="schedule", codes=["13.1.1"]))
        execute(
            self.s,
            "upsert_items",
            dict(kind="category", category_kind="schedule", items=[dict(description="ELECTRICAL")]),
        )
        self.assertEqual(self.categories()[-1], "SUB ANALYSIS")
        workbook = self.dir / "boq.xlsx"
        execute(self.s, "project", dict(action="export_xlsx", path=str(workbook)))
        headings = [
            row[1]
            for row in load_workbook(workbook)["Schedule"].iter_rows(values_only=True)
            if row[0] is None and isinstance(row[1], str) and row[1].isupper() and row[2] is None
        ]
        self.assertEqual(headings[-2:], ["SUB ANALYSIS", "TOTAL"])

    def test_earlier_projects_show_sub_analysis_last_when_opened(self):
        execute(self.s, "import_items", dict(source=SOURCE, kind="schedule", codes=["19.7.1.1", "13.1.1"]))
        path = self.dir / "old.eproj"
        execute(self.s, "project", dict(action="save_copy", path=str(path)))
        with closing(sqlite3.connect(path)) as db, db:  # Order as earlier versions stored it.
            db.execute('UPDATE ScheduleCategoryTable SET "order" = "order" + 1')
            db.execute("UPDATE ScheduleCategoryTable SET \"order\" = 0 WHERE description = 'SUB ANALYSIS'")
        execute(self.s, "project", dict(action="open", path=str(path), discard=True))
        self.assertEqual(self.categories()[-1], "SUB ANALYSIS")
        self.assertFalse(self.s.workspace_dirty)


if __name__ == "__main__":
    unittest.main()
