<script setup>
import { computed } from "vue";

import { uploadUrl } from "@/utils/files.js";

const props = defineProps({
  question: { type: Object, required: true },
  index: { type: Number, required: true },
  /** 'answer' - участник отвечает, 'review' - администратор проверяет (ответ только для чтения). */
  mode: { type: String, default: "answer" },
});

/** single: число или null, multiple: массив, text/detailed: строка. */
const answer = defineModel("answer", {
  type: [Number, String, Array],
  default: null,
});
/** Баллы, выставленные администратором (режим review). */
const point = defineModel("point", { type: Number, default: 0 });

const readonly = computed(() => props.mode === "review");
const groupName = computed(() => `question-${props.question.id}`);

const hasOptions = computed(() =>
  ["single", "multiple"].includes(props.question.type),
);
const isEmpty = computed(() => {
  const value = answer.value;
  if (Array.isArray(value)) return value.length === 0;
  return value === null || value === undefined || String(value).trim() === "";
});
</script>

<template>
  <section
    :id="`question-${question.id}`"
    class="card flex flex-col gap-4"
    :aria-labelledby="`${groupName}-title`"
  >
    <header class="flex items-center justify-between gap-3">
      <h2 :id="`${groupName}-title`" class="font-semibold text-brand-900">
        Вопрос {{ index + 1 }}
      </h2>
      <span class="badge badge-brand">{{ question.score }} б.</span>
    </header>

    <img
      v-if="question.image"
      :src="uploadUrl(question.image)"
      alt=""
      loading="lazy"
      class="max-h-96 w-full rounded-lg object-contain"
    />

    <p class="whitespace-pre-line text-slate-800">{{ question.issue }}</p>

    <fieldset v-if="hasOptions" class="flex flex-col gap-2">
      <legend class="sr-only">Варианты ответа</legend>

      <template v-if="question.type === 'single'">
        <label
          v-for="option in question.options"
          :key="option.id"
          class="choice"
        >
          <input
            v-model="answer"
            type="radio"
            class="radio mt-0.5"
            :name="groupName"
            :value="option.id"
            :disabled="readonly"
          />
          <span>{{ option.text }}</span>
        </label>
      </template>

      <template v-else>
        <label
          v-for="option in question.options"
          :key="option.id"
          class="choice"
        >
          <input
            v-model="answer"
            type="checkbox"
            class="check mt-0.5"
            :value="option.id"
            :disabled="readonly"
          />
          <span>{{ option.text }}</span>
        </label>
      </template>
    </fieldset>

    <template v-else-if="readonly">
      <p v-if="isEmpty" class="text-sm text-slate-400">Ответ не дан</p>
      <p
        v-else
        class="whitespace-pre-line rounded-lg bg-slate-50 px-4 py-3 text-sm"
      >
        {{ answer }}
      </p>
    </template>

    <input
      v-else-if="question.type === 'text'"
      v-model="answer"
      type="text"
      class="input"
      placeholder="Ваш ответ"
      maxlength="500"
      :aria-label="`Ответ на вопрос ${index + 1}`"
    />
    <textarea
      v-else
      v-model="answer"
      rows="6"
      class="input"
      placeholder="Развёрнутый ответ"
      maxlength="5000"
      :aria-label="`Ответ на вопрос ${index + 1}`"
    />

    <div
      v-if="readonly"
      class="flex items-center justify-between gap-3 border-t border-slate-100 pt-4"
    >
      <label
        :for="`${groupName}-point`"
        class="text-sm font-medium text-slate-700"
        >Баллы за ответ</label
      >
      <div class="flex items-center gap-2">
        <input
          :id="`${groupName}-point`"
          v-model.number="point"
          type="number"
          min="0"
          :max="question.score"
          step="1"
          class="input w-24 text-right"
        />
        <span class="text-sm text-slate-500">из {{ question.score }}</span>
      </div>
    </div>
  </section>
</template>
