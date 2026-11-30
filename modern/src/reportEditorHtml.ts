/** Convert SunEditor's table wrappers and rule markers into report presentation HTML. */
export function reportEditorHtml(field: HTMLElement): string {
  const copy = field.cloneNode(true) as HTMLElement;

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
  return copy.innerHTML;
}
