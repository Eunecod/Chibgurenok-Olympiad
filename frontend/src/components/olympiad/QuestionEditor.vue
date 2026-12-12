<script setup>
import { onBeforeUnmount } from "vue";
import { Plus, Trash2, X } from "lucide-vue-next";

import FilePicker from "@/components/ui/FilePicker.vue";
import { useToast } from "@/composables/useToast.js";
import {
  IMAGE_ACCEPT,
  IMAGE_EXTENSIONS,
  checkUpload,
  withUniqueName,
} from "@/utils/files.js";
import { newOption, newQuestion } from "@/utils/olympiadDraft.js";
import { QUESTION_TYPES } from "@/utils/quiz.js";

defineProps({
  index: { type: Number, required: true },
});
const question = defineModel({ type: Object, required: true });
defineEmits(["remove"]);

const toast = useToast();

function changeType(type) {
  const fresh = newQuestion();
  question.value.type = type;
  question.value.options =
    type === "single" || type === "multiple" ? [newOption(), newOption()] : [];
  question.value.correct = type === "multiple" ? [] : null;
  question.value.accepted = fresh.accepted;
}

function removeOption(key) {
  question.value.options = question.value.options.filter(
    (option) => option.key !== key,
  );
  if (question.value.type === "single" && question.value.correct === key)
    question.value.correct = null;
  if (question.value.type === "multiple")
    question.value.correct = question.value.correct.filter(
      (item) => item !== key,
    );
}

function pickImage(file) {
  const problem = checkUpload(file, IMAGE_EXTENSIONS);
  if (problem) return toast.error(problem);

  releaseImage();
  const renamed = withUniqueName(file);
  question.value.image = {
    file: renamed,
    name: renamed.name,
    preview: URL.createObjectURL(renamed),
  };
}

function releaseImage() {
  if (question.value.image?.preview)
    URL.revokeObjectURL(question.value.image.preview);
}

function removeImage() {
  releaseImage();
  question.value.image = null;
}

onBeforeUnmount(releaseImage);
</script>

<template>
  <section class="card flex flex-col gap-4">
    <header class="flex items-center justify-between gap-3">
      <h3 class="section-title">Вопрос {{ index + 1 }}</h3>
      <button
        type="button"
        class="btn btn-ghost btn-sm text-red-600 hover:bg-red-50"
        aria-label="Удалить вопрос"
        @click="$emit('remove')"
      >
        <Trash2 class="size-4" />
        Удалить
      </button>
    </header>

    <div class="grid gap-4 sm:grid-cols-[1fr_8rem]">
      <div>
        <label :for="`type-${question.key}`" class="label">Тип вопроса</label>
        <select
          :id="`type-${question.key}`"
          :value="question.type"
          class="input"
          @change="changeType($event.target.value)"
        >
          <option value="" disabled>Выберите тип</option>
          <option
            v-for="type in QUESTION_TYPES"
            :key="type.value"
            :value="type.value"
          >
            {{ type.label }}
          </option>
        </select>
      </div>
      <div>
        <label :for="`score-${question.key}`" class="label">Баллы</label>
        <input
          :id="`score-${question.key}`"
          v-model.number="question.score"
          type="number"
          min="0"
          max="100"
          step="1"
          class="input"
        />
      </div>
    </div>

    <div>
      <label :for="`issue-${question.key}`" class="label">Текст вопроса</label>
      <textarea
        :id="`issue-${question.key}`"
        v-model="question.issue"
        rows="3"
        maxlength="5000"
        class="input"
      />
    </div>

    <div class="flex flex-col gap-3">
      <div class="flex flex-wrap items-center gap-3">
        <FilePicker
          label="Добавить изображение"
          :accept="IMAGE_ACCEPT"
          @pick="pickImage"
        />
        <button
          v-if="question.image"
          type="button"
          class="btn btn-ghost btn-sm"
          @click="removeImage"
        >
          <X class="size-4" />
          Убрать
        </button>
      </div>
      <img
        v-if="question.image"
        :src="question.image.preview"
        alt="Изображение к вопросу"
        class="max-h-64 rounded-lg object-contain"
      />
    </div>

    <fieldset
      v-if="question.type === 'single' || question.type === 'multiple'"
      class="flex flex-col gap-2"
    >
      <legend class="label">
        Варианты ответа
        <span class="font-normal text-slate-500"
          >— отметьте
          {{
            question.type === "single" ? "правильный" : "все правильные"
          }}</span
        >
      </legend>

      <div
        v-for="(option, optionIndex) in question.options"
        :key="option.key"
        class="flex items-center gap-3"
      >
        <input
          v-if="question.type === 'single'"
          v-model="question.correct"
          type="radio"
          class="radio"
          :name="`correct-${question.key}`"
          :value="option.key"
          :aria-label="`Вариант ${optionIndex + 1} правильный`"
        />
        <input
          v-else
          v-model="question.correct"
          type="checkbox"
          class="check"
          :value="option.key"
          :aria-label="`Вариант ${optionIndex + 1} правильный`"
        />
        <input
          v-model="option.text"
          type="text"
          class="input"
          maxlength="1000"
          :placeholder="`Вариант ${optionIndex + 1}`"
        />
        <button
          type="button"
          class="btn btn-ghost btn-sm"
          :disabled="question.options.length <= 2"
          :aria-label="`Удалить вариант ${optionIndex + 1}`"
          @click="removeOption(option.key)"
        >
          <X class="size-4" />
        </button>
      </div>

      <button
        type="button"
        class="btn btn-secondary btn-sm self-start"
        @click="question.options.push(newOption())"
      >
        <Plus class="size-4" />
        Добавить вариант
      </button>
    </fieldset>

    <fieldset v-else-if="question.type === 'text'" class="flex flex-col gap-2">
      <legend class="label">Допустимые ответы</legend>
      <p class="hint mt-0!">
        Ответ участника засчитывается, если совпадает с одним из вариантов (с
        учётом регистра).
      </p>

      <div
        v-for="(_, answerIndex) in question.accepted"
        :key="answerIndex"
        class="flex items-center gap-3"
      >
        <input
          v-model="question.accepted[answerIndex]"
          type="text"
          class="input"
          maxlength="500"
          :placeholder="`Ответ ${answerIndex + 1}`"
        />
        <button
          type="button"
          class="btn btn-ghost btn-sm"
          :disabled="question.accepted.length <= 1"
          :aria-label="`Удалить ответ ${answerIndex + 1}`"
          @click="question.accepted.splice(answerIndex, 1)"
        >
          <X class="size-4" />
        </button>
      </div>

      <button
        type="button"
        class="btn btn-secondary btn-sm self-start"
        @click="question.accepted.push('')"
      >
        <Plus class="size-4" />
        Добавить ответ
      </button>
    </fieldset>

    <p v-else-if="question.type === 'detailed'" class="alert alert-info">
      Развёрнутый ответ проверяется вручную: баллы выставляются в разделе
      «Результаты олимпиад».
    </p>
  </section>
</template>
