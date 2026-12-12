<script setup>
defineProps({
  title: { type: String, required: true },
  text: { type: String, default: "" },
});
</script>

<template>
  <div
    class="flex flex-col items-center gap-2 rounded-2xl border border-dashed border-slate-300 bg-white px-6 py-12 text-center"
  >
    <div class="text-slate-400"><slot name="icon" /></div>
    <p class="font-semibold text-slate-800">{{ title }}</p>
    <p v-if="text" class="max-w-md text-sm text-slate-500">{{ text }}</p>
    <slot />
  </div>
</template>
