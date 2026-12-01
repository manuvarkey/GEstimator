"""Report regressions for real SVG logos, aligned cross-references and replacements."""

import base64
import re
import tempfile
import unittest
from contextlib import closing
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

from openpyxl import load_workbook

from estimator.data.measurement import MeasurementItemCustom
from estimator.data.schedule import ScheduleDatabase, ScheduleItemModel
from estimator.undo import Stack
from modern.backend.persistence import export_output
from modern.backend.reporting.datasets import Analysis
from modern.backend.reporting.document import ReportDocument, ScheduleRow, build_document
from modern.backend.reporting.html import render_html
from modern.backend.reporting.logo import logo_data
from modern.backend.reporting.measurements import MeasurementOutput, MeasurementSheet
from modern.backend.reporting.narrative import Narrative
from modern.backend.reporting.specification import ReportSpec
from modern.backend.reporting.workbook import write_workbook


class ReportRefinements(unittest.TestCase):
    """Exercise detached rendering without allocating editor or project state."""

    def document(self, template="NLBH"):
        spec = ReportSpec.parse(
            dict(
                font_family="DejaVu Sans",
                sections=[
                    dict(id="schedule", kind="schedule"),
                    dict(id="abstract", kind="measurement_abstract"),
                    dict(id="detail", kind="measurements"),
                    dict(id="analysis", kind="analyses"),
                ],
            )
        )
        item = ScheduleRow("2", "1", "Work", "1", "1.1", "Child", "m", "12", "5", "60", "", "1", "Parent work")
        outputs = tuple(
            MeasurementOutput(str(i), "1.1", "Child", "m", str(i), "", "1", "Parent work") for i in range(1, 9)
        )
        if template == "NLBH":
            columns = ("Description", "Breakup", "No", "L", "B", "H", "Total")
            records = (("Trench", "", "1", "2", "3", "2", "12"),)
            outputs = (replace(outputs[0], quantity="12"),)
            numeric, output_columns = (2, 3, 4, 5, 6), (6,)
        else:
            columns = ("Description", *(f"N{i}" for i in range(1, 9)))
            records = (("Points", *(str(i) for i in range(1, 9))),)
            numeric, output_columns = tuple(range(1, 9)), tuple(range(1, 9))
        sheet = MeasurementSheet(
            1,
            "Work",
            "Detail",
            template,
            columns,
            records,
            (),
            outputs,
            numeric_columns=numeric,
            output_columns=output_columns,
        )
        return ReportDocument(1, "Name of work", spec, (item,), (), "60", measurements=(sheet,))

    def test_single_and_multi_output_sums_and_references_share_the_output_columns(self):
        for template, count in (("NLBH", 1), ("NNNNNNNN", 8)):
            with self.subTest(template=template):
                html = render_html(self.document(template)).split("</style>", 1)[1]
                details = html.split('id="detail"', 1)[1].split("</section>", 1)[0]
                rows = re.findall(r'<tr class="(total-row|reference-row)">(.*?)</tr>', details)
                self.assertEqual([kind for kind, _ in rows], ["total-row", "reference-row", "reference-row"])
                cells = [re.findall(r"<td[^>]*>(.*?)</td>", body) for _, body in rows]
                self.assertEqual(len(cells[0]), 8 if template == "NLBH" else 10)
                self.assertEqual(cells[1][1], "Qty C/o Page No.")
                self.assertEqual(cells[2][1], "Item No.")
                self.assertEqual(sum('href="#abstract:item:0"' in cell for cell in cells[1]), count)
                self.assertEqual(sum('href="#schedule:item:2"' in cell for cell in cells[2]), count)
                self.assertEqual(cells[0][-count:], [str(i) for i in range(1, 9)] if count == 8 else ["12"])
                self.assertIn('<td class="number">2</td>', details)
                self.assertIn("Parent work", html.split('id="abstract"', 1)[1].split("</section>", 1)[0])
                self.assertIn('Child</td><td class="">', html)
                self.assertIn('id="schedule:item:2"', html)

    def test_workbook_output_sums_and_links_align_and_keep_numeric_text_right_aligned(self):
        for template, output_column in (("NLBH", 8), ("NNNNNNNN", 3)):
            with self.subTest(template=template), tempfile.TemporaryDirectory() as directory:
                path = Path(directory, "report.xlsx")
                write_workbook(self.document(template), path)
                workbook = load_workbook(path)
                self.addCleanup(workbook.close)
                sheet = workbook.worksheets[4]
                total = next(cell.row for row in sheet for cell in row if cell.column == 2 and cell.value == "Total")
                self.assertEqual(sheet.cell(total, output_column).data_type, "f")
                carry = sheet.cell(total + 1, output_column)
                number = sheet.cell(total + 2, output_column)
                self.assertTrue(carry.hyperlink.target.startswith("#'Measurement abstract'!"))
                self.assertTrue(number.hyperlink.target.startswith("#'Schedule'!"))
                self.assertTrue(number.font.italic)
                self.assertEqual(number.alignment.horizontal, "right")
                record_row = next(cell.row for row in sheet for cell in row if cell.value in ("Trench", "Points"))
                self.assertEqual(sheet.cell(record_row, output_column).alignment.horizontal, "right")
                abstract = workbook.worksheets[3]
                child = next(cell.row for row in abstract for cell in row if cell.column == 1 and cell.value == "1.1")
                self.assertIsNone(abstract.cell(child, 3).value)
                self.assertEqual(abstract.cell(child - 1, 2).value, "Parent work")

    def test_workbook_merges_headings_and_context_without_duplicate_outputs_or_frozen_rows(self):
        document = self.document()
        analysis = Analysis(
            "1.1",
            "Child analysis\nSecond line",
            "m",
            "",
            "5",
            "5",
            (),
            "Work",
            parent_code="1",
            parent_description="Parent analysis",
        )
        notes = ReportSpec.parse(
            dict(sections=[dict(id="notes", kind="narrative", body="<p>Text</p>", body_format="html")])
        ).sections[0]
        document = replace(
            document,
            analyses=(analysis,),
            narratives=(Narrative("notes", ("<p>Text</p>",)),),
            specification=replace(document.specification, sections=(*document.specification.sections, notes)),
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory, "layout.xlsx")
            write_workbook(document, path)
            with closing(load_workbook(path)) as workbook:
                self.assertEqual(
                    workbook.sheetnames,
                    [
                        "Cover",
                        "Contents",
                        "Schedule",
                        "Measurement abstract",
                        "Measurements",
                        "Analyses of rates",
                        "Notes",
                    ],
                )
                for name in ("Measurements", "Analyses of rates", "Notes"):
                    self.assertIsNone(workbook[name].freeze_panes)
                self.assertFalse(workbook["Notes"].print_options.horizontalCentered)
                for name, width, descriptions in (
                    ("Measurements", 8, ("Parent work", "Child")),
                    ("Analyses of rates", 6, ("1 — Parent analysis", "1.1 — Child analysis\nSecond line")),
                ):
                    sheet = workbook[name]
                    self.assertIn(f"A1:{chr(64 + width)}1", {str(value) for value in sheet.merged_cells.ranges})
                    for description in descriptions:
                        cell = next(cell for row in sheet for cell in row if cell.value == description)
                        self.assertEqual(cell.alignment.horizontal, "left")
                        if "\n" in description:
                            self.assertGreaterEqual(sheet.row_dimensions[cell.row].height, 30)
                        self.assertTrue(
                            any(
                                value.min_row == cell.row and value.min_col == cell.column and value.max_col == width
                                for value in sheet.merged_cells.ranges
                            )
                        )
                    self.assertNotIn("Output", [cell.value for row in sheet for cell in row])

    def test_workbook_names_are_bounded_unique_and_quote_links(self):
        titles = ("Owner's report", "Owner's report", "Cover", "Contents", "x" * 60, "x" * 60, "[]/?*:")
        spec = ReportSpec.parse(
            dict(sections=[dict(id=f"s{i}", kind="schedule", title=title) for i, title in enumerate(titles)])
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory, "names.xlsx")
            write_workbook(replace(self.document(), specification=spec), path)
            with closing(load_workbook(path)) as workbook:
                self.assertEqual(
                    workbook.sheetnames[2:6], ["Owner's report", "Owner's report (2)", "Cover (2)", "Contents (2)"]
                )
                self.assertTrue(all(len(name) <= 31 for name in workbook.sheetnames))
                self.assertEqual(workbook["Contents"]["A2"].hyperlink.target, "#'Owner''s report'!A1")

    def test_child_only_selection_keeps_parent_context_for_both_measurement_views(self):
        with tempfile.TemporaryDirectory() as directory:
            db = ScheduleDatabase(Stack())
            db.create_new_database(str(Path(directory, "source.eproj")))
            try:
                db.insert_item(ScheduleItemModel("1", "Parent", "", category="Work"))
                db.insert_item(ScheduleItemModel("1.1", "Child", "m", category="Work", parent="1"))
                child = db.ScheduleTable.get(code="1.1")
                measurements = db.get_measurement()
                item = MeasurementItemCustom(plugin="_1_NLBH")
                item.itemnos[0] = child.id
                measurements.append_item(item)
                db.set_measurement(measurements)
                spec = ReportSpec.parse(dict(item_ids=[str(child.id)], sections=[dict(id="a", kind="measurements")]))
                document = build_document(db, 1, spec)
                self.assertEqual([row.code for row in document.schedule], ["1.1"])
                self.assertEqual(document.schedule[0].parent_description, "Parent")
                self.assertEqual(document.measurements[0].outputs[0].parent_code, "1")
            finally:
                db.close_database()

    def test_measurement_context_includes_children_and_abstract_parent_only_once(self):
        document = self.document()
        child = replace(document.schedule[0], id="3", code="1.2", description="Second child")
        output = replace(document.measurements[0].outputs[0], code="1.2", description=child.description)
        document = replace(
            document,
            schedule=(*document.schedule, child),
            measurements=(replace(document.measurements[0], outputs=(*document.measurements[0].outputs, output)),),
        )
        html = render_html(document).split("</style>", 1)[1]
        abstract = html.split('id="abstract"', 1)[1].split("</section>", 1)[0]
        detail = html.split('id="detail"', 1)[1].split("</section>", 1)[0]
        self.assertEqual(abstract.count("Parent work"), 1)
        self.assertLess(detail.index("Parent work"), detail.index("1.1 — Child"))
        self.assertIn("1.2 — Second child", detail)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory, "report.xlsx")
            write_workbook(document, path)
            workbook = load_workbook(path)
            self.addCleanup(workbook.close)
            values = [cell.value for row in workbook.worksheets[3] for cell in row]
            self.assertEqual(values.count("Parent work"), 1)

    def test_measurement_description_limits_preserve_records_and_quantities(self):
        document = self.document()
        sections = tuple(
            replace(section, description_words=2) if section.kind == "measurements" else section
            for section in document.specification.sections
        )
        sheet = document.measurements[0]
        output = replace(sheet.outputs[0], description="Long child description retained end")
        document = replace(
            document,
            specification=replace(document.specification, sections=sections),
            measurements=(replace(sheet, description="A long measured sheet caption", outputs=(output,)),),
        )
        html = render_html(document).split('id="detail"', 1)[1].split("</section>", 1)[0]
        self.assertIn("A … caption", html)
        self.assertIn("Long … end", html)
        self.assertIn("Trench", html)
        self.assertIn(">12</td>", html)
        spec = ReportSpec.parse(
            dict(sections=[dict(id="m", kind="measurements", description_words=2, description_lines=1)])
        )
        self.assertEqual(spec.sections[0].description_words, 2)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory, "report.xlsx")
            write_workbook(document, path)
            workbook = load_workbook(path)
            self.addCleanup(workbook.close)
            values = [cell.value for row in workbook.worksheets[4] for cell in row]
            self.assertIn("1. A … caption", values)
            self.assertIn("Long … end", values)

    def test_section_defaults_and_explicit_saved_options(self):
        spec = self.document().specification
        self.assertEqual([section.show_name_of_work for section in spec.sections], [True, True, False, True])
        self.assertTrue(spec.sections[-1].each_item_page)
        saved = ReportSpec.parse(
            dict(sections=[dict(id="a", kind="analyses", show_name_of_work=False, each_item_page=False)])
        )
        self.assertFalse(saved.sections[0].show_name_of_work)
        self.assertFalse(saved.sections[0].each_item_page)

    def test_svg_editor_metadata_is_normalized_but_external_and_active_content_rejected(self):
        def uri(source):
            return "data:image/svg+xml;base64," + base64.b64encode(source.encode()).decode()

        source = """<?xml version="1.0"?><!DOCTYPE svg PUBLIC "-//W3C//DTD SVG 1.1//EN" "http://www.w3.org/Graphics/SVG/1.1/DTD/svg11.dtd">
<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" width="50" height="50">
<metadata><inkscape:info/></metadata><inkscape:namedview/><defs><path id="shape" d="M0 0h10v10z"/></defs><use href="#shape"/>
</svg>"""
        normalized = logo_data(uri(source))
        decoded = base64.b64decode(normalized.partition(",")[2]).decode()
        self.assertNotIn("DOCTYPE", decoded)
        self.assertNotIn("metadata", decoded)
        self.assertIn('href="#shape"', decoded)
        for payload in (
            "<script/>",
            '<use href="https://example.com/image.svg#shape"/>',
            '<image href="file:///tmp/image.png"/>',
        ):
            with self.subTest(payload=payload), self.assertRaises(ValueError):
                logo_data(uri('<svg xmlns="http://www.w3.org/2000/svg">' + payload + "</svg>"))

    def test_confirmed_nonportal_export_replaces_atomically_and_preserves_failed_output(self):
        with (
            tempfile.TemporaryDirectory() as directory,
            patch("modern.backend.persistence.flatpak_document", return_value=False),
        ):
            path = Path(directory, "report.html")
            path.write_text("old")
            with self.assertRaises(RuntimeError):
                with export_output(path, True) as staged:
                    staged.write_text("incomplete")
                    raise RuntimeError("render failed")
            self.assertEqual(path.read_text(), "old")
            with export_output(path, True) as staged:
                staged.write_text("complete")
                self.assertEqual(path.read_text(), "old")
            self.assertEqual(path.read_text(), "complete")
            with self.assertRaises(FileExistsError):
                with export_output(path):
                    self.fail("Unconfirmed overwrite")
            self.assertEqual(list(Path(directory).iterdir()), [path])
