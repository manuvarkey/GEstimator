/** Convert rich-text edits to readable report presentation source. */
const logoAlt = "Estimate logo";
export const logoMarkup = `<img src="{{ logo }}" alt="${logoAlt}">`;
const logoMarker = "data-se-report-logo";
const logoPlaceholder =
  "data:image/svg+xml," +
  encodeURIComponent(
    '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="36"><rect width="64" height="36" rx="4" fill="#e4e4e7"/><text x="32" y="22" text-anchor="middle" font-family="sans-serif" font-size="12" fill="#3f3f46">Logo</text></svg>',
  );

function editorLogoSource(logo: string) {
  return logo.startsWith("data:image/") ? logo : logoPlaceholder;
}

export function updateEditorLogos(field: ParentNode, logo: string) {
  const source = editorLogoSource(logo);
  field.querySelectorAll<HTMLImageElement>(`img[${logoMarker}]`).forEach((image) => {
    if (image.getAttribute("src") !== source) image.setAttribute("src", source);
    if (image.contentEditable !== "false") image.contentEditable = "false";
    // The editor owns the display size for this locked image, including after a reload.
    for (const dimension of ["width", "height", "inline-size", "block-size"]) {
      image.removeAttribute(dimension);
      image.style.removeProperty(dimension);
    }
  });
}

export function createEditorLogo(document: Document, logo: string) {
  const locked = document.createElement("span");
  locked.className = "se-report-logo";
  locked.setAttribute(logoMarker, "");
  locked.setAttribute("contenteditable", "false");
  const image = document.createElement("img");
  image.setAttribute(logoMarker, "");
  image.contentEditable = "false";
  image.setAttribute("draggable", "false");
  image.alt = logoAlt;
  image.src = editorLogoSource(logo);
  locked.append(image);
  return locked;
}

/** Python validates the fragment and marks logo positions before it reaches the editor. */
export function reportVisualHtml(html: string, logo: string) {
  const template = document.createElement("template");
  template.innerHTML = html;
  template.content.querySelectorAll(`span[${logoMarker}]`).forEach((marker) => {
    marker.replaceWith(createEditorLogo(marker.ownerDocument, logo));
  });
  return template.innerHTML;
}

const blockTags = new Set(
  "div p h1 h2 h3 h4 h5 h6 hr ul ol li table caption colgroup col thead tbody tfoot tr th td".split(" "),
);
const blockContainers = new Set("div ul ol li table colgroup thead tbody tfoot tr th td".split(" "));

function indentBlocks(parent: HTMLElement, depth: number) {
  const children = Array.from(parent.children) as HTMLElement[];
  for (const child of children) {
    if (blockContainers.has(child.localName)) indentBlocks(child, depth + 1);
  }
  if (
    !children.length ||
    !Array.from(parent.childNodes).every((node) =>
      node instanceof Element ? blockTags.has(node.localName) : /^[\t\n\f\r ]*$/.test(node.textContent ?? ""),
    )
  )
    return;

  // Add line breaks only between block elements. Spaces around inline text, images and Jinja fields matter.
  const indent = "  ".repeat(depth);
  parent.replaceChildren();
  for (const child of children) {
    if (depth || parent.hasChildNodes()) parent.append("\n" + indent);
    parent.append(child);
  }
  if (depth) parent.append("\n" + "  ".repeat(depth - 1));
}

export function reportEditorHtml(field: HTMLElement): string {
  // The template keeps the cloned markup inert, including the unresolved image URL.
  const template = field.ownerDocument.createElement("template");
  const copy = template.content.appendChild(field.cloneNode(true)) as HTMLElement;

  // SunEditor stores table sizing and placement on its resizable figure.
  copy.querySelectorAll<HTMLTableElement>("figure.se-input-component > table").forEach((table) => {
    const figure = table.parentElement!;
    if (figure.style.width) table.style.width = figure.style.width;
    if (figure.style.cssFloat) table.style.cssFloat = figure.style.cssFloat;
    if (table.classList.contains("se-table-layout-fixed")) table.style.tableLayout = "fixed";
    figure.replaceWith(table);
  });
  copy.querySelectorAll<HTMLElement>("caption.se-table-caption-bottom").forEach((caption) => {
    caption.style.captionSide = "bottom";
  });
  copy.querySelectorAll("hr").forEach((rule) => {
    const line = ["solid", "dashed", "dotted"].find((style) => rule.classList.contains("__se__" + style));
    if (line) {
      rule.setAttribute("style", `border: 0; border-top: 1px ${line} currentcolor`);
    }
  });

  // Visual source has no authored classes. The widget adds selection markers
  // and editable cell attributes that should never enter a report definition.
  copy
    .querySelectorAll<HTMLElement>("[class], [contenteditable], [data-se-placeholder-line], [se-cell-align], [style]")
    .forEach((element) => {
      element.removeAttribute("class");
      element.removeAttribute("contenteditable");
      element.removeAttribute("data-se-placeholder-line");
      element.removeAttribute("se-cell-align");
      if (element.style.cursor) element.style.removeProperty("cursor");
      if (element.style.borderImage === "none" && element.getAttribute("style")?.includes("border-image:")) {
        element.style.removeProperty("border-image");
      }
      if (!element.style.length) element.removeAttribute("style");
    });
  // Store the template field rather than the locked element or its current preview image.
  const logo = copy.ownerDocument.createElement("template");
  logo.innerHTML = logoMarkup;
  copy.querySelectorAll(`img[${logoMarker}]`).forEach((image) => {
    const marker = image.closest(`span[${logoMarker}]`) ?? image;
    // SunEditor puts an invisible caret stop next to an inline object.
    if (marker.previousSibling?.nodeValue === "\u200b") marker.previousSibling.remove();
    if (marker.nextSibling?.nodeValue === "\u200b") marker.nextSibling.remove();
    marker.replaceWith(logo.content.cloneNode(true));
  });
  indentBlocks(copy, 0);
  return copy.innerHTML;
}
