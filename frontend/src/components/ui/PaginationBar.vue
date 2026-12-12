<script setup>
import { ChevronLeft, ChevronRight } from "lucide-vue-next";

defineProps({
  totalPages: { type: Number, required: true },
});
const page = defineModel({ type: Number, default: 1 });
</script>

<template>
  <nav
    v-if="totalPages > 1"
    class="flex items-center justify-between gap-3"
    aria-label="Страницы"
  >
    <span class="text-sm text-slate-600"
      >Страница {{ page }} из {{ totalPages }}</span
    >
    <div class="flex gap-2">
      <button
        type="button"
        class="btn btn-secondary btn-sm"
        :disabled="page <= 1"
        aria-label="Предыдущая страница"
        @click="page--"
      >
        <ChevronLeft class="size-4" />
      </button>
      <button
        type="button"
        class="btn btn-secondary btn-sm"
        :disabled="page >= totalPages"
        aria-label="Следующая страница"
        @click="page++"
      >
        <ChevronRight class="size-4" />
      </button>
    </div>
  </nav>
</template>
