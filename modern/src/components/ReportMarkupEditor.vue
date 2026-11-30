<script setup lang="ts">
/** Edit report source as text. */
const source = defineModel<string>({ default: "" });
withDefaults(defineProps<{ label: string; maxlength?: number; disabled?: boolean }>(), { maxlength: 20000 });
</script>
<template>
  <label>
    {{ label }}
    <textarea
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
