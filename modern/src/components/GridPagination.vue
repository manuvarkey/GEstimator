<script setup lang="ts">
/** Render navigation for a zero-based page and the grid's authoritative item count. */
import { projectGridPageSize } from "../useProjectGrid";

defineProps<{ page: number; total: number; busy: boolean }>();
const emit = defineEmits<{ changePage: [page: number] }>();
</script>

<template>
  <nav class="pagination" aria-label="Grid pages">
    <button
      type="button"
      class="text-button"
      data-tooltip="Show the previous page of grid items."
      :disabled="busy || page === 0"
      @click="emit('changePage', page - 1)"
    >
      Previous
    </button>
    <span>{{ total }} items · Page {{ page + 1 }}</span>
    <button
      type="button"
      class="text-button"
      data-tooltip="Show the next page of grid items."
      :disabled="busy || (page + 1) * projectGridPageSize >= total"
      @click="emit('changePage', page + 1)"
    >
      Next
    </button>
  </nav>
</template>
