<script setup>
defineProps({
  /** [{ id, answered }] */
  items: { type: Array, required: true },
});

function scrollTo(id) {
  document
    .getElementById(`question-${id}`)
    ?.scrollIntoView({ behavior: "smooth", block: "start" });
}
</script>

<template>
  <nav aria-label="Навигация по вопросам">
    <ul class="grid grid-cols-6 gap-2 sm:grid-cols-8 lg:grid-cols-5">
      <li v-for="(item, index) in items" :key="item.id">
        <button
          type="button"
          class="flex size-9 w-full items-center justify-center rounded-lg border text-sm font-medium transition-colors"
          :class="
            item.answered
              ? 'border-brand-600 bg-brand-600 text-white'
              : 'border-slate-300 bg-white text-slate-700 hover:bg-slate-100'
          "
          :aria-label="`Вопрос ${index + 1}${item.answered ? ', есть ответ' : ', без ответа'}`"
          @click="scrollTo(item.id)"
        >
          {{ index + 1 }}
        </button>
      </li>
    </ul>
  </nav>
</template>
