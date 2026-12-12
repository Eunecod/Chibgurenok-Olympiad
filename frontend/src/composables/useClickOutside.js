import { onBeforeUnmount, onMounted } from "vue";

/** Вызывает handler при клике вне элемента или нажатии Escape. */
export function useClickOutside(elementRef, handler) {
  const onPointer = (event) => {
    if (elementRef.value && !elementRef.value.contains(event.target)) handler();
  };
  const onKey = (event) => {
    if (event.key === "Escape") handler();
  };

  onMounted(() => {
    document.addEventListener("pointerdown", onPointer);
    document.addEventListener("keydown", onKey);
  });
  onBeforeUnmount(() => {
    document.removeEventListener("pointerdown", onPointer);
    document.removeEventListener("keydown", onKey);
  });
}
