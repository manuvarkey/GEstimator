<script setup lang="ts">
/** Collect estimate operations while the project editor owns validation and history. */
import { computed, ref } from "vue";
import type { EstimateAdjustment, EstimateOperation } from "../projectViewTypes";
import { formatMoney } from "../numberFormatting";
import type { TemplateRow } from "../programSettings";
import AnalysisRowEditor from "./AnalysisRowEditor.vue";
import PersistentDialog from "./PersistentDialog.vue";

const props = defineProps<{
  rows: readonly EstimateAdjustment[];
  subtotal: string;
  revision: number;
  busy: boolean;
  error: string;
  apply: (rows: EstimateOperation[], revision: number) => Promise<boolean>;
}>();

const kinds = ["Weight", "Subtotal", "Multiply", "Round"] as const;
const open = ref(false);
const revision = ref(0);
const original = ref<readonly EstimateAdjustment[]>([]);
const rows = ref<TemplateRow[]>([]);
const attempted = ref(false);
const operations = computed(() =>
  rows.value
    .filter((row) => row.kind !== "Group")
    .map(({ kind, description, value }) => ({ kind, description, value: kind === "Subtotal" ? "" : value })),
);
const edited = computed(
  () =>
    operations.value.length !== original.value.length ||
    operations.value.some((row, index) => {
      const before = original.value[index]!;
      return row.kind !== before.kind || row.description !== before.description || row.value !== before.value;
    }),
);

function show() {
  revision.value = props.revision;
  original.value = props.rows;
  rows.value = props.rows.map(({ kind, description, value }) => ({ kind, description, value }));
  attempted.value = false;
  open.value = true;
}

async function apply() {
  if (props.busy || !edited.value) return;
  attempted.value = true;
  if (await props.apply(operations.value, revision.value)) open.value = false;
}

defineExpose({ show });
</script>

<template>
  <PersistentDialog v-model:visible="open" header="Estimate adjustments" :busy="busy">
    <form @submit.prevent="apply">
      <p class="dialog-intro">
        Schedule subtotal <strong>{{ formatMoney(subtotal) }}</strong
        ><br />
        Insert a Subtotal row to include earlier additions in the base for the next percentage or multiplier.
      </p>
      <AnalysisRowEditor v-model="rows" :kinds="kinds" prefix="Adjustment" :limit="30" :disabled="busy" estimate>
        <template #default="{ index }">
          <output v-if="!edited && original[index]">{{ formatMoney(original[index].amount) }}</output>
        </template>
      </AnalysisRowEditor>
      <p v-if="attempted && error" class="dialog-error" role="alert">{{ error }}</p>
      <div class="dialog-footer">
        <button type="button" class="button secondary" :disabled="busy" @click="open = false">Cancel</button>
        <button type="submit" class="button apply" :disabled="busy || !edited">Apply adjustments</button>
      </div>
    </form>
  </PersistentDialog>
</template>
