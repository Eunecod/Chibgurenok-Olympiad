<script setup>
import { computed } from "vue";
import { Clock } from "lucide-vue-next";

import { formatDuration } from "@/utils/dates.js";

const props = defineProps({
  seconds: { type: Number, required: true },
});

// Подсветка нарастает по мере приближения конца времени.
const tone = computed(() => {
  if (props.seconds <= 60) return "text-red-600";
  if (props.seconds <= 300) return "text-amber-600";
  return "text-brand-800";
});
</script>

<template>
  <div
    class="flex items-center gap-2 font-mono text-lg font-semibold tabular-nums"
    :class="tone"
    role="timer"
    aria-label="Оставшееся время"
  >
    <Clock class="size-5" />
    {{ formatDuration(seconds) }}
  </div>
</template>
