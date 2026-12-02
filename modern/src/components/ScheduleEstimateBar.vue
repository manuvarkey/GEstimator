<script setup lang="ts">
/** Arrange the schedule controls and render the total returned by the project grid. */
import { ref } from "vue";
import { formatMoney } from "../numberFormatting";
import type { EstimateOperation, GridState } from "../projectViewTypes";
import EstimateAdjustmentsDialog from "./EstimateAdjustmentsDialog.vue";
import GridPagination from "./GridPagination.vue";

defineProps<{
  state?: GridState;
  page: number;
  busy: boolean;
  readOnly: boolean;
  error: string;
  apply: (rows: EstimateOperation[], revision: number) => Promise<boolean>;
}>();
const emit = defineEmits<{ changePage: [page: number] }>();
const adjustments = ref<InstanceType<typeof EstimateAdjustmentsDialog>>();
</script>

<template>
  <div class="schedule-estimate-total">
    <button
      v-if="state && !readOnly"
      type="button"
      class="button secondary small"
      data-tooltip="Apply percentage additions, subtotals, multipliers or rounding to the Schedule subtotal."
      :disabled="busy"
      @click="adjustments?.show()"
    >
      Estimate adjustments
    </button>
    <GridPagination :page="page" :total="state?.total ?? 0" :busy="busy" @change-page="emit('changePage', $event)" />
    <div v-if="state" class="schedule-total-value" role="status" aria-label="Overall estimate total">
      <span>Overall estimate total </span><strong>{{ formatMoney(state.grand_total ?? "0.00") }}</strong>
    </div>
    <EstimateAdjustmentsDialog
      v-if="state && !readOnly"
      ref="adjustments"
      :rows="state.estimate_adjustments ?? []"
      :subtotal="state.estimate_subtotal ?? '0.00'"
      :revision="state.revision"
      :busy="busy"
      :error="error"
      :apply="apply"
    />
  </div>
</template>
