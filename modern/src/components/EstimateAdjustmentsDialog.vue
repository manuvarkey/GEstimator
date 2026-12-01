<script setup lang="ts">
/** Collect estimate operations while the project editor owns validation and history. */
import { computed, ref, watch } from "vue";
import { currentBackendSession, request } from "../backend";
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
const preview = ref<{ rows: readonly EstimateOperation[]; amounts: readonly (string | null)[] }>();
const previewError = ref("");
let session = "";
let subtotal = "";
const operations = computed(() =>
  rows.value
    .filter((row) => row.kind !== "Group")
    .map(({ kind, description, value }) => ({ kind, description, value: kind === "Subtotal" ? "" : value })),
);
function sameOperation(row: EstimateOperation, before?: EstimateOperation) {
  return row.kind === before?.kind && row.description === before?.description && row.value === before?.value;
}
const edited = computed(
  () =>
    operations.value.length !== original.value.length ||
    operations.value.some((row, index) => !sameOperation(row, original.value[index])),
);
const amounts = computed(() => {
  const result = preview.value;
  // The unchanged prefix still has valid amounts while the next calculation is queued.
  let samePrefix = true;
  return operations.value.map((row, index) => {
    const previous = result?.rows[index];
    samePrefix = samePrefix && row.kind === previous?.kind && row.value === previous?.value;
    return samePrefix ? (result?.amounts[index] ?? null) : null;
  });
});

watch([open, edited, operations], ([shown, changed, draft], _, onCleanup) => {
  previewError.value = "";
  if (!shown || !changed) {
    if (shown) preview.value = { rows: original.value, amounts: original.value.map((row) => row.amount) };
    return;
  }
  let obsolete = false;
  const pending = window.setTimeout(async () => {
    try {
      const amounts = await request<(string | null)[]>(
        "schedule.editor.estimate_adjustments.preview",
        { revision: revision.value, subtotal, rows: draft },
        session,
      );
      if (!obsolete) preview.value = { rows: draft, amounts };
    } catch (reason) {
      if (!obsolete) previewError.value = String(reason);
    }
  }, 150);
  onCleanup(() => {
    obsolete = true;
    window.clearTimeout(pending);
  });
});

function show() {
  revision.value = props.revision;
  session = currentBackendSession();
  subtotal = props.subtotal;
  original.value = props.rows;
  rows.value = props.rows.map(({ kind, description, value }) => ({ kind, description, value }));
  preview.value = { rows: original.value, amounts: original.value.map((row) => row.amount) };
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
  <PersistentDialog
    v-model:visible="open"
    class="estimate-adjustments-dialog"
    header="Estimate adjustments"
    :busy="busy"
  >
    <form @submit.prevent="apply">
      <p class="dialog-intro">
        Schedule subtotal <strong>{{ formatMoney(subtotal) }}</strong
        ><br />
        Insert a Subtotal row to include earlier additions in the base for the next weighted addition or multiplier.
      </p>
      <AnalysisRowEditor v-model="rows" :kinds="kinds" prefix="Adjustment" :limit="30" :disabled="busy" estimate>
        <template #amount="{ index }">
          <output :aria-label="`Adjustment ${index + 1} amount`" :title="formatMoney(amounts[index])">
            {{ formatMoney(amounts[index]) || "—" }}
          </output>
        </template>
      </AnalysisRowEditor>
      <p v-if="attempted && error" class="dialog-error" role="alert">{{ error }}</p>
      <p v-else-if="previewError" class="dialog-error" role="status">{{ previewError }}</p>
      <div class="dialog-footer">
        <button type="button" class="button secondary" :disabled="busy" @click="open = false">Cancel</button>
        <button type="submit" class="button apply" :disabled="busy || !edited">Apply adjustments</button>
      </div>
    </form>
  </PersistentDialog>
</template>
