"""Validate offline author HTML/CSS once for facing pages and formatted notes.

Only presentation markup enters the report. Project values are escaped before
parsing, and assets can reference only the already validated embedded logo.
"""

import re
from dataclasses import dataclass, field
from html import escape, unescape
from html.parser import HTMLParser

import tinycss2
from tinycss2.ast import HashToken
from tinycss2.color3 import parse_color

TAGS = set(
    "div p span h1 h2 h3 h4 h5 h6 strong b em i u del s sub sup small br hr "
    "table caption colgroup col thead tbody tfoot tr th td ul ol li img".split()
)
VOID = {"br", "col", "hr", "img"}
VISUAL_TAGS = TAGS - {"small", "img"}
LOGO_EXPRESSION = re.compile(r"\{\{\s*logo\s*\}\}")
LOGO_ALT = "Estimate logo"
VISUAL_STYLES = {
    "text-align",
    "text-decoration",
    "list-style-type",
    "font-size",
    "color",
    "background-color",
    "vertical-align",
}
TABLE_TAGS = {"table", "caption", "colgroup", "col", "thead", "tbody", "tfoot", "tr", "th", "td"}
TABLE_STYLES = set(
    "width height float table-layout border border-top border-bottom border-left border-right border-color "
    "border-style border-width caption-side font-weight font-style".split()
)
COLOR_PROPERTIES = {
    "color",
    "background-color",
    "border",
    "border-color",
    "border-top",
    "border-bottom",
    "border-left",
    "border-right",
}
PROPERTIES = set(
    "color background-color font-family font-size font-weight font-style text-align text-decoration "
    "line-height letter-spacing white-space vertical-align width max-width min-width height min-height max-height "
    "margin margin-top margin-bottom margin-left margin-right padding padding-top padding-bottom padding-left "
    "padding-right border border-top border-bottom border-left border-right border-color border-style border-width "
    "border-collapse border-spacing caption-side float "
    "display flex-direction justify-content align-items gap flex table-layout list-style-type "
    "break-before break-after break-inside position top bottom left right".split()
)


def declarations(source):
    """Allow ordinary presentation values and canonicalize RGB colors emitted by the editor."""
    result = []
    for declaration in tinycss2.parse_declaration_list(source, skip_whitespace=True, skip_comments=True):
        if declaration.type != "declaration" or declaration.lower_name not in PROPERTIES or declaration.important:
            raise ValueError("Unsupported template CSS property or declaration")
        tokens = declaration.value
        if declaration.lower_name in COLOR_PROPERTIES:
            tokens = [_color_token(token) for token in tokens]
        if any(
            token.type not in {"ident", "dimension", "number", "percentage", "hash", "whitespace", "literal", "string"}
            for token in tokens
        ):
            raise ValueError("Template CSS cannot load assets or use functions")
        if any(
            abs(getattr(token, "value", 0)) > 10000
            for token in tokens
            if token.type in {"number", "dimension", "percentage"}
        ):
            raise ValueError("Template CSS numbers must be between -10000 and 10000")
        value = tinycss2.serialize(tokens).strip()
        if not value or any(char in value for char in "<>\\"):
            raise ValueError("Invalid template CSS value")
        if declaration.lower_name == "position" and value not in {"static", "relative", "absolute"}:
            raise ValueError("Template positioning supports static, relative and absolute only")
        result.append(f"{declaration.lower_name}:{value}")
    return ";".join(result)


def _color_token(token):
    """Replace only literal RGB/RGBA functions with equivalent hexadecimal colors."""
    if token.type != "function" or token.lower_name not in {"rgb", "rgba"}:
        return token
    color = parse_color(token)
    if color is None:
        return token
    channels = color[:3] if color.alpha == 1 else color
    value = "".join(f"{round(max(0, min(1, channel)) * 255):02x}" for channel in channels)
    return HashToken(token.source_line, token.source_column, value, False)


def stylesheet(source):
    """Scope simple selectors to the facing page; reject at-rules and global rules."""
    output = []
    for rule in tinycss2.parse_stylesheet(source, skip_whitespace=True, skip_comments=True):
        if rule.type != "qualified-rule":
            raise ValueError("Template CSS supports style rules only; at-rules are unavailable")
        selectors = tinycss2.serialize(rule.prelude).strip().split(",")
        if any(not re.fullmatch(r"[A-Za-z0-9_.\s>*-]+", selector.strip()) for selector in selectors):
            raise ValueError("Use element and class selectors in template CSS")
        scoped = ",".join(".custom-facing " + selector.strip() for selector in selectors)
        output.append(scoped + "{" + declarations(tinycss2.serialize(rule.content)) + "}")
    return "".join(output)


@dataclass
class Element:
    """Parsed author presentation; text leaves never become markup."""

    tag: str
    attrs: dict = field(default_factory=dict)
    children: list = field(default_factory=list)

    def html(self):
        if self.tag == "img" and not self.attrs.get("src"):
            return ""
        attrs = "".join(f' {key}="{escape(value, quote=True)}"' for key, value in self.attrs.items())
        body = "".join(child.html() if isinstance(child, Element) else escape(child) for child in self.children)
        return f"<{self.tag}{attrs}>" + ("" if self.tag in VOID else body + f"</{self.tag}>")


def table_layout(table):
    """Map cell spans to column positions, preserving independent widths for unmerged rows."""
    direct = [child for child in table.children if isinstance(child, Element)]
    columns = sum(isinstance(col, Element) for child in direct if child.tag == "colgroup" for col in child.children)
    if columns > 12:
        raise ValueError("Formatted report tables support up to twelve columns")
    # Walk direct rows and row groups in document order, including mixed legacy tables.
    grouped = []
    for child in direct:
        if child.tag == "tr":
            if not grouped or grouped[-1][0] != "tr":
                grouped.append(("tr", []))
            grouped[-1][1].append(child)
        elif child.tag in {"thead", "tbody", "tfoot"}:
            grouped.append((child.tag, [row for row in child.children if isinstance(row, Element)]))

    layout = []
    for _, rows in grouped:
        occupied = [0] * 12
        for index, row in enumerate(rows):
            cells, column = [], 0
            for cell in (child for child in row.children if isinstance(child, Element)):
                while column < 12 and occupied[column] > index:
                    column += 1
                end = column + int(cell.attrs.get("colspan", 1))
                row_end = index + int(cell.attrs.get("rowspan", 1))
                if end > 12 or any(expiry > index for expiry in occupied[column:end]):
                    raise ValueError("Formatted report tables support up to twelve columns with non-overlapping cells")
                if row_end > len(rows):
                    raise ValueError("A formatted report cell cannot span beyond its row group")
                occupied[column:end] = [row_end] * (end - column)
                cells.append((cell, column, end, row_end - index))
                column = end
            width = max((i + 1 for i, expiry in enumerate(occupied) if expiry > index), default=0)
            layout.append((width, cells))
    return layout


class _Parser(HTMLParser):
    """Reject unsupported markup explicitly instead of silently stripping author work."""

    def __init__(self, logo, allow_logo_field, expand_text_logo):
        super().__init__(convert_charrefs=True)
        self.root = Element("div")
        self.stack = [self.root]
        self.logo = logo
        self.allow_logo_field = allow_logo_field
        self.expand_text_logo = expand_text_logo
        self.count = 0

    def handle_starttag(self, tag, attrs):
        self.count += 1
        if tag not in TAGS or len(self.stack) > 32 or self.count > 4000:
            raise ValueError("Unsupported template HTML element or excessive nesting")
        parent = self.stack[-1].tag
        required = {
            "tr": {"table", "thead", "tbody", "tfoot"},
            "td": {"tr"},
            "th": {"tr"},
            "thead": {"table"},
            "tbody": {"table"},
            "tfoot": {"table"},
            "caption": {"table"},
            "colgroup": {"table"},
            "col": {"colgroup"},
            "li": {"ol", "ul"},
        }
        children = {
            "table": {"caption", "colgroup", "thead", "tbody", "tfoot", "tr"},
            "colgroup": {"col"},
            "tr": {"td", "th"},
            "thead": {"tr"},
            "tbody": {"tr"},
            "tfoot": {"tr"},
            "ol": {"li"},
            "ul": {"li"},
        }
        if tag in required and parent not in required[tag] or parent in children and tag not in children[parent]:
            raise ValueError("Invalid template table or list structure")
        values = {}
        for key, value in attrs:
            if key in values or value is None:
                raise ValueError("Invalid template HTML attribute")
            if key == "class" and re.fullmatch(r"[A-Za-z0-9_ -]{1,200}", value):
                values[key] = value
            elif key == "style":
                values[key] = declarations(value)
            elif key == "start" and tag == "ol" and value.isdecimal() and 1 <= int(value) <= 10000:
                values[key] = value
            elif key == "colspan" and tag in {"td", "th"} and value.isdecimal() and 1 <= int(value) <= 12:
                values[key] = value
            elif key == "rowspan" and tag in {"td", "th"} and value.isdecimal() and 1 <= int(value) <= 4000:
                values[key] = value
            elif tag == "img" and key == "alt":
                values[key] = value
            elif (
                tag == "img" and key == "src" and value == self.logo and (not value or value.startswith("data:image/"))
            ):
                values[key] = value
            elif self.allow_logo_field and tag == "img" and key == "src" and LOGO_EXPRESSION.fullmatch(value):
                values[key] = value
            else:
                raise ValueError(f"Unsupported template HTML attribute: {key}")
        if tag == "img" and "src" not in values:
            raise ValueError("Template images must use the estimate logo field")
        node = Element(tag, values)
        self.stack[-1].children.append(node)
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if len(self.stack) == 1 or self.stack[-1].tag != tag:
            raise ValueError("Template HTML tags must be balanced and properly nested")
        if tag == "table":
            table_layout(self.stack[-1])
        self.stack.pop()

    def handle_data(self, data):
        if data.strip() and self.stack[-1].tag in {"table", "colgroup", "thead", "tbody", "tfoot", "tr", "ul", "ol"}:
            raise ValueError("Place template text inside table cells or list items")
        children = self.stack[-1].children
        if self.expand_text_logo and self.logo and self.logo in data:
            # Resolve bare fields in text only. Generated images follow the same validation limits.
            first, *remaining = data.split(self.logo)
            children.append(first)
            for part in remaining:
                self.handle_starttag("img", [("src", self.logo), ("alt", LOGO_ALT)])
                children.append(part)
        else:
            children.append(data)

    def handle_decl(self, decl):
        raise ValueError("Use an HTML fragment without a document declaration")

    def handle_pi(self, data):
        raise ValueError("Unsupported template processing instruction")


def parse(source, logo="", *, allow_logo_field=False, expand_text_logo=False):
    """Return bounded canonical presentation nodes, with no executable attributes."""
    parser = _Parser(logo, allow_logo_field, expand_text_logo)
    parser.feed(source)
    parser.close()
    if len(parser.stack) != 1:
        raise ValueError("Template HTML tags must be closed")
    return parser.root


def render_html(source, logo=""):
    """Escape text leaves and emit only validated HTML elements and attributes."""
    root = parse(source, logo, expand_text_logo=True)
    return "".join(child.html() if isinstance(child, Element) else escape(child) for child in root.children)


def visual_editor(params):
    """Return canonical, display-safe markup for basic templates, or None for source mode."""
    source = params.get("source")
    if not isinstance(source, str) or len(source) > 60000:
        raise ValueError("Invalid report editor source")
    # Preserve advanced syntax and encoded braces that would become active
    # template fields after the browser rewrites the edited HTML.
    remaining = unescape(re.sub(r"\{\{\s*[a-z_]+\s*\}\}", "", source))
    if "<!--" in source or any(marker in remaining for marker in ("{%", "{#", "{{")):
        return None
    try:
        root = parse(source, allow_logo_field=True)
    except ValueError:
        return None
    pending = [root]
    while pending:
        node = pending.pop()
        if node.tag not in VISUAL_TAGS or node.attrs.keys() - {"style", "start", "colspan", "rowspan"}:
            return None
        allowed_styles = VISUAL_STYLES
        if node.tag in TABLE_TAGS:
            allowed_styles = allowed_styles | TABLE_STYLES
        elif node.tag == "hr":
            allowed_styles = allowed_styles | {"border", "border-top"}
        if any(
            d.lower_name not in allowed_styles for d in tinycss2.parse_declaration_list(node.attrs.get("style", ""))
        ):
            return None
        children = []
        marker = {"data-se-report-logo": ""}
        for child in node.children:
            if isinstance(child, Element):
                if (
                    child.tag == "img"
                    and child.attrs.keys() == {"src", "alt"}
                    and child.attrs["alt"] == LOGO_ALT
                    and LOGO_EXPRESSION.fullmatch(child.attrs["src"])
                ):
                    children.append(Element("span", marker))
                else:
                    pending.append(child)
                    children.append(child)
            else:
                # Send inert markers for both authored image tags and standalone fields.
                first, *remaining = LOGO_EXPRESSION.split(child)
                children.append(first)
                for part in remaining:
                    children.extend((Element("span", marker), part))
        node.children = children
    return "".join(child.html() if isinstance(child, Element) else escape(child) for child in root.children)
