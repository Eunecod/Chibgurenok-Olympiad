<script setup>
import { LoaderCircle } from "lucide-vue-next";

defineProps({
  label: { type: String, default: "Загрузка…" },
});
</script>

<template>
  <div
    class="flex items-center justify-center gap-2 py-12 text-slate-500"
    role="status"
  >
    <LoaderCircle class="size-5 animate-spin" />
    <span class="text-sm">{{ label }}</span>
  </div>
</template>
