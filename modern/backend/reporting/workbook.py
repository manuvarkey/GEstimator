"""Excel presentation of the same immutable data used by HTML/PDF reports."""

import re
from copy import copy
from decimal import Decimal, InvalidOperation
from textwrap import wrap

from openpyxl import Workbook
from openpyxl.cell.rich_text import CellRichText, TextBlock
from openpyxl.cell.text import InlineFont
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.page import PageMargins
from openpyxl.worksheet.pagebreak import Break

from ..estimate_adjustments import LABELS
from .document import ReportDocument
from .fonts import DEFAULT_FONT
from .groups import category_groups
from .measurement_abstract import item_description, measured_items, measurement_context
from .tables import COLUMNS, column_widths, table_values
from .workbook_formulas import AnalysisFormulas, WorkbookLinks, adjusted_rate, sheet_ref
from .workbook_formulas import formula as _formula
from .workbook_markup import write_markup


def _text(sheet, row, column, value):
    """Store user text literally, including values beginning with an equals sign."""
    cell = sheet.cell(row, column, str(value))
    cell.font = Font(size=10)
    cell.data_type = "s"
    cell.alignment = Alignment(vertical="top", wrap_text=True)
    return cell


def _heading(sheet, row, value, width, column=1, size=10, bold=False):
    """Keep a literal heading across the available printed table width."""
    for merged in list(sheet.merged_cells.ranges):
        if merged.min_row == merged.max_row == row and merged.min_col == column:
            sheet.unmerge_cells(str(merged))
    cell = _text(sheet, row, column, value)
    cell.font = Font(size=size, bold=bold)
    cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
    if width > column:
        sheet.merge_cells(start_row=row, start_column=column, end_row=row, end_column=width)


def _sheet_title(section, workbook):
    """Use readable Excel-safe names with bounded, case-insensitive suffixes."""
    title = re.sub(r"[\x00-\x1f\\/*?:\[\]]", " ", section.title).strip().strip("'")
    base = (title or section.kind)[:31]
    used = {name.casefold() for name in workbook.sheetnames}
    candidate, number = base, 2
    while candidate.casefold() in used:
        suffix = f" ({number})"
        candidate = base[: 31 - len(suffix)] + suffix
        number += 1
    return candidate


def _table(sheet, headings, rows, numeric=(), start_row=3, numeric_format=None):
    """Style a printable worksheet with repeated headings and numeric money cells."""
    for column, heading in enumerate(headings, 1):
        cell = _text(sheet, start_row, column, heading)
        cell.font = Font(bold=True)
        cell.fill = PatternFill("solid", fgColor="E4EEF2")
    for index, values in enumerate(rows, start_row + 1):
        for column, value in enumerate(values, 1):
            if column in numeric and value not in (None, ""):
                cell = sheet.cell(index, column, Decimal(value))
                cell.font = Font(size=10)
                cell.number_format = numeric_format or (
                    "General" if headings[column - 1] in ("Quantity", "Qty", "Sl. No.") else "#,##0.00"
                )
                cell.alignment = Alignment(horizontal="right", vertical="top")
            else:
                _text(sheet, index, column, value or "")
    for column, width in enumerate(column_widths(headings), 1):
        # One full report table is about 120 Excel character units before print fitting.
        letter = get_column_letter(column)
        sheet.column_dimensions[letter].width = max(8, width * 1.2)
    sheet.print_title_rows = "1:3"
    sheet.freeze_panes = "A4"
    sheet.sheet_properties.pageSetUpPr.fitToPage = True
    sheet.page_setup.orientation = "landscape" if len(headings) > 3 else "portrait"
    sheet.page_setup.paperSize = sheet.PAPERSIZE_A4
    sheet.page_setup.fitToWidth = 1
    sheet.page_setup.fitToHeight = 0
    sheet.print_options.horizontalCentered = True


def write_workbook(document: ReportDocument, destination):
    """Write sections in order; contents links are sheet links, never PDF page claims."""
    workbook = Workbook()
    cover = workbook.active
    cover.title = "Cover"
    spec = document.specification
    for index, value in enumerate(
        (spec.title, document.project, spec.organization, spec.reference, spec.issue_date), 1
    ):
        _text(cover, index, 1, value)
    if spec.office:
        _text(cover, 6, 1, spec.office)
    cover.column_dimensions["A"].width = 80
    if spec.facing_template:
        cover.delete_rows(1, cover.max_row)
        cover.column_dimensions["A"].width = 8
        write_markup(cover, document.facing, logo=spec.logo)
    contents = workbook.create_sheet("Contents")
    _text(contents, 1, 1, "Contents")
    sections = [section for section in spec.sections if section.enabled]
    # Allocate every destination before filling tables so formulas can reference
    # a sheet regardless of the order of report sections.
    destinations = []
    for index, section in enumerate(sections, 1):
        inline = section.kind == "signoff" and not section.new_page and len(workbook.worksheets) > 2
        sheet = workbook.worksheets[-1] if inline else workbook.create_sheet(_sheet_title(section, workbook))
        destinations.append((section, sheet, inline))
    links = _workbook_links(document, destinations)
    for index, (section, sheet, inline) in enumerate(destinations, 1):
        # Allocate sanitized names before formulas and contents links are written.
        start = sheet.max_row + 3 if inline else 1
        position = start
        if section.show_title:
            _text(sheet, position, 1, section.title).font = Font(bold=True, size=16)
            position += 1
        work_row = position if section.show_name_of_work else None
        if work_row is not None:
            _text(sheet, work_row, 1, document.project)
            position += 1
        link = _text(contents, index + 1, 1, section.title)
        link.hyperlink = "#" + sheet_ref(sheet, f"A{start}")
        link.style = "Hyperlink"
        if section.kind == "signoff":
            intro = next((item.pages[0] for item in document.narratives if item.id == section.id), "")
            visible_width = links.measurement_input_start - 2 if sheet in links.measurement_sheets else sheet.max_column
            position = _write_intro(sheet, position, intro, visible_width) if intro else position
            _write_signoff(sheet, section, position, inline, visible_width)
            links.print_widths[sheet] = max(visible_width, len(section.signoff_blocks))
        else:
            _write_section(document, sheet, section, links, notes_start=position)
        width = links.measurement_input_start - 2 if sheet in links.measurement_sheets else sheet.max_column
        width = max(width, links.print_widths.get(sheet, 0))
        if section.show_title:
            _heading(sheet, start, section.title, width, size=16, bold=True)
        if work_row is not None:
            _heading(sheet, work_row, document.project, width)
        if section.kind in ("narrative", "measurements", "analyses"):
            sheet.freeze_panes = None
        if section.orientation != "auto" and not inline:
            sheet.page_setup.orientation = section.orientation
    links.finish()
    contents.column_dimensions["A"].width = 60
    untitled = {sheet for section, sheet, inline in destinations if not inline and not section.show_title}
    for sheet in workbook:
        end = sheet.max_column
        if sheet in links.measurement_sheets:
            end = max(links.measurement_input_start - 2, links.print_widths.get(sheet, 0))
            sheet.print_area = f"A1:{get_column_letter(end)}{sheet.max_row}"
        if sheet not in untitled and (sheet is not cover or not spec.facing_template):
            _heading(sheet, 1, sheet["A1"].value or "", end, size=16, bold=True)
        _presentation(sheet, document)
    workbook.save(destination)


def _write_section(document, sheet, section, links, *, notes_start):
    """Fill one section worksheet from immutable presentation values."""
    kind = section.kind
    if kind == "narrative":
        narrative = next(item for item in document.narratives if item.id == section.id)
        position = notes_start
        for index, body in enumerate(narrative.pages):
            if index:
                sheet.row_breaks.append(Break(id=position - 1))
            position = write_markup(sheet, body, position, document.specification.logo) + 1
        sheet.column_dimensions["A"].width = 8
        # Centering a wide single-column notes sheet can clip its left edge in Calc.
        sheet.print_options.horizontalCentered = False
    elif kind == "measurements":
        _write_measurements(document, sheet, section, links)
    elif kind == "measurement_abstract":
        _write_measurement_abstract(document, sheet, section, links)
    elif kind in COLUMNS:
        _write_fixed_table(document, sheet, section, links)
    elif kind == "analyses":
        _write_analyses(document, sheet, section, links)


def _write_intro(sheet, start, intro, visible_width):
    """Wrap a resolved signoff introduction above its signature columns."""
    position = start
    span = max(visible_width, 3)
    for line in intro.splitlines():
        for offset in range(0, max(1, len(line)), 100):
            _text(sheet, position, 1, line[offset : offset + 100])
            sheet.merge_cells(start_row=position, start_column=1, end_row=position, end_column=span)
            sheet.row_dimensions[position].height = 26
            position += 1
    return position + 1


def _write_signoff(sheet, section, start, inline, visible_width):
    """Append editable signatures to the preceding sheet unless a page is requested."""
    sheet.row_dimensions[start].height = 20
    sheet.row_dimensions[start + 1].height = (
        max(3, max(block.body.count("\n") + 1 for block in section.signoff_blocks)) * 14
    )
    if inline:
        # Preserve the schedule's column geometry, orientation and repeated rows.
        columns = max(visible_width, len(section.signoff_blocks))
        count = len(section.signoff_blocks)
        for index, block in enumerate(section.signoff_blocks):
            first = index * columns // count + 1
            last = (index + 1) * columns // count
            _text(sheet, start, first, block.caption).font = Font(bold=True, size=10)
            _text(sheet, start + 1, first, block.body)
            if last > first:
                sheet.merge_cells(start_row=start, start_column=first, end_row=start, end_column=last)
                sheet.merge_cells(start_row=start + 1, start_column=first, end_row=start + 1, end_column=last)
    else:
        _table(
            sheet,
            tuple(block.caption for block in section.signoff_blocks),
            [tuple(block.body for block in section.signoff_blocks)],
            start_row=start,
        )


def _write_analyses(document, sheet, section, links):
    """Retain category and item headings while assigning explicit per-item page breaks."""
    position = 3
    count = 0
    for category, items in category_groups(document.analyses):
        if count and section.each_item_page:
            sheet.row_breaks.append(Break(id=position - 1))
        _heading(sheet, position, category, 6, size=12, bold=True)
        position += 1
        for offset, (_, item) in enumerate(items):
            if offset and section.each_item_page:
                sheet.row_breaks.append(Break(id=position - 1))
            if item.parent_code:
                _heading(sheet, position, f"{item.parent_code} — {item.parent_description}", 6)
                position += 1
            _heading(sheet, position, f"{item.code} — {item.description}", 6, bold=True)
            rows = [
                (
                    row.code,
                    row.description + ("\n" + row.remarks if row.remarks else ""),
                    row.unit,
                    row.quantity,
                    row.rate,
                    row.amount,
                )
                for row in item.rows
            ]
            _table(
                sheet, ("Code", "Description", "Unit", "Qty", "Rate", "Amount"), rows, (4, 5, 6), start_row=position + 1
            )
            formulas = AnalysisFormulas()
            for row_index, row in enumerate(item.rows, position + 2):
                if row.kind == "Resource":
                    _formula(sheet, row_index, 5, adjusted_rate(row.code, row, links.resources))
                amount = formulas.amount(row.kind, row_index, row.quantity)
                if amount is not None:
                    _formula(sheet, row_index, 6, amount)
            links.analyses.setdefault(
                item.code, (sheet_ref(sheet, f"F{position + 1 + len(rows)}"), item.calculated_rate)
            )
            # Continuous items retain two blank rows after the final table row.
            position += len(rows) + (2 if section.each_item_page else 4)
            count += 1
    sheet.print_title_rows = "1:2"


def _write_measurements(document, sheet, section, links):
    """Keep each variable-width template table and its independent outputs together."""
    position = 3
    count = 0
    for category, items in category_groups(document.measurements):
        if count and section.each_item_page:
            sheet.row_breaks.append(Break(id=position - 1))
        width = max(len(item.columns) + 1 for _, item in items)
        _heading(sheet, position, category, width, size=12, bold=True)
        position += 1
        for offset, (index, measurement) in enumerate(items):
            if offset and section.each_item_page:
                sheet.row_breaks.append(Break(id=position - 1))
            links.measurement_headings.setdefault(index, sheet_ref(sheet, f"A{position}"))
            width = len(measurement.columns) + 1
            _heading(
                sheet,
                position,
                f"{measurement.number}. {item_description(measurement.description, section) or measurement.template}",
                width,
                bold=True,
            )
            _heading(sheet, position + 1, f"{measurement.category} · {measurement.template}", width)
            context = measurement_context(measurement, section)
            for offset, (code, description, _) in enumerate(context, position + 2):
                _text(sheet, offset, 1, code)
                _heading(sheet, offset, description, width, column=2)
            position += len(context)
            numeric = tuple(
                i + 2
                for i in measurement.numeric_columns
                if all(_is_number(record[i]) for record in measurement.records)
            )
            records = [(number, *record) for number, record in enumerate(measurement.records, 1)]
            _table(
                sheet,
                ("Sl. No.", *measurement.columns),
                records,
                (1, *numeric),
                start_row=position + 2,
                numeric_format="General",
            )
            records_header = position + 2
            _measurement_column_remarks(sheet, records_header, measurement)
            for row in sheet.iter_rows(min_row=records_header + 1, max_row=records_header + len(records)):
                for column in measurement.numeric_columns:
                    row[column + 1].alignment = Alignment(horizontal="right", vertical="top", wrap_text=True)
            position += len(measurement.records) + 4
            summary_start = position - 1
            summary_groups = (
                1 if len(measurement.output_columns) == len(measurement.outputs) else len(measurement.outputs)
            )
            position += summary_groups * 3
            if measurement.properties:
                _table(sheet, ("Property", "Value"), measurement.properties, start_row=position)
                position += len(measurement.properties) + 2
            _measurement_totals(sheet, summary_start, records_header, measurement, index, links)
            _measurement_summary(sheet, summary_start, measurement, links)
            links.measurement_sheets.add(sheet)
            position += 0 if section.each_item_page else 2
            count += 1
    sheet.print_title_rows = "1:2"
    sheet.page_setup.orientation = "portrait"


def _measurement_column_remarks(sheet, row, measurement):
    """Keep italic remarks inside their caption cells without shifting record formulas."""
    for index, remark in measurement.column_remarks().items():
        cell = sheet.cell(row, index + 2)
        cell.value = CellRichText([str(cell.value) + "\n", TextBlock(InlineFont(i=True, b=False), remark)])
        width = max(1, int(sheet.column_dimensions[cell.column_letter].width))
        lines = sum(max(1, len(wrap(line, width))) for line in str(cell.value).split("\n"))
        dimension = sheet.row_dimensions[row]
        dimension.height = max(dimension.height or 0, min(409, lines * 15 + 4))


def _measurement_summary(sheet, start, measurement, links):
    """Align worksheet sums and italic references under each template output."""
    columns = measurement.output_columns
    shared = len(columns) == len(measurement.outputs)
    for index, output in enumerate(measurement.outputs):
        row = start if shared else start + index * 3
        column = columns[index] + 2 if shared else len(measurement.columns) + 1
        _text(sheet, row, 2, "Total" if shared else f"Total · {output.label}").font = Font(bold=True)
        for offset, label in ((1, "Qty C/o"), (2, "Item No.")):
            _text(sheet, row + offset, 2, label).font = Font(italic=True)
        if output.code in links.measured_codes:
            cell = _text(sheet, row + 1, column, "[Measurement abstract]")
            links.carry.append((cell, output.code))
        item_label = f"[{output.code}]" if len(measurement.outputs) > 1 and output.code else output.code
        cell = _text(sheet, row + 2, column, item_label)
        links.schedule_references.append((cell, output.code))
        for offset in (1, 2):
            cell = sheet.cell(row + offset, column)
            cell.font = Font(italic=True)
            cell.alignment = Alignment(horizontal="right", vertical="top", wrap_text=True)


def _write_fixed_table(document, sheet, section, links):
    """Keep numeric types and totals correct when columns move or are omitted."""
    columns, rows = table_values(document, section, excel=True)
    _table(
        sheet,
        tuple(column.title for column in columns),
        rows,
        tuple(index for index, column in enumerate(columns, 1) if column.numeric),
    )
    column_by_key = {column.key: index for index, column in enumerate(columns, 1)}
    _fixed_formulas(document, sheet, section.kind, column_by_key, links)
    if section.kind == "schedule":
        for row_index, item in enumerate(document.schedule, 4):
            column = column_by_key.get("code", 1)
            links.schedule_headings.setdefault(item.code, sheet_ref(sheet, f"{get_column_letter(column)}{row_index}"))
    if section.kind not in ("abstract", "schedule"):
        if section.kind in ("resources", "resource_usage"):
            sheet.page_setup.orientation = "portrait"
        return
    # The total remains a separate summary even when Amount is hidden or first.
    keys = [column.key for column in columns]
    amount_column = max(2, keys.index("amount") + 1) if "amount" in keys else 2
    label_column = 2 if section.kind == "schedule" and section.columns is None else 1
    _text(
        sheet, len(rows) + 5, label_column, "Schedule subtotal" if document.estimate_adjustments else "Estimate total"
    )
    sum_column = column_by_key.get("amount")
    total_row = len(rows) + 5
    if sum_column and rows:
        letter = get_column_letter(sum_column)
        _formula(sheet, total_row, amount_column, f"SUM({letter}4:{letter}{len(rows) + 3})")
    else:
        sheet.cell(
            total_row, amount_column, Decimal(document.estimate_subtotal or document.total)
        ).number_format = "#,##0.00"

    if document.estimate_adjustments:
        write_estimate_adjustments(sheet, document.estimate_adjustments, total_row, label_column, amount_column)


def write_estimate_adjustments(sheet, adjustments, base_row, label_column, amount_column):
    """Seed the analysis formulas from the schedule subtotal cell."""
    amount_letter = get_column_letter(amount_column)
    base = f"{amount_letter}{base_row}"
    factor_column = max(label_column, amount_column) + 1
    tracker = AnalysisFormulas(
        previous=base, total=[base], amount_column=amount_letter, factor_column=get_column_letter(factor_column)
    )
    for index, row in enumerate(adjustments, base_row + 1):
        label = LABELS[row.kind]
        _text(sheet, index, label_column, f"{row.description} ({label})" if row.description else label)
        if row.value:
            value = Decimal(row.value)
            cell = sheet.cell(index, factor_column, value.scaleb(-2) if row.kind == "Weight" else value)
            if row.kind == "Weight":
                cell.number_format = "0.############%"
        _formula(sheet, index, amount_column, tracker.amount(row.kind, index, row.value))
    total_row = base_row + len(adjustments) + 1
    _text(sheet, total_row, label_column, "Estimate total")
    _formula(sheet, total_row, amount_column, f"ROUND({tracker.amount('Subtotal', total_row, '')},2)")


def _workbook_links(document, destinations):
    """Index known catalog cells and reserve room beside measurement tables."""
    has_abstract = any(section.kind == "measurement_abstract" for section, _, _ in destinations)
    links = WorkbookLinks(
        measured_codes={value.item.code for value in measured_items(document)} if has_abstract else set(),
        measurement_input_start=max([6, *(len(item.columns) + 1 for item in document.measurements)]) + 2,
    )
    for section, sheet, _ in destinations:
        if section.kind != "resources":
            continue
        columns, _ = table_values(document, section, excel=True)
        for row_index, resource in enumerate(document.resources, 4):
            for column, choice in enumerate(columns, 1):
                if choice.key in ("rate", "tax", "discount"):
                    address = f"{get_column_letter(column)}{row_index}"
                    links.resources.setdefault((resource.code, choice.key), sheet_ref(sheet, address))
    return links


def _fixed_formulas(document, sheet, kind, columns, links):
    """Keep accepted overrides and cross-reference compatible rate cells."""
    amount, rate, quantity = (columns.get(key) for key in ("amount", "rate", "quantity"))
    if kind == "abstract" and amount:
        for index, row in enumerate(document.abstract, 4):
            links.category_amounts.append((sheet.cell(index, amount), row.category_id))
    if kind not in ("schedule", "resource_usage"):
        return
    categories = {}
    for index, row in enumerate(getattr(document, kind), 4):
        if kind == "schedule":
            if not row.unit:
                continue
            if rate:
                links.analysis_rates.append((sheet.cell(index, rate), row.code, row.rate))
            if amount:
                first, _ = categories.get(row.category_id, (index, index))
                categories[row.category_id] = (first, index)
        if kind == "resource_usage" and rate and (row.code, "rate") in links.resources:
            _formula(sheet, index, rate, adjusted_rate(row.code, row, links.resources))
        if quantity and rate and amount:
            _formula(
                sheet, index, amount, f"ROUND({get_column_letter(quantity)}{index}*{get_column_letter(rate)}{index},2)"
            )
    if kind == "schedule" and amount:
        letter = get_column_letter(amount)
        for category, (first, last) in categories.items():
            links.schedule_amounts.setdefault(category, sheet_ref(sheet, f"{letter}{first}:{letter}{last}"))


def _is_number(value):
    """Custom record columns can contain both blank and numeric values."""
    if value == "":
        return True
    try:
        return Decimal(value).is_finite()
    except InvalidOperation:
        return False


def _measurement_totals(sheet, header, records_header, measurement, index, links):
    """Sum independently captured record contributions for each installed template."""
    weights = measurement.total_weights
    shared = len(measurement.output_columns) == len(measurement.outputs)
    for output_index, output in enumerate(measurement.outputs):
        row = header if shared else header + output_index * 3
        target = measurement.output_columns[output_index] + 2 if shared else len(measurement.columns) + 1
        address = f"{get_column_letter(target)}{row}"
        links.measurement_quantities.setdefault((index, output_index), sheet_ref(sheet, address))
        if not measurement.sum_records:
            _formula(sheet, row, target, str(Decimal(output.quantity)), "General")
            continue
        if not measurement.record_totals:
            _formula(sheet, row, target, "SUM(0)", "General")
            continue
        terms = []
        for component in range(len(weights)) if weights else (output_index,):
            column = _contribution_column(sheet, records_header, measurement, component, links)
            letter = get_column_letter(column)
            first = records_header + 1
            last = records_header + len(measurement.record_totals)
            term = f"SUM({letter}{first}:{letter}{last})"
            if weights:
                weight = sheet.cell(records_header - 1, column, Decimal(weights[component])).coordinate
                term = f"{term}*{weight}"
            terms.append(term)
        _formula(sheet, row, target, "ROUND(" + "+".join(terms) + ",3)", "General")


def _contribution_column(sheet, header, measurement, component, links):
    """Link to a visible output when it agrees with the engine's contribution."""
    values = [Decimal(record[component]) for record in measurement.record_totals]
    if measurement.output_columns:
        visible = measurement.output_columns[component] + 2
        cells = [sheet.cell(row, visible) for row in range(header + 1, header + 1 + len(values))]
        if all(cell.data_type == "n" and cell.value == value for cell, value in zip(cells, values)):
            return visible
    # Steel and templates whose display precision differs keep exact, editable
    # contributions beside the printed table.
    column = links.measurement_input_start + component
    caption = f"Length {component + 1}" if measurement.total_weights else measurement.outputs[component].label
    _text(sheet, header, column, caption + " contribution")
    sheet.column_dimensions[get_column_letter(column)].width = 19
    for row, value in enumerate(values, header + 1):
        sheet.cell(row, column, value)
    return column


def _write_measurement_abstract(document, sheet, section, links):
    """Write brought-forward entries, their worksheet links and formula totals."""
    rows, pending, totals = [], [], []
    shown_parents = set()
    for category, items in category_groups(measured_items(document)):
        rows.append(("", category, "", ""))
        for _, measured in items:
            item = measured.item
            if item.parent_code and item.parent_code not in shown_parents:
                shown_parents.add(item.parent_code)
                rows.append((item.parent_code, item_description(item.parent_description, section), "", ""))
            rows.append((item.code, item_description(item.description, section), "", ""))
            links.abstract_headings.setdefault(item.code, sheet_ref(sheet, f"A{len(rows) + 3}"))
            start = len(rows) + 4
            for entry in measured.entries:
                rows.append(("", f"Qty B/F [Measurement {entry.number}]", entry.output.unit, entry.output.quantity))
                pending.append((len(rows) + 3, entry.index, entry.output_index))
            totals.append((len(rows) + 4, start, len(rows) + 3))
            rows.append(("", "Total", item.unit, measured.total))
    _table(sheet, ("Code", "Description", "Unit", "Quantity"), rows, (4,))
    for row, index, output in pending:
        links.forward.append((sheet.cell(row, 2), sheet.cell(row, 4), index, output))
    for row, first, last in totals:
        _formula(sheet, row, 4, f"SUM(D{first}:D{last})", "General")
    sheet.page_setup.orientation = "portrait"


def _presentation(sheet, document):
    """Apply document typography and 20 mm print margins to every worksheet."""
    spec = document.specification
    for row in sheet:
        for cell in row:
            font = copy(cell.font)
            font.name = spec.font_family or DEFAULT_FONT
            font.sz = (10 if cell.style == "Hyperlink" else (font.sz or 10)) * spec.font_scale
            cell.font = font
    for dimension in sheet.row_dimensions.values():
        if dimension.height is not None:
            dimension.height *= spec.font_scale
    # Excel does not automatically expand merged rows to fit wrapped descriptions.
    for merged in sheet.merged_cells.ranges:
        if merged.min_row != merged.max_row:
            continue
        cell = sheet.cell(merged.min_row, merged.min_col)
        width = sum(
            sheet.column_dimensions[get_column_letter(column)].width
            for column in range(merged.min_col, merged.max_col + 1)
        )
        capacity = max(1, int(width * 10 / cell.font.sz))
        lines = sum(max(1, len(wrap(line, capacity))) for line in str(cell.value or "").split("\n"))
        dimension = sheet.row_dimensions[cell.row]
        dimension.height = min(409, max(dimension.height or 0, lines * cell.font.sz * 1.5))
    margin = 20 / 25.4
    sheet.page_margins = PageMargins(
        left=margin, right=margin, top=margin, bottom=margin, header=8 / 25.4, footer=8 / 25.4
    )
    sheet.page_setup.paperSize = sheet.PAPERSIZE_A4

    # Double ampersands keep project strings literal in Excel's header/footer syntax.
    def literal(value):
        return value.replace("&", "&&").replace("\n", " ").replace("\r", " ")[:240]

    sheet.oddHeader.left.text = "&P"
    sheet.oddHeader.right.text = literal(str(sheet["A1"].value or spec.title))
    sheet.oddFooter.left.text = literal(spec.organization or document.project or spec.title) + " · GEstimator"
    sheet.oddFooter.right.text = "Page &P of &N"
    for region in (sheet.oddHeader.left, sheet.oddHeader.right, sheet.oddFooter.left, sheet.oddFooter.right):
        region.size = 8 * spec.font_scale
        region.font = spec.font_family or DEFAULT_FONT
    sheet.HeaderFooter.differentFirst = sheet.title == "Cover"
