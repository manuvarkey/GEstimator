/** Pointer insertion markers shared by report sections and selected columns. */
import { ref, type Ref } from "vue";
export function useDragReorder<T>(values: Ref<T[]>, key: (value: T) => string, locked = () => false) {
  const dragging = ref<string>();
  const marker = ref<{ key: string; after: boolean }>();
  function end() {
    dragging.value = undefined;
    marker.value = undefined;
  }
  function start(event: DragEvent, identity: string) {
    if (locked()) return;
    dragging.value = identity;
    event.dataTransfer?.setData("text/plain", identity);
    if (event.dataTransfer) event.dataTransfer.effectAllowed = "move";
  }
  function over(event: DragEvent, identity: string) {
    if (locked() || !dragging.value || !values.value.some((value) => key(value) === identity)) return;
    event.preventDefault();
    const bounds = (event.currentTarget as HTMLElement).getBoundingClientRect();
    marker.value = { key: identity, after: event.clientY >= bounds.top + bounds.height / 2 };
    if (event.dataTransfer) event.dataTransfer.dropEffect = "move";
  }
  function drop(event: DragEvent) {
    event.preventDefault();
    const source = values.value.findIndex((value) => key(value) === dragging.value);
    const target = values.value.findIndex((value) => key(value) === marker.value?.key);
    if (!locked() && source >= 0 && target >= 0) {
      const next = [...values.value];
      const [item] = next.splice(source, 1);
      const insertion = target + (marker.value?.after ? 1 : 0) - (source < target ? 1 : 0);
      next.splice(insertion, 0, item!);
      values.value = next;
    }
    end();
  }
  function indicator(identity: string) {
    return marker.value?.key === identity ? (marker.value.after ? "drop-after" : "drop-before") : "";
  }
  return { start, over, drop, end, indicator };
}
