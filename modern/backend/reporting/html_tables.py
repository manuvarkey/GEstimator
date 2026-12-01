"""Shared escaped HTML tables and internal report page links."""

from dataclasses import dataclass

from markupsafe import Markup

from .tables import column_widths
from .template_loader import render_template


@dataclass(frozen=True)
class Heading:
    """A category separator spanning the visible columns."""

    label: str


@dataclass(frozen=True)
class Total:
    """A subtotal row with the same column layout as the preceding rows."""

    values: tuple


@dataclass(frozen=True)
class Reference:
    """Italic cross-reference cells aligned with the template output columns."""

    values: tuple


@dataclass(frozen=True)
class ItemLink:
    """A schedule item number, with the same label in screen and printed output."""

    target: str
    label: str

    def html(self):
        return render_template("links.html.j2", kind="item", target=self.target, label=self.label)


@dataclass(frozen=True)
class Anchor:
    """A stable destination embedded in a table cell."""

    target: str
    label: str

    def html(self):
        return render_template("links.html.j2", kind="anchor", target=self.target, label=self.label)


@dataclass(frozen=True)
class PageLink:
    """A printable page number and its continuous HTML fallback."""

    target: str
    screen_label: str
    prefix: str = ""
    suffix: str = ""

    def html(self):
        return render_template(
            "links.html.j2",
            kind="page",
            target=self.target,
            label=self.screen_label,
            prefix=self.prefix,
            suffix=self.suffix,
        )


def table(headings, rows, numeric=(), descriptions=(), widths=(), totals=(), *, heading_notes=None):
    """Build accessible table markup without interpolating arbitrary attributes."""
    # Only our explicit internal link types may supply trusted HTML cells.
    prepared = []
    for row in rows:
        if isinstance(row, Heading):
            prepared.append(dict(kind="heading", label=row.label))
            continue
        kind = "total-row" if isinstance(row, Total) else "reference-row" if isinstance(row, Reference) else ""
        values = row.values if isinstance(row, (Total, Reference)) else row
        cells = [
            Markup(value.html()) if isinstance(value, (Anchor, PageLink, ItemLink)) else str(value) for value in values
        ]
        prepared.append(dict(kind=kind, cells=cells))
    return render_template(
        "table.html.j2",
        headings=headings,
        rows=prepared,
        numeric=numeric,
        descriptions=descriptions,
        widths=widths or column_widths(headings),
        totals=totals,
        heading_notes=heading_notes or {},
    )
