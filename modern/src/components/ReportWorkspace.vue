<script setup lang="ts">
import { computed, defineAsyncComponent, nextTick, onBeforeUnmount, ref, watch } from "vue";
import { save } from "@tauri-apps/plugin-dialog";
import AppIcon from "./AppIcon.vue";
import ReportFacingEditor from "./ReportFacingEditor.vue";
import ReportLogoEditor from "./ReportLogoEditor.vue";
import ReportAppearance from "./ReportAppearance.vue";
import ReportSections from "./ReportSections.vue";
import { programSettings } from "../programSettings";
import { useReportSettings } from "../useReportSettings";
import { currentBackendSession, request } from "../backend";
import { activeDocument } from "../documents";
import { recallTabState, rememberTabState } from "../tabMemory";
import { formatMoney } from "../numberFormatting";
import {
  renderReportExport,
  reportExporting,
  reportExportMessage,
  reportNumberFormat,
  waitReportJob,
} from "../reportExport";
import { notify } from "../statusNotice";
import type { ReportFormat, ReportPaginatedPreview, ReportSpecification } from "../reportTypes";

const ReportPages = defineAsyncComponent(() => import("./ReportPages.vue"));

const props = defineProps<{
  revision: number;
  externalBusy: boolean;
  active: boolean;
  refreshProject: () => Promise<void>;
}>();
const emit = defineEmits<{ busy: [value: boolean] }>();
const documentId = activeDocument.value;
const session = currentBackendSession();
type Preview = {
  report: ReportPaginatedPreview;
  revision: number;
  definition: string;
  specification: ReportSpecification;
  locale: string;
};
type ReportMemory = { preview?: Preview; format: ReportFormat; settingsExpanded: boolean };
const memory = recallTabState<ReportMemory>("report");
const preview = ref<Preview | undefined>(memory?.preview);
const format = ref<ReportFormat>(memory?.format ?? "html");
const settingsExpanded = ref(memory?.settingsExpanded ?? false);
const settingsWidthLabel = computed(() => (settingsExpanded.value ? "Narrow settings" : "Expand settings"));
const generating = ref(false);
const previewError = ref("");
const {
  specification,
  defaults,
  error,
  warning,
  replacing,
  loading,
  saving,
  pending,
  canReset,
  commit,
  discard,
  reset,
} = useReportSettings({
  session,
  revision: () => props.revision,
  active: () => props.active,
  externalBusy: () => props.externalBusy || generating.value,
  setBusy: (value) => emit("busy", value),
  refreshProject: () => props.refreshProject(),
});
const locked = computed(() => loading.value || saving.value || generating.value || props.externalBusy);
const editingLocked = computed(
  () => loading.value || generating.value || props.externalBusy || (!!warning.value && !replacing.value),
);
const composition = ref<HTMLFieldSetElement>();
let focusedHandle: HTMLElement | undefined;
watch(editingLocked, async (locked) => {
  if (locked) {
    const field = document.activeElement;
    focusedHandle =
      field instanceof HTMLElement && field.matches("[data-report-reorder]") && composition.value?.contains(field)
        ? field
        : undefined;
    return;
  }
  const handle = focusedHandle;
  focusedHandle = undefined;
  await nextTick();
  if (props.active && document.activeElement === document.body) handle?.focus({ preventScroll: true });
});
const locale = computed(() => programSettings.value?.number_locale ?? "");
const stale = computed(
  () =>
    !!preview.value &&
    (preview.value.revision !== props.revision ||
      preview.value.definition !== JSON.stringify(specification.value) ||
      preview.value.locale !== locale.value),
);
const canExport = computed(() => !!preview.value && !stale.value && !locked.value && !reportExporting.value);
const fallbackHtml = computed(() => {
  const report = preview.value?.report;
  return report?.kind === "html" ? report.html.replace("<head>", '<head><base href="about:srcdoc">') : "";
});
let generation = 0;

async function generate() {
  if (locked.value || !specification.value || reportExporting.value || !(await commit())) return;
  if (generating.value) return;
  const token = ++generation;
  const definition = JSON.stringify(specification.value);
  const captured = {
    revision: props.revision,
    specification: JSON.parse(definition) as ReportSpecification,
    locale: locale.value,
  };
  generating.value = true;
  emit("busy", true);
  previewError.value = "";
  try {
    const { token: job } = await request<{ token: string }>(
      "report.preview.start",
      {
        revision: captured.revision,
        specification: captured.specification,
        number_format: reportNumberFormat(captured.locale),
      },
      session,
    );
    const report = await waitReportJob<ReportPaginatedPreview>(job);
    if (token === generation) preview.value = { ...captured, definition, report };
  } catch (reason) {
    if (token === generation) previewError.value = String(reason);
  } finally {
    if (token === generation) {
      generating.value = false;
      emit("busy", false);
    }
  }
}

async function exportReport() {
  const captured = preview.value;
  if (!canExport.value || !captured) return;
  reportExporting.value = true;
  reportExportMessage.value = "";
  try {
    const numberFormat = reportNumberFormat(captured.locale);
    // Keep the preview's exact definition and revision across the native chooser.
    const selectedFormat = format.value;
    const labels = { html: "HTML document", xlsx: "Excel workbook", pdf: "PDF document" };
    const path = await save({
      defaultPath: `estimate-report.${selectedFormat}`,
      filters: [{ name: labels[selectedFormat], extensions: [selectedFormat] }],
    });
    if (typeof path !== "string") return;
    await renderReportExport(
      {
        revision: captured.revision,
        specification: captured.specification,
        format: selectedFormat,
        path,
        replace_selected: true,
        number_format: numberFormat,
      },
      session,
    );
  } catch (reason) {
    reportExportMessage.value = String(reason);
    notify("Report export failed: " + String(reason));
  } finally {
    reportExporting.value = false;
  }
}

onBeforeUnmount(() => {
  generation++;
  emit("busy", false);
  rememberTabState(documentId, "report", {
    preview: preview.value,
    format: format.value,
    settingsExpanded: settingsExpanded.value,
  } satisfies ReportMemory);
});
function expandForRichText(event: MouseEvent) {
  if (event.target instanceof Element && event.target.closest('.report-visual-editor [contenteditable="true"]')) {
    settingsExpanded.value = true;
  }
}

defineExpose({ exportWorkbook: exportReport, canExport, commit, pending });
</script>

<template>
  <section class="report-workspace" aria-label="Report workspace" :aria-busy="locked">
    <p v-if="error" class="error" role="alert">{{ error }}</p>
    <p v-if="warning" class="error" role="alert">{{ warning }}</p>
    <p v-if="previewError" class="error" role="alert">{{ previewError }}</p>
    <p v-if="stale" class="report-status" role="status">
      Preview is out of date. Generate a new preview before exporting.
    </p>
    <div class="report-body" :class="{ 'report-body-wide': settingsExpanded }">
      <aside class="report-settings" aria-label="Report settings">
        <div class="panel-heading report-settings-heading">
          <span>Report settings</span>
          <button
            type="button"
            class="icon-button"
            :aria-label="settingsWidthLabel"
            :data-tooltip="
              settingsExpanded
                ? 'Make more room for the report preview.'
                : 'Make more room for editing report settings.'
            "
            @click="settingsExpanded = !settingsExpanded"
          >
            <AppIcon :name="settingsExpanded ? 'narrow' : 'widen'" />
          </button>
        </div>
        <div class="report-scroll" @click="expandForRichText">
          <fieldset
            v-if="specification"
            ref="composition"
            class="report-composition-fields"
            :disabled="editingLocked"
            aria-label="Report composition"
          >
            <details class="settings-group" name="report-settings" open>
              <summary>
                <span
                  >Report details<small>{{ specification.title || "Title, organization and reference" }}</small></span
                >
                <AppIcon class="settings-chevron" name="chevron" />
              </summary>
              <div class="settings-group-body">
                <label>Report title<input v-model="specification.title" maxlength="10000" /></label>
                <label>Organization<input v-model="specification.organization" maxlength="10000" /></label>
                <label>Reference<input v-model="specification.reference" maxlength="10000" /></label>
                <label
                  >Issue date<input
                    v-model="specification.issue_date"
                    maxlength="10000"
                    placeholder="e.g. 26 November 2026"
                /></label>
                <label
                  >Office<textarea v-model="specification.office" rows="3" maxlength="10000" data-multiline />
                </label>
                <ReportLogoEditor v-model="specification.logo" />
                <ReportFacingEditor
                  v-model:source="specification.facing_template"
                  v-model:css="specification.facing_css"
                  :disabled="editingLocked"
                />
              </div>
            </details>
            <details class="settings-group" name="report-settings">
              <summary>
                <span
                  >Page and typography<small
                    >20 mm margins · {{ Math.round((specification.font_scale ?? 1) * 100) }}% font scale</small
                  ></span
                >
                <AppIcon class="settings-chevron" name="chevron" />
              </summary>
              <div class="settings-group-body"><ReportAppearance v-model="specification" /></div>
            </details>
            <ReportSections
              v-model="specification.sections"
              :locked="editingLocked"
              :default-sections="defaults?.sections ?? []"
              :signoff-defaults="
                specification.sections.find((section) => section.kind === 'signoff')?.signoff_blocks ??
                programSettings?.estimate_defaults.signoff_blocks ??
                []
              "
            />
            <button
              type="button"
              class="button secondary small report-reset-settings"
              :disabled="locked || !canReset"
              data-tooltip="Restore the program's report defaults. Project Undo restores your previous settings."
              @click="reset"
            >
              <AppIcon name="refresh" :size="16" />
              Reset report settings
            </button>
          </fieldset>
          <div class="report-edit-status">
            <button
              v-if="warning && !replacing"
              class="button secondary small"
              :disabled="locked"
              @click="replacing = true"
            >
              Replace unreadable settings
            </button>
            <button
              v-if="(error && pending) || replacing"
              class="button secondary small"
              :disabled="locked"
              @click="discard"
            >
              Discard pending edits
            </button>
            <button v-if="error && !specification" class="button secondary small" :disabled="locked" @click="discard">
              Retry loading report
            </button>
            <p v-if="specification" class="report-hint" role="status">
              {{
                saving
                  ? "Updating project report…"
                  : pending
                    ? "Report edits pending."
                    : "Report edits update the working project. Save project to keep them in the file."
              }}
            </p>
          </div>
        </div>
        <div class="report-controls">
          <button
            class="button secondary"
            data-tooltip="Render the current report settings and project data as a page preview."
            :disabled="locked || !specification || reportExporting"
            @click="generate"
          >
            <AppIcon name="refresh" />Generate preview
          </button>
          <label
            >Output format
            <select v-model="format" :disabled="locked">
              <option value="html">HTML</option>
              <option value="xlsx">Excel</option>
              <option value="pdf">PDF</option>
            </select>
          </label>
          <button
            class="button primary"
            data-tooltip="Save the current report in the selected output format."
            :disabled="!canExport"
            @click="exportReport"
          >
            <AppIcon name="file" />Export…
          </button>
          <div v-if="reportExporting" class="export-progress" role="status">
            <progress aria-label="Exporting report" />Exporting report…
          </div>
          <p v-if="reportExportMessage" class="error" role="alert">{{ reportExportMessage }}</p>
        </div>
      </aside>
      <div class="report-preview">
        <p v-if="generating" class="report-rendering" role="status">Rendering report pages…</p>
        <template v-if="preview">
          <div class="report-summary">
            Estimate total: <strong>{{ formatMoney(preview.report.total) }}</strong>
          </div>
          <ReportPages v-if="preview.report.kind === 'pdf'" :report="preview.report" />
          <template v-else>
            <p class="report-rendering" role="status">{{ preview.report.warning }}</p>
            <iframe title="Report preview" :srcdoc="fallbackHtml" sandbox="" />
          </template>
        </template>
        <p v-else class="report-empty">Choose sections and generate a preview to prepare your report.</p>
      </div>
    </div>
  </section>
</template>

<style scoped>
.report-workspace {
  display: flex;
  flex-direction: column;
  min-height: 0;
  height: 100%;
  padding: 12px;
  gap: 10px;
}
.report-controls {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  padding: 10px 12px;
  border-block-start: 1px solid var(--line);
}
.report-controls > button:first-child,
.export-progress,
.report-controls > p {
  flex-basis: 100%;
}
.report-controls > label {
  flex: 1;
  min-inline-size: 0;
}
.report-controls select {
  flex: 1;
}
.report-controls label,
.export-progress {
  display: flex;
  align-items: center;
  gap: 8px;
}
.export-progress progress {
  inline-size: 54px;
}
.report-status {
  margin: 0;
  color: var(--muted);
}
.report-body {
  display: grid;
  grid-template-columns: minmax(280px, 340px) minmax(0, 1fr);
  gap: 16px;
  min-height: 0;
  flex: 1;
}
.report-body-wide {
  grid-template-columns: minmax(340px, min(66%, 760px)) minmax(0, 1fr);
}
.report-settings-heading {
  display: flex;
  justify-content: space-between;
  gap: 8px;
  height: auto;
  min-block-size: 32px;
  padding-block: 4px;
}
.report-settings {
  min-width: 0;
  min-height: 0;
  display: grid;
  grid-template-rows: auto minmax(0, 1fr) auto;
  overflow: hidden;
  background: var(--panel);
  border: 1px solid var(--line);
}
.report-scroll {
  overflow: auto;
  min-width: 0;
  min-height: 0;
}
.report-composition-fields {
  margin: 0;
  padding: 0 12px 12px;
  min-width: 0;
  border: 0;
}
.report-reset-settings {
  inline-size: 100%;
  justify-content: center;
}
.settings-group-body > label {
  display: grid;
  gap: 4px;
  margin-bottom: 12px;
}
.settings-group {
  border: 1px solid transparent;
  border-block-end-color: var(--line);
  padding-inline: 6px;
}
.settings-group[open] {
  border-color: var(--line);
  border-radius: 6px;
  background: var(--bg);
}
.settings-group summary {
  display: flex;
  align-items: center;
  gap: 10px;
  padding-block: 10px;
  cursor: pointer;
}
summary .settings-chevron {
  margin-inline-start: auto;
  flex-shrink: 0;
  color: var(--muted);
}
details[open] > summary .settings-chevron {
  transform: rotate(90deg);
}
summary:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}
summary small {
  display: block;
  font-weight: normal;
  color: var(--muted);
  margin-block-start: 3px;
}
.settings-group-body {
  padding-block: 6px;
}

.report-edit-status {
  padding: 0 12px 12px;
}
.report-hint {
  font-size: var(--text-size-small);
  color: var(--muted);
}
.report-preview {
  display: flex;
  flex-direction: column;
  min-width: 0;
  min-height: 0;
  border: 1px solid var(--line);
  background: var(--panel);
}
.report-preview iframe {
  border: 0;
  flex: 1;
  min-height: 300px;
  width: 100%;
  background: white;
}
.report-summary,
.report-rendering {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  padding: 10px;
  border-bottom: 1px solid var(--line);
}
.report-empty {
  padding: 24px;
  color: var(--muted);
}
@media (max-width: 800px) {
  .report-body {
    display: flex;
    flex-direction: column;
    overflow: auto;
  }
  .report-settings {
    block-size: min(65vh, 520px);
    flex-shrink: 0;
  }
  .report-body-wide .report-settings {
    block-size: 100%;
    min-block-size: min(65vh, 520px);
  }
  .report-preview {
    block-size: min(80vh, 850px);
    min-height: 400px;
    flex-shrink: 0;
  }
}
</style>
