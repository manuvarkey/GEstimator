<script setup lang="ts">
/** Edit report source as text. */
import { nextTick, ref } from "vue";

const source = defineModel<string>({ default: "" });
const props = withDefaults(defineProps<{ label: string; maxlength?: number; disabled?: boolean }>(), {
  maxlength: 20000,
});
const field = ref<HTMLTextAreaElement>();

async function insert(markup: string) {
  const textarea = field.value;
  if (!textarea || props.disabled) return;
  const { selectionStart: start, selectionEnd: end, selectionDirection } = textarea;
  // Keep the selected source intact and insert at the active end of the selection.
  const position = selectionDirection === "backward" ? start : end;
  const value = source.value.slice(0, position) + markup + source.value.slice(position);
  if (value.length > props.maxlength) return;
  source.value = value;
  await nextTick();
  textarea.focus();
  textarea.setSelectionRange(position + markup.length, position + markup.length);
}

defineExpose({ insert });
</script>
<template>
  <label>
    {{ label }}
    <textarea
      ref="field"
      v-model="source"
      :maxlength="maxlength"
      :disabled="disabled"
      rows="14"
      data-multiline
      spellcheck="false"
    />
  </label>
</template>
<style scoped>
label {
  display: grid;
  gap: 8px;
  min-inline-size: 0;
}
textarea {
  min-height: 220px;
  resize: vertical;
  font-family: monospace;
}
</style>
