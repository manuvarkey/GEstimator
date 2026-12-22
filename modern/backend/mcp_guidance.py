"""Shared skill prompts and session-specific skill and database note reminders."""

import secrets
import weakref
from collections import OrderedDict
from threading import Lock

from .mcp_skills import SCHEME

ESTIMATE = "shared/estimate-preparation"
MEASUREMENT = "shared/measurement"
ANALYSIS = "shared/rate-analysis"
SKILL_GUIDANCE = (
    f"Read {ESTIMATE} before preparing an estimate, {MEASUREMENT} before takeoff or measurement edits, "
    f"and {ANALYSIS} before preparing or changing rate analyses. Also read applicable trade skills and references. "
    "Use describe_source section=skill:<library>/<skill> or the gestimator://skills/ URI. "
    "Reuse each guide for this session until skills change."
)
EXPRESSION_GUIDANCE = (
    "In editable numeric record fields, send expressions as strings. Preserve useful calculations and use separate "
    "dimension columns where available. Use parentheses, +, -, *, /, //, %, ** for powers (not ^), pi, e and "
    "functions such as sqrt, sin, cos and radians. Examples: 2*(1.5+6+1.5), pi*0.3**2/4, sqrt(3**2+4**2), "
    "6/cos(radians(30)). Maximum 200 characters, exponents from -12 to 12. Template rounding applies."
)


def required_skills(name, args):
    """Yield applicable guides in operation order, including individual writes in a batch."""
    if name == "batch":
        for op in args["ops"]:
            yield from required_skills(op["tool"], op["args"])
    elif name in ("edit_analysis", "apply_analysis_rules"):
        yield ANALYSIS
    elif name == "edit_measurements":
        yield MEASUREMENT
    elif name == "recalculate":
        yield MEASUREMENT if args["what"] == "quantities" else ANALYSIS
    elif name in ("import_items", "upsert_items", "move_items") or (
        name == "project" and args["action"] == "import_xlsx"
    ):
        kind = args["kind"]
        if kind == "category":
            kind = args.get("category_kind", "schedule")
        yield ESTIMATE if kind == "schedule" else ANALYSIS


class _SessionReads:
    """Keep only read markers. Closed database snapshots can be released independently."""

    def __init__(self):
        self.skills = {}
        self.notes = weakref.WeakKeyDictionary()


class SkillSessions:
    """Track successful reads only. Session IDs never confer access or select a project."""

    def __init__(self):
        self._lock = Lock()
        self._sessions = OrderedDict()
        self._local = _SessionReads()

    def start(self):
        """Bound memory even for clients that never close a session."""
        key = secrets.token_urlsafe(24)
        with self._lock:
            self._sessions[key] = _SessionReads()
            if len(self._sessions) > 256:
                self._sessions.popitem(last=False)
        return key

    def _reads(self, key):
        # Direct service calls have a private context. Unidentified HTTP requests never share it.
        if key is None:
            return self._local
        if key in self._sessions:
            self._sessions.move_to_end(key)
            return self._sessions[key]
        return _SessionReads()

    def record_note(self, key, db, section):
        """Credit the exact attached snapshot, even when several libraries share a name."""
        with self._lock:
            self._reads(key).notes.setdefault(db, set()).add(section)

    def read_sections(self, key, db):
        """Return a stable copy of the sections this client received for the source."""
        with self._lock:
            return frozenset(self._reads(key).notes.get(db, ()))

    def record(self, key, catalog, uri):
        """Remember the exact snapshot served without retaining old document contents."""
        if uri in (SCHEME + ESTIMATE, SCHEME + MEASUREMENT, SCHEME + ANALYSIS):
            with self._lock:
                self._reads(key).skills[uri] = weakref.ref(catalog)

    def advise(self, key, catalog, name, args, warnings):
        """Append one reminder per missing guide after a successful operation."""
        guides = dict.fromkeys(required_skills(name, args))
        if not guides:
            return
        with self._lock:
            reads = self._reads(key).skills
            for guide in guides:
                uri = SCHEME + guide
                if uri in reads and reads[uri]() is catalog:
                    continue
                if uri in catalog.documents:
                    warnings.append(
                        dict(
                            code="skill_not_read",
                            uri=uri,
                            message=f"Read describe_source section={uri} and check this work against the guide.",
                        )
                    )
