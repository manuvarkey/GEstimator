<script setup lang="ts">
/** Keep visual and advanced editing on the same source without rewriting it on view changes. */
import { computed, defineAsyncComponent, ref, watch } from "vue";
import { request } from "../backend";
import { logoMarkup } from "../reportEditorHtml";
import ReportMarkupEditor from "./ReportMarkupEditor.vue";

const ReportVisualEditor = defineAsyncComponent(() => import("./ReportVisualEditor.vue"));
const source = defineModel<string>({ default: "" });
const props = withDefaults(
  defineProps<{
    label: string;
    sourceLabel: string;
    logo: string;
    maxlength?: number;
    customLayout?: boolean;
    disabled?: boolean;
  }>(),
  { maxlength: 20000 },
);
const advanced = ref(false);
const prepared = ref<string>();
const error = ref("");
const unsupported = ref(false);
const showSource = computed(() => advanced.value || props.customLayout);
const markupEditor = ref<InstanceType<typeof ReportMarkupEditor>>();
const visualEditor = ref<InstanceType<typeof ReportVisualEditor>>();
let visualEdit: string | undefined;

watch(
  [source, advanced, () => props.customLayout],
  async ([value, sourceMode, customLayout], _, onCleanup) => {
    if (value === visualEdit && !sourceMode && !customLayout) return;
    visualEdit = undefined;
    if (customLayout) advanced.value = true;
    if (sourceMode || customLayout) return;
    error.value = "";
    unsupported.value = false;
    if (!value) {
      prepared.value = "";
      return;
    }

    // Keep the visual field inactive while Python checks externally supplied source.
    prepared.value = undefined;
    let cancelled = false;
    onCleanup(() => (cancelled = true));
    try {
      const html = await request<string | null>("report.editor.visual", { source: value });
      if (cancelled) return;
      if (html === null) {
        unsupported.value = true;
        advanced.value = true;
      } else {
        prepared.value = html;
      }
    } catch (reason) {
      if (!cancelled) {
        error.value = String(reason);
        advanced.value = true;
      }
    }
  },
  { immediate: true },
);

function change(html: string) {
  visualEdit = html;
  source.value = html;
}

function insertLogo() {
  if (showSource.value) void markupEditor.value?.insert(logoMarkup);
  else visualEditor.value?.insertLogo();
}
</script>

<template>
  <div class="report-html-editor">
    <div class="report-html-actions">
      <button
        type="button"
        class="button secondary small"
        :disabled="disabled || customLayout"
        @click="advanced = !advanced"
      >
        {{ showSource ? "Rich text" : "Advanced HTML" }}
      </button>
      <button
        type="button"
        class="button secondary small"
        :disabled="disabled || (!showSource && !visualEditor)"
        @mousedown.prevent
        @click="insertLogo"
      >
        Insert logo
      </button>
      <slot v-if="!showSource" name="visual-actions" />
    </div>
    <template v-if="showSource">
      <p v-if="customLayout || unsupported" class="field-hint" role="status">
        This content uses custom markup or styles. Edit it in the advanced editor.
      </p>
      <p v-if="error" class="error" role="alert">{{ error }}</p>
      <ReportMarkupEditor
        ref="markupEditor"
        v-model="source"
        :label="sourceLabel"
        :maxlength="maxlength"
        :disabled="disabled"
      />
      <slot name="source-options" />
    </template>
    <template v-else>
      <span>{{ label }}</span>
      <p v-if="prepared === undefined" class="field-hint" role="status">Loading rich text…</p>
      <ReportVisualEditor
        v-else
        ref="visualEditor"
        :key="prepared"
        :html="prepared"
        :label="label"
        :logo="logo"
        :disabled="disabled"
        @change="change"
      />
    </template>
  </div>
</template>

<style scoped>
.report-html-editor {
  display: grid;
  gap: 8px;
  min-inline-size: 0;
}
.report-html-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
.field-hint {
  margin: 0;
  color: var(--muted);
  font-size: var(--text-size-small);
}
</style>
