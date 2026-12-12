<script setup>
import { CircleAlert, CircleCheck, Info, TriangleAlert } from "lucide-vue-next";

import { useToastsStore } from "@/stores/toasts.js";

const store = useToastsStore();

const VARIANTS = {
  success: { icon: CircleCheck, class: "alert-success" },
  error: { icon: CircleAlert, class: "alert-error" },
  warning: { icon: TriangleAlert, class: "alert-warning" },
  info: { icon: Info, class: "alert-info" },
};
</script>

<template>
  <div
    class="pointer-events-none fixed inset-x-0 top-20 z-50 flex flex-col items-center gap-2 px-4"
    aria-live="polite"
  >
    <TransitionGroup name="toast">
      <button
        v-for="toast in store.items"
        :key="toast.id"
        type="button"
        class="alert pointer-events-auto w-full max-w-md cursor-pointer text-left shadow-lg"
        :class="VARIANTS[toast.type].class"
        @click="store.dismiss(toast.id)"
      >
        <component
          :is="VARIANTS[toast.type].icon"
          class="mt-0.5 size-4 shrink-0"
        />
        <span>{{ toast.message }}</span>
      </button>
    </TransitionGroup>
  </div>
</template>
