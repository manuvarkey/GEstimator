<script setup lang="ts">
/** Reorder stable section instances by handle, or Alt+Arrow on a focused handle. */
import { computed, ref } from "vue";
import { useDragReorder } from "../useDragReorder";
import AppIcon from "./AppIcon.vue";
import ReportSectionLayout from "./ReportSectionLayout.vue";
import SignoffEditor from "./SignoffEditor.vue";
import ReportNotesEditor from "./ReportNotesEditor.vue";
import type { ReportSection, ReportSectionKind, SignoffBlock } from "../reportTypes";
const sections = defineModel<ReportSection[]>({ required: true });
const props = defineProps<{
  locked: boolean;
  defaultSections: ReportSection[];
  signoffDefaults: SignoffBlock[];
  logo: string;
}>();
const reorder = useDragReorder(
  sections,
  (section) => section.id,
  () => props.locked,
);
const nextKind = ref<ReportSectionKind>("narrative");
const openedNotes = ref(new Set<string>());
const titles: Record<ReportSectionKind, string> = {
  narrative: "Notes",
  abstract: "Abstract of estimate",
  schedule: "Schedule",
  signoff: "Signoff",
  analyses: "Analyses of rates",
  resources: "Resources",
  resource_usage: "Resource usage",
  measurement_abstract: "Measurement abstract",
  measurements: "Measurements",
};
const defaultByKind = computed(() => new Map(props.defaultSections.map((section) => [section.kind, section])));
function label(kind: string) {
  return kind.replaceAll("_", " ");
}
function actionLabel(section: ReportSection) {
  return section.id === "notes-signoff" ? "notes signoff" : label(section.kind);
}
function toggleSection(section: ReportSection) {
  const next = !section.enabled;
  // The supplied Notes signoff follows Notes while the default pair is together.
  const following = sections.value[sections.value.indexOf(section) + 1];
  if (section.id === "narrative" && following?.id === "notes-signoff" && following.enabled === section.enabled)
    following.enabled = next;
  section.enabled = next;
}
function structuredSignoff() {
  const blocks = defaultByKind.value.get("signoff")?.signoff_blocks ?? props.signoffDefaults;
  return blocks.length ? blocks.map((block) => ({ ...block })) : [{ caption: "Signature", body: "" }];
}
function add() {
  if (props.locked || sections.value.length >= 20) return;
  const kind = nextKind.value;
  const defaults = defaultByKind.value.get(kind);
  sections.value = [
    ...sections.value,
    {
      id: `${kind}-${crypto.randomUUID()}`,
      kind,
      title: defaults?.title ?? titles[kind],
      enabled: true,
      new_page: kind !== "signoff",
      each_item_page: kind === "analyses",
      show_name_of_work: kind !== "measurements" && kind !== "signoff",
      show_title: kind !== "signoff",
      ...(kind === "narrative" ? { body: "", body_format: "html" } : {}),
      ...(kind === "signoff"
        ? { signoff_blocks: structuredSignoff(), signoff_intro: defaults?.signoff_intro ?? "" }
        : {}),
    },
  ];
}

function openNotes(event: Event, section: ReportSection) {
  if (section.kind === "narrative" && (event.currentTarget as HTMLDetailsElement).open) {
    openedNotes.value.add(section.id);
  }
}

function remove(section: ReportSection) {
  openedNotes.value.delete(section.id);
  sections.value = sections.value.filter((value) => value.id !== section.id);
}
</script>
<template>
  <div class="report-composition">
    <h2>Report sections</h2>
    <p class="field-hint">
      Toggle a numbered badge to include a section. Drag its handle to reorder, or focus the handle and press Alt+↑/↓.
    </p>
    <ol class="report-sections" aria-label="Report sections" data-reorder-list>
      <li
        v-for="(section, index) in sections"
        :key="section.id"
        :class="reorder.indicator(section.id)"
        :data-reorder-key="section.id"
      >
        <details
          class="section-settings"
          :class="{ 'section-included': section.enabled }"
          name="report-settings"
          @toggle="openNotes($event, section)"
        >
          <summary>
            <button
              type="button"
              class="section-badge"
              :aria-label="`Include ${actionLabel(section)}`"
              :aria-pressed="section.enabled"
              :disabled="locked"
              @click.stop.prevent="toggleSection(section)"
            >
              {{ index + 1 }}
            </button>
            <button
              type="button"
              class="icon-button drag-handle"
              :disabled="locked"
              :aria-label="`Reorder ${actionLabel(section)}`"
              title="Drag to reorder; Alt+Up/Down to move"
              data-report-reorder
              @pointerdown.stop="reorder.start($event, section.id)"
              @pointermove="reorder.pointerMove"
              @pointerup="reorder.drop"
              @pointercancel="reorder.cancel"
              @lostpointercapture="reorder.cancel"
              @click.stop.prevent
              @keydown.alt.up.prevent="reorder.keyboard($event, section.id, -1)"
              @keydown.alt.down.prevent="reorder.keyboard($event, section.id, 1)"
            >
              <AppIcon name="grip" />
            </button>
            <span
              >{{ section.title || label(section.kind)
              }}<small
                >{{ section.enabled ? "Included" : "Excluded" }} · {{ section.orientation || "auto" }} pages</small
              ></span
            ><AppIcon class="chevron" name="chevron" />
          </summary>
          <div class="section-body">
            <label
              >Section title<input
                v-model="section.title"
                :aria-label="`${label(section.kind)} title`"
                maxlength="10000"
            /></label>
            <label v-if="section.kind === 'narrative' || section.kind === 'signoff'">
              <input
                type="checkbox"
                :aria-label="`${actionLabel(section)} show section title`"
                :checked="section.show_title ?? section.kind !== 'signoff'"
                @change="section.show_title = ($event.target as HTMLInputElement).checked"
              />Show section title
            </label>
            <label>
              <input
                v-model="section.show_name_of_work"
                type="checkbox"
                :aria-label="`${label(section.kind)} show name of work`"
              />Show name of work
            </label>
            <label v-if="section.kind === 'signoff'"
              >Text before signature blocks
              <textarea v-model="section.signoff_intro" rows="3" maxlength="10000" data-multiline />
            </label>
            <ReportNotesEditor
              v-if="section.kind === 'narrative' && openedNotes.has(section.id)"
              :disabled="locked"
              :logo="logo"
              v-model="section.body"
            />
            <SignoffEditor
              v-if="section.kind === 'signoff' && section.signoff_blocks"
              v-model="section.signoff_blocks"
              :label="`${section.title} signature`"
            />
            <label v-if="section.kind === 'signoff'"
              ><input v-model="section.new_page" type="checkbox" />Start signoff on a separate page</label
            >
            <label v-if="section.kind === 'analyses' || section.kind === 'measurements'"
              ><input
                v-model="section.each_item_page"
                type="checkbox"
                :aria-label="`${label(section.kind)} separate item pages`"
              />Print each item on a separate page</label
            >
            <template v-if="section.kind === 'measurement_abstract' || section.kind === 'measurements'">
              <label v-if="section.kind === 'measurements'"
                ><input
                  type="checkbox"
                  :checked="section.show_item_descriptions !== false"
                  @change="section.show_item_descriptions = ($event.target as HTMLInputElement).checked"
                />Show item descriptions</label
              >
              <label
                >Maximum description lines (0 for all)
                <input
                  type="number"
                  min="0"
                  max="50"
                  step="1"
                  :value="section.description_lines || 0"
                  @input="section.description_lines = Number(($event.target as HTMLInputElement).value)"
                />
              </label>
              <label
                >Maximum description words (0 for all)
                <input
                  type="number"
                  min="0"
                  max="500"
                  step="1"
                  :value="section.description_words || 0"
                  @input="section.description_words = Number(($event.target as HTMLInputElement).value)"
                />
              </label>
            </template>
            <ReportSectionLayout
              :kind="section.kind"
              :locked="locked"
              :inline="section.kind === 'signoff' && !section.new_page"
              v-model:columns="section.columns"
              v-model:orientation="section.orientation"
            />
            <button class="button danger small" type="button" :disabled="locked" @click="remove(section)">
              <AppIcon name="trash" />Remove section
            </button>
          </div>
        </details>
      </li>
    </ol>
    <div class="add-section">
      <label
        >Add page or section<select v-model="nextKind">
          <option v-for="(title, kind) in titles" :key="kind" :value="kind">
            {{ defaultByKind.get(kind)?.title || title }}
          </option>
        </select></label
      ><button
        class="button secondary small"
        type="button"
        aria-label="Add section"
        title="Add section"
        :disabled="locked || sections.length >= 20"
        @click="add"
      >
        <AppIcon name="plus" />
      </button>
    </div>
  </div>
</template>
<style scoped>
h2 {
  font-size: var(--text-size-heading);
}
.report-sections {
  list-style: none;
  padding: 0;
  margin: 0;
}
li {
  position: relative;
}
.section-settings {
  border: 1px solid transparent;
  border-block-end-color: var(--line);
  padding-inline: 6px;
}
.section-settings[open] {
  border-color: var(--line);
  border-radius: 6px;
  background: var(--bg);
}
.section-badge {
  min-width: 28px;
  flex-shrink: 0;
  height: 28px;
  padding: 0;
  color: var(--muted);
  background: var(--raised);
  border: 1px solid var(--line);
  border-radius: 6px;
}
.section-included .section-badge {
  color: var(--panel);
  background: var(--accent);
  border-color: var(--accent);
}
.drag-handle {
  cursor: grab;
  touch-action: none;
  user-select: none;
}
.drag-handle:active {
  cursor: grabbing;
}
summary {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  padding: 8px 0;
}
.section-settings > summary {
  color: var(--muted);
}
.section-included > summary {
  color: var(--text);
}
summary small {
  display: block;
  color: var(--muted);
  font-weight: normal;
  margin-block-start: 3px;
}
.chevron {
  margin-inline-start: auto;
  flex-shrink: 0;
}
details[open] > summary .chevron {
  transform: rotate(90deg);
}
.section-body {
  padding-block-end: 12px;
}
.section-body > label {
  display: grid;
  gap: 4px;
  margin-block: 12px;
}
.section-body > label:has(input[type="checkbox"]) {
  display: flex;
  align-items: start;
  gap: 6px;
}
.add-section {
  display: flex;
  align-items: flex-end;
  gap: 8px;
  margin-block-start: 12px;
}
.add-section > button {
  flex-shrink: 0;
  margin-block-end: 8px;
}
.add-section label {
  flex: 1;
  min-inline-size: 0;
  display: grid;
  gap: 4px;
  margin-block: 8px;
}
.field-hint {
  color: var(--muted);
  font-size: var(--text-size-small);
}
</style>
