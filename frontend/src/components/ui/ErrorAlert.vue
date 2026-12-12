<script setup>
import { CircleAlert, RefreshCw } from "lucide-vue-next";

defineProps({
  message: { type: String, required: true },
  retry: { type: Boolean, default: false },
});
defineEmits(["retry"]);
</script>

<template>
  <div class="alert alert-error" role="alert">
    <CircleAlert class="mt-0.5 size-4 shrink-0" />
    <div class="flex-1">{{ message }}</div>
    <button
      v-if="retry"
      type="button"
      class="btn btn-secondary btn-sm"
      @click="$emit('retry')"
    >
      <RefreshCw class="size-3.5" />
      Повторить
    </button>
  </div>
</template>
