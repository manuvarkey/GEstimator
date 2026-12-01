<script setup lang="ts">
/** Edit ordered calculation rows for program templates and estimate adjustments. */
import { analysisTemplateKinds, type TemplateRow } from "../programSettings";
import AppIcon from "./AppIcon.vue";

const rows = defineModel<TemplateRow[]>({ required: true });
withDefaults(
  defineProps<{
    kinds?: readonly TemplateRow["kind"][];
    disabled?: boolean;
    prefix?: string;
    limit?: number;
    estimate?: boolean;
  }>(),
  { limit: 100, prefix: "Row" },
);
const captions = {
  Group: { label: "Resource group", value: "Code" },
  Subtotal: { label: "Subtotal", value: "" },
  Weight: { label: "Percentage addition", value: "Percentage" },
  Multiply: { label: "Multiply", value: "Multiplier" },
  Round: { label: "Round", value: "Rounding places or increment" },
};
const keys = new WeakMap<TemplateRow, number>();
let nextKey = 0;
function keyFor(row: TemplateRow) {
  if (!keys.has(row)) keys.set(row, nextKey++);
  return keys.get(row)!;
}

function add(kind: TemplateRow["kind"]) {
  rows.value.push({ kind, description: kind === "Group" ? "Resource group" : "", code: "", value: "" });
}

function move(index: number, delta: number) {
  const next = index + delta;
  [rows.value[index], rows.value[next]] = [rows.value[next]!, rows.value[index]!];
}
</script>

<template>
  <div v-if="kinds" class="analysis-row-tools" role="group" aria-label="Insert calculation row">
    <button
      v-for="kind in kinds"
      :key="kind"
      type="button"
      class="button small secondary"
      :disabled="disabled || rows.length >= limit"
      @click="add(kind)"
    >
      <AppIcon name="plus" />{{ captions[kind].label }}
    </button>
  </div>
  <div class="template-rows" v-if="rows.length">
    <fieldset v-for="(row, index) in rows" :key="keyFor(row)" class="template-row" :disabled="disabled">
      <legend>{{ prefix }} {{ index + 1 }}</legend>
      <div class="template-fields">
        <label>
          Type
          <select v-model="row.kind" :aria-label="`${prefix} ${index + 1} type`" :disabled="disabled">
            <option v-for="kind in kinds ?? analysisTemplateKinds" :key="kind" :value="kind">
              {{ kinds ? captions[kind].label : kind }}
            </option>
          </select>
        </label>
        <label>
          Description
          <input
            v-model="row.description"
            :aria-label="`${prefix} ${index + 1} description`"
            :placeholder="estimate ? captions[row.kind].label : undefined"
          />
        </label>
        <label v-if="row.kind !== 'Subtotal'">
          {{ row.kind === "Weight" && !estimate ? "Factor" : captions[row.kind].value }}
          <input v-if="row.kind === 'Group'" v-model="row.code" :aria-label="`${prefix} ${index + 1} code`" />
          <input
            v-else
            v-model="row.value"
            :aria-label="estimate ? undefined : `${prefix} ${index + 1} value`"
            :required="estimate"
          />
        </label>
      </div>
      <div class="template-actions">
        <slot :index="index" />
        <div class="template-order">
          <button
            type="button"
            class="icon-button"
            :aria-label="`Move ${prefix.toLowerCase()} ${index + 1} up`"
            :disabled="disabled || index === 0"
            title="Move this row earlier"
            @click="move(index, -1)"
          >
            <AppIcon name="up" />
          </button>
          <button
            type="button"
            class="icon-button"
            :aria-label="`Move ${prefix.toLowerCase()} ${index + 1} down`"
            :disabled="disabled || index === rows.length - 1"
            title="Move this row later"
            @click="move(index, 1)"
          >
            <AppIcon name="down" />
          </button>
          <button
            type="button"
            class="icon-button danger"
            :aria-label="`Remove ${prefix.toLowerCase()} ${index + 1}`"
            :disabled="disabled"
            title="Remove this row"
            @click="rows.splice(index, 1)"
          >
            <AppIcon name="trash" />
          </button>
        </div>
      </div>
    </fieldset>
  </div>
  <button
    v-if="!kinds"
    type="button"
    class="button small secondary"
    :disabled="disabled || rows.length >= limit"
    @click="add('Group')"
  >
    Add template row
  </button>
</template>

<style scoped>
.analysis-row-tools,
.template-actions,
.template-order {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 6px;
}
.template-rows {
  display: grid;
  gap: 8px;
  margin-block-start: 12px;
}
.template-rows:has(+ button) {
  max-block-size: 330px;
  overflow: auto;
  margin-block-end: 12px;
}
.template-row {
  margin: 0;
  padding: 6px 10px;
  min-inline-size: 0;
  border: 1px solid var(--line);
  border-radius: var(--control-radius);
}
.template-fields {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 145px), 1fr));
  align-items: end;
  gap: 8px;
}
.template-fields label {
  display: grid;
  min-inline-size: 0;
  gap: 3px;
}
.template-actions {
  margin-block-start: 4px;
}
.template-order {
  margin-inline-start: auto;
}
</style>
