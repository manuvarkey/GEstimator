<script setup lang="ts">
/** Mount SunEditor in its own DOM subtree and publish edits through the report model. */
import { onBeforeUnmount, onMounted, ref, watch } from "vue";
import suneditor, { helper } from "suneditor";
import { align, backgroundColor, blockStyle, fontColor, fontSize, hr, list, table } from "suneditor/plugins";
import { createEditorLogo, reportEditorHtml, reportVisualHtml, updateEditorLogos } from "../reportEditorHtml";
import "suneditor/css/editor";
import "suneditor/css/contents";

const props = defineProps<{ html: string; label: string; disabled: boolean; logo: string }>();
const emit = defineEmits<{ change: [html: string] }>();
const target = ref<HTMLElement>();
let instance: ReturnType<typeof suneditor.create> | undefined;
let initial = "";
let ready = false;
let composing = false;

function publish() {
  if (!ready || !instance || props.disabled || composing) return;
  const field = instance.$.frameContext.get("wysiwyg");
  updateEditorLogos(field, props.logo);
  const html = instance.isEmpty() ? "" : reportEditorHtml(field);
  if (html === initial) return;
  initial = html;
  emit("change", html);
}

function updateField() {
  if (!ready || !instance) return;
  const field = instance.$.frameContext.get("wysiwyg");
  field.setAttribute("aria-label", props.label);
  field.setAttribute("contenteditable", String(!props.disabled));
}

onMounted(() => {
  if (!target.value) return;
  instance = suneditor.create(target.value, {
    value: reportVisualHtml(props.html, props.logo),
    attributeWhitelist: { img: "draggable" },
    plugins: [align, backgroundColor, blockStyle, fontColor, fontSize, hr, list, table],
    buttonList: [
      ["undo", "redo"],
      ["blockStyle", "align", "list"],
      ["bold", "italic", "underline", "strike", "subscript", "superscript"],
      ["fontSize", "fontColor", "backgroundColor"],
      ["table", "hr"],
    ],
    blockStyle: { items: ["p", "h1", "h2", "h3", "h4", "h5", "h6"] },
    fontSize: { sizeUnit: "pt" },
    tagStyles: { hr: "border|border-top", table: "width|float|table-layout", caption: "caption-side" },
    defaultLine: "p",
    autoLinkify: false,
    height: "240px",
    statusbar: false,
    toolbar_sticky: -1,
    events: {
      onload: ({ $ }) => {
        const field = $.frameContext.get("wysiwyg");
        field.setAttribute("role", "textbox");
        field.setAttribute("aria-multiline", "true");
        field.setAttribute("data-multiline", "");
        updateEditorLogos(field, props.logo);
        initial = instance?.isEmpty() ? "" : reportEditorHtml(field);
        ready = true;
        updateField();
      },
      onChange: publish,
    },
  });
});

watch(() => [props.label, props.disabled], updateField);
watch(
  () => props.logo,
  (logo) => {
    if (ready && instance) updateEditorLogos(instance.$.frameContext.get("wysiwyg"), logo);
  },
);

function paste(event: ClipboardEvent) {
  // Read clipboard text before the widget processes rich clipboard markup.
  event.preventDefault();
  event.stopPropagation();
  const text = event.clipboardData?.getData("text/plain");
  if (ready && text && !props.disabled) {
    instance?.$.html.insert(helper.converter.htmlToEntity(text).replace(/\r\n?|\n/g, "<br>"));
    publish();
  }
}

function finishComposition() {
  composing = false;
  publish();
}

function insertLogo() {
  if (!ready || !instance || props.disabled) return;
  // Use a native image without the widget's image-editing plugin.
  const field = instance.$.frameContext.get("wysiwyg");
  instance.$.html.insert(createEditorLogo(field.ownerDocument, props.logo));
  publish();
}

defineExpose({ insertLogo });
onBeforeUnmount(() => instance?.destroy());
</script>

<template>
  <div
    class="report-visual-editor"
    :inert="disabled"
    @input="publish"
    @compositionstart="composing = true"
    @compositionend="finishComposition"
    @paste.capture="paste"
    @drop.capture.prevent.stop
  >
    <div ref="target" />
  </div>
</template>

<style scoped>
.report-visual-editor {
  min-inline-size: 0;
}
/* SunEditor mounts dropdowns and table property menus in a carrier under body. */
:global(.sun-editor) {
  --se-main-font-family: var(--ui-font-family);
  --se-main-font-size: var(--text-size-ui);
  --se-main-color: var(--text);
  --se-main-color-lighter: var(--muted);
  --se-main-out-color: var(--line);
  --se-main-background-color: var(--panel);
  --se-main-divider-color: var(--line);
  --se-main-border-color: var(--line);
  --se-main-shadow-color: var(--line-soft);
  --se-hover-color: var(--text);
  --se-hover-light-color: var(--raised);
  --se-active-light3-color: var(--accent-soft);
  --se-active-light4-color: var(--accent-soft);
  --se-active-light5-color: var(--accent-soft);
  --se-active-dark3-color: var(--accent);
  --se-active-dark5-color: var(--accent);
  --se-active-hover-color: var(--accent);
  --se-active-font-color: var(--text);
  --se-select-menu-hover-bg: var(--raised);
  --se-select-menu-active-bg: var(--accent-soft);
}
.report-visual-editor :deep(.sun-editor) {
  border-radius: var(--control-radius);
}
.report-visual-editor :deep(.se-btn-tray) {
  /* The widget's positioned tooltip boxes can extend past both ends of the toolbar. */
  overflow-x: clip;
  overflow-y: visible;
}
.report-visual-editor :deep(.sun-editor-editable) {
  --se-edit-background-color: var(--well);
  --se-edit-font-color: var(--text);
  --se-caret-color: var(--text);
  font-family: var(--ui-font-family);
  font-size: var(--text-size-ui);
  overflow-wrap: anywhere;
}
.report-visual-editor :deep(img[data-se-report-logo]) {
  display: inline-block;
  inline-size: auto;
  block-size: auto;
  max-inline-size: min(100%, 48mm);
  max-block-size: 40mm;
  object-fit: contain;
  vertical-align: middle;
}
</style>
