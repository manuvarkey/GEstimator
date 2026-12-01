"""Resolve print orientation and inline placement for enabled report sections."""


def section_layouts(sections):
    """Yield each enabled section with its effective orientation and placement."""
    previous = None
    for section in sections:
        if not section.enabled:
            continue
        inline = section.kind == "signoff" and not section.new_page and previous is not None
        if inline:
            yield section, previous, True
            continue
        orientation = "portrait" if section.orientation == "auto" else section.orientation
        yield section, orientation, False
        previous = orientation
