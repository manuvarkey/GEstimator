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
from modern.backend.reporting.markup import parse, stylesheet, visual_editor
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

    def test_visual_editor_preserves_fields_and_leaves_advanced_source_in_source_mode(self):
        basic = '<h1 style="text-align: center;">{{ title }}</h1><p>A &amp; B</p>'
        self.assertEqual(
            visual_editor({"source": basic}), '<h1 style="text-align:center">{{ title }}</h1><p>A &amp; B</p>'
        )
        for source in (
            '<div class="identity">Office</div>',
            '<p style="position:absolute">Office</p>',
            '<p style="text-align:url(example)">Office</p>',
            "{% if title %}<p>{{ title }}</p>{% endif %}",
            "<p>{{ title | upper }}</p>",
            "<p>&#123;&#123; title &#125;&#125;</p>",
            '<table class="custom"><tr><td>Office</td></tr></table>',
            '<p onclick="invalid">Office</p>',
        ):
            with self.subTest(source=source):
                self.assertIsNone(visual_editor({"source": source}))

    def test_visual_table_and_text_styles_round_trip_to_report_formats(self):
        source = (
            '<p><del><sub><span style="font-size:18pt;color:rgb(12, 34, 56);'
            'background-color:rgba(255, 255, 0, 0.5)">Label</span></sub></del><sup>2</sup></p>'
            '<hr style="border:0;border-top:1px dashed currentcolor">'
            '<table><caption>Rates</caption><colgroup><col style="width:30%"><col></colgroup>'
            '<tbody><tr><td rowspan="2" style="border:2px solid rgb(12, 34, 56);'
            'background-color:#ffee00;vertical-align:middle;text-align:right">Item</td><td>One</td></tr>'
            "<tr><td>Two</td></tr></tbody></table>"
        )
        canonical = visual_editor({"source": source})
        self.assertIsNotNone(canonical)
        self.assertIn("color:#0c2238;background-color:#ffff0080", canonical)
        document = self.document(facing_template=source)
        self.assertIn(canonical, render_html(document))
        destination = Path(self.temp.name) / "styled.xlsx"
        write_workbook(document, destination)
        workbook = load_workbook(destination, rich_text=True)
        self.addCleanup(workbook.close)
        cover = workbook["Cover"]
        run, exponent = cover["A1"].value
        self.assertEqual((run.font.strike, run.font.vertAlign, run.font.sz), (True, "subscript", 18))
        self.assertEqual(run.font.color.rgb, "FF0C2238")
        self.assertEqual(exponent.font.vertAlign, "superscript")
        self.assertEqual(cover["A2"].border.bottom.style, "dashed")
        self.assertEqual(str(cover["A3"].value), "Rates")
        self.assertIn("A4:F5", str(cover.merged_cells))
        self.assertEqual(str(cover["G5"].value), "Two")
        cell = cover["A4"]
        self.assertEqual((cell.alignment.horizontal, cell.alignment.vertical), ("right", "center"))
        self.assertEqual(cell.fill.fgColor.rgb, "FFFFEE00")
        self.assertEqual((cell.border.left.style, cell.border.left.color.rgb), ("medium", "FF0C2238"))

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
        self.assertIn('<header id="report:cover" class="custom-facing rich-notes">', html)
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

    def test_html_notes_keep_literal_text_and_empty_custom_restores_standard_cover(self):
        document = self.document(
            sections=[
                dict(id="notes", kind="narrative", body="<p>&lt;h1&gt;Literal&lt;/h1&gt;</p>", body_format="html")
            ]
        )
        html = render_html(document)
        self.assertIn('class="cover"', html)
        self.assertIn("&lt;h1&gt;Literal&lt;/h1&gt;", html)
        self.assertNotIn('class="custom-facing', html)
        self.assertEqual(document.specification.sections[0].body_format, "html")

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
            '<table><tr><td rowspan="2">x</td></tr></table>',
            '<table><tr><td rowspan="2">x</td></tr><tr><td colspan="12">y</td></tr></table>',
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
        self.assertEqual(validate({})["notes_format"], "html")
        for legacy in ({}, {"notes_format": "plain"}):
            with self.subTest(legacy=legacy), self.assertRaisesRegex(ValueError, "Estimate notes require HTML"):
                validate({"notes": "Existing notes", **legacy})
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
