<script setup lang="ts">
import { ref, watch } from "vue";
import type { PDFDocumentProxy, RenderTask } from "pdfjs-dist";

const props = defineProps<{ pdf: PDFDocumentProxy; number: number; scale: number }>();
const emit = defineEmits<{ link: [destination: string | unknown[]]; error: [message: string] }>();
const surface = ref<HTMLDivElement>();
const links = ref<{ destination: string | unknown[]; left: number; top: number; width: number; height: number }[]>([]);

watch(
  () => [props.pdf, props.number, props.scale, surface.value] as const,
  async ([pdf, number, scale, host], _, onCleanup) => {
    if (!host) return;
    let active = true;
    let task: RenderTask | undefined;
    onCleanup(() => {
      active = false;
      task?.cancel();
    });
    links.value = [];
    try {
      const page = await pdf.getPage(number);
      if (!active) return;
      const viewport = page.getViewport({ scale });
      const density = Math.min(window.devicePixelRatio || 1, 2);
      const canvas = document.createElement("canvas");
      canvas.width = Math.ceil(viewport.width * density);
      canvas.height = Math.ceil(viewport.height * density);
      canvas.setAttribute("role", "img");
      canvas.setAttribute("aria-label", `Page ${number}`);
      task = page.render({ canvas, viewport, transform: [density, 0, 0, density, 0, 0] });
      await task.promise;
      if (!active) return;
      host.replaceChildren(canvas);
      const annotations: { dest?: string | unknown[]; rect: number[] }[] = await page.getAnnotations({
        intent: "display",
      });
      if (!active) return;
      links.value = annotations.flatMap(({ dest, rect }) => {
        if (!dest) return [];
        const [x1, y1] = viewport.convertToViewportPoint(rect[0], rect[1]);
        const [x2, y2] = viewport.convertToViewportPoint(rect[2], rect[3]);
        return [
          {
            destination: dest,
            left: Math.min(x1, x2),
            top: Math.min(y1, y2),
            width: Math.abs(x2 - x1),
            height: Math.abs(y2 - y1),
          },
        ];
      });
    } catch (reason) {
      if (active) emit("error", String(reason));
    }
  },
  { flush: "post" },
);
</script>

<template>
  <div ref="surface" class="page-image" />
  <a
    v-for="(link, index) in links"
    :key="index"
    class="page-link"
    href="#"
    aria-label="Go to linked report location"
    :style="{ left: `${link.left}px`, top: `${link.top}px`, width: `${link.width}px`, height: `${link.height}px` }"
    @click.prevent="emit('link', link.destination)"
  />
</template>

<style scoped>
.page-image,
.page-image :deep(canvas) {
  width: 100%;
  height: 100%;
  display: block;
}
.page-link {
  position: absolute;
}
</style>
