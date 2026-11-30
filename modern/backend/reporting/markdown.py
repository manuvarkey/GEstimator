"""Small bounded notes Markdown mapped to the shared report presentation tree.

This supports author notes, not arbitrary HTML or a full CommonMark document.
Decode estimate-field entities only after recognizing syntax so project strings
cannot introduce headings, tables, emphasis or alignment directives.
"""

import re
from html import unescape

from .markup import Element, render_html

LIST = re.compile(r"^( *)([-+*]|\d+[.)])\s+(.*)$")
HEADING = re.compile(r"^(#{1,6})\s+(.+)$")
INLINE = re.compile(r"\\([\\`*_{}\[\]()#+.!|>-])|(`)([^`\n]+)\2|(\*\*|__)(.+?)\4|(\*|_)([^\n]+?)\6")
SEPARATOR = re.compile(r"^:?-{3,}:?$")


def inline(source):
    """Recognize emphasis and code before decoding escaped literal field values."""
    result, position = [], 0
    for match in INLINE.finditer(source):
        if match.start() > position:
            result.append(unescape(source[position : match.start()]))
        if match[1] is not None:
            result.append(match[1])
        elif match[2] is not None:
            result.append(Element("span", {"style": "font-family:monospace"}, [unescape(match[3])]))
        else:
            tag, text = ("strong", match[5]) if match[4] else ("em", match[7])
            # Code stays literal; only the matched author emphasis becomes markup.
            result.append(Element(tag, children=[unescape(text)]))
        position = match.end()
    if position < len(source):
        result.append(unescape(source[position:]))
    return result


def _cells(line):
    """Split pipe tables while retaining escaped literal pipes in cell text."""
    source = line.strip()
    if source.startswith("|"):
        source = source[1:]
    if source.endswith("|") and not source.endswith("\\|"):
        source = source[:-1]
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", source)]


class _Parser:
    """A cursor keeps nested lists and alignment blocks in source order."""

    def __init__(self, source):
        self.lines = source.replace("\r\n", "\n").replace("\r", "\n").expandtabs(4).split("\n")
        self.position = 0

    def blocks(self, depth=0, aligned=False):
        """Parse headings, paragraphs, tables, lists and explicit alignment blocks."""
        if depth > 16:
            raise ValueError("Notes Markdown nesting exceeds sixteen levels")
        output = []
        while self.position < len(self.lines):
            line = self.lines[self.position].strip()
            self.position += 1
            if not line:
                continue
            if line == ":::":
                if not aligned:
                    raise ValueError("Unmatched notes alignment marker")
                return output
            if line.startswith("::: "):
                alignment = line[4:].strip()
                if alignment not in {"left", "center", "right"}:
                    raise ValueError("Use left, center or right notes alignment")
                output.append(Element("div", {"style": "text-align:" + alignment}, self.blocks(depth + 1, True)))
            elif heading := HEADING.fullmatch(line):
                output.append(Element("h" + str(len(heading[1])), children=inline(heading[2])))
            elif re.fullmatch(r"(?:-{3,}|\*{3,}|_{3,})", line):
                output.append(Element("hr"))
            elif LIST.match(self.lines[self.position - 1]):
                self.position -= 1
                output.append(self.list(depth + 1))
            elif self._headerless(self.position - 1):
                self.position -= 1
                output.append(self.table())
            elif "|" in line and self._separator(self.position):
                output.append(self.table(line))
            else:
                paragraph = [line]
                while self.position < len(self.lines) and not self._boundary(self.position):
                    paragraph.append(self.lines[self.position].strip())
                    self.position += 1
                output.append(Element("p", children=inline("\n".join(paragraph))))
        if aligned:
            raise ValueError("Close the notes alignment block with :::")
        return output

    def _separator(self, index):
        cells = _cells(self.lines[index]) if index < len(self.lines) else ()
        return bool(cells) and all(SEPARATOR.fullmatch(cell.replace(" ", "")) for cell in cells)

    def _headerless(self, index):
        line = self.lines[index].strip()
        return (
            line.startswith("|")
            and line.endswith("|")
            and self._separator(index)
            and index + 1 < len(self.lines)
            and "|" in self.lines[index + 1]
        )

    def _boundary(self, index):
        line = self.lines[index].strip()
        return (
            not line
            or line.startswith(":::")
            or HEADING.fullmatch(line)
            or LIST.match(self.lines[index])
            or re.fullmatch(r"(?:-{3,}|\*{3,}|_{3,})", line)
            or self._headerless(index)
            or ("|" in line and self._separator(index + 1))
        )

    def table(self, header=None):
        """A leading delimiter starts a body-only table. Colons control alignment."""
        separators = [cell.replace(" ", "") for cell in _cells(self.lines[self.position])]
        self.position += 1
        columns = len(separators)
        if not 1 <= columns <= 12 or (header is not None and len(_cells(header)) != columns):
            raise ValueError("Notes tables need matching columns and up to twelve columns")
        alignments = [
            "center" if cell.startswith(":") and cell.endswith(":") else "right" if cell.endswith(":") else "left"
            for cell in separators
        ]

        def row(source, tag):
            cells = _cells(source)
            if len(cells) != columns:
                raise ValueError("Notes table rows must have the same number of columns")
            return Element(
                "tr",
                children=[
                    Element(tag, {"style": "text-align:" + align}, inline(value))
                    for value, align in zip(cells, alignments)
                ],
            )

        rows = [row(header, "th")] if header is not None else []
        while (
            self.position < len(self.lines) and "|" in self.lines[self.position] and self.lines[self.position].strip()
        ):
            rows.append(row(self.lines[self.position], "td"))
            self.position += 1
        return Element("table", children=rows)

    def list(self, depth):
        """Retain list indentation, nested lists and indented continuation text."""
        if depth > 16:
            raise ValueError("Notes Markdown nesting exceeds sixteen levels")
        first = LIST.match(self.lines[self.position])
        indent, ordered = len(first[1]), first[2][0].isdigit()
        start = int(first[2][:-1]) if ordered else 1
        if not 1 <= start <= 10000:
            raise ValueError("Notes list numbering must start between 1 and 10000")
        output = Element("ol" if ordered else "ul", {"start": str(start)} if ordered and start != 1 else {})
        while self.position < len(self.lines):
            match = LIST.match(self.lines[self.position])
            if not match or len(match[1]) != indent or match[2][0].isdigit() != ordered:
                break
            self.position += 1
            item = Element("li", children=inline(match[3]))
            output.children.append(item)
            while self.position < len(self.lines):
                line = self.lines[self.position]
                if not line.strip():
                    next_line = self.position + 1
                    while next_line < len(self.lines) and not self.lines[next_line].strip():
                        next_line += 1
                    if (
                        next_line < len(self.lines)
                        and len(self.lines[next_line]) - len(self.lines[next_line].lstrip()) > indent
                    ):
                        self.position = next_line
                        continue
                    if next_line < len(self.lines):
                        next_item = LIST.match(self.lines[next_line])
                        if next_item and len(next_item[1]) == indent and next_item[2][0].isdigit() == ordered:
                            self.position = next_line
                    break
                nested = LIST.match(line)
                if nested and len(nested[1]) > indent:
                    item.children.append(self.list(depth + 1))
                elif len(line) - len(line.lstrip()) > indent:
                    item.children.extend(["\n", *inline(line.strip())])
                    self.position += 1
                else:
                    break
        return output


def render(source):
    """Emit escaped, validated presentation shared by HTML/PDF and Excel."""
    nodes = _Parser(source).blocks()
    # Reuse the existing presentation bounds and validation at the output seam.
    return render_html("".join(node.html() for node in nodes))
