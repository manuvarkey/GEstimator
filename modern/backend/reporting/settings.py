"""Optional project report definitions, using the existing project undo/save boundary."""

import json
from dataclasses import asdict

from .estimate_fields import default_specification
from .narrative import validate_sources
from .specification import ReportSpec

KEY = "project_report_specification"
MAX_BYTES = 1_000_000


def _check(service, params):
    """Reject writes/reads for a replaced project or stale revision."""
    if service.db is None:
        raise ValueError("Open a project first")
    revision = params.get("revision")
    if type(revision) is not int or revision != service.revision:
        raise ValueError("Stale report settings; refresh the view")


def _encode(specification, *, limit=MAX_BYTES):
    """Normalize a versioned definition without retaining mutable request values."""
    if specification.item_ids is not None or specification.category_ids is not None:
        # SQL keys can be reused after deletion. Persist selections only after
        # their invalidation lifecycle is implemented alongside project edits.
        raise ValueError("Save report settings without item or category filters")
    value = asdict(specification)
    for section in value["sections"]:
        if section["show_item_descriptions"]:
            del section["show_item_descriptions"]
    value["schema_version"] = 1
    encoded = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    if limit is not None and len(encoded.encode("utf-8")) > limit:
        raise ValueError("Report settings exceed the 1 MB limit")
    return encoded


def _decode(raw):
    """Validate stored definitions without resolving their author templates."""
    if not isinstance(raw, str):
        raise ValueError("Invalid report settings text")
    if len(raw.encode("utf-8")) > MAX_BYTES:
        raise ValueError("Report settings exceed the 1 MB limit")
    value = json.loads(raw)
    sections = value.get("sections") if isinstance(value, dict) else None
    if isinstance(sections, list):
        # Older saved signoffs always printed their heading.
        for section in sections:
            if isinstance(section, dict) and section.get("kind") == "signoff":
                section.setdefault("show_title", True)
    return _encode(ReportSpec.parse(value))


def read(service, params):
    """Ignore invalid optional definitions visibly, preserving their original bytes.

    Reading settings does not inspect analysis/measurement data, activate drafts,
    or change project state. Future definitions survive ordinary open/save cycles.
    """
    _check(service, params)
    raw = service.db.get_project_settings().get(KEY)
    specification, warning = None, ""
    if raw is not None:
        try:
            specification = json.loads(_decode(raw))
        except (ValueError, TypeError, RecursionError):
            warning = "Saved report settings cannot be read by this version. They remain unchanged until you choose to replace them."
    return dict(
        specification=specification,
        # Return defaults in the same canonical shape as saved settings so the
        # editor can recognize a reset even after loading the saved definition.
        defaults=json.loads(
            _encode(ReportSpec.parse(default_specification(service.db, params.get("estimate_defaults"))), limit=None)
        ),
        warning=warning,
        revision=service.revision,
    )


def apply(service, params):
    """Apply validated settings as one project edit; saving the file is separate."""
    _check(service, params)
    service.guard_draft({})
    specification = ReportSpec.parse(params.get("specification"))
    encoded = _encode(specification)
    settings = service.db.get_project_settings()
    current = settings.get(KEY)
    if current != encoded:
        if current is not None and params.get("replace_unreadable") is not True:
            try:
                _decode(current)
            except (ValueError, TypeError, RecursionError) as error:
                raise ValueError("Choose to replace the unreadable report settings before editing") from error
        validate_sources(specification, settings.get("project_name") or "")

        def update():
            settings = service.db.get_project_settings()
            settings[KEY] = encoded
            service.db.set_project_settings(settings)

        service.project_editor.mutate(update)
    return dict(specification=json.loads(encoded), warning="", revision=service.revision)
