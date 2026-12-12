import { defineStore } from "pinia";

let nextId = 1;

export const useToastsStore = defineStore("toasts", {
  state: () => ({ items: [] }),
  actions: {
    push(message, type = "info", duration = 5000) {
      const id = nextId++;
      this.items.push({ id, message, type });
      setTimeout(() => this.dismiss(id), duration);
    },
    dismiss(id) {
      this.items = this.items.filter((toast) => toast.id !== id);
    },
  },
});
