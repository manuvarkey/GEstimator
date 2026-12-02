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
  Weight: { label: "Weighted addition", value: "5% or 0.05" },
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
    <div
      v-for="(row, index) in rows"
      :key="keyFor(row)"
      class="template-row"
      :data-kind="row.kind"
      :class="{ 'template-row-with-amount': $slots.amount }"
      role="group"
      :aria-label="`${prefix} ${index + 1}`"
    >
      <select v-model="row.kind" :aria-label="`${prefix} ${index + 1} type`" title="Row type" :disabled="disabled">
        <option v-for="kind in kinds ?? analysisTemplateKinds" :key="kind" :value="kind">
          {{ kinds || kind === "Weight" ? captions[kind].label : kind }}
        </option>
      </select>
      <input
        v-model="row.description"
        :aria-label="`${prefix} ${index + 1} description`"
        placeholder="Description"
        :disabled="disabled"
      />
      <input
        v-if="row.kind === 'Group'"
        v-model="row.code"
        :aria-label="`${prefix} ${index + 1} code`"
        placeholder="Code"
        :disabled="disabled"
      />
      <input
        v-else-if="row.kind !== 'Subtotal'"
        v-model="row.value"
        :aria-label="`${prefix} ${index + 1} value`"
        :placeholder="captions[row.kind].value"
        :title="captions[row.kind].value"
        :disabled="disabled"
        :required="estimate"
      />
      <div v-if="$slots.amount" class="template-amount">
        <slot name="amount" :index="index" />
      </div>
      <div class="template-order">
        <button
          type="button"
          class="icon-button"
          :aria-label="`Move ${prefix.toLowerCase()} ${index + 1} up`"
          :disabled="disabled || index === 0"
          data-tooltip="Move this row earlier"
          @click="move(index, -1)"
        >
          <AppIcon name="up" />
        </button>
        <button
          type="button"
          class="icon-button"
          :aria-label="`Move ${prefix.toLowerCase()} ${index + 1} down`"
          :disabled="disabled || index === rows.length - 1"
          data-tooltip="Move this row later"
          @click="move(index, 1)"
        >
          <AppIcon name="down" />
        </button>
        <button
          type="button"
          class="icon-button danger"
          :aria-label="`Remove ${prefix.toLowerCase()} ${index + 1}`"
          :disabled="disabled"
          data-tooltip="Remove this row"
          @click="rows.splice(index, 1)"
        >
          <AppIcon name="trash" />
        </button>
      </div>
    </div>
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
.analysis-row-tools {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 6px;
}
.template-rows {
  display: grid;
  gap: 4px;
  margin-block-start: 8px;
}
.template-rows:has(+ button) {
  max-block-size: 330px;
  overflow: auto;
  margin-block-end: 12px;
}
.template-row {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 1.35fr) minmax(0, 0.9fr) auto;
  align-items: center;
  gap: 6px;
}
.template-row-with-amount {
  grid-template-columns: minmax(0, 1fr) minmax(0, 1.35fr) minmax(0, 0.9fr) max(20ch, 15%) auto;
}
.template-row > :is(input, select) {
  min-inline-size: 0;
  inline-size: 100%;
}
.template-order {
  display: flex;
  align-items: center;
  grid-column: -2 / -1;
}
.template-amount {
  grid-column: 4;
  text-align: end;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-variant-numeric: tabular-nums;
}
.template-row[data-kind="Subtotal"] > .template-amount {
  color: var(--green);
  font-weight: 550;
}
.template-row[data-kind="Weight"] > .template-amount,
.template-row[data-kind="Multiply"] > .template-amount {
  color: var(--amber);
}
.template-row[data-kind="Round"] > .template-amount {
  color: var(--accent);
  font-weight: 600;
}
</style>
