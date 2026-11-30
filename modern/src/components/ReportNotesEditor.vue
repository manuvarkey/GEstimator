<script setup lang="ts">
/** Author one to six notes pages as Markdown, plain text or validated presentation HTML. */
import { computed, ref, watch } from "vue";
import AppIcon from "./AppIcon.vue";
import SettingsTabs from "./SettingsTabs.vue";
import { historyNotesStructure } from "../reportNoteExamples";
import ReportMarkupEditor from "./ReportMarkupEditor.vue";
import ReportHtmlEditor from "./ReportHtmlEditor.vue";
defineProps<{ disabled?: boolean }>();
const body = defineModel<string>({ default: "" });
const format = defineModel<"plain" | "html" | "markdown">("format", { default: "plain" });
const pages = computed(() => body.value.split("\f"));
const selected = ref("0");
const index = computed(() => Number(selected.value));
const tabs = computed(() => pages.value.map((_, i) => ({ key: String(i), label: "Page " + (i + 1) })));
watch(
  () => pages.value.length,
  (length) => {
    if (index.value >= length) selected.value = String(Math.max(0, length - 1));
  },
);
function add() {
  const nextIndex = pages.value.length;
  body.value += "\f";
  selected.value = String(nextIndex);
}
function remove() {
  const removed = index.value;
  const next = pages.value.filter((_, i) => i !== removed);
  body.value = next.join("\f");
  selected.value = String(Math.min(removed, next.length - 1));
}
function edit(index: number, value: string) {
  const next = [...pages.value];
  next[index] = value;
  body.value = next.join("\f");
}
</script>
<template>
  <div class="notes-pages">
    <label
      >Notes format<select v-model="format" aria-label="Notes format">
        <option value="html">Rich text</option>
        <option value="markdown">Markdown</option>
        <option value="plain">Plain text</option>
      </select></label
    >
    <button
      class="button secondary small"
      type="button"
      :disabled="!!pages[index]?.trim() || (format !== 'markdown' && pages.some((page) => page.trim()))"
      @click="
        format = 'markdown';
        edit(index, historyNotesStructure);
      "
    >
      Insert history-sheet structure
    </button>
    <SettingsTabs v-model="selected" :tabs="tabs" label="Notes pages">
      <ReportHtmlEditor
        v-if="format === 'html'"
        :key="index"
        :disabled="disabled"
        :model-value="pages[index]"
        :label="index ? `Notes text page ${index + 1}` : 'Notes text'"
        :source-label="index ? `Notes HTML page ${index + 1}` : 'Notes HTML'"
        @update:model-value="edit(index, $event)"
      />
      <ReportMarkupEditor
        v-else-if="format === 'markdown'"
        format="markdown"
        :model-value="pages[index]"
        :label="index ? `Notes text page ${index + 1}` : 'Notes text'"
        @update:model-value="edit(index, $event)"
      />
      <label v-else
        >Notes page {{ index + 1 }}
        <textarea
          :value="pages[index]"
          :aria-label="index ? `Notes text page ${index + 1}` : 'Notes text'"
          maxlength="20000"
          rows="16"
          data-multiline
          @input="edit(index, ($event.target as HTMLTextAreaElement).value)"
        />
      </label>
      <div class="editor-page-actions">
        <button class="button secondary small" type="button" :disabled="pages.length >= 6" @click="add">
          <AppIcon name="plus" />Add notes page
        </button>
        <button class="button danger small" type="button" :disabled="index === 0" @click="remove">
          <AppIcon name="trash" />Remove current page
        </button>
      </div>
    </SettingsTabs>
    <p class="field-hint">
      Jinja2 fields:
      <code v-pre
        >{{ name_of_work }}, {{ organization }}, {{ office }}, {{ reference }}, {{ issue_date }}, {{ estimate_total }},
        {{ title }}, {{ item_count }}, {{ category_count }}</code
      >. Text filters (upper, lower, title, trim, default) and if conditions are supported. Each page starts a new
      printed page; long text may flow further.
    </p>
  </div>
</template>
<style scoped>
label {
  display: grid;
  gap: 6px;
  margin-block: 12px;
}
textarea {
  min-height: 280px;
  resize: vertical;
}
.field-hint {
  color: var(--muted);
  font-size: var(--text-size-small);
  overflow-wrap: anywhere;
}
</style>
