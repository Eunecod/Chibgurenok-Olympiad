import { useToastsStore } from "@/stores/toasts.js";

export function useToast() {
  const store = useToastsStore();
  return {
    success: (message) => store.push(message, "success"),
    error: (message) => store.push(message, "error", 7000),
    info: (message) => store.push(message, "info"),
    warning: (message) => store.push(message, "warning", 7000),
  };
}
