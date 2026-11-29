<script setup lang="ts">
/** Estimate metadata shared by program defaults and project properties. */
import ReportFacingEditor from "./ReportFacingEditor.vue";
import ReportLogoEditor from "./ReportLogoEditor.vue";
import SignoffEditor from "./SignoffEditor.vue";
import ReportNotesEditor from "./ReportNotesEditor.vue";
import type { EstimateFields } from "../reportTypes";
const values = defineModel<EstimateFields>({ required: true });
const props = defineProps<{ defaults?: EstimateFields; label: string }>();
const fields = [
  { key: "title", label: "Report title" },
  { key: "organization", label: "Organization" },
  { key: "reference", label: "Estimate reference" },
] as const;
function restore(key: keyof EstimateFields) {
  if (props.defaults) values.value = { ...values.value, [key]: JSON.parse(JSON.stringify(props.defaults[key])) };
}
</script>
<template>
  <div class="estimate-fields">
    <div v-for="field in fields" :key="field.key" class="estimate-field">
      <label
        >{{ field.label }}<input v-model="values[field.key]" :aria-label="`${label} ${field.label}`" maxlength="10000"
      /></label>
      <p v-if="defaults" class="field-hint">
        Program default: {{ defaults[field.key] || "(empty)" }}
        <button
          class="button secondary small"
          type="button"
          :aria-label="`Use program default for ${field.key}`"
          @click="restore(field.key)"
        >
          Use default
        </button>
      </p>
    </div>
    <div v-if="label === 'Project'" class="estimate-field">
      <label
        >Issue date<input v-model="values.issue_date" :aria-label="label + ' Issue date'" maxlength="10000"
      /></label>
    </div>
    <div class="estimate-field">
      <label
        >Office<textarea
          v-model="values.office"
          :aria-label="label + ' Office'"
          rows="3"
          maxlength="10000"
          data-multiline
        />
      </label>
      <button v-if="defaults" class="button secondary small restore-default" type="button" @click="restore('office')">
        Use program default office
      </button>
    </div>
    <ReportLogoEditor v-model="values.logo" :label="label + ' logo'" />
    <button v-if="defaults" class="button secondary small restore-default" type="button" @click="restore('logo')">
      Use program default logo
    </button>
    <ReportFacingEditor v-model:source="values.facing_template" v-model:css="values.facing_css" />
    <button
      v-if="defaults"
      class="button secondary small restore-default"
      type="button"
      @click="
        restore('facing_template');
        restore('facing_css');
      "
    >
      Use program default facing template
    </button>
    <details>
      <summary>Default block headings</summary>
      <div class="default-group-body">
        <label v-for="(_, kind) in values.headings" :key="kind" class="estimate-field">
          {{ kind.replaceAll("_", " ") }}
          <input
            v-model="values.headings[kind]"
            :aria-label="kind.replaceAll('_', ' ') + ' default heading'"
            maxlength="10000"
          />
        </label>
        <button
          v-if="defaults"
          class="button secondary small restore-default"
          type="button"
          @click="restore('headings')"
        >
          Use program default headings
        </button>
      </div>
    </details>
    <details>
      <summary>Default notes pages</summary>
      <div class="default-group-body">
        <ReportNotesEditor v-model="values.notes" v-model:format="values.notes_format" />
        <button
          v-if="defaults"
          class="button secondary small restore-default"
          type="button"
          @click="
            restore('notes');
            restore('notes_format');
          "
        >
          Use program default notes
        </button>
      </div>
    </details>
    <details>
      <summary>Signoff blocks</summary>
      <div class="default-group-body">
        <label
          >Text before signature blocks (Jinja2)
          <textarea v-model="values.signoff_intro" rows="3" maxlength="10000" data-multiline />
        </label>
        <button
          v-if="defaults"
          class="button secondary small restore-default"
          type="button"
          @click="restore('signoff_intro')"
        >
          Use program default signoff text
        </button>
        <SignoffEditor v-model="values.signoff_blocks" :label="`${label} signoff`" />
        <button
          v-if="defaults"
          class="button secondary small restore-default"
          type="button"
          @click="restore('signoff_blocks')"
        >
          Use program default signoff blocks
        </button>
      </div>
    </details>
  </div>
</template>
<style scoped>
label {
  display: grid;
  gap: 4px;
}
.estimate-fields,
.estimate-field,
.default-group-body {
  display: grid;
  gap: 12px;
  min-inline-size: 0;
}
.estimate-fields button {
  justify-self: start;
}
.estimate-field {
  margin: 0;
}
.field-hint {
  margin: 0;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  color: var(--muted);
  font-size: var(--text-size-small);
}
.default-group-body {
  padding-block: 8px 12px;
}
.restore-default {
  margin-block-start: 4px;
  max-inline-size: 100%;
  white-space: normal;
}
summary {
  cursor: pointer;
  padding-block: 8px;
}
</style>
