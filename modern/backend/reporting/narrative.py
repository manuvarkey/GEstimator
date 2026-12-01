"""Bounded Jinja templates resolved once to plain text or validated presentation HTML."""

from dataclasses import dataclass

from jinja2 import StrictUndefined, TemplateError, nodes
from jinja2.sandbox import ImmutableSandboxedEnvironment

from .markup import render_html
from .regional import NumberFormat

ALLOWED = (
    nodes.Template,
    nodes.Output,
    nodes.TemplateData,
    nodes.Name,
    nodes.Const,
    nodes.Filter,
    nodes.If,
    nodes.Compare,
    nodes.Operand,
    nodes.Not,
    nodes.And,
    nodes.Or,
    nodes.CondExpr,
)
FIELDS = (
    "project_name",
    "name_of_work",
    "title",
    "organization",
    "office",
    "reference",
    "issue_date",
    "estimate_total",
    "item_count",
    "category_count",
    "logo",
)


@dataclass(frozen=True)
class Narrative:
    """Rendered pages detached from request values and project models."""

    id: str
    pages: tuple[str, ...]


class _TemplateAmount(str):
    """Keep the raw amount for comparisons and format it when Jinja inserts it."""


def _text_filter(filter_value):
    """Retain amount formatting when a text filter leaves the raw value intact."""

    def apply(value, *args, **kwargs):
        result = filter_value(value, *args, **kwargs)
        return value if isinstance(value, _TemplateAmount) and result == value else result

    return apply


def render(source, context, *, html=False, numbers=NumberFormat()):
    """Allow substitution, conditionals and small text filters; reject calls/loops/imports.

    Parsing the allowlisted AST before compilation prevents repeated expansion or
    arbitrary computation. Only primitive estimate strings enter the environment.
    """
    environment = ImmutableSandboxedEnvironment(
        undefined=StrictUndefined,
        autoescape=html,
        finalize=lambda value: numbers.format(value) if isinstance(value, _TemplateAmount) else value,
    )
    environment.globals.clear()
    environment.filters = {
        key: _text_filter(environment.filters[key]) for key in ("upper", "lower", "title", "trim", "default")
    }
    try:
        tree = environment.parse(source)
        children = list(tree.find_all(nodes.Node))
        if len(children) > 2000 or any(not isinstance(node, ALLOWED) for node in children):
            raise ValueError(
                "Templates support estimate fields, if conditions and text filters; calls, loops and imports are unavailable"
            )
        if any(isinstance(node, nodes.Name) and node.name not in FIELDS for node in children):
            raise ValueError("Unknown estimate field in template")
        result, size = [], 0
        for chunk in environment.from_string(tree).generate(context):
            size += len(chunk)
            maximum = 1000000 if html else 100000
            if size > maximum:
                raise ValueError(f"Rendered template exceeds {maximum} characters")
            result.append(chunk)
        return "".join(result)
    except (TemplateError, RecursionError) as error:
        raise ValueError(f"Invalid report template: {error}") from error


def _context(spec, project, total, item_count, category_count):
    """Expose primitive estimate values to author templates."""
    return dict(
        project_name=project,
        name_of_work=project,
        title=spec.title,
        organization=spec.organization,
        office=spec.office,
        reference=spec.reference,
        issue_date=spec.issue_date,
        estimate_total=_TemplateAmount(total),
        item_count=str(item_count),
        category_count=str(category_count),
        logo=spec.logo,
    )


def context(document):
    """Use the captured estimate for preview and export."""
    return _context(
        document.specification,
        document.project,
        document.total,
        sum(bool(row.unit) for row in document.schedule),
        len(document.abstract),
    )


def _narrative_page(source, values, logo, numbers=NumberFormat()):
    """Resolve and validate the HTML shared by all report outputs."""
    return render_html(render(source, values, html=True, numbers=numbers), logo)


def validate_sources(spec, project_name):
    """Check edited templates without recalculating the estimate on each edit.

    Preview and export still validate all rendered output with the actual totals
    and counts, which can select other branches of a template.
    """
    values = _context(spec, project_name, "0.00", 0, 0)
    if spec.facing_template:
        render_html(render(spec.facing_template, values, html=True), spec.logo)
    for section in spec.sections:
        if section.enabled and section.kind == "narrative":
            for source in section.body.split("\f"):
                _narrative_page(source, values, spec.logo)
        if section.enabled and section.kind == "signoff" and section.signoff_intro:
            render(section.signoff_intro, values)


def build_facing(document, numbers):
    """Resolve placeholders before validating the custom offline facing fragment."""
    source = document.specification.facing_template
    return _narrative_page(source, context(document), document.specification.logo, numbers) if source else ""


def build_narratives(document, numbers):
    """Resolve each enabled notes instance against the immutable estimate."""
    spec = document.specification
    values = context(document)

    return tuple(
        Narrative(
            section.id,
            tuple(_narrative_page(source, values, spec.logo, numbers) for source in section.body.split("\f")),
        )
        if section.kind == "narrative"
        else Narrative(section.id, (render(section.signoff_intro, values, numbers=numbers),))
        for section in spec.sections
        if section.enabled and (section.kind == "narrative" or section.kind == "signoff" and section.signoff_intro)
    )
