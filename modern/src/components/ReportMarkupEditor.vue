<script setup lang="ts">
/** Author bounded presentation markup; only the Python renderer creates report HTML. */
import { computed, ref } from "vue";
const source = defineModel<string>({ default: "" });
const props = withDefaults(defineProps<{ label: string; maxlength?: number; format?: "html" | "markdown" }>(), {
  maxlength: 20000,
  format: "html",
});
const editor = ref<HTMLTextAreaElement>();
const htmlTools = [
  { label: "Heading", before: "<h2>", after: "</h2>" },
  { label: "Paragraph", before: "<p>", after: "</p>" },
  { label: "Center", before: '<p style="text-align:center">', after: "</p>" },
  { label: "Bold", before: "<strong>", after: "</strong>" },
  { label: "Italic", before: "<em>", after: "</em>" },
  { label: "List", before: "<ol>\n  <li>", after: "</li>\n</ol>" },
  { label: "Table", before: "<table>\n  <tr><td>Label</td><td>", after: "</td></tr>\n</table>" },
];
const markdownTools = [
  { label: "Heading", before: "## ", after: "", block: true },
  { label: "Paragraph", before: "\n\n", after: "\n\n", block: false },
  { label: "Center", before: "::: center\n", after: "\n:::", block: true },
  { label: "Right", before: "::: right\n", after: "\n:::", block: true },
  { label: "Bold", before: "**", after: "**", block: false },
  { label: "Italic", before: "*", after: "*", block: false },
  { label: "List", before: "1. ", after: "", block: true },
  { label: "Bullet list", before: "- ", after: "", block: true },
  { label: "Table", before: "| Field | Value |\n| --- | --- |\n| Label | ", after: " |", block: true },
  { label: "Table without headers", before: "| --- | --- |\n| Label | ", after: " |", block: true },
];
const tools = computed(() =>
  props.format === "markdown" ? markdownTools : htmlTools.map((tool) => ({ ...tool, block: false })),
);
function insert(before: string, after: string, block: boolean) {
  const field = editor.value;
  if (!field) return;
  const start = field.selectionStart,
    end = field.selectionEnd;
  if (block) {
    if (start && source.value[start - 1] !== "\n") before = "\n\n" + before;
    if (end < source.value.length && source.value[end] !== "\n") after += "\n\n";
  }
  if (source.value.length + before.length + after.length > field.maxLength) return;
  source.value =
    source.value.slice(0, start) + before + source.value.slice(start, end) + after + source.value.slice(end);
  requestAnimationFrame(() => {
    field.focus();
    field.setSelectionRange(start + before.length, end + before.length);
  });
}
</script>
<template>
  <div class="markup-editor">
    <div class="markup-tools" role="group" :aria-label="label + ' formatting'">
      <button
        v-for="tool in tools"
        :key="tool.label"
        class="button secondary small"
        type="button"
        @click="insert(tool.before, tool.after, tool.block)"
      >
        {{ tool.label }}
      </button>
    </div>
    <label
      >{{ label
      }}<textarea
        ref="editor"
        v-model="source"
        :aria-label="label"
        :maxlength="maxlength"
        rows="14"
        data-multiline
        spellcheck="false"
      />
    </label>
    <p v-if="format === 'markdown'" class="field-hint">
      Markdown: # headings, **bold**, *italic*, numbered or bullet lists, and pipe tables. Start a table with its
      separator row to omit headers. Indent nested lists. Center/Right buttons insert ::: alignment blocks. Raw HTML is
      displayed as text. Generate a report preview to check the result.
    </p>
    <p v-else class="field-hint">
      HTML fragment: headings, paragraphs, emphasis, nested lists and tables. Use inline style for alignment and
      spacing. Scripts, links and external assets are unavailable. Generate a report preview to check the result.
    </p>
  </div>
</template>
<style scoped>
.markup-editor,
label {
  display: grid;
  gap: 8px;
  min-inline-size: 0;
}
.markup-tools {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
}
textarea {
  min-height: 220px;
  resize: vertical;
  font-family: monospace;
}
.field-hint {
  margin: 0;
  color: var(--muted);
  font-size: var(--text-size-small);
}
</style>
