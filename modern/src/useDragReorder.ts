/** Reorder keyed rows with a pointer or the focused handle, including inside native WebViews. */
import { nextTick, onBeforeUnmount, ref, type Ref } from "vue";

export function useDragReorder<T>(values: Ref<T[]>, key: (value: T) => string, locked = () => false) {
  const marker = ref<{ key: string; after: boolean }>();
  let drag:
    | {
        identity: string;
        handle: HTMLElement;
        list: HTMLElement;
        scroll: HTMLElement | null;
        pointer: number;
        startX: number;
        startY: number;
        x: number;
        y: number;
      }
    | undefined;
  let frame = 0;

  function move(identity: string, target: number, handle: HTMLElement) {
    const source = values.value.findIndex((value) => key(value) === identity);
    if (locked() || source < 0 || target < 0 || target >= values.value.length || source === target) return;
    const next = [...values.value];
    const [item] = next.splice(source, 1);
    next.splice(target, 0, item!);
    values.value = next;
    // Moving a keyed DOM node can blur it even though Vue reuses the element.
    void nextTick(() => {
      if (document.activeElement === document.body) handle.focus({ preventScroll: false });
    });
  }

  function keyboard(event: KeyboardEvent, identity: string, direction: number) {
    const source = values.value.findIndex((value) => key(value) === identity);
    if (source >= 0) move(identity, source + direction, event.currentTarget as HTMLElement);
  }

  function cancel(event?: PointerEvent) {
    if (event && event.pointerId !== drag?.pointer) return;
    const previous = drag;
    drag = undefined;
    marker.value = undefined;
    cancelAnimationFrame(frame);
    frame = 0;
    if (previous?.handle.hasPointerCapture(previous.pointer)) previous.handle.releasePointerCapture(previous.pointer);
  }

  function start(event: PointerEvent, identity: string) {
    if (locked() || event.button !== 0 || !event.isPrimary) return;
    const handle = event.currentTarget as HTMLElement;
    const list = handle.closest<HTMLElement>("[data-reorder-list]");
    if (!list) return;
    cancel();
    event.preventDefault();
    handle.focus({ preventScroll: true });
    handle.setPointerCapture(event.pointerId);
    const { clientX: x, clientY: y } = event;
    drag = {
      identity,
      handle,
      list,
      scroll: list.closest(".report-scroll"),
      pointer: event.pointerId,
      startX: x,
      startY: y,
      x,
      y,
    };
  }

  function updateTarget() {
    if (!drag) return;
    // Hit-test through pointer capture and only accept direct rows of this list.
    let row = document.elementFromPoint(drag.x, drag.y) as HTMLElement | null;
    while (row && row.parentElement !== drag.list) row = row.parentElement;
    const identity = row?.dataset.reorderKey;
    if (!row || !identity || !values.value.some((value) => key(value) === identity)) {
      marker.value = undefined;
      return;
    }
    const bounds = row.getBoundingClientRect();
    const after = drag.y >= bounds.top + bounds.height / 2;
    if (marker.value?.key !== identity || marker.value.after !== after) marker.value = { key: identity, after };
  }

  function track() {
    if (!drag || locked()) return cancel();
    if (drag.scroll) {
      const { top, bottom, left, right } = drag.scroll.getBoundingClientRect();
      if (drag.x >= left && drag.x <= right && drag.y >= top && drag.y <= bottom) {
        const edge = 28;
        if (drag.y < top + edge) drag.scroll.scrollTop -= 12;
        else if (drag.y > bottom - edge) drag.scroll.scrollTop += 12;
      }
    }
    updateTarget();
    frame = requestAnimationFrame(track);
  }

  function pointerMove(event: PointerEvent) {
    if (!drag || event.pointerId !== drag.pointer) return;
    drag.x = event.clientX;
    drag.y = event.clientY;
    if (!frame && Math.hypot(drag.x - drag.startX, drag.y - drag.startY) >= 4) track();
  }

  function drop(event: PointerEvent) {
    if (!drag || event.pointerId !== drag.pointer) return;
    if (frame) {
      drag.x = event.clientX;
      drag.y = event.clientY;
      updateTarget();
      const source = values.value.findIndex((value) => key(value) === drag?.identity);
      const target = values.value.findIndex((value) => key(value) === marker.value?.key);
      if (source >= 0 && target >= 0) {
        const insertion = target + (marker.value?.after ? 1 : 0) - (source < target ? 1 : 0);
        move(drag.identity, insertion, drag.handle);
      }
    }
    cancel();
  }

  function indicator(identity: string) {
    return marker.value?.key === identity ? (marker.value.after ? "drop-after" : "drop-before") : "";
  }

  onBeforeUnmount(() => cancel());
  return { start, pointerMove, drop, cancel, keyboard, indicator };
}
