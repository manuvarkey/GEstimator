"""Map validated report markup to printable Excel paragraphs, lists and tables.

Excel receives literal values and useful structure rather than browser CSS.
Twelve layout columns allow label/value tables without changing other sheets.
"""

from textwrap import wrap

from openpyxl.cell.rich_text import CellRichText, TextBlock
from openpyxl.cell.text import InlineFont
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from .markup import Element, parse

INLINE = {"span", "strong", "b", "em", "i", "u", "small", "br"}


def _runs(node, bold=False, italic=False, underline=False):
    """Retain inline emphasis without turning author strings into Excel formulas."""
    if isinstance(node, str):
        return [TextBlock(InlineFont(b=bold, i=italic, u="single" if underline else None), node)] if node else []
    if node.tag == "br":
        return ["\n"]
    return [
        run
        for child in node.children
        for run in _runs(
            child,
            bold or node.tag in {"strong", "b", "th"},
            italic or node.tag in {"em", "i"},
            underline or node.tag == "u",
        )
    ]


def _literal(sheet, row, first, last, node, *, prefix="", size=10, bold=False, align="left"):
    """Merge available width and size wrapped rows; long text continues visibly."""
    runs = _runs(node, bold=bold)
    rich = CellRichText(([prefix] if prefix else []) + runs)
    content = str(rich)
    # Excel limits cell text and row height. Continue oversized blocks on new rows.
    width = (last - first + 1) * 8
    chunks = _chunks(content, width, size)
    for offset, chunk in enumerate(chunks):
        cell = sheet.cell(row + offset, first)
        cell.value = rich if len(chunks) == 1 else chunk
        cell.data_type = "s"
        cell.font = Font(size=size, bold=bold)
        cell.alignment = Alignment(horizontal=align, vertical="top", wrap_text=True)
        if last > first:
            sheet.merge_cells(start_row=row + offset, start_column=first, end_row=row + offset, end_column=last)
        lines = sum(max(1, len(wrap(line, max(8, width)))) for line in chunk.split("\n"))
        dimension = sheet.row_dimensions[row + offset]
        dimension.height = max(dimension.height or 0, min(409, lines * size * 1.6 + 8))
    return row + len(chunks)


def _chunks(content, width, size):
    """Continue text before it exceeds Excel's maximum visible row height."""
    budget = max(1, int(300 / (size * 1.6)))
    chunks, start, column, lines = [], 0, 0, 1
    for index, char in enumerate(content):
        column += 1
        if char == "\n" or column >= width:
            lines += 1
            column = 0
        if lines >= budget:
            chunks.append(content[start : index + 1])
            start, lines = index + 1, 1
    if start < len(content) or not chunks:
        chunks.append(content[start:])
    return chunks


def _table(sheet, node, position):
    """Keep table rows and cell spans within a fixed printable twelve-column grid."""
    rows = []
    for child in node.children:
        if isinstance(child, Element) and child.tag == "tr":
            rows.append(child)
        elif isinstance(child, Element) and child.tag in {"thead", "tbody", "tfoot"}:
            rows.extend(row for row in child.children if isinstance(row, Element) and row.tag == "tr")
    for row in rows:
        cells = [child for child in row.children if isinstance(child, Element) and child.tag in {"td", "th"}]
        units = sum(int(cell.attrs.get("colspan", 1)) for cell in cells)
        if not 1 <= units <= 12:
            raise ValueError("Formatted report tables support up to twelve columns")
        unit, next_row = 0, position + 1
        for cell in cells:
            first = unit * 12 // units + 1
            unit += int(cell.attrs.get("colspan", 1))
            last = unit * 12 // units
            end = _literal(sheet, position, first, last, cell, bold=cell.tag == "th", align=_alignment(cell))
            next_row = max(next_row, end)
            if cell.tag == "th":
                sheet.cell(position, first).fill = PatternFill("solid", fgColor="E4EEF2")
        position = next_row
    return position + 1


def write_markup(sheet, source, start=1, logo=""):
    """Write validated HTML structure and return the first free row."""
    root = parse(source, logo)
    for column in range(1, 13):
        sheet.column_dimensions[get_column_letter(column)].width = 8
    sheet.print_options.horizontalCentered = False
    sheet.sheet_properties.pageSetUpPr.fitToPage = True
    sheet.page_setup.fitToWidth = 1
    sheet.page_setup.fitToHeight = 0
    sheet.page_setup.orientation = "portrait"
    sheet.freeze_panes = None
    return _blocks(sheet, root.children, start)


def _alignment(node, fallback="left"):
    """Preserve explicit Markdown paragraph and table column alignment in Excel."""
    style = dict(part.split(":", 1) for part in node.attrs.get("style", "").split(";") if ":" in part)
    value = style.get("text-align", fallback).strip()
    return value if value in {"left", "center", "right"} else fallback


def _blocks(sheet, children, position, depth=0, ordered=False, alignment="left", start=1):
    """Flatten layout containers while keeping paragraph and list ordering."""
    number = start - 1
    for node in children:
        if isinstance(node, str):
            if node.strip():
                position = _literal(sheet, position, 1, 12, node)
            continue
        if node.tag == "table":
            position = _table(sheet, node, position)
        elif node.tag in {"ul", "ol"}:
            position = _blocks(
                sheet, node.children, position, depth + 1, node.tag == "ol", alignment, int(node.attrs.get("start", 1))
            )
        elif node.tag == "div" or (
            node.tag == "li" and any(isinstance(child, Element) and child.tag not in INLINE for child in node.children)
        ):
            if node.tag == "li":
                number += 1
                inline = Element(
                    "p",
                    children=[
                        child for child in node.children if not isinstance(child, Element) or child.tag in INLINE
                    ],
                )
                marker = f"{number}. " if ordered else "• "
                position = _literal(sheet, position, min(depth + 1, 6), 12, inline, prefix=marker, align=alignment)
                nested = [child for child in node.children if isinstance(child, Element) and child.tag not in INLINE]
            else:
                nested = node.children
            position = _blocks(sheet, nested, position, depth, ordered, _alignment(node, alignment))
        elif node.tag not in {"img", "hr"}:
            heading = node.tag.startswith("h") and node.tag[1:].isdigit()
            number += node.tag == "li"
            marker = (f"{number}. " if ordered else "• ") if node.tag == "li" else ""
            align = _alignment(node, alignment)
            position = _literal(
                sheet,
                position,
                min(depth + 1, 6),
                12,
                node,
                prefix=marker,
                size=max(11, 18 - int(node.tag[1:]) * 2) if heading else 10,
                bold=heading,
                align=align,
            )
        else:
            position += 1
    return position
