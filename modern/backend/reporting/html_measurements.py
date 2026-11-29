"""HTML/PDF measurement details and bidirectional printable page references."""

from decimal import Decimal, InvalidOperation

from .groups import category_groups
from .html_tables import Anchor, Heading, ItemLink, PageLink, Reference, Total, table, text
from .measurement_abstract import first_enabled, item_description, measured_items, measurement_context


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
    if not entries:
        return "<p>No selected schedule items have linked measurements.</p>"
    return table(("Code", "Description", "Unit", "Quantity"), entries, (3,), (1,))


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
    output = []
    for category_index, (category, items) in enumerate(category_groups(document.measurements)):
        page_class = ' class="item-page"' if category_index and section.each_item_page else ""
        output.append(f'<h2{page_class} id="{section.id}:category:{category_index}">{text(category)}</h2>')
        for position, (index, sheet) in enumerate(items):
            page_break = bool(position and section.each_item_page)
            output.append(
                _measurement_item(
                    sheet, f"{section.id}:measurement:{index}", page_break, numbers, targets, schedule_targets, section
                )
            )
    return "".join(output)


def _measurement_item(sheet, anchor, page_break, numbers, targets, schedule_targets, section):
    """Keep the caption and remarks with the first record while allowing long tables to flow."""
    css = "measurement-item item-page" if page_break else "measurement-item"
    caption = f"{sheet.number}. {item_description(sheet.description, section) or sheet.template}"
    template = f' <span class="measurement-template">· {text(sheet.template)}</span>' if sheet.description else ""
    output = [f'<article class="{css}">', f'<h3 class="item-heading" id="{anchor}">{text(caption)}{template}</h3>']
    for code, description, parent in measurement_context(sheet, section):
        css = "analysis-parent" if parent else "measurement-description"
        output.append(f'<p class="{css}">{text(code)} — {text(description)}</p>')
    remarks = [f"{row.code} — {row.remarks}" if row.code else row.remarks for row in sheet.outputs if row.remarks]
    if remarks:
        output.append(f'<p class="measurement-remarks"><em>{text(chr(10).join(remarks))}</em></p>')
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
    if sheet.properties:
        output.append(table(("Property", "Value"), sheet.properties))
    records.extend(_summary_rows(sheet, targets, schedule_targets, numbers))
    numeric = (0, *(column + 1 for column in sheet.numeric_columns))
    descriptions = tuple(column for column in range(1, len(headings)) if column not in numeric)
    output.append(table(headings, records, numeric, descriptions))
    output.append("</article>")
    return "".join(output)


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
