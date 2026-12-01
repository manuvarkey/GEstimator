"""Measurement and narrative reports preserve accepted template data and plain text."""

import copy
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from openpyxl import load_workbook

from estimator.data.measurement import MeasurementItemCustom, MeasurementItemHeading, RecordCustom
from estimator.data.schedule import ScheduleDatabase, ScheduleItemModel
from estimator.undo import Stack
from modern.backend.reporting import ReportSpec, build_document
from modern.backend.reporting.html import render_html
from modern.backend.reporting.workbook import write_workbook
from modern.backend.service import Service


class ReportCustomization(unittest.TestCase):
    """Use a multi-output template so filtering cannot silently combine units."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.source = Path(self.temp.name) / "project.eproj"
        db = ScheduleDatabase(Stack())
        db.create_new_database(str(self.source))
        for code, unit in (("A", "m"), ("B", "m2")):
            db.insert_item(ScheduleItemModel(code, "Work " + code, unit, category="Work"))
        ids = {row.code: row.id for row in db.ScheduleTable.select()}
        meas = db.get_measurement()
        meas.append_item(MeasurementItemHeading(["<Category>"]))
        item = MeasurementItemCustom(plugin="_2_LLLLL")
        item.remark = "<Linked sheet>"
        item.itemnos[:2] = [ids["A"], ids["B"]]
        item.item_remarks[:2] = ["Length", "Area"]
        item.append_record(
            RecordCustom(
                ["=Literal", "", "1/3", "2.3456", "", "", ""], item.cust_funcs, item.total_func_item, item.columntypes
            )
        )
        meas.append_item(item)
        meas.append_item(MeasurementItemCustom(plugin="_1_NLBH"))
        db.set_measurement(meas)
        db.close_database()
        self.original = self.source.read_bytes()
        self.service = Service()
        self.addCleanup(self.service.close)
        self.service.call("project.open", dict(path=str(self.source)))
        self.spec = dict(
            sections=[
                dict(id="measurements", kind="measurements"),
                dict(
                    id="notes",
                    kind="narrative",
                    body="<p>=Notes</p><p>&lt;script&gt;alert(1)&lt;/script&gt;</p>",
                    body_format="html",
                ),
                dict(id="other", kind="narrative", body="<p>Other notes</p>", body_format="html"),
            ]
        )

    def document(self, **settings):
        return build_document(self.service.db, self.service.revision, ReportSpec.parse({**self.spec, **settings}))

    def test_template_results_filtering_and_read_only_snapshot(self):
        db = self.service.db
        before = list(db.database.connection().iterdump())
        editor = self.service.project_editor
        ids, history = copy.deepcopy(editor.ids), copy.deepcopy(editor.history)
        document = self.document()
        sheet = document.measurements[0]
        self.assertEqual(sheet.category, "<Category>")
        self.assertEqual(sheet.records[0][0], "=Literal")
        self.assertEqual(sheet.records[0][2:4], ("0.333", "2.346"))
        self.assertEqual(
            [(r.code, r.unit, r.quantity) for r in sheet.outputs[:2]], [("A", "m", "0.333"), ("B", "m2", "2.346")]
        )
        identity = str(db.ScheduleTable.get(code="A").id)
        filtered = self.document(item_ids=[identity])
        self.assertEqual(len(filtered.measurements), 1)
        self.assertEqual(len(filtered.measurements[0].outputs), 5)
        self.assertEqual(len(document.measurements), 2)
        for field in ("item_ids", "category_ids"):
            self.assertEqual(self.document(**{field: []}).measurements, ())
        with patch.object(db, "get_measurement", side_effect=AssertionError("disabled dataset")):
            self.assertEqual(self.document(sections=[]).measurements, ())
        detached = document.to_dict()
        detached["measurements"][0]["records"][0][0] = "changed"
        self.assertEqual(sheet.records[0][0], "=Literal")
        self.assertEqual(before, list(db.database.connection().iterdump()))
        self.assertEqual((ids, history), (editor.ids, editor.history))
        self.assertEqual(self.original, self.source.read_bytes())

    def test_measurement_numbering_preserves_categories_and_filtered_positions(self):
        db = self.service.db
        measurements = db.get_measurement()
        measurements.append_item(MeasurementItemHeading(["<Category>"]))
        measurements.append_item(MeasurementItemCustom(measurements.items[1].get_model()[1], "_2_LLLLL"))
        db.set_measurement(measurements)
        document = self.document()
        self.assertEqual([sheet.number for sheet in document.measurements], ["1.1", "1.2", "2.1"])
        self.assertNotEqual(document.measurements[0].category_id, document.measurements[-1].category_id)
        identity = str(db.ScheduleTable.get(code="A").id)
        filtered = self.document(item_ids=[identity])
        self.assertEqual([sheet.number for sheet in filtered.measurements], ["1.1", "2.1"])
        html = render_html(filtered).split("</style>", 1)[1]
        self.assertIn('id="measurements:category:1"', html)

    def test_html_and_workbook_keep_text_literal_and_outputs_separate(self):
        document = self.document()
        html = render_html(document)
        self.assertIn("&lt;Linked sheet&gt;", html)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", html)
        self.assertNotIn("<script>", html)
        self.assertIn('<div class="note-page rich-notes"><p>Other notes', html)
        self.assertIn('class="section" id="measurements"', html)
        self.assertIn(">Sl. No.</th>", html)
        self.assertIn('L1<em class="column-remark">Length</em>', html)
        self.assertIn('L2<em class="column-remark">Area</em>', html)
        self.assertIn('class="measurement-description">A — Work A</p>', html)
        hidden = self.document(sections=[dict(id="measurements", kind="measurements", show_item_descriptions=False)])
        hidden_html = render_html(hidden)
        self.assertNotIn('class="measurement-description"', hidden_html)
        self.assertIn('L1<em class="column-remark">Length</em>', hidden_html)
        self.assertIn("0.333", hidden_html)
        hidden_path = Path(self.temp.name) / "hidden.xlsx"
        write_workbook(hidden, hidden_path)
        with closing(load_workbook(hidden_path)) as hidden_book:
            values = [cell.value for row in hidden_book["Measurements"] for cell in row]
            self.assertNotIn("Work A", values)
            self.assertIn("L1\nLength", values)
        path = Path(self.temp.name) / "report.xlsx"
        write_workbook(document, path)
        workbook = load_workbook(path, rich_text=True)
        self.addCleanup(workbook.close)
        self.assertEqual(
            [str(workbook.worksheets[3][f"A{row}"].value) for row in (3, 4)], ["=Notes", "<script>alert(1)</script>"]
        )
        self.assertEqual(workbook.worksheets[3]["A3"].data_type, "s")
        self.assertEqual(str(workbook.worksheets[4]["A3"].value), "Other notes")
        cells = [cell for sheet in workbook for row in sheet for cell in row]
        self.assertTrue(any(cell.data_type == "f" and "SUM(" in cell.value for cell in cells))
        self.assertTrue(any(cell.value == "=Literal" for cell in cells))
        self.assertTrue(any(cell.value == 2.346 and cell.data_type == "n" for cell in cells))
        self.assertEqual(workbook.worksheets[2].page_setup.orientation, "portrait")
        captions = {str(cell.value): cell for row in workbook.worksheets[2] for cell in row}
        self.assertTrue(captions["L1\nLength"].value[-1].font.i)
        self.assertTrue(captions["L2\nArea"].value[-1].font.i)

    def test_measurement_abstract_links_each_output_and_sums_matching_units(self):
        document = self.document(
            sections=[
                dict(id="billed", kind="measurement_abstract", description_words=1),
                dict(id="detail", kind="measurements"),
            ]
        )
        html = render_html(document)
        for target in ("detail:measurement:0", "billed:item:0", "billed:item:1"):
            self.assertIn(f'href="#{target}"', html)
        self.assertIn("Qty B/F [", html)
        self.assertIn("Qty C/o Page No.", html)
        self.assertIn("Work …", html)
        self.assertEqual(html.count(">Sl. No.</th>"), 2)
        self.assertNotIn("<script>", html)
        path = Path(self.temp.name) / "linked.xlsx"
        write_workbook(document, path)
        with closing(load_workbook(path)) as workbook:
            abstract, details = workbook.worksheets[2], workbook.worksheets[3]
            self.assertEqual(abstract["D6"].data_type, "f")
            self.assertTrue(abstract["D6"].value.startswith("='Measurements'!D"))
            self.assertEqual(abstract["C6"].value, "m")
            self.assertEqual(abstract["D7"].value, "=SUM(D6:D6)")
            self.assertEqual(abstract["C9"].value, "m2")
            self.assertTrue(abstract["B6"].hyperlink.target.startswith("#'Measurements'!"))
            self.assertTrue(
                any(
                    cell.hyperlink and cell.hyperlink.target.startswith("#'Measurement abstract'!")
                    for row in details
                    for cell in row
                )
            )

    def test_template_constants_and_wide_columns_are_retained(self):
        db = self.service.db
        measurement = db.get_measurement()
        steel = MeasurementItemCustom(plugin="civil_steel_table")
        measurement.append_item(steel)
        db.set_measurement(measurement)
        sheet = self.document().measurements[-1]
        self.assertEqual(
            sheet.properties,
            tuple((caption, str(value)) for caption, value in zip(steel.captions_udata, steel.user_data)),
        )
        self.assertEqual(sheet.columns[10], steel.captions[10] + " · " + str(steel.user_data[0]))
        self.assertEqual([row.quantity for row in sheet.outputs], [str(value) for value in steel.get_total()])
        html = render_html(self.document())
        self.assertIn("Property", html)
        self.assertIn(str(steel.user_data[-1]), html)

    def test_body_validation_and_dirty_draft_protection(self):
        for body in (None, 1, "x" * 60001):
            with self.subTest(body_type=type(body)), self.assertRaises(ValueError):
                ReportSpec.parse(dict(sections=[dict(id="notes", kind="narrative", body=body, body_format="html")]))
        with self.assertRaisesRegex(ValueError, "Only narrative"):
            ReportSpec.parse(dict(sections=[dict(id="s", kind="schedule", body="Text")]))
        editor = self.service.project_editor
        editor.ensure_ids()
        identity = editor.ids[1]
        self.service.call("measurement.draft.open", dict(revision=self.service.revision, id=identity))
        self.service.call("measurement.record_add", dict(revision=self.service.revision, id=identity))
        with self.assertRaisesRegex(ValueError, "Unsaved measurement"):
            self.service.call("report.document", dict(revision=self.service.revision, specification=self.spec))
        self.assertTrue(editor.measurement_draft.dirty)
