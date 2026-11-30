"""Notes Markdown shares presentation across exports without interpreting estimate text."""

import json
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from openpyxl import load_workbook

from modern.backend.reporting.document import ReportDocument
from modern.backend.reporting.estimate_fields import validate
from modern.backend.reporting.html import render_html
from modern.backend.reporting.markdown import render
from modern.backend.reporting.narrative import build_narratives
from modern.backend.reporting.settings import _encode
from modern.backend.reporting.specification import ReportSpec
from modern.backend.reporting.workbook import write_workbook


class ReportMarkdown(unittest.TestCase):
    """Exercise author syntax, old definitions, bounded errors and Excel fidelity."""

    def document(self, body, **values):
        spec = ReportSpec.parse(
            dict(sections=[dict(id="notes", kind="narrative", body=body, body_format="markdown")], **values)
        )
        snapshot = ReportDocument(1, "# Work **literal** | pipe\n::: right\n<script>x</script>", spec, (), (), "123.00")
        return replace(snapshot, narratives=build_narratives(snapshot))

    def test_headings_lists_emphasis_tables_alignment_and_raw_html(self):
        body = """::: center
## History
**Office** and *reference*
:::

1. Building
   1. Lighting
   2. Fans
2. Services
   - Wiring

| Description | Quantity |
| :--- | ---: |
| Pipe \\| fittings | 2 |

::: right
Name
Designation
:::

<script>alert(1)</script>"""
        result = render(body)
        self.assertIn('<div style="text-align:center"><h2>History</h2>', result)
        self.assertIn("<strong>Office</strong> and <em>reference</em>", result)
        self.assertIn(
            "<ol><li>Building<ol><li>Lighting</li><li>Fans</li></ol></li><li>Services<ul><li>Wiring</li></ul></li></ol>",
            result,
        )
        self.assertIn('<td style="text-align:left">Pipe | fittings</td><td style="text-align:right">2</td>', result)
        self.assertIn('<div style="text-align:right"><p>Name\nDesignation</p></div>', result)
        self.assertIn("&lt;script&gt;", result)
        self.assertNotIn("<script>", result)

    def test_blank_lines_continue_numbering_and_explicit_start_is_preserved(self):
        self.assertEqual(
            render("3. First\n\n4. Second\n   Continued\n\n5. Third"),
            '<ol start="3"><li>First</li><li>Second\nContinued</li><li>Third</li></ol>',
        )

    def test_fields_do_not_introduce_markdown_but_filters_and_conditionals_work(self):
        doc = self.document(
            """{% if organization %}## {{ organization | upper }}{% endif %}

| Work | Total |
| --- | ---: |
| {{ name_of_work }} | {{ estimate_total }} |

{{ office }}""",
            organization="Office *literal*",
            office="**Literal**\n\n# Not a heading",
        )
        page = doc.narratives[0].pages[0]
        self.assertIn("<h2>OFFICE *LITERAL*</h2>", page)
        self.assertIn("# Work **literal** | pipe\n::: right\n&lt;script&gt;x&lt;/script&gt;", page)
        self.assertNotIn("<strong>", page)
        self.assertEqual(page.count("<h2>"), 1)
        self.assertNotIn("<h1>", page)
        self.assertIn('<td style="text-align:right">123.00</td>', page)
        self.assertIn(page, render_html(doc))

    def test_excel_preserves_alignment_emphasis_lists_and_literal_formulas(self):
        doc = self.document("""::: center
## History
:::

| Text | Quantity |
| :--- | ---: |
| **Bold** | 42 |

3. Main
   - Nested

::: right
Signature
:::

=SUM(A1)""")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "report.xlsx"
            write_workbook(doc, path)
            workbook = load_workbook(path, rich_text=True)
            self.addCleanup(workbook.close)
            sheet = workbook["Notes"]
            cells = {str(cell.value): cell for row in sheet for cell in row if cell.value is not None}
            self.assertEqual(cells["History"].alignment.horizontal, "center")
            self.assertEqual(cells["Signature"].alignment.horizontal, "right")
            self.assertEqual(cells["42"].alignment.horizontal, "right")
            self.assertTrue(cells["Bold"].value[0].font.b)
            self.assertEqual(cells["=SUM(A1)"].data_type, "s")
            self.assertTrue(any("Nested" in value for value in cells))
            self.assertIn("3. Main", cells)
            self.assertIsNone(sheet.freeze_panes)

    def test_separator_first_table_has_aligned_body_cells_and_no_header(self):
        doc = self.document("Notes text\n| :--- | ---: |\n| **Work** | {{ estimate_total }} |\n| Office | 42 |")
        page = doc.narratives[0].pages[0]
        self.assertIn("<p>Notes text</p><table>", page)
        self.assertNotIn("<th", page)
        self.assertIn('<td style="text-align:right">123.00</td>', page)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "headerless.xlsx"
            write_workbook(doc, path)
            workbook = load_workbook(path, rich_text=True)
            self.addCleanup(workbook.close)
            cells = {str(cell.value): cell for row in workbook["Notes"] for cell in row if cell.value is not None}
            self.assertEqual(cells["Work"].fill.patternType, None)
            self.assertTrue(cells["Work"].value[0].font.b)
            self.assertEqual(cells["123.00"].alignment.horizontal, "right")

    def test_source_round_trip_old_notes_and_new_defaults(self):
        doc = self.document("## Notes\n\nBody\f::: right\nSignature\n:::")
        encoded = json.loads(_encode(doc.specification))
        self.assertEqual(ReportSpec.parse(encoded), doc.specification)
        self.assertEqual(len(doc.narratives[0].pages), 2)
        self.assertEqual(validate({})["notes_format"], "markdown")
        self.assertEqual(validate({"notes": "# Existing literal"})["notes_format"], "plain")
        self.assertEqual(
            ReportSpec.parse(dict(sections=[dict(id="n", kind="narrative", body="# Existing literal")]))
            .sections[0]
            .body_format,
            "plain",
        )
        self.assertEqual(validate({"notes": "<p>Saved</p>", "notes_format": "html"})["notes_format"], "html")

    def test_malformed_tables_alignment_and_nesting_fail_visibly(self):
        for body in (
            "::: center\nMissing close",
            "::: invalid\nText\n:::",
            ":::",
            "| A | B |\n| --- | --- |\n| Only one |",
            "::: center\n" * 18 + "Text\n" + ":::\n" * 18,
        ):
            with self.subTest(body=body), self.assertRaises(ValueError):
                render(body)
        self.assertEqual(
            render("Text with \\*literal stars\\* and `**code**`"),
            '<p>Text with *literal stars* and <span style="font-family:monospace">**code**</span></p>',
        )
        with self.assertRaises(ValueError):
            self.document("{{ unknown }}")
