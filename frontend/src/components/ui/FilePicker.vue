<script setup>
import { Upload } from "lucide-vue-next";

defineProps({
  label: { type: String, default: "Выбрать файл" },
  accept: { type: String, default: "" },
  filename: { type: String, default: "" },
});
const emit = defineEmits(["pick"]);

function onChange(event) {
  const [file] = event.target.files;
  if (file) emit("pick", file);
  // Сбрасываем значение, чтобы тот же файл можно было выбрать повторно.
  event.target.value = "";
}
</script>

<template>
  <label
    class="btn btn-secondary has-focus-visible:outline-2 has-focus-visible:outline-offset-2 has-focus-visible:outline-brand-500"
  >
    <Upload class="size-4" />
    <span>{{ label }}</span>
    <input type="file" class="sr-only" :accept="accept" @change="onChange" />
    <span v-if="filename" class="max-w-40 truncate text-xs text-slate-500">{{
      filename
    }}</span>
  </label>
</template>
