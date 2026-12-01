"""Render installed report layouts; project-authored sources stay in narrative.py."""

from pathlib import Path, PurePosixPath

from jinja2 import Environment, FileSystemLoader, StrictUndefined, TemplateNotFound

TEMPLATE_DIRECTORY = Path(__file__).with_name("templates")


class _InstalledLoader(FileSystemLoader):
    """Confine template includes to the installed directory, including symlinks."""

    def get_source(self, environment, template):
        path = PurePosixPath(template)
        if path.is_absolute() or ".." in path.parts or "\\" in template or ":" in template:
            raise TemplateNotFound(template)
        directory = Path(self.searchpath[0]).resolve()
        candidate = (directory / template).resolve()
        if not candidate.is_relative_to(directory):
            raise TemplateNotFound(template)
        return super().get_source(environment, template)


_environment = Environment(
    loader=_InstalledLoader(TEMPLATE_DIRECTORY),
    undefined=StrictUndefined,
    autoescape=lambda name: not name or not name.endswith((".css", ".css.j2", ".json.j2")),
    trim_blocks=True,
    lstrip_blocks=True,
)
_environment.globals.clear()


def render_template(name: str, **values) -> str:
    """Render a developer-owned layout with escaped text and explicit trusted fragments.

    Names come from application code, never requests. StrictUndefined makes a
    misspelled context field fail visibly; auto-reload picks up local file edits.
    PyInstaller ships these assets beside this module in its extraction directory.
    """
    return _environment.get_template(name).render(**values)
