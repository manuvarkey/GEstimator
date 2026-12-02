<script setup lang="ts">
/** Present button help through one overlay shared by all workspaces and dialogs. */
import { nextTick, onBeforeUnmount, onMounted, ref } from "vue";

const tooltipId = "workspace-button-tooltip";
const panel = ref<HTMLElement>();
const content = ref<{ heading: string; detail: string }>();
const placement = ref<{ left: number; top: number }>();
let anchor: HTMLButtonElement | undefined;
let showTimer: ReturnType<typeof setTimeout> | undefined;
let hideTimer: ReturnType<typeof setTimeout> | undefined;
let observer: MutationObserver | undefined;
let pointerInPanel = false;

function describe(button: HTMLButtonElement, add: boolean) {
  const ids = new Set(button.getAttribute("aria-describedby")?.split(/\s+/).filter(Boolean));
  if (add) ids.add(tooltipId);
  else ids.delete(tooltipId);
  if (ids.size) button.setAttribute("aria-describedby", [...ids].join(" "));
  else button.removeAttribute("aria-describedby");
}

function close() {
  clearTimeout(showTimer);
  clearTimeout(hideTimer);
  observer?.disconnect();
  if (anchor && content.value?.detail) describe(anchor, false);
  anchor = undefined;
  content.value = undefined;
  placement.value = undefined;
  pointerInPanel = false;
}

function position() {
  if (!anchor || !panel.value) return;
  const button = anchor.getBoundingClientRect();
  if (button.bottom <= 0 || button.top >= window.innerHeight || button.right <= 0 || button.left >= window.innerWidth)
    return close();
  const box = panel.value.getBoundingClientRect();
  const margin = 8;
  const gap = 5;
  const below = button.bottom + gap;
  placement.value = {
    left: Math.max(margin, Math.min(button.left, window.innerWidth - box.width - margin)),
    top: below + box.height + margin <= window.innerHeight ? below : Math.max(margin, button.top - box.height - gap),
  };
}

async function show(button: HTMLButtonElement) {
  if (anchor !== button || !button.isConnected) return close();
  const detail = button.dataset.tooltip?.trim();
  if (!detail) return close();
  const heading = (button.getAttribute("aria-label") || button.textContent || "").replace(/\s+/g, " ").trim();
  content.value = { heading: heading || detail, detail: heading && detail !== heading ? detail : "" };
  if (content.value.detail) describe(button, true);
  // A workspace can unmount the anchor while its help is visible.
  observer = new MutationObserver(() => {
    if (!button.isConnected || !button.getClientRects().length) close();
  });
  observer.observe(document.body, { childList: true, subtree: true });
  await nextTick();
  position();
}

function enter(target: EventTarget | null, delay: number) {
  if (!(target instanceof Element)) return;
  const button = target.closest<HTMLButtonElement>("button[data-tooltip]");
  if (!button) return;
  clearTimeout(hideTimer);
  if (button === anchor) return;
  close();
  anchor = button;
  showTimer = setTimeout(() => void show(button), delay);
}

function overPanel(event: PointerEvent) {
  const box = panel.value?.getBoundingClientRect();
  return (
    !!box &&
    event.clientX >= box.left &&
    event.clientX <= box.right &&
    event.clientY >= box.top &&
    event.clientY <= box.bottom
  );
}

function followPointer(event: PointerEvent) {
  if (overPanel(event)) {
    pointerInPanel = true;
    clearTimeout(hideTimer);
  } else if (pointerInPanel) {
    pointerInPanel = false;
    if (!anchor?.matches(":hover, :focus-visible")) hideTimer = setTimeout(close, 100);
  }
}

function pointerOver(event: PointerEvent) {
  if (event.pointerType === "touch") return;
  if (overPanel(event)) followPointer(event);
  else enter(event.target, 300);
}

function pointerOut(event: PointerEvent) {
  const from = event.target;
  const to = event.relatedTarget;
  if (!(from instanceof Node) || !anchor?.contains(from)) return;
  if (to instanceof Node && anchor.contains(to)) return;
  if (anchor && anchor === document.activeElement && anchor.matches(":focus-visible")) return;
  clearTimeout(showTimer);
  hideTimer = setTimeout(close, 100);
}

function focusIn(event: FocusEvent) {
  if (event.target instanceof HTMLElement && event.target.matches(":focus-visible")) enter(event.target, 0);
}

function focusOut(event: FocusEvent) {
  if (anchor && event.target === anchor && !anchor.matches(":hover")) close();
}

function escape(event: KeyboardEvent) {
  if (event.key === "Escape") close();
}

onMounted(() => {
  document.addEventListener("pointerover", pointerOver, true);
  document.addEventListener("pointerout", pointerOut, true);
  document.addEventListener("pointermove", followPointer, true);
  document.addEventListener("pointerdown", close, true);
  document.addEventListener("click", close, true);
  document.addEventListener("focusin", focusIn, true);
  document.addEventListener("focusout", focusOut, true);
  document.addEventListener("keydown", escape, true);
  window.addEventListener("resize", position);
  window.addEventListener("scroll", position, true);
});
onBeforeUnmount(() => {
  document.removeEventListener("pointerover", pointerOver, true);
  document.removeEventListener("pointerout", pointerOut, true);
  document.removeEventListener("pointermove", followPointer, true);
  document.removeEventListener("pointerdown", close, true);
  document.removeEventListener("click", close, true);
  document.removeEventListener("focusin", focusIn, true);
  document.removeEventListener("focusout", focusOut, true);
  document.removeEventListener("keydown", escape, true);
  window.removeEventListener("resize", position);
  window.removeEventListener("scroll", position, true);
  close();
});
</script>

<template>
  <Teleport to="body">
    <div
      v-if="content"
      :id="tooltipId"
      ref="panel"
      role="tooltip"
      class="button-tooltip"
      :style="placement ? { left: placement.left + 'px', top: placement.top + 'px' } : { visibility: 'hidden' }"
    >
      <strong :aria-hidden="content.detail ? 'true' : undefined">{{ content.heading }}</strong>
      <span v-if="content.detail">{{ content.detail }}</span>
    </div>
  </Teleport>
</template>
