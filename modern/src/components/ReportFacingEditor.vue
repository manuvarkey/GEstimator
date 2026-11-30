<script setup lang="ts">
/** Share custom facing-page source between defaults, project settings and Reports. */
import { ref } from "vue";
import ReportHtmlEditor from "./ReportHtmlEditor.vue";
defineProps<{ disabled?: boolean }>();
const source = defineModel<string>("source", { default: "" });
const css = defineModel<string>("css", { default: "" });
const open = ref(false);

function visualStarter() {
  source.value = `<h1 style="text-align:center">{{ title }}</h1>
<h2 style="text-align:center">{{ name_of_work }}</h2>
<p>Reference: {{ reference }}</p>
<p>Issued: {{ issue_date }}</p>
<p>{{ organization }}</p>
<p>{{ office }}</p>`;
}
</script>
<template>
  <details class="facing-editor" @toggle="open = ($event.currentTarget as HTMLDetailsElement).open">
    <summary>Custom facing page template</summary>
    <div class="facing-body">
      <p class="field-hint">
        Leave the custom content empty to use the standard facing page. HTML and PDF use this layout. Excel preserves
        text, emphasis, lists and tables; CSS layout and images do not transfer.
      </p>
      <ReportHtmlEditor
        v-if="open"
        v-model="source"
        label="Facing page text"
        source-label="Facing page HTML"
        :maxlength="10000"
        :custom-layout="!!css.trim()"
        :disabled="disabled"
      >
        <template #visual-actions>
          <button class="button secondary small" type="button" :disabled="disabled || !!source" @click="visualStarter">
            Start from standard fields
          </button>
        </template>
        <template #source-options>
          <label
            >Facing page CSS<textarea
              v-model="css"
              aria-label="Facing page CSS"
              :disabled="disabled"
              rows="8"
              maxlength="10000"
              data-multiline
              spellcheck="false"
            />
          </label>
          <p class="field-hint">
            CSS uses element/class selectors and applies only to the facing page. At-rules, URLs and functions are
            unavailable. Use the logo field as the image source.
          </p>
        </template>
      </ReportHtmlEditor>
      <p class="field-hint" v-pre>
        Fields include {{ title }}, {{ name_of_work }}, {{ organization }}, {{ office }}, {{ reference }},
        {{ issue_date }}, {{ estimate_total }} and {{ logo }}. Text filters and if conditions are supported.
      </p>
    </div>
  </details>
</template>
<style scoped>
.facing-body,
label {
  display: grid;
  gap: 8px;
  min-inline-size: 0;
}
.facing-body {
  padding-block: 12px;
}
summary {
  cursor: pointer;
  padding-block: 8px;
}
button {
  justify-self: start;
}
textarea {
  resize: vertical;
  font-family: monospace;
}
.field-hint {
  margin: 0;
  color: var(--muted);
  font-size: var(--text-size-small);
  overflow-wrap: anywhere;
}
</style>
