"""HTML/PDF measurement details and bidirectional printable page references."""

from decimal import Decimal, InvalidOperation

from markupsafe import Markup

from .groups import category_groups
from .html_tables import Anchor, Heading, ItemLink, PageLink, Reference, Total, table
from .measurement_abstract import first_enabled, item_description, measured_items, measurement_context
from .template_loader import render_template


def measurement_abstract(document, section, numbers):
    """Show one brought-forward quantity per accepted link and a total per item."""
    destination = first_enabled(document, "measurements")
    entries = []
    shown_parents = set()
    for category, items in category_groups(measured_items(document)):
        entries.append(Heading(category))
        for index, measured in items:
            item = measured.item
            description = item_description(item.description, section)
            if item.parent_code and item.parent_code not in shown_parents:
                shown_parents.add(item.parent_code)
                entries.append((item.parent_code, item_description(item.parent_description, section), "", ""))
            entries.append((Anchor(f"{section.id}:item:{index}", item.code), description, "", ""))
            for entry in measured.entries:
                target = f"{destination.id}:measurement:{entry.index}" if destination else ""
                label = f"Measurement {entry.number}"
                value = PageLink(target, label, "Qty B/F [", "]") if target else f"Qty B/F [{label}]"
                entries.append(("", value, entry.output.unit, numbers.format(entry.output.quantity)))
            entries.append(Total(("", "Total", item.unit, numbers.format(measured.total))))
    return render_template(
        "measurement_abstract.html.j2",
        table=Markup(table(("Code", "Description", "Unit", "Quantity"), entries, (3,), (1,)))
        if entries
        else Markup(""),
    )


def measurements(document, section, numbers):
    """Retain numbered template records, separate totals and optional carry-over links."""
    destination = first_enabled(document, "measurement_abstract")
    targets = (
        {value.item.code: f"{destination.id}:item:{index}" for index, value in enumerate(measured_items(document))}
        if destination
        else {}
    )
    schedule = first_enabled(document, "schedule")
    schedule_targets = {row.code: f"{schedule.id}:item:{row.id}" for row in document.schedule} if schedule else {}
    groups = []
    for category, items in category_groups(document.measurements):
        bodies = []
        for position, (index, sheet) in enumerate(items):
            body = _measurement_item(
                sheet,
                f"{section.id}:measurement:{index}",
                bool(position and section.each_item_page),
                numbers,
                targets,
                schedule_targets,
                section,
            )
            bodies.append(Markup(body))
        groups.append(dict(category=category, bodies=bodies))
    return render_template("item_groups.html.j2", groups=groups, section=section)


def _measurement_item(sheet, anchor, page_break, numbers, targets, schedule_targets, section):
    """Keep the caption and remarks with the first record while allowing long tables to flow."""
    css = "measurement-item item-page" if page_break else "measurement-item"
    caption = f"{sheet.number}. {item_description(sheet.description, section) or sheet.template}"
    headings = ("Sl. No.", *sheet.columns)
    records = [
        (
            index,
            *(
                numbers.format(value) if column in sheet.numeric_columns and _numeric(value) else value
                for column, value in enumerate(record)
            ),
        )
        for index, record in enumerate(sheet.records, 1)
    ]
    records.extend(_summary_rows(sheet, targets, schedule_targets, numbers))
    numeric = (0, *(column + 1 for column in sheet.numeric_columns))
    descriptions = tuple(column for column in range(1, len(headings)) if column not in numeric)
    rendered_records = table(
        headings,
        records,
        numeric,
        descriptions,
        heading_notes={i + 1: note for i, note in sheet.column_remarks().items()},
    )
    return render_template(
        "measurement.html.j2",
        sheet=sheet,
        css=css,
        caption=caption,
        anchor=anchor,
        context=measurement_context(sheet, section),
        properties=Markup(table(("Property", "Value"), sheet.properties)) if sheet.properties else Markup(""),
        records=Markup(rendered_records),
    )


def _summary_rows(sheet, targets, schedule_targets, numbers):
    """Put sums and cross-references beneath their corresponding output fields.

    Multi-output templates expose independent sum columns. Templates without a
    visible output column retain separate labelled totals in the last column.
    """
    width = len(sheet.columns) + 1
    columns = sheet.output_columns
    groups = (
        [list(enumerate(sheet.outputs))]
        if len(columns) == len(sheet.outputs)
        else [[(index, output)] for index, output in enumerate(sheet.outputs)]
    )
    rows = []
    for outputs in groups:
        total, carry, items = ([""] * width for _ in range(3))
        total[1] = "Total" if len(groups) == 1 else f"Total · {outputs[0][1].label}"
        carry[1] = "Qty C/o Page No."
        items[1] = "Item No."
        for index, output in outputs:
            column = columns[index] + 1 if len(columns) == len(sheet.outputs) else width - 1
            total[column] = numbers.format(output.quantity)
            if output.code in targets:
                carry[column] = PageLink(targets[output.code], "Measurement abstract", "[", "]")
            if output.code:
                label = f"[{output.code}]" if len(sheet.outputs) > 1 else output.code
                items[column] = (
                    ItemLink(schedule_targets[output.code], label) if output.code in schedule_targets else label
                )
        rows.append(Total(tuple(total)))
        if any(output.code in targets for _, output in outputs):
            rows.append(Reference(tuple(carry)))
        if any(output.code for _, output in outputs):
            rows.append(Reference(tuple(items)))
    return rows


def _numeric(value):
    """Template custom columns may emit both text and finite numbers."""
    try:
        return Decimal(value).is_finite()
    except InvalidOperation:
        return False
