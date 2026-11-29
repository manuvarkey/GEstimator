<script setup lang="ts">
/** Edit presentation choices; Python validates fields and projects authoritative values. */
import { computed } from "vue";
import { useDragReorder } from "../useDragReorder";
import AppIcon from "./AppIcon.vue";
import type { ReportColumnKey, ReportSection, ReportSectionKind } from "../reportTypes";

const props = defineProps<{ kind: ReportSectionKind; inline?: boolean }>();
const columns = defineModel<ReportColumnKey[] | null>("columns", { default: null });
const orientation = defineModel<ReportSection["orientation"]>("orientation", { default: "auto" });
type Choice = { key: ReportColumnKey; title: string };
const common: Choice[] = [
  { key: "code", title: "Code" },
  { key: "description", title: "Description" },
  { key: "unit", title: "Unit" },
];
const choices: Partial<Record<ReportSectionKind, Choice[]>> = {
  abstract: [
    { key: "category", title: "Category" },
    { key: "amount", title: "Amount" },
  ],
  schedule: [
    ...common,
    { key: "quantity", title: "Quantity" },
    { key: "rate", title: "Rate" },
    { key: "amount", title: "Amount" },
    { key: "remarks", title: "Remarks" },
  ],
  resources: [
    ...common,
    { key: "rate", title: "Basic rate" },
    { key: "tax", title: "Tax %" },
    { key: "discount", title: "Discount %" },
    { key: "reference", title: "Reference" },
  ],
  resource_usage: [
    ...common,
    { key: "quantity", title: "Quantity" },
    { key: "rate", title: "Adjusted rate" },
    { key: "amount", title: "Amount" },
    { key: "category", title: "Category" },
  ],
};
const label = computed(() => props.kind.replaceAll("_", " "));
const available = computed(() => choices[props.kind] ?? []);
const ordered = computed(() => {
  const selected = columns.value ?? [];
  return [
    ...selected.flatMap((key) => available.value.filter((choice) => choice.key === key)),
    ...available.value.filter((choice) => !selected.includes(choice.key)),
  ];
});

function customize(enabled: boolean) {
  columns.value = enabled
    ? available.value
        .filter((choice) => props.kind !== "schedule" || choice.key !== "remarks")
        .map((choice) => choice.key)
    : null;
}
function toggle(key: ReportColumnKey) {
  if (!columns.value) return;
  columns.value = columns.value.includes(key)
    ? columns.value.filter((value) => value !== key)
    : [...columns.value, key];
}
const selectedColumns = computed({
  get: () => columns.value ?? [],
  set: (value) => {
    columns.value = value;
  },
});
const reorder = useDragReorder(selectedColumns, (key) => key);
function move(key: ReportColumnKey, direction: number) {
  if (!columns.value) return;
  const values = [...columns.value];
  const index = values.indexOf(key);
  const target = index + direction;
  if (index < 0 || target < 0 || target >= values.length) return;
  values.splice(index, 1);
  values.splice(target, 0, key);
  columns.value = values;
}
</script>

<template>
  <div class="section-layout">
    <label class="orientation"
      >Page orientation
      <select :disabled="inline" v-model="orientation" :aria-label="`${label} page orientation`">
        <option value="auto">Auto</option>
        <option value="portrait">Portrait</option>
        <option value="landscape">Landscape</option>
      </select>
    </label>
    <template v-if="available.length">
      <label class="customize-columns"
        ><input
          type="checkbox"
          :checked="columns !== null"
          :aria-label="`${label} custom columns`"
          @change="customize(($event.target as HTMLInputElement).checked)"
        />Customize columns</label
      >
      <ol v-if="columns !== null" :aria-label="`${label} columns`">
        <li
          v-for="choice in ordered"
          :key="choice.key"
          :class="reorder.indicator(choice.key)"
          @dragover="reorder.over($event, choice.key)"
          @drop="reorder.drop"
        >
          <label
            ><input
              type="checkbox"
              :checked="columns.includes(choice.key)"
              :disabled="columns.length === 1 && columns.includes(choice.key)"
              :aria-label="`Include ${label} ${choice.title} column`"
              @change="toggle(choice.key)"
            />{{ choice.title }}</label
          >
          <button
            type="button"
            class="icon-button column-grip"
            :aria-label="'Reorder ' + label + ' ' + choice.title + ' column'"
            title="Drag to reorder; Alt+Up/Down to move"
            :disabled="!columns.includes(choice.key)"
            :draggable="columns.includes(choice.key)"
            @dragstart="reorder.start($event, choice.key)"
            @dragend="reorder.end"
            @keydown.alt.up.prevent="move(choice.key, -1)"
            @keydown.alt.down.prevent="move(choice.key, 1)"
          >
            <AppIcon name="grip" />
          </button>
        </li>
      </ol>
    </template>
    <p v-if="inline">Inline signoff uses the preceding page’s orientation.</p>
    <p v-else>Orientation applies to printed pages. Auto keeps the format’s default layout.</p>
  </div>
</template>

<style scoped>
.section-layout {
  margin-block: 12px;
}
.orientation {
  display: grid;
  gap: 4px;
  margin-block: 12px;
}
.customize-columns {
  display: flex;
  align-items: center;
  gap: 6px;
  font-weight: 600;
  padding-block: 6px;
  border-block-end: 1px solid var(--line);
}
.column-grip:not(:disabled) {
  cursor: grab;
}
ol {
  list-style: none;
  padding-inline-start: 12px;
}
li {
  position: relative;
  display: flex;
  align-items: center;
  gap: 4px;
  margin-block: 6px;
}
li label {
  flex: 1;
}
p {
  color: var(--muted);
  font-size: var(--text-size-small);
}
</style>
