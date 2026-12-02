<script setup lang="ts">
/** Switch the shared ribbon between captioned and icon-only actions. */
import { computed } from "vue";
import { compactRibbon } from "../appearance";
import AppIcon from "./AppIcon.vue";

defineProps<{ controls: string }>();
const label = computed(() => (compactRibbon.value ? "Expand ribbon" : "Compact ribbon"));
</script>

<template>
  <button
    type="button"
    class="icon-button"
    :aria-controls="controls"
    :aria-label="label"
    :title="label"
    @click="compactRibbon = !compactRibbon"
  >
    <AppIcon :name="compactRibbon ? 'down' : 'up'" />
  </button>
</template>
