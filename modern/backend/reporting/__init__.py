"""Report snapshots/exports and saved definitions; Service retains revision/draft guards."""

from base64 import b64encode
from pathlib import Path

from ..persistence import export_output
from ..validation import text
from . import export_jobs, markup, settings
from .document import build_document
from .html import render_html
from .pdf import find_renderer, render_pdf
from .regional import NumberFormat
from .specification import ReportSpec
from .workbook import write_workbook


def capture(service, params, *, numbers=None):
    """Validate a report request and capture only accepted working-project data."""
    if service.db is None:
        raise ValueError("Open a project first")
    revision = params.get("revision")
    if type(revision) is not int or revision != service.revision:
        raise ValueError("Stale report request; refresh the view")
    # A report must never silently apply, discard or omit a pending draft.
    service.guard_draft({})
    specification = ReportSpec.parse(params.get("specification", {}))
    return build_document(
        service.db, revision, specification, numbers or NumberFormat.parse(params.get("number_format"))
    )


def document(service, params):
    """Return detached JSON report data through the desktop boundary."""
    return capture(service, params).to_dict()


def preview(service, params):
    """Return fixed-layout offline HTML plus the captured revision and definition."""
    numbers = NumberFormat.parse(params.get("number_format"))
    snapshot = capture(service, params, numbers=numbers)
    return dict(document=snapshot.to_dict(), html=render_html(snapshot, numbers))


def start_paginated_preview(service, params):
    """Capture the report on the owner thread and render its proof in the background."""
    numbers = NumberFormat.parse(params.get("number_format"))
    snapshot = capture(service, params, numbers=numbers)
    return export_jobs.start(_paginated_preview, snapshot, numbers)


def _paginated_preview(snapshot, numbers):
    """Return the exact PDF layout without publishing a file."""
    html = render_html(snapshot, numbers)
    renderer = find_renderer()
    if renderer is None:
        return dict(
            kind="html",
            html=html,
            total=snapshot.total,
            warning="The PDF renderer is unavailable. Page boundaries are unavailable in this preview.",
        )
    pdf, diagnostics = render_pdf(html, renderer)
    return dict(
        kind="pdf",
        total=snapshot.total,
        pdf=b64encode(pdf).decode("ascii"),
        destinations=[
            dict(id="report:cover", title="Cover"),
            dict(id="report:contents", title="Contents"),
            *(
                dict(id=section.id, title=section.title)
                for section in snapshot.specification.sections
                if section.enabled
            ),
        ],
        warnings=[diagnostics] if diagnostics else [],
    )


def _render_pdf(html):
    """Use the same managed renderer for the proof and the final PDF."""
    renderer = find_renderer()
    if renderer is None:
        raise ValueError("WeasyPrint is unavailable. Install or repair GEstimator's PDF renderer.")
    return render_pdf(html, renderer)


def export(service, params, progress):
    """Render a fresh revision-checked snapshot and publish through the export boundary."""
    arguments = _export_arguments(service, params)
    progress("Rendering report")
    return _render_export(*arguments)


def start_export(service, params):
    """Release the project owner and desktop bridge while the worker renders."""
    return export_jobs.start(_render_export, *_export_arguments(service, params))


def _export_arguments(service, params):
    """Only immutable values cross the thread boundary."""
    numbers = NumberFormat.parse(params.get("number_format"))
    snapshot = capture(service, params, numbers=numbers)
    format = params.get("format")
    if format not in ("html", "xlsx", "pdf"):
        raise ValueError("Choose HTML, Excel or PDF report output")
    destination = Path(text(params.get("path"))).resolve()
    if destination.suffix.lower() != f".{format}":
        raise ValueError(f"Choose a .{format} report filename")
    return (snapshot, format, destination, params.get("replace_selected") is True, numbers)


def _render_export(snapshot, format, destination, replace_selected, number_format):
    """Publish an immutable snapshot without accessing the project database."""
    warnings = []
    # Complete text/PDF rendering before opening the final destination. Workbook
    # failures are cleaned up by the same existing publication context manager.
    output = None
    if format in ("html", "pdf"):
        html = render_html(snapshot, number_format)
        if format == "pdf":
            output, diagnostics = _render_pdf(html)
            if diagnostics:
                warnings.append(diagnostics)
        else:
            output = html.encode("utf-8")
    with export_output(destination, replace_selected) as target:
        if format == "xlsx":
            write_workbook(snapshot, target)
        else:
            target.write_bytes(output)
    return dict(saved=str(destination), revision=snapshot.revision, warnings=warnings)
