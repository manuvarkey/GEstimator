"""Report selection, calculation parity and read-only snapshot regression tests."""

import copy
import json
import tempfile
import unittest
from dataclasses import FrozenInstanceError
from decimal import Decimal
from pathlib import Path

from openpyxl import load_workbook

from estimator import misc
from estimator.data.schedule import ScheduleDatabase, ScheduleItemModel
from estimator.undo import Stack
from modern.backend.mcp_operations import execute
from modern.backend.reporting import ReportSpec, build_document
from modern.backend.reporting.html import render_html
from modern.backend.reporting.workbook import write_workbook
from modern.backend.service import Service


class ReportDocuments(unittest.TestCase):
    """Exercise real project service reads without a renderer dependency."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.source = Path(self.temp.name) / "report.eproj"
        db = ScheduleDatabase(Stack())
        db.create_new_database(str(self.source))
        for code, unit, rate, quantity, category, parent in (
            ("H", "", "999", "99", "Work", None),
            ("A", "m", "0.05", "0.1", "Work", "H"),
            ("B", "m", "0.05", "0.1", "Work", "H"),
            ("C", "kg", "7.13", "2", "Services", None),
            ("D", "kg", "500", "10", misc.SUB_ANA_TITLE, None),
        ):
            item = ScheduleItemModel(
                code, "<Work> " + code, unit, Decimal(rate), Decimal(quantity), category=category, parent=parent
            )
            db.insert_item(item)
        settings = db.get_project_settings()
        settings["project_name"] = "<Real project>"
        db.set_project_settings(settings)
        db.close_database()
        self.original = self.source.read_bytes()
        self.service = Service()
        self.service.call("project.open", dict(path=str(self.source)))

    def tearDown(self):
        self.service.close()
        self.assertEqual(self.source.read_bytes(), self.original)
        self.temp.cleanup()

    def report(self, specification=None, **params):
        return self.service.call(
            "report.document", dict(revision=self.service.revision, specification=specification or {}, **params)
        )

    def identity(self, code):
        table = self.service.db.ScheduleTable
        return str(table.get(table.code == code).id)

    def state(self):
        """Capture SQL and transient state beyond the ordinary public state response."""
        service = self.service
        editor = service.project_editor
        return copy.deepcopy(
            (
                list(service.db.database.connection().iterdump()),
                service.state(),
                service.signature(),
                [vars(model) for model in service.history],
                [vars(model) for model in service.future],
                service.clipboard,
                editor.history,
                editor.future,
                editor.clipboard,
                editor.ids,
                editor.record_ids,
            )
        )

    def test_rounding_stored_rates_heading_and_dependency_exclusion(self):
        before = self.state()
        result = self.report()
        self.assertEqual(result["total"], "14.28")
        self.assertEqual([row["code"] for row in result["schedule"]], ["H", "A", "B", "C"])
        self.assertIsNone(result["schedule"][0]["amount"])
        self.assertEqual([row["amount"] for row in result["abstract"]], ["0.02", "14.26"])
        view = self.service.call("schedule.editor.state", {})
        self.assertEqual(result["total"], view["grand_total"])
        summary = execute(self.service, "get_summary", {})["data"]
        self.assertEqual(result["total"], summary["grand_total"])
        self.assertEqual(before, self.state())
        json.dumps(result, allow_nan=False)

    def test_standard_workbook_total_excludes_dependencies_without_adjustments(self):
        output = Path(self.temp.name) / "schedule.xlsx"
        self.service.call("project.export_xlsx", dict(path=str(output)))
        workbook = load_workbook(output)
        self.addCleanup(workbook.close)
        schedule = workbook["Schedule"]
        labels = {cell.value: cell.row for cell in schedule["B"] if cell.value is not None}
        first = labels["Work"]
        last = labels[misc.SUB_ANA_TITLE] - 1
        dependency = next(cell.row for cell in schedule["A"] if cell.value == "D")
        self.assertEqual(schedule[f"F{dependency}"].value, f"=ROUND(D{dependency}*E{dependency},2)")
        self.assertEqual(
            schedule[f"F{labels['TOTAL']}"].value, f'=ROUND(SUMIF(C{first}:C{last},"?*",F{first}:F{last}),2)'
        )

    def test_estimate_adjustment_preview_uses_fractional_weights_without_a_write(self):
        service = self.service
        subtotal = service.call("schedule.editor.state", {})["estimate_subtotal"]
        before = self.state()
        rows = [
            dict(kind="Weight", description="", value="10%"),
            dict(kind="Weight", description="", value="0.10"),
            dict(kind="Subtotal", description="", value=""),
            dict(kind="Multiply", description="", value=""),
            dict(kind="Round", description="", value="0"),
        ]
        params = dict(revision=service.revision, subtotal=subtotal, rows=rows)
        method = "schedule.editor.estimate_adjustments.preview"
        self.assertEqual(service.call(method, params), ["1.43", "1.43", "17.14", None, None])
        rows[3]["value"] = "2"
        self.assertEqual(service.call(method, params), ["1.43", "1.43", "17.14", "34.28", "34"])
        with self.assertRaisesRegex(ValueError, "Stale project edit"):
            service.call(method, {**params, "revision": service.revision - 1})
        self.assertEqual(before, self.state())

    def test_estimate_adjustments_chain_round_trip_and_exports(self):
        service = self.service
        rows = [
            dict(kind="Weight", description="Contingencies", value="10%"),
            dict(kind="Weight", description="Discount", value="-0.05"),
            dict(kind="Subtotal", description="Before tax", value=""),
            dict(kind="Weight", description="<Tax>", value="20/100"),
            dict(kind="Subtotal", description="With tax", value=""),
            dict(kind="Multiply", description="Multiplier", value="2"),
            dict(kind="Round", description="Rounded", value="0"),
        ]

        def edit(operations):
            return service.call(
                "project.settings.edit",
                dict(revision=service.revision, settings=dict(project_estimate_adjustments=operations)),
            )

        edit(rows)
        view = service.call("schedule.editor.state", {})
        report = self.report()
        self.assertEqual(view["estimate_subtotal"], "14.28")
        self.assertEqual(view["grand_total"], "36.00")
        self.assertEqual(view["estimate_adjustments"], report["estimate_adjustments"])
        self.assertEqual(report["total"], "36.00")
        self.assertEqual(report["estimate_adjustments"][0]["value"], "0.1")
        self.assertEqual(
            [row["amount"] for row in report["estimate_adjustments"]],
            ["1.43", "-0.71", "15.00", "3.00", "18.00", "36.00", "36"],
        )
        self.assertEqual(self.report(dict(item_ids=[self.identity("C")]))["total"], "36.00")
        self.assertEqual(self.report(dict(item_ids=[]))["total"], "0.00")
        with self.assertRaises(ValueError):
            edit([*rows, dict(kind="Multiply", description="", value="1/0")])
        self.assertEqual(self.report()["estimate_adjustments"], report["estimate_adjustments"])

        document = build_document(service.db, service.revision, ReportSpec.parse({}))
        rendered = render_html(document)
        self.assertIn("&lt;Tax&gt;", rendered)
        self.assertIn('<td>Percentage addition</td><td class="number">10%</td>', rendered)
        self.assertIn('<p class="total">Schedule subtotal: 14.28</p>', rendered)
        for caption in ("Value", "Amount"):
            self.assertIn(f'<th class="number">{caption}</th>', rendered)
        self.assertIn("Estimate total: 36.00", rendered)
        output = Path(self.temp.name) / "adjustments.xlsx"
        write_workbook(document, output)
        workbook = load_workbook(output)
        abstract = workbook["Abstract of estimate"]
        amounts = {label.value: amount.value for label, amount in abstract.iter_rows(min_col=1, max_col=2)}
        self.assertEqual(amounts["Schedule subtotal"], "=SUM(B4:B5)")
        self.assertEqual(amounts["Contingencies (Percentage addition)"], "=ROUND(C8*B7,2)")
        self.assertEqual(abstract["C8"].value, 0.1)
        self.assertEqual(abstract["C8"].number_format, "0.############%")
        self.assertEqual(amounts["Estimate total"], "=ROUND(B14,2)")
        workbook.close()

        legacy = Path(self.temp.name) / "schedule.xlsx"
        service.call("project.export_xlsx", dict(path=str(legacy)))
        workbook = load_workbook(legacy)
        schedule = workbook["Schedule"]
        self.assertTrue(any(cell.value == "Estimate total" for cell in schedule["B"]))
        base = next(cell.row for cell in schedule["B"] if cell.value == "Schedule subtotal")
        dependency = next(cell.row for cell in schedule["A"] if cell.value == "D")
        self.assertNotIn(f"F{dependency}", schedule[f"F{base}"].value)
        workbook.close()

        service.call("project.undo", dict(revision=service.revision))
        self.assertEqual(self.report()["total"], "14.28")
        service.call("project.redo", dict(revision=service.revision))
        self.assertEqual(self.report()["total"], "36.00")
        destination = Path(self.temp.name) / "round-trip.eproj"
        service.call("project.save_copy", dict(path=str(destination)))
        service.call("project.open", dict(path=str(destination)))
        self.assertEqual(self.report()["estimate_adjustments"], report["estimate_adjustments"])

    def test_selection_intersection_order_and_empty_selection(self):
        work = self.service.db.ScheduleCategoryTable.get(description="Work")
        result = self.report(dict(item_ids=[self.identity("C"), self.identity("B")]))
        self.assertEqual([row["code"] for row in result["schedule"]], ["B", "C"])
        self.assertEqual(result["total"], "14.27")
        result = self.report(dict(item_ids=[self.identity("C"), self.identity("B")], category_ids=[str(work.id)]))
        self.assertEqual([row["code"] for row in result["schedule"]], ["B"])
        self.assertEqual(result["total"], "0.01")
        for specification in (dict(item_ids=[]), dict(category_ids=[]), dict(item_ids=[self.identity("D")])):
            result = self.report(specification)
            self.assertEqual(result["schedule"], [])
            self.assertEqual(result["abstract"], [])
            self.assertEqual(result["total"], "0.00")

    def test_sections_and_specification_are_detached_and_immutable(self):
        raw = dict(sections=[dict(id="approval", kind="signoff", title="Approval", enabled=False)])
        spec = ReportSpec.parse(raw)
        raw["sections"][0]["title"] = "Changed"
        snapshot = build_document(self.service.db, self.service.revision, spec)
        with self.assertRaises(FrozenInstanceError):
            snapshot.total = "0"
        with self.assertRaises(FrozenInstanceError):
            snapshot.schedule[0].code = "Changed"
        result = snapshot.to_dict()
        self.assertEqual(result["specification"]["sections"][0]["title"], "Approval")
        result["schedule"][1]["amount"] = "999"
        self.assertEqual(snapshot.schedule[1].amount, "0.01")
        self.service.call(
            "schedule.editor.edit", dict(revision=self.service.revision, id=self.identity("C"), field="qty", value="3")
        )
        self.assertEqual(snapshot.total, "14.28")
        before = self.state()
        self.assertEqual(self.report()["total"], "21.41")
        self.assertEqual(before, self.state())
        self.service.call("project.undo", dict(revision=self.service.revision))
        before = self.state()
        self.assertEqual(self.report()["total"], "14.28")
        self.assertEqual(before, self.state())

    def test_malformed_specifications_and_stale_selections_preserve_state(self):
        before = self.state()
        for spec in (
            None,
            [],
            dict(schema_version=True),
            dict(schema_version=2),
            dict(unknown=True),
            dict(sections="schedule"),
            dict(sections=[dict(id="x", kind="missing")]),
            dict(sections=[dict(id="x", kind="schedule", enabled=1)]),
            dict(sections=[dict(id="bad id", kind="schedule")]),
            dict(sections=[dict(id="x", kind="schedule"), dict(id="x", kind="abstract")]),
            dict(item_ids=["0"]),
            dict(item_ids=[1]),
            dict(item_ids=["1", "1"]),
            dict(item_ids=["999999"]),
            dict(category_ids=["999999"]),
            dict(title=3),
        ):
            with self.subTest(spec=spec), self.assertRaises(ValueError):
                self.service.call("report.document", dict(revision=self.service.revision, specification=spec))
        for revision in (None, True, "1", self.service.revision - 1):
            with self.subTest(revision=revision), self.assertRaisesRegex(ValueError, "Stale report"):
                self.service.call("report.document", dict(revision=revision))
        self.assertEqual(before, self.state())

    def test_dirty_analysis_cannot_be_silently_omitted_or_discarded(self):
        self.service.call("analysis.load", dict(code="C"))
        self.service.call("analysis.edit", dict(revision=self.service.revision, field="ana_remarks", value="Draft"))
        before = self.state()
        with self.assertRaisesRegex(ValueError, "Unsaved analysis"):
            self.report(discard=True)
        self.assertEqual(before, self.state())

    def test_dirty_measurement_draft_is_preserved(self):
        from estimator.data.measurement import MeasurementItemCustom

        measurement = self.service.db.get_measurement()
        measurement.append_item(MeasurementItemCustom(plugin="_1_NLBH"))
        self.service.db.set_measurement(measurement)
        editor = self.service.project_editor
        editor.ensure_ids()
        identity = editor.ids[0]
        self.service.call("measurement.draft.open", dict(revision=self.service.revision, id=identity))
        self.service.call("measurement.record_add", dict(revision=self.service.revision, id=identity))
        before = self.state()
        draft = editor.measurement_draft
        with self.assertRaisesRegex(ValueError, "Unsaved measurement"):
            self.report(discard=True)
        self.assertIs(editor.measurement_draft, draft)
        self.assertTrue(draft.dirty)
        self.assertEqual(before, self.state())

    def test_requires_open_project(self):
        self.service.call("project.close", dict(discard=True))
        with self.assertRaisesRegex(ValueError, "Open a project"):
            self.report()


if __name__ == "__main__":
    unittest.main()
