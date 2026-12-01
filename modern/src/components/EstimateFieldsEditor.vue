<script setup lang="ts">
/** Edit reusable defaults for new report definitions. */
import ReportFacingEditor from "./ReportFacingEditor.vue";
import ReportLogoEditor from "./ReportLogoEditor.vue";
import SignoffEditor from "./SignoffEditor.vue";
import ReportNotesEditor from "./ReportNotesEditor.vue";
import type { EstimateFields } from "../reportTypes";
const values = defineModel<EstimateFields>({ required: true });
defineProps<{ disabled?: boolean }>();
const fields = [
  { key: "title", label: "Report title" },
  { key: "organization", label: "Organization" },
  { key: "reference", label: "Estimate reference" },
] as const;
function headingCaption(kind: string) {
  return kind
    .split("_")
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
    .join(" ");
}
</script>
<template>
  <div class="estimate-fields">
    <div v-for="field in fields" :key="field.key" class="estimate-field">
      <label
        >{{ field.label
        }}<input v-model="values[field.key]" :aria-label="`Program default ${field.label}`" maxlength="10000"
      /></label>
    </div>
    <div class="estimate-field">
      <label
        >Office<textarea
          v-model="values.office"
          aria-label="Program default Office"
          rows="3"
          maxlength="10000"
          data-multiline
        />
      </label>
    </div>
    <ReportLogoEditor v-model="values.logo" label="Program default logo" />
    <ReportFacingEditor
      v-model:source="values.facing_template"
      v-model:css="values.facing_css"
      :logo="values.logo"
      :disabled="disabled"
    />
    <details>
      <summary>Default block headings</summary>
      <div class="default-group-body">
        <label v-for="(_, kind) in values.headings" :key="kind" class="heading-field">
          <span>{{ headingCaption(kind) }}</span>
          <input
            v-model="values.headings[kind]"
            :aria-label="headingCaption(kind) + ' default heading'"
            maxlength="10000"
          />
        </label>
      </div>
    </details>
    <details>
      <summary>Default notes pages</summary>
      <div class="default-group-body">
        <ReportNotesEditor v-model="values.notes" :logo="values.logo" :disabled="disabled" />
      </div>
    </details>
    <details>
      <summary>Signoff blocks</summary>
      <div class="default-group-body">
        <label
          >Text before signature blocks (Jinja2)
          <textarea v-model="values.signoff_intro" rows="3" maxlength="10000" data-multiline />
        </label>
        <SignoffEditor v-model="values.signoff_blocks" label="Program default signoff" />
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
.estimate-field {
  margin: 0;
}
.heading-field {
  grid-template-columns: minmax(0, 11rem) minmax(0, 1fr);
  align-items: center;
  column-gap: 12px;
}
.heading-field input {
  min-inline-size: 0;
  inline-size: 100%;
}
.default-group-body {
  padding-block: 8px 12px;
}
summary {
  cursor: pointer;
  padding-block: 8px;
}
</style>
