"""Validate offline author HTML/CSS once for facing pages and formatted notes.

Only presentation markup enters the report. Project values are escaped before
parsing, and assets can reference only the already validated embedded logo.
"""

import re
from dataclasses import dataclass, field
from html import escape
from html.parser import HTMLParser

import tinycss2

TAGS = set(
    "div p span h1 h2 h3 h4 h5 h6 strong b em i u small br hr table thead tbody tfoot tr th td ul ol li img".split()
)
VOID = {"br", "hr", "img"}
PROPERTIES = set(
    "color background-color font-family font-size font-weight font-style text-align text-decoration "
    "line-height letter-spacing white-space vertical-align width max-width min-width height min-height max-height "
    "margin margin-top margin-bottom margin-left margin-right padding padding-top padding-bottom padding-left "
    "padding-right border border-top border-bottom border-left border-right border-collapse border-spacing "
    "display flex-direction justify-content align-items gap flex table-layout list-style-type "
    "break-before break-after break-inside position top bottom left right".split()
)


def declarations(source):
    """Allow ordinary presentation values, excluding URLs, functions and CSS escapes."""
    result = []
    for declaration in tinycss2.parse_declaration_list(source, skip_whitespace=True, skip_comments=True):
        if declaration.type != "declaration" or declaration.lower_name not in PROPERTIES or declaration.important:
            raise ValueError("Unsupported template CSS property or declaration")
        if any(
            token.type not in {"ident", "dimension", "number", "percentage", "hash", "whitespace", "literal", "string"}
            for token in declaration.value
        ):
            raise ValueError("Template CSS cannot load assets or use functions")
        if any(
            abs(getattr(token, "value", 0)) > 10000
            for token in declaration.value
            if token.type in {"number", "dimension", "percentage"}
        ):
            raise ValueError("Template CSS numbers must be between -10000 and 10000")
        value = tinycss2.serialize(declaration.value).strip()
        if not value or any(char in value for char in "<>\\"):
            raise ValueError("Invalid template CSS value")
        if declaration.lower_name == "position" and value not in {"static", "relative", "absolute"}:
            raise ValueError("Template positioning supports static, relative and absolute only")
        result.append(f"{declaration.lower_name}:{value}")
    return ";".join(result)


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


class _Parser(HTMLParser):
    """Reject unsupported markup explicitly instead of silently stripping author work."""

    def __init__(self, logo):
        super().__init__(convert_charrefs=True)
        self.root = Element("div")
        self.stack = [self.root]
        self.logo = logo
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
            "li": {"ol", "ul"},
        }
        children = {
            "table": {"thead", "tbody", "tfoot", "tr"},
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
            elif tag == "img" and key == "alt":
                values[key] = value
            elif (
                tag == "img" and key == "src" and value == self.logo and (not value or value.startswith("data:image/"))
            ):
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
        if (
            tag == "tr"
            and sum(
                int(child.attrs.get("colspan", 1)) for child in self.stack[-1].children if isinstance(child, Element)
            )
            > 12
        ):
            raise ValueError("Formatted report tables support up to twelve columns")
        self.stack.pop()

    def handle_data(self, data):
        if data.strip() and self.stack[-1].tag in {"table", "thead", "tbody", "tfoot", "tr", "ul", "ol"}:
            raise ValueError("Place template text inside table cells or list items")
        self.stack[-1].children.append(data)

    def handle_decl(self, decl):
        raise ValueError("Use an HTML fragment without a document declaration")

    def handle_pi(self, data):
        raise ValueError("Unsupported template processing instruction")


def parse(source, logo=""):
    """Return bounded canonical presentation nodes, with no executable attributes."""
    parser = _Parser(logo)
    parser.feed(source)
    parser.close()
    if len(parser.stack) != 1:
        raise ValueError("Template HTML tags must be closed")
    return parser.root


def render_html(source, logo=""):
    """Escape text leaves and emit only validated HTML elements and attributes."""
    root = parse(source, logo)
    return "".join(child.html() if isinstance(child, Element) else escape(child) for child in root.children)
