import { computed, onBeforeUnmount, ref, toRaw, watch } from "vue";
import { request } from "./backend";
import { programSettings } from "./programSettings";
import type { ReportSettings, ReportSpecification } from "./reportTypes";

const editDelay = 450;

/** Buffer typing, then send a validated edit through the project's undo and save boundary. */
export function useReportSettings(context: {
  session: string;
  revision: () => number;
  active: () => boolean;
  externalBusy: () => boolean;
  setBusy: (busy: boolean) => void;
  refreshProject: () => Promise<void>;
}) {
  const specification = ref<ReportSpecification>();
  const defaults = ref<ReportSpecification>();
  const error = ref("");
  const warning = ref("");
  const replacing = ref(false);
  const loading = ref(false);
  const saving = ref(false);
  const current = computed(() => JSON.stringify(specification.value));
  const canReset = computed(() => !!defaults.value && current.value !== JSON.stringify(defaults.value));
  const accepted = ref<string>();
  const pending = computed(() => current.value !== accepted.value);
  let revision: number | undefined;
  let timer: ReturnType<typeof setTimeout> | undefined;
  let savingTask: Promise<boolean> | undefined;
  let disposed = false;

  async function read() {
    return request<ReportSettings>(
      "report.settings",
      { revision: context.revision(), estimate_defaults: programSettings.value?.estimate_defaults },
      context.session,
    );
  }

  async function load() {
    loading.value = true;
    context.setBusy(true);
    try {
      const result = await read();
      if (disposed) return;
      const value = result.specification ?? structuredClone(result.defaults);
      accepted.value = JSON.stringify(value);
      specification.value = value;
      defaults.value = result.defaults;
      warning.value = result.warning;
      replacing.value = false;
      revision = result.revision;
      error.value = "";
    } catch (reason) {
      error.value = String(reason);
    } finally {
      loading.value = false;
      if (!disposed) context.setBusy(false);
    }
  }

  async function savePending() {
    saving.value = true;
    context.setBusy(true);
    error.value = "";
    try {
      // Compare the accepted definition when another project operation changed the revision.
      if (revision !== context.revision()) {
        const latest = await read();
        if (
          JSON.stringify(latest.specification ?? latest.defaults) !== accepted.value ||
          latest.warning !== warning.value
        )
          throw new Error("The project report changed. Discard your pending edits to load the latest settings.");
        revision = latest.revision;
      }
      // Keep edits made while the request is running and submit them against its new revision.
      while (pending.value) {
        const snapshot = current.value!;
        const result: { specification: ReportSpecification; revision: number } = await request(
          "report.settings.apply",
          { revision, specification: JSON.parse(snapshot), replace_unreadable: replacing.value },
          context.session,
        );
        if (disposed) return false;
        revision = result.revision;
        warning.value = "";
        replacing.value = false;
        accepted.value = JSON.stringify(result.specification);
        if (current.value === snapshot) specification.value = result.specification;
        await context.refreshProject();
        if (revision !== context.revision()) break;
      }
      return !pending.value;
    } catch (reason) {
      error.value = String(reason);
      return false;
    } finally {
      saving.value = false;
      if (!disposed) context.setBusy(false);
    }
  }

  /** Flush pending edits before a project save, history action or document transition. */
  async function commit(): Promise<boolean> {
    clearTimeout(timer);
    if (savingTask) return savingTask;
    if (!pending.value) return true;
    if (loading.value || context.externalBusy()) return false;
    savingTask = savePending();
    try {
      return await savingTask;
    } finally {
      savingTask = undefined;
    }
  }

  function discard() {
    clearTimeout(timer);
    void load();
  }

  /** Restore the current defaults as one undoable settings edit. */
  async function reset() {
    if (!defaults.value || !canReset.value) return;
    specification.value = structuredClone(toRaw(defaults.value));
    await commit();
  }

  watch(current, () => {
    if (saving.value || loading.value) return;
    clearTimeout(timer);
    if (pending.value) timer = setTimeout(() => void commit(), editDelay);
    else error.value = "";
  });
  watch(
    [context.active, context.revision, () => programSettings.value?.estimate_defaults, context.externalBusy],
    ([active, nextRevision, nextDefaults, externalBusy], [wasActive, , previousDefaults]) => {
      if (!active || externalBusy || saving.value || loading.value) return;
      if (pending.value) {
        if (!error.value) void commit();
      } else if (!wasActive || nextRevision !== revision || nextDefaults !== previousDefaults) {
        void load();
      }
    },
    { immediate: true },
  );
  onBeforeUnmount(() => {
    disposed = true;
    clearTimeout(timer);
  });

  return {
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
  };
}
