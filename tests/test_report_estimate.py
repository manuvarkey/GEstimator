"""Estimate metadata, grouped contents, templated pages and bundled report fonts."""

import base64
import json
import shutil
import subprocess
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from openpyxl import load_workbook

from estimator.data.measurement import MeasurementItemCustom, MeasurementItemHeading
from estimator.data.schedule import ResourceItemModel, ScheduleDatabase, ScheduleItemModel
from estimator.undo import Stack
from modern.backend.reporting import ReportSpec, build_document
from modern.backend.reporting.estimate_fields import KEY, default_specification, validate
from modern.backend.reporting.html import render_html
from modern.backend.reporting.narrative import render
from modern.backend.reporting.pdf import find_renderer, render_pdf
from modern.backend.reporting.settings import KEY as REPORT_KEY
from modern.backend.reporting.workbook import write_workbook
from modern.backend.service import Service


class EstimateReports(unittest.TestCase):
    """Check document behavior and persistence rather than UI implementation details."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.service = Service()
        self.addCleanup(self.service.close)
        self.defaults = dict(
            organization="Office",
            reference="REF",
            signoff_blocks=[dict(caption="Engineer", body="A. Person\nDivision")],
        )
        self.service.call("project.new", {})
        self.db = self.service.db
        values = self.db.get_project_settings()
        values["project_name"] = "Test work"
        self.db.set_project_settings(values)
        for code, category in (("A", "Civil"), ("B", "Civil"), ("C", "Electrical")):
            model = ScheduleItemModel(code, code + " description", "m", 10, 2, category=category)
            model.resources = {"R": ResourceItemModel("R", "Material", "kg", 5, category="Materials")}
            model.add_ana_group("Materials")
            model.add_ana_res(["R", 2, ""], 0)
            model.add_ana_sum("Total")
            self.db.insert_item(model)
        measurement = self.db.get_measurement()
        for category in ("Civil", "Electrical"):
            heading = MeasurementItemHeading()
            heading.remark = category
            measurement.append_item(heading)
            for index in range(2):
                item = MeasurementItemCustom(plugin="_1_NLBH")
                item.remark = f"{category} sheet {index + 1}"
                measurement.append_item(item)
        self.db.set_measurement(measurement)

    def document(self, **changes):
        spec = default_specification(self.db, self.defaults)
        spec.update(changes)
        return build_document(self.db, self.service.revision, ReportSpec.parse(spec))

    def test_program_defaults_seed_unsaved_report_and_legacy_values_take_precedence(self):
        def read(organization):
            return self.service.call(
                "report.settings",
                dict(revision=self.service.revision, estimate_defaults=dict(organization=organization)),
            )

        self.assertNotIn(KEY, self.db.get_project_settings())
        spec = read("Office")["defaults"]
        self.assertEqual(
            [item["id"] for item in spec["sections"]][:5],
            ["narrative", "notes-signoff", "abstract", "signoff", "schedule"],
        )
        self.assertFalse(spec["sections"][3]["new_page"])
        self.assertEqual(spec["organization"], "Office")
        self.assertEqual(read("Other office")["defaults"]["organization"], "Other office")
        settings = self.db.get_project_settings()
        settings[KEY] = json.dumps(
            {**self.defaults, "organization": "Legacy office", "issue_date": "Issued for tender"}
        )
        self.db.set_project_settings(settings)
        legacy = read("Other office")["defaults"]
        self.assertEqual(legacy["organization"], "Legacy office")
        self.assertEqual(legacy["issue_date"], "Issued for tender")
        self.assertEqual(legacy["sections"][3]["signoff_blocks"], self.defaults["signoff_blocks"])
        self.service.call(
            "report.settings.apply",
            dict(revision=self.service.revision, specification={**legacy, "organization": "Edited office"}),
        )
        path = str(Path(self.temp.name) / "saved.eproj")
        self.service.call("project.save_copy", dict(path=path))
        self.service.call("project.open", dict(path=path))
        self.assertEqual(read("New defaults")["specification"]["organization"], "Edited office")
        self.assertEqual(self.service.db.get_project_settings()[KEY], settings[KEY])

    def test_notes_and_signoff_heading_visibility_in_html_and_workbook(self):
        defaults = default_specification(
            self.db, {**self.defaults, "notes": "<p>Scope of work</p>", "notes_format": "html"}
        )
        notes, notes_signoff, abstract, signoff, *_ = defaults["sections"]
        self.assertTrue(notes["show_title"])
        for section in (notes_signoff, signoff):
            self.assertTrue(section["enabled"])
            self.assertFalse(section["show_title"])
            self.assertFalse(section["show_name_of_work"])
            self.assertFalse(section["new_page"])
        notes.update(show_title=False, show_name_of_work=False)
        notes_signoff["show_name_of_work"] = True
        signoff["show_title"] = True
        document = build_document(self.db, self.service.revision, ReportSpec.parse(defaults))
        html = render_html(document)
        self.assertIn('href="#narrative">Notes</a>', html)
        self.assertIn('id="narrative"><div', html)
        self.assertIn('id="notes-signoff"><p class="work-name">Name of work: Test work', html)
        self.assertIn('id="signoff"><h1>Signoff</h1>', html)
        path = Path(self.temp.name) / "heading-visibility.xlsx"
        write_workbook(document, path)
        with closing(load_workbook(path)) as workbook:
            sheet = workbook["Notes"]
            values = [str(cell.value) for cell in sheet["A"]]
            self.assertEqual(values[0], "Scope of work")
            self.assertIn("Test work", values)
            self.assertNotIn("Notes signoff", values)
            self.assertIn("Engineer", values)
            self.assertIn("Signoff", [cell.value for cell in workbook["Abstract of estimate"]["A"]])
            self.assertEqual(workbook["Contents"]["A2"].hyperlink.target, "#'Notes'!A1")

        # Saved definitions from before heading controls retain their printed headings.
        settings = self.db.get_project_settings()
        settings[REPORT_KEY] = json.dumps(dict(sections=[dict(id="old", kind="signoff", show_name_of_work=True)]))
        self.db.set_project_settings(settings)
        saved = self.service.call("report.settings", dict(revision=self.service.revision))
        self.assertTrue(saved["specification"]["sections"][0]["show_title"])
        self.assertTrue(saved["specification"]["sections"][0]["show_name_of_work"])

    def test_logo_and_office_are_saved_and_signoff_remains_escaped(self):
        def image(source):
            return "data:image/svg+xml;base64," + base64.b64encode(source.encode()).decode()

        logo = image('<svg xmlns="http://www.w3.org/2000/svg"><rect width="5" height="5"/></svg>')
        program = validate(dict(office="<Office>\nDivision", logo=logo, issue_date="Old default"))
        self.assertNotIn("issue_date", program)
        settings = self.db.get_project_settings()
        settings[KEY] = json.dumps(dict(**program, issue_date="Issued for tender"))
        values = json.loads(settings[KEY])
        values["headings"]["signoff"] = "Approval"
        values["signoff_intro"] = "Certified for {{ office }}"
        settings[KEY] = json.dumps(values)
        self.db.set_project_settings(settings)
        path = str(Path(self.temp.name) / "embedded.eproj")
        self.service.call("project.save_copy", dict(path=path))
        self.service.call("project.open", dict(path=path))
        defaults = default_specification(self.service.db)
        self.assertEqual(defaults["logo"], logo)
        self.assertEqual(defaults["issue_date"], "Issued for tender")
        self.assertEqual(defaults["sections"][3]["title"], "Approval")
        html = render_html(build_document(self.service.db, self.service.revision, ReportSpec.parse(defaults)))
        self.assertIn(f'src="{logo}"', html)
        self.assertIn('class="cover-office">&lt;Office&gt;\nDivision', html)
        self.assertIn("Certified for &lt;Office&gt;\nDivision", html)
        for invalid in (
            "https://example.invalid/logo.svg",
            image('<svg xmlns="http://www.w3.org/2000/svg"><script/></svg>'),
            image(
                '<svg xmlns="http://www.w3.org/2000/svg"><path style="fill:url(https://example.invalid/logo)"/></svg>'
            ),
        ):
            with self.subTest(logo=invalid), self.assertRaises(ValueError):
                ReportSpec.parse(dict(logo=invalid))

    def test_categories_item_contents_and_independent_pages(self):
        document = self.document(
            sections=[dict(id=kind, kind=kind, each_item_page=True) for kind in ("analyses", "measurements")]
        )
        self.assertEqual([item.category for item in document.analyses], ["Civil", "Civil", "Electrical"])
        self.assertEqual([item.number for item in document.measurements], ["1.1", "1.2", "2.1", "2.2"])
        html = render_html(document)
        for target in (
            "analyses:category:0",
            "analyses:analysis:1",
            "measurements:category:1",
            "measurements:measurement:3",
        ):
            self.assertIn(f'href="#{target}"', html)
            self.assertIn(f'id="{target}"', html)
        self.assertIn('class="item-heading"', html)
        self.assertEqual(html.count('class="measurement-item item-page"'), 2)
        path = Path(self.temp.name) / "report.xlsx"
        write_workbook(document, path)
        with closing(load_workbook(path)) as workbook:
            self.assertEqual(len(workbook.worksheets[2].row_breaks.brk), 2)
            self.assertEqual(len(workbook.worksheets[3].row_breaks.brk), 3)
            heading = next(cell for row in workbook.worksheets[2] for cell in row if cell.value == "A — A description")
            self.assertTrue(heading.font.bold)
            self.assertEqual(heading.font.sz, 10)

    def test_xlsx_analysis_omits_rate_summaries_and_keeps_two_blank_rows(self):
        for separate in (False, True):
            with self.subTest(separate=separate):
                document = self.document(sections=[dict(id="a", kind="analyses", each_item_page=separate)])
                path = Path(self.temp.name) / "analysis-spacing.xlsx"
                write_workbook(document, path)
                with closing(load_workbook(path)) as workbook:
                    sheet = workbook["Analyses of rates"]
                    values = [cell.value for row in sheet for cell in row]
                    self.assertNotIn("Stored schedule rate", values)
                    self.assertNotIn("Calculated analysis rate", values)
                    first, second = document.analyses[:2]
                    first_row = next(
                        cell.row for row in sheet for cell in row if cell.value == f"{first.code} — {first.description}"
                    )
                    second_row = next(
                        cell.row
                        for row in sheet
                        for cell in row
                        if cell.value == f"{second.code} — {second.description}"
                    )
                    final_row = first_row + 1 + len(first.rows)
                    self.assertEqual(second_row - final_row - 1, 0 if separate else 2)
                    self.assertEqual(sheet.cell(final_row, 6).data_type, "f")
                    for row in sheet.iter_rows(min_row=final_row + 1, max_row=second_row - 1):
                        self.assertTrue(all(cell.value is None for cell in row))

    def test_long_schedule_row_starts_on_the_previous_rows_page(self):
        renderer = find_renderer()
        pdftotext = shutil.which("pdftotext")
        if not renderer or not pdftotext:
            self.skipTest("The PDF renderer and pdftotext are required")
        for index in range(16):
            self.db.insert_item(
                ScheduleItemModel(f"R{index:02}", f"Filler row {index:02}", "m", 1, 1, category="Civil")
            )
        description = "\n".join(f"Continuation line {index:02}" for index in range(34))
        self.db.insert_item(ScheduleItemModel("LONG", description, "m", 1, 1, category="Civil"))
        document = self.document(sections=[dict(id="work", kind="schedule", columns=["code", "description"])])
        rendered, _ = render_pdf(render_html(document), renderer)
        path = Path(self.temp.name) / "rows.pdf"
        path.write_bytes(rendered)
        pages = subprocess.check_output(
            [pdftotext, "-enc", "UTF-8", "-layout", str(path), "-"], encoding="utf-8"
        ).split("\f")
        preceding = next(page for page in pages if "Filler row 15" in page)
        continuation = next(page for page in pages if "Continuation line 33" in page)
        self.assertIn("Continuation line 00", preceding)
        self.assertNotIn("Continuation line 33", preceding)
        self.assertIn("Description", continuation)

    def test_inline_and_separate_editable_signoffs_and_work_name(self):
        sections = [
            dict(id="schedule", kind="schedule", show_name_of_work=True),
            dict(id="signoff", kind="signoff", signoff_blocks=self.defaults["signoff_blocks"]),
        ]
        doc = self.document(sections=sections)
        html = render_html(doc)
        self.assertIn('class="section inline" id="signoff"', html)
        self.assertIn("Name of work: Test work", html)
        self.assertIn("<strong>Engineer</strong>", html)
        self.assertIn("A. Person\nDivision", html)
        path = Path(self.temp.name) / "report.xlsx"
        write_workbook(doc, path)
        workbook = load_workbook(path)
        self.assertEqual(workbook.sheetnames, ["Cover", "Contents", "Schedule"])
        self.assertTrue(any(cell.value == "Engineer" for row in workbook.worksheets[2] for cell in row))
        workbook.close()
        sections[1]["new_page"] = True
        write_workbook(self.document(sections=sections), path)
        workbook = load_workbook(path)
        self.assertEqual(len(workbook.sheetnames), 4)
        workbook.close()

    def test_templated_notes_pages_and_literal_output(self):
        source = (
            "<p>Work: {{ name_of_work }}</p><p>{{ organization | upper }}</p><p>{{ estimate_total }}</p>"
            "\f{% if reference %}<p>Ref: {{ reference }}</p>{% endif %}"
        )
        doc = self.document(sections=[dict(id="notes", kind="narrative", body=source, body_format="html")])
        self.assertEqual(
            doc.narratives[0].pages, ("<p>Work: Test work</p><p>OFFICE</p><p>60.00</p>", "<p>Ref: REF</p>")
        )
        self.assertEqual(doc.specification.sections[0].body, source)
        path = Path(self.temp.name) / "notes.xlsx"
        write_workbook(doc, path)
        workbook = load_workbook(path)
        self.assertEqual(
            [workbook.worksheets[2][f"A{row}"].value for row in (3, 4, 5)], ["Work: Test work", "OFFICE", "60.00"]
        )
        self.assertEqual(len(workbook.worksheets[2].row_breaks.brk), 1)
        workbook.close()
        for source in (
            "{{ unknown }}",
            '{{ "x" * 1000000 }}',
            "{% for x in range(10) %}x{% endfor %}",
            "{{ organization.__class__ }}",
            '{% include "file" %}',
        ):
            with self.subTest(source=source), self.assertRaises(ValueError):
                render(source, dict(organization="Office"))

    def test_bundled_font_is_embedded_only_for_default_or_iosevka(self):
        html = render_html(self.document(sections=[]))
        self.assertEqual(html.count("data:font/woff2;base64,"), 2)
        self.assertIn('font-family:"Iosevka"', html)
        self.assertLess(len(html.encode("utf-8")), 10_000_000)
        custom = render_html(self.document(sections=[], font_family="DejaVu Serif"))
        self.assertNotIn("data:font/", custom)

    def test_long_notes_are_not_truncated_by_excel_cell_limits(self):
        body = "x" * 40000
        document = self.document(sections=[dict(id="notes", kind="narrative", body=body, body_format="html")])
        path = Path(self.temp.name) / "long-notes.xlsx"
        write_workbook(document, path)
        with closing(load_workbook(path)) as workbook:
            sheet = workbook.worksheets[2]
            restored = "".join(sheet.cell(row, 1).value or "" for row in range(3, sheet.max_row + 1))
            self.assertEqual(restored, body)
            self.assertTrue(all(len(sheet.cell(row, 1).value or "") <= 32767 for row in range(3, sheet.max_row + 1)))
        six = "\f".join("abcdef")
        section = dict(id="notes", kind="narrative", body=six, body_format="html")
        self.assertEqual(ReportSpec.parse(dict(sections=[section])).sections[0].body, six)
        with self.assertRaises(ValueError):
            ReportSpec.parse(dict(sections=[{**section, "body": six + "\fg"}]))
