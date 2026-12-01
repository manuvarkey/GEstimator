"""Prepare immutable report values for developer-owned Jinja HTML/PDF layouts."""

from decimal import Decimal

from markupsafe import Markup

from ..estimate_adjustments import LABELS
from .datasets import resource_description
from .document import ReportDocument
from .fonts import DEFAULT_FONT, bundled_css
from .groups import category_groups
from .html_measurements import measurement_abstract, measurements
from .html_tables import Anchor, Heading, Total
from .html_tables import table as _table
from .layout import section_layouts
from .markup import stylesheet
from .regional import NumberFormat
from .tables import COLUMNS, column_widths, table_values
from .template_loader import render_template


def _css_string(value):
    """Quote text as a CSS string, including HTML raw-text terminators and controls."""
    return '"' + "".join(char if char.isalnum() or char in " -_." else f"\\{ord(char):x} " for char in value) + '"'


def _presentation_style(spec):
    """Supply escaped CSS values without changing physical page margins."""
    default_font = not spec.font_family or spec.font_family == DEFAULT_FONT
    return render_template(
        "presentation.css.j2",
        family=_css_string(spec.font_family or "Iosevka"),
        fallback="monospace" if default_font else "sans-serif",
        font_faces=bundled_css() if default_font else "",
        body_size=f"{10 * spec.font_scale:g}",
        running_size=f"{8 * spec.font_scale:g}",
    )


def render_html(document: ReportDocument, numbers: NumberFormat = NumberFormat()) -> str:
    """Render the installed layouts; only generated/validated fragments bypass escaping."""
    spec = document.specification
    # Step 1: prepare presentation without changing the captured data or amounts.
    sections = [
        _section_view(document, section, orientation, inline, numbers)
        for section, orientation, inline in section_layouts(spec.sections)
    ]
    # Step 2: render text with autoescaping; author HTML/CSS has already been validated.
    html = render_template(
        "document.html.j2",
        document=document,
        spec=spec,
        sections=sections,
        footer_label=spec.organization or document.project or spec.title,
        presentation_style=Markup(_presentation_style(spec)),
        facing=Markup(document.facing),
        facing_style=Markup(stylesheet(spec.facing_css)) if spec.facing_template else Markup(""),
    )
    if len(html.encode("utf-8")) > 10_000_000:
        raise ValueError("Report HTML exceeds the 10 MB limit; select fewer items")
    return html


def _section_view(document, section, orientation, inline, numbers):
    """Describe one section's layout and contents links independently of markup."""
    css = ["section"]
    if orientation == "landscape":
        css.append("wide")
    elif not inline and section.orientation == "portrait":
        css.append("portrait")
    if inline:
        css.append("inline")
    detail = section.kind in ("analyses", "measurements")
    return dict(
        section=section,
        css=" ".join(css),
        item_pages=("separate" if section.each_item_page else "continuous") if detail else "",
        body=Markup(_section_body(document, section, numbers)),
        contents_kind=("analysis" if section.kind == "analyses" else "measurement") if detail else "",
        contents=_item_contents(document, section) if detail else (),
    )


def _analyses(document, section, numbers):
    """Prepare grouped engine-result tables for the shared item-group layout."""
    groups = [
        dict(
            category=category,
            bodies=[
                Markup(_analysis_item(analysis, section, index, position, numbers))
                for position, (index, analysis) in enumerate(items)
            ],
        )
        for category, items in category_groups(document.analyses)
    ]
    return render_template("item_groups.html.j2", groups=groups, section=section)


def _analysis_item(analysis, section, index, position, numbers):
    """Keep small analyses together while permitting long result tables to split."""
    compact = len(analysis.rows) <= 12 and sum(len(row.description) + len(row.remarks) for row in analysis.rows) <= 1600
    css = "analysis-item keep-together" if compact else "analysis-item"
    if section.each_item_page and position:
        css += " item-page"
    table = _table(
        ("Code", "Description", "Unit", "Qty", "Rate", "Amount"),
        [
            (
                row.code,
                _analysis_description(row, numbers) + ("\n" + row.remarks if row.remarks else ""),
                row.unit,
                row.quantity,
                numbers.format(row.rate),
                numbers.format(row.amount),
            )
            for row in analysis.rows
        ],
        (3, 4, 5),
        (1,),
    )
    return render_template(
        "analysis.html.j2",
        analysis=analysis,
        section=section,
        index=index,
        css=css,
        table=Markup(table),
        stored_rate=numbers.format(analysis.stored_rate),
        calculated_rate=numbers.format(analysis.calculated_rate),
    )


def _analysis_description(row, numbers):
    """Localize the embedded resource adjustments alongside the displayed rates."""
    if row.kind != "Resource" or not row.basic_rate:
        return row.description
    return resource_description(
        row.resource_name, row.basic_rate, Decimal(row.tax), Decimal(row.discount), row.reference, numbers.format
    )


def _estimate_breakdown(document, numbers):
    """Format accepted estimate operations; the template never recalculates amounts."""
    return render_template(
        "estimate_breakdown.html.j2",
        subtotal=numbers.format(document.estimate_subtotal),
        rows=[
            dict(
                description=row.description,
                operation=LABELS[row.kind],
                value=numbers.format(Decimal(row.value).scaleb(2).normalize()) + "%"
                if row.kind == "Weight"
                else row.value,
                amount=numbers.format(row.amount),
            )
            for row in document.estimate_adjustments
        ],
    )


def _section_body(document, section, numbers):
    """Select a presentation adapter without putting domain logic in templates."""
    if section.kind in COLUMNS:
        show_total = section.kind in ("abstract", "schedule")
        breakdown = _estimate_breakdown(document, numbers) if show_total and document.estimate_adjustments else ""
        return render_template(
            "fixed_section.html.j2",
            table=Markup(_fixed_table(document, section, numbers)),
            show_total=show_total,
            breakdown=Markup(breakdown),
            total=numbers.format(document.total),
        )
    if section.kind == "analyses":
        return _analyses(document, section, numbers)
    if section.kind == "narrative":
        narrative = next(item for item in document.narratives if item.id == section.id)
        return render_template("notes.html.j2", pages=[Markup(page) for page in narrative.pages])
    if section.kind == "measurements":
        return measurements(document, section, numbers)
    if section.kind == "measurement_abstract":
        return measurement_abstract(document, section, numbers)
    intro = next((item.pages[0] for item in document.narratives if item.id == section.id), "")
    return render_template("signoff.html.j2", intro=intro, blocks=section.signoff_blocks)


def _fixed_table(document, section, numbers):
    """Group detail rows by category and keep schedule subtotals in the same columns."""
    grouped = section.kind in ("schedule", "resources", "resource_usage")
    columns, rows = table_values(document, section, group_categories=grouped)
    monetary = {"rate", "amount"}

    def formatted(values):
        return tuple(
            numbers.format(value) if column.key in monetary else value for column, value in zip(columns, values)
        )

    if grouped:
        source = getattr(document, section.kind)
        totals = {row.category_id: row.amount for row in document.abstract} if section.kind == "schedule" else {}
        amounts = next((i for i, col in enumerate(columns) if col.key == "amount"), None)
        label = next((i for i, col in enumerate(columns) if col.key == "description"), 0)
        if label == amounts and len(columns) > 1:
            label = 1
        output = []
        for category, items in category_groups(source):
            output.append(Heading(category))
            for i, item in items:
                values = list(formatted(rows[i]))
                if section.kind == "schedule":
                    code_column = next((n for n, col in enumerate(columns) if col.key == "code"), 0)
                    values[code_column] = Anchor(f"{section.id}:item:{item.id}", values[code_column])
                output.append(tuple(values))
            subtotal = totals.get(getattr(items[0][1], "category_id", None))
            if subtotal is not None:
                values = [""] * len(columns)
                values[label] = "Category total"
                if amounts is None or amounts == label:
                    values[label] += ": " + numbers.format(subtotal)
                else:
                    values[amounts] = numbers.format(subtotal)
                output.append(Total(tuple(values)))
    else:
        output = [formatted(row) for row in rows]
    headings = tuple(column.title for column in columns)
    return _table(
        headings,
        output,
        tuple(index for index, column in enumerate(columns) if column.numeric),
        tuple(index for index, column in enumerate(columns) if column.multiline),
        widths=column_widths(headings),
    )


def _item_contents(document, section):
    """Supply plain labels and stable indexes for the nested contents outline."""
    analyses = section.kind == "analyses"
    items = document.analyses if analyses else document.measurements
    return [
        dict(
            category=category,
            entries=[
                dict(
                    index=index, label=item.code if analyses else f"{item.number}. {item.description or item.template}"
                )
                for index, item in values
            ],
        )
        for category, values in category_groups(items)
    ]
