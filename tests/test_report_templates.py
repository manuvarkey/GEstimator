"""Author templates preserve report values, reject active content and round trip safely."""

import json
import tempfile
import unittest
from pathlib import Path

from openpyxl import load_workbook

from estimator.data.schedule import ScheduleDatabase, ScheduleItemModel
from estimator.undo import Stack
from modern.backend.reporting import ReportSpec, build_document
from modern.backend.reporting.estimate_fields import default_specification, validate
from modern.backend.reporting.html import render_html
from modern.backend.reporting.markup import parse, stylesheet
from modern.backend.reporting.markup import render_html as markup_html
from modern.backend.reporting.settings import _encode
from modern.backend.reporting.workbook import write_workbook


class ReportTemplates(unittest.TestCase):
    """Test source compatibility and a single immutable HTML/PDF/Excel capture."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.db = ScheduleDatabase(Stack())
        self.db.create_new_database(str(Path(self.temp.name) / "test.eproj"))
        self.addCleanup(self.db.close_database)
        self.db.set_project_settings({**self.db.get_project_settings(), "project_name": '<b>Work & "quote"</b>'})
        self.db.insert_item(ScheduleItemModel("1", "Test", "m", 2, 3, category="Work"))

    def document(self, **spec):
        return build_document(self.db, 1, ReportSpec.parse(spec))

    def test_facing_and_notes_escape_fields_keep_structure_and_write_literal_excel(self):
        source = "<h1>{{ title }}</h1><p>{{ name_of_work }}</p><table><tr><th>Cost</th><td>{{ estimate_total }}</td></tr></table>"
        body = '<h2 style="text-align:center">Scope</h2><p><strong>Bold</strong> and <em>italic</em></p><ol><li>Group<ol><li>Provision</li></ol></li></ol><p>=SUM(A1)</p>'
        before = list(self.db.database.connection().iterdump())
        document = self.document(
            title="<Estimate>",
            facing_template=source,
            facing_css="h1 { color:navy; }",
            sections=[dict(id="notes", kind="narrative", body=body, body_format="html")],
        )
        html = render_html(document)
        self.assertIn('<header class="custom-facing rich-notes">', html)
        self.assertIn(".custom-facing h1{color:navy}", html)
        self.assertIn("&lt;b&gt;Work &amp;", html)
        self.assertNotIn("<b>Work", html)
        self.assertIn("<ol><li>Group<ol><li>Provision</li></ol></li></ol>", html)
        self.assertNotIn('class="cover"', html.split("</style>")[-1])
        destination = Path(self.temp.name) / "report.xlsx"
        write_workbook(document, destination)
        with_workbook = load_workbook(destination, rich_text=True)
        self.addCleanup(with_workbook.close)
        cover, notes = with_workbook["Cover"], with_workbook["Notes"]
        self.assertEqual(str(cover["A1"].value), "<Estimate>")
        self.assertTrue(any(str(cell.value) == "6.00" for row in cover for cell in row))
        values = [cell for row in notes for cell in row if cell.value is not None]
        self.assertTrue(any("Provision" in str(cell.value) for cell in values))
        self.assertTrue(any(str(cell.value) == "=SUM(A1)" and cell.data_type == "s" for cell in values))
        emphasis = next(cell.value for cell in values if str(cell.value) == "Bold and italic")
        self.assertTrue(emphasis[0].font.b)
        self.assertTrue(emphasis[-1].font.i)
        self.assertIsNone(notes.freeze_panes)
        self.assertEqual(before, list(self.db.database.connection().iterdump()))

    def test_plain_notes_and_standard_cover_remain_default_and_empty_custom_restores_cover(self):
        document = self.document(sections=[dict(id="notes", kind="narrative", body="<h1>Literal</h1>")])
        html = render_html(document)
        self.assertIn('class="cover"', html)
        self.assertIn("&lt;h1&gt;Literal&lt;/h1&gt;", html)
        self.assertNotIn('class="custom-facing', html)
        self.assertEqual(document.specification.sections[0].body_format, "plain")

    def test_reject_active_content_external_assets_css_escape_and_bad_structure(self):
        for source in (
            "<script>alert(1)</script>",
            "<iframe></iframe>",
            '<p onclick="alert(1)">x</p>',
            '<img src="https://example.com/x">',
            '<img src="file:///etc/passwd">',
            '<a href="https://example.com">link</a>',
            '<p style="background-color:url(x)">x</p>',
            '<p style="color:expression(x)">x</p>',
            "<p><strong>x</p></strong>",
            "<table><p>lost text</p></table>",
            "<tr><td>x</td></tr>",
            "<table><tr>" + "<td>x</td>" * 13 + "</tr></table>",
        ):
            with self.subTest(source=source), self.assertRaises(ValueError):
                markup_html(source)
        for css in (
            '@import "https://example.com";',
            "@page { margin:0; }",
            "p { background-image:url(x); }",
            "p { color:red !important; }",
            "p { position:fixed; }",
            'p::after { content:"text"; }',
            "p { width:1e100mm; }",
            'p { font-family:"</style>"; }',
        ):
            with self.subTest(css=css), self.assertRaises(ValueError):
                stylesheet(css)
        with self.assertRaises(ValueError):
            parse("<div>" * 34 + "</div>" * 34)
        for source in ("{{ unknown }}", "{{ title.__class__ }}", "{% for x in title %}x{% endfor %}"):
            with self.subTest(source=source), self.assertRaises(ValueError):
                self.document(facing_template=source)

    def test_custom_sources_and_defaults_survive_normalization_without_migration(self):
        source = "<h1>{{ title }}</h1>"
        values = validate(
            dict(facing_template=source, facing_css="h1 { text-align:center; }", notes=source, notes_format="html")
        )
        defaults = default_specification(self.db, values)
        self.assertEqual(defaults["facing_template"], source)
        self.assertEqual(defaults["sections"][0]["body_format"], "html")
        spec = ReportSpec.parse(defaults)

        normalized = ReportSpec.parse(json.loads(_encode(spec)))
        self.assertEqual(spec, normalized)
        self.assertEqual(validate({})["notes_format"], "markdown")
        self.assertEqual(validate({"notes": "Existing notes"})["notes_format"], "plain")
        with self.assertRaises(ValueError):
            self.document(sections=[dict(id="s", kind="schedule", body_format="html")])

    def test_long_markup_cells_continue_without_excel_text_or_row_overflow(self):
        body = "<table><tr><td>" + "Long description " * 3000 + "</td><td>Value</td></tr></table>"
        document = self.document(sections=[dict(id="notes", kind="narrative", body=body, body_format="html")])
        destination = Path(self.temp.name) / "long.xlsx"
        write_workbook(document, destination)
        workbook = load_workbook(destination)
        self.addCleanup(workbook.close)
        sheet = workbook["Notes"]
        text = "".join(str(cell.value or "") for row in sheet for cell in row)
        self.assertEqual(text.count("Long description"), 3000)
        self.assertTrue(all((row.height or 0) <= 409 for row in sheet.row_dimensions.values()))
