<script setup lang="ts">
import { computed, nextTick, ref, shallowRef, watch } from "vue";
import { getDocument, GlobalWorkerOptions } from "pdfjs-dist/legacy/build/pdf.mjs";
import type { PDFDocumentLoadingTask, PDFDocumentProxy } from "pdfjs-dist";
import workerUrl from "pdfjs-dist/legacy/build/pdf.worker.min.mjs?url";
import type { ReportPdfPreview } from "../reportTypes";
import ReportPage from "./ReportPage.vue";

GlobalWorkerOptions.workerSrc = workerUrl;
const props = defineProps<{ report: ReportPdfPreview }>();
const pdf = shallowRef<PDFDocumentProxy>();
const pages = ref<{ width: number; height: number }[]>([]);
const viewport = ref<HTMLDivElement>();
const size = ref({ width: 0, height: 0 });
const visible = shallowRef(new Set<number>());
const sized = computed(() => size.value.width > 0 && size.value.height > 0);
const zoom = ref("page");
const destination = ref("");
const error = ref("");
const loading = ref(true);

watch(
  () => props.report,
  async (report, _, onCleanup) => {
    let active = true;
    loading.value = true;
    error.value = "";
    pdf.value = undefined;
    pages.value = [];
    visible.value = new Set();
    viewport.value?.scrollTo(0, 0);
    let task: PDFDocumentLoadingTask | undefined;
    onCleanup(() => {
      active = false;
      void task?.destroy().catch(() => {});
    });
    try {
      const decoded = atob(report.pdf);
      const data = new Uint8Array(decoded.length);
      for (let index = 0; index < decoded.length; index++) data[index] = decoded.charCodeAt(index);
      task = getDocument({ data, useWasm: false, isOffscreenCanvasSupported: false });
      const loaded = await task.promise;
      const dimensions = [];
      // Load page boxes in batches so mixed orientations reserve the right scroll space.
      // Rasterization is left to the pages currently near the viewport.
      for (let start = 1; start <= loaded.numPages && active; start += 16) {
        const count = Math.min(16, loaded.numPages - start + 1);
        dimensions.push(
          ...(await Promise.all(
            Array.from({ length: count }, async (_, index) => {
              const page = await loaded.getPage(start + index);
              const { width, height } = page.getViewport({ scale: 1 });
              return { width, height };
            }),
          )),
        );
      }
      if (!active) return;
      pdf.value = loaded;
      pages.value = dimensions;
    } catch (reason) {
      if (active) error.value = String(reason);
    } finally {
      if (active) loading.value = false;
    }
  },
  { immediate: true },
);

watch(viewport, (root, _, onCleanup) => {
  if (!root) return;
  const observer = new ResizeObserver(() => {
    size.value = { width: Math.max(0, root.clientWidth - 24), height: Math.max(0, root.clientHeight - 24) };
  });
  observer.observe(root);
  onCleanup(() => observer.disconnect());
});

watch(
  [viewport, pages, sized],
  ([root, , ready], _, onCleanup) => {
    if (!root || !ready) return;
    const observer = new IntersectionObserver(
      (entries) => {
        const next = new Set(visible.value);
        for (const entry of entries) {
          const number = Number((entry.target as HTMLElement).dataset.page);
          if (entry.isIntersecting) next.add(number);
          else next.delete(number);
        }
        visible.value = next;
      },
      { root, rootMargin: "240px" },
    );
    root.querySelectorAll("[data-page]").forEach((element) => observer.observe(element));
    onCleanup(() => observer.disconnect());
  },
  { flush: "post" },
);

// Fit width uses one scale across the document so portrait and landscape retain
// their physical proportions. Fit page also constrains the tallest sheet.
const scale = computed(() => {
  const widest = Math.max(1, ...pages.value.map((page) => page.width));
  const tallest = Math.max(1, ...pages.value.map((page) => page.height));
  const fitWidth = size.value.width / widest;
  return zoom.value === "width"
    ? fitWidth
    : zoom.value === "page"
      ? Math.min(fitWidth, size.value.height / tallest)
      : Number(zoom.value);
});

async function jump(id: string | unknown[]) {
  const loaded = pdf.value;
  if (!loaded || !id) return;
  error.value = "";
  try {
    const target = typeof id === "string" ? await loaded.getDestination(id) : id;
    if (!target) throw new Error("This section has no printable destination.");
    const page =
      (typeof target[0] === "number"
        ? target[0]
        : await loaded.getPageIndex(target[0] as Parameters<PDFDocumentProxy["getPageIndex"]>[0])) + 1;
    if (pdf.value !== loaded) return;
    const element = viewport.value?.querySelector<HTMLElement>(`[data-page="${page}"]`);
    if (!element || !viewport.value) return;
    const source = await loaded.getPage(page);
    if (pdf.value !== loaded || !viewport.value) return;
    const view = source.getViewport({ scale: scale.value });
    const y = typeof target[3] === "number" ? view.convertToViewportPoint(0, target[3])[1] : 0;
    const root = viewport.value;
    root.scrollTo({
      left: 0,
      top: root.scrollTop + element.getBoundingClientRect().top - root.getBoundingClientRect().top + y - 12,
    });
  } catch (reason) {
    if (pdf.value === loaded) error.value = String(reason);
  }
}

async function chooseSection() {
  const id = destination.value;
  await jump(id);
  await nextTick();
  if (destination.value === id) destination.value = "";
}

watch(zoom, async () => {
  const root = viewport.value;
  if (!root) return;
  const top = root.getBoundingClientRect().top;
  const current = Array.from(root.querySelectorAll<HTMLElement>("[data-page]")).find(
    (page) => page.getBoundingClientRect().bottom > top,
  );
  await nextTick();
  if (current?.isConnected) root.scrollTop += current.getBoundingClientRect().top - top - 12;
});
</script>

<template>
  <p v-if="loading" class="page-feedback" role="status">Loading pages…</p>
  <p v-if="error" class="error page-feedback" role="alert">{{ error }}</p>
  <details v-if="report.warnings.length" class="page-feedback">
    <summary>PDF renderer warnings</summary>
    <p>{{ report.warnings.join("\n") }}</p>
  </details>
  <div v-if="pdf" class="page-toolbar">
    <label
      >Jump to section
      <select v-model="destination" @change="chooseSection">
        <option value="">Choose section</option>
        <option v-for="item in report.destinations" :key="item.id" :value="item.id">{{ item.title }}</option>
      </select>
    </label>
    <label
      >Zoom
      <select v-model="zoom">
        <option value="width">Fit width</option>
        <option value="page">Fit page</option>
        <option value="1.5">150%</option>
        <option value="2">200%</option>
      </select>
    </label>
  </div>
  <div v-if="pdf" ref="viewport" class="report-pages" role="region" tabindex="0" aria-label="Report pages">
    <div v-if="sized" class="page-stack">
      <div
        v-for="(page, index) in pages"
        :key="index"
        :data-page="index + 1"
        class="paper"
        :style="{ width: `${page.width * scale}px`, height: `${page.height * scale}px` }"
      >
        <ReportPage
          v-if="scale > 0 && visible.has(index + 1)"
          :pdf="pdf"
          :number="index + 1"
          :scale="scale"
          @link="jump"
          @error="error = $event"
        />
      </div>
    </div>
  </div>
</template>

<style scoped>
.page-toolbar {
  display: flex;
  flex-wrap: wrap;
  gap: 8px 16px;
  padding: 8px 12px;
  border-block-end: 1px solid var(--line);
}
.page-toolbar label {
  display: flex;
  align-items: center;
  gap: 8px;
}
.page-toolbar select {
  width: auto;
  max-width: min(42vw, 240px);
}
.page-feedback {
  padding: 8px 12px;
}
.report-pages {
  flex: 1;
  min-height: 0;
  overflow: auto;
  scrollbar-gutter: stable;
  background: var(--well);
}
.page-stack {
  display: grid;
  justify-items: center;
  width: max-content;
  min-width: 100%;
  gap: 16px;
  padding: 12px;
  box-sizing: border-box;
}
.paper {
  position: relative;
  background: white;
  outline: 1px solid var(--line);
}
</style>
