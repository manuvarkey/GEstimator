/** Convert rich-text edits to readable report presentation source. */
export const logoField = "{{ logo }}";
export const logoMarkup = `<img src="${logoField}" alt="Estimate logo">`;
const logoPattern = /\{\{\s*logo\s*\}\}/;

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

function replaceLogoFields(parent: HTMLElement) {
  const document = parent.ownerDocument;
  const walker = document.createTreeWalker(parent, NodeFilter.SHOW_TEXT);
  const fields: Text[] = [];
  while (walker.nextNode()) {
    const text = walker.currentNode as Text;
    if (logoPattern.test(text.data)) fields.push(text);
  }
  for (const text of fields) {
    const parts = text.data.split(logoPattern);
    const image = document.createElement("template");
    image.innerHTML = logoMarkup;
    const content = document.createDocumentFragment();
    content.append(parts[0]!);
    for (const part of parts.slice(1)) content.append(image.content.cloneNode(true), part);
    text.replaceWith(content);
  }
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
  indentBlocks(copy, 0);
  replaceLogoFields(copy);
  return copy.innerHTML;
}
