"""Report schedule import discrepancies without changing project data or conflict decisions."""

import re

from peewee import JOIN


def _schedule_rows(db, codes):
    """Read only mapped rows and their immediate parent codes in bounded batches."""
    table = db.ScheduleTable
    parent = table.alias()
    codes = list(codes)
    for start in range(0, len(codes), 500):
        yield from (
            table.select(table.code, table.remarks, parent.code)
            .join(parent, JOIN.LEFT_OUTER, on=(table.parent == parent.id))
            .where(table.code.in_(codes[start : start + 500]))
            .tuples()
        )


def schedule_import_warnings(source, project, code_map):
    """Check final placement and references, including existing rows reused by skip."""
    prefix = source.get_project_settings().get("project_item_code") or ""
    destination = {code: (remarks, parent) for code, remarks, parent in _schedule_rows(project, code_map.values())}
    for original, _, parent in _schedule_rows(source, code_map):
        # Renumbering changes the destination parent code but never the source reference.
        code = code_map[original]
        remarks, actual = destination[code]
        expected = code_map.get(parent, parent)
        if parent and actual != expected:
            yield dict(
                code="schedule_parent_mismatch",
                item=code,
                expected_parent=expected,
                actual_parent=actual,
                message="Check the source heading and keep the variant as a separate child row.",
            )

        # Allow surrounding notes without accepting a longer code such as 1.10 for 1.1.
        reference = f"{prefix} {original}".strip()
        if not re.search(r"(?<![\w.])" + re.escape(reference) + r"(?![\w.]|[-/]\w)", remarks or ""):
            yield dict(
                code="missing_source_reference",
                item=code,
                reference=reference,
                message="Verify the database match and retain the original reference in Remarks.",
            )
