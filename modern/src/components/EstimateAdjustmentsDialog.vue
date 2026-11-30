<script setup lang="ts">
import { ref } from "vue";
import type { EstimateAdjustment, EstimateOperation } from "../projectViewTypes";
import { formatMoney } from "../numberFormatting";
import PersistentDialog from "./PersistentDialog.vue";

const props = defineProps<{
  rows: readonly EstimateAdjustment[];
  subtotal: string;
  revision: number;
  busy: boolean;
  error: string;
  apply: (rows: EstimateOperation[], revision: number) => Promise<boolean>;
}>();

const kinds = { Weight: "Percentage addition", Subtotal: "Subtotal", Multiply: "Multiply", Round: "Round" };
const labels = { Weight: "Percentage", Subtotal: "", Multiply: "Multiplier", Round: "Rounding places or increment" };
const open = ref(false);
const revision = ref(0);
const rows = ref<(EstimateOperation & { id: number; amount?: string })[]>([]);
const edited = ref(false);
const attempted = ref(false);
let nextId = 0;

function show() {
  revision.value = props.revision;
  rows.value = props.rows.map((row) => ({ ...row, id: nextId++ }));
  edited.value = false;
  attempted.value = false;
  open.value = true;
}

function add() {
  rows.value.push({ id: nextId++, kind: "Weight", description: "", value: "" });
  edited.value = true;
}

function move(index: number, direction: number) {
  const destination = index + direction;
  [rows.value[index], rows.value[destination]] = [rows.value[destination], rows.value[index]];
  edited.value = true;
}

async function apply() {
  attempted.value = true;
  const operations = rows.value.map(({ kind, description, value }) => ({ kind, description, value }));
  if (await props.apply(operations, revision.value)) open.value = false;
}

defineExpose({ show });
</script>

<template>
  <PersistentDialog v-model:visible="open" header="Estimate adjustments" :busy="busy">
    <form @submit.prevent="apply" @input="edited = true">
      <p>
        Schedule subtotal <strong>{{ formatMoney(subtotal) }}</strong>
      </p>
      <p>Insert a Subtotal row to include earlier additions in the base for the next percentage or multiplier.</p>
      <fieldset v-for="(row, index) in rows" :key="row.id" class="estimate-operation" :disabled="busy">
        <legend>Adjustment {{ index + 1 }}</legend>
        <label>
          Operation
          <select v-model="row.kind" @change="edited = true">
            <option v-for="(label, kind) in kinds" :key="kind" :value="kind">{{ label }}</option>
          </select>
        </label>
        <label>Description <input v-model="row.description" :placeholder="kinds[row.kind]" /></label>
        <label v-if="row.kind !== 'Subtotal'">
          {{ labels[row.kind] }}
          <input v-model="row.value" required />
        </label>
        <div class="dialog-footer">
          <output v-if="!edited && row.amount !== undefined">{{ formatMoney(row.amount) }}</output>
          <button type="button" :disabled="index === 0" @click="move(index, -1)">Move up</button>
          <button type="button" :disabled="index === rows.length - 1" @click="move(index, 1)">Move down</button>
          <button
            type="button"
            @click="
              rows.splice(index, 1);
              edited = true;
            "
          >
            Remove
          </button>
        </div>
      </fieldset>
      <p v-if="attempted && error" role="alert">{{ error }}</p>
      <div class="dialog-footer">
        <button type="button" :disabled="busy || rows.length >= 30" @click="add">Add adjustment</button>
        <button type="button" :disabled="busy" @click="open = false">Cancel</button>
        <button type="submit" class="apply" :disabled="busy || !edited">Apply adjustments</button>
      </div>
    </form>
  </PersistentDialog>
</template>

<style scoped>
.estimate-operation {
  margin-block: 12px;
  border: 1px solid var(--line);
}
.estimate-operation label {
  display: grid;
  gap: 4px;
  margin-block: 8px;
}
</style>
