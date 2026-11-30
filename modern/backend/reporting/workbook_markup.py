"""Map validated report markup to printable Excel paragraphs, lists and tables.

Excel receives literal values and useful structure rather than browser CSS.
Twelve layout columns allow label/value tables without changing other sheets.
"""

import re
from textwrap import wrap

from openpyxl.cell.rich_text import CellRichText, TextBlock
from openpyxl.cell.text import InlineFont
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.merge import MergedCellRange
from tinycss2.color3 import parse_color

from .markup import Element, parse, table_layout

INLINE = {"span", "strong", "b", "em", "i", "u", "del", "s", "sub", "sup", "small", "br"}


def _styles(node):
    """Read canonical inline CSS from an already validated node."""
    return dict(part.split(":", 1) for part in node.attrs.get("style", "").split(";") if ":" in part)


def _excel_color(value):
    """Excel uses opaque ARGB values for run colors, fills and borders."""
    if re.fullmatch(r"#[0-9a-fA-F]{8}", value):
        if value[-2:] == "00":
            return None
        value = value[:7]
    color = parse_color(value)
    if color and color != "currentColor" and color.alpha:
        return "FF" + "".join(f"{round(channel * 255):02X}" for channel in color[:3])
    return None


def _runs(node, font):
    """Retain Excel-supported inline formatting and write literal text."""
    if isinstance(node, str):
        return [TextBlock(InlineFont(**font), node)] if node else []
    if node.tag == "br":
        return ["\n"]
    font = font.copy()
    if node.tag in {"strong", "b", "th"}:
        font["b"] = True
    if node.tag in {"em", "i"}:
        font["i"] = True
    if node.tag == "u":
        font["u"] = "single"
    if node.tag in {"s", "del"}:
        font["strike"] = True
    if node.tag in {"sub", "sup"}:
        font["vertAlign"] = {"sub": "subscript", "sup": "superscript"}[node.tag]
    styles = _styles(node)
    if styles.get("font-weight") in {"bold", "700"}:
        font["b"] = True
    if styles.get("font-style") == "italic":
        font["i"] = True
    decoration = styles.get("text-decoration", "").split()
    if "underline" in decoration:
        font["u"] = "single"
    if "line-through" in decoration:
        font["strike"] = True
    size = re.fullmatch(r"(\d+(?:\.\d+)?)(pt|px)", styles.get("font-size", ""))
    if size:
        font["sz"] = max(1, min(409, float(size[1]) * (0.75 if size[2] == "px" else 1)))
    color = _excel_color(styles.get("color", ""))
    if color:
        font["color"] = color
    return [run for child in node.children for run in _runs(child, font)]


def _literal(sheet, row, first, last, node, *, prefix="", size=10, bold=False, align="left"):
    """Merge available width and size wrapped rows; long text continues visibly."""
    runs = _runs(node, {"b": bold})
    rich = CellRichText(([prefix] if prefix else []) + runs)
    content = str(rich)
    # Excel limits cell text and row height. Continue oversized blocks on new rows.
    width = (last - first + 1) * 8
    line_size = max([size] + [run.font.sz or size for run in runs if isinstance(run, TextBlock)])
    chunks = _chunks(content, width, line_size)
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
        dimension.height = max(dimension.height or 0, min(409, lines * line_size * 1.6 + 8))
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


def _cell_border(value):
    """Translate the table editor's solid, dotted, dashed and double borders."""
    parts = value.split()
    style = next((word for word in parts if word in {"solid", "dotted", "dashed", "double"}), None)
    if style is None:
        return Side()
    if style == "solid":
        width = next((float(match[1]) for part in parts if (match := re.fullmatch(r"(\d+(?:\.\d+)?)px", part))), 1)
        style = "thick" if width >= 3 else "medium" if width > 1 else "thin"
    color = next((color for part in parts if (color := _excel_color(part))), None)
    return Side(style=style, color=color)


def _table_cell_style(sheet, row, end, first, last, node):
    """Apply a cell's fill and outer borders to its printable Excel range."""
    styles = _styles(node)
    color = _excel_color(styles.get("background-color", ""))
    vertical = {"top": "top", "middle": "center", "bottom": "bottom"}.get(styles.get("vertical-align"), "top")
    border = {
        edge: _cell_border(styles.get(f"border-{edge}", styles.get("border", "")))
        for edge in ("left", "top", "right", "bottom")
    }
    for index in range(row, end):
        cell = sheet.cell(index, first)
        cell.alignment = Alignment(horizontal=_alignment(node), vertical=vertical, wrap_text=True)
        if color or node.tag == "th":
            cell.fill = PatternFill("solid", fgColor=color or "E4EEF2")
        cell.border = Border(**border)
        if last > first:
            # Merged-cell edges are serialized separately by Excel.
            area = f"{get_column_letter(first)}{index}:{get_column_letter(last)}{index}"
            MergedCellRange(sheet, area).format()


def _table(sheet, node, position):
    """Keep table rows and cell spans within a fixed printable twelve-column grid."""
    caption = next((child for child in node.children if isinstance(child, Element) and child.tag == "caption"), None)
    caption_below = caption is not None and _styles(caption).get("caption-side") == "bottom"
    if caption is not None and not caption_below:
        position = _literal(sheet, position, 1, 12, caption, align=_alignment(caption))

    rows = table_layout(node)
    merged = any(span > 1 for _, cells in rows for _, _, _, span in cells)
    table_width = max((width for width, _ in rows), default=0) if merged else None
    row_positions, merges = [], []
    for index, (width, cells) in enumerate(rows):
        if not width:
            raise ValueError("Formatted report tables support up to twelve columns")
        units = table_width or width
        row_positions.append(position)
        next_row = position + 1
        for cell, start, stop, span in cells:
            first = start * 12 // units + 1
            last = stop * 12 // units
            end = _literal(sheet, position, first, last, cell, bold=cell.tag == "th", align=_alignment(cell))
            next_row = max(next_row, end)
            if span > 1 and end == position + 1:
                merges.append((index, index + span, first, last))
            _table_cell_style(sheet, position, end, first, last, cell)
        position = next_row
    row_positions.append(position)
    for start, stop, first, last in merges:
        row = row_positions[start]
        if first < last:
            sheet.unmerge_cells(start_row=row, end_row=row, start_column=first, end_column=last)
        sheet.merge_cells(start_row=row, end_row=row_positions[stop] - 1, start_column=first, end_column=last)
    if caption_below:
        position = _literal(sheet, position, 1, 12, caption, align=_alignment(caption))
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
    value = _styles(node).get("text-align", fallback).strip()
    return value if value in {"left", "center", "right", "justify"} else fallback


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
        elif node.tag == "hr":
            rule = _styles(node).get("border-top", "").split()
            weight = next((style for style in rule if style in {"dashed", "dotted"}), "thin")
            for column in range(1, 13):
                sheet.cell(position, column).border = Border(bottom=Side(style=weight))
            position += 1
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
