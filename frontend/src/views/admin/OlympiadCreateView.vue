<script setup>
import { computed, onBeforeUnmount, onMounted, reactive, ref } from "vue";
import { useRouter } from "vue-router";
import { FileText, LoaderCircle, Plus, X } from "lucide-vue-next";

import { createDiscipline, createOlympiad, uploadFiles } from "@/api/admin.js";
import { errorMessage } from "@/api/client.js";
import { getDisciplines } from "@/api/catalog.js";
import QuestionEditor from "@/components/olympiad/QuestionEditor.vue";
import BaseModal from "@/components/ui/BaseModal.vue";
import FilePicker from "@/components/ui/FilePicker.vue";
import FormField from "@/components/ui/FormField.vue";
import { useRequest } from "@/composables/useRequest.js";
import { useToast } from "@/composables/useToast.js";
import { todayIso } from "@/utils/dates.js";
import {
  DOCUMENT_ACCEPT,
  DOCUMENT_EXTENSIONS,
  IMAGE_ACCEPT,
  IMAGE_EXTENSIONS,
  checkUpload,
  withUniqueName,
} from "@/utils/files.js";
import {
  buildOlympiadPayload,
  newOlympiad,
  newQuestion,
  totalScore,
  validateDraft,
} from "@/utils/olympiadDraft.js";

const router = useRouter();
const toast = useToast();

const olympiad = reactive(newOlympiad());
const questions = ref([]);
const disciplines = useRequest(getDisciplines, []);

const publishing = ref(false);
const problems = ref([]);
// Файлы, которые уже загружены: при повторной публикации после ошибки их не отправляем снова.
const uploaded = new Set();

const disciplineModal = ref(false);
const newDiscipline = reactive({ subject: "", level: "" });
const disciplineSaving = ref(false);

const total = computed(() => totalScore(questions.value));

onMounted(disciplines.run);

function releaseImage() {
  if (olympiad.image?.preview) URL.revokeObjectURL(olympiad.image.preview);
}
onBeforeUnmount(releaseImage);

function pickImage(file) {
  const problem = checkUpload(file, IMAGE_EXTENSIONS);
  if (problem) return toast.error(problem);
  releaseImage();
  const renamed = withUniqueName(file);
  olympiad.image = {
    file: renamed,
    name: renamed.name,
    preview: URL.createObjectURL(renamed),
  };
}

function removeImage() {
  releaseImage();
  olympiad.image = null;
}

function pickDocument(file) {
  const problem = checkUpload(file, DOCUMENT_EXTENSIONS);
  if (problem) return toast.error(problem);
  const renamed = withUniqueName(file);
  olympiad.document = { file: renamed, name: renamed.name, title: file.name };
}

function addQuestion() {
  questions.value.push(newQuestion());
}

async function saveDiscipline() {
  if (!newDiscipline.subject.trim() || !newDiscipline.level.trim()) {
    toast.error("Укажите предмет и категорию.");
    return;
  }
  disciplineSaving.value = true;
  try {
    disciplines.data.value = await createDiscipline(
      newDiscipline.subject.trim(),
      newDiscipline.level.trim(),
    );
    toast.success("Дисциплина добавлена.");
    newDiscipline.subject = "";
    newDiscipline.level = "";
    disciplineModal.value = false;
  } catch (e) {
    toast.error(errorMessage(e));
  } finally {
    disciplineSaving.value = false;
  }
}

async function publish() {
  problems.value = validateDraft(olympiad, questions.value);
  if (problems.value.length) {
    document
      .getElementById("problems")
      ?.scrollIntoView({ behavior: "smooth", block: "center" });
    return;
  }

  publishing.value = true;
  try {
    const files = [
      olympiad.image,
      olympiad.document,
      ...questions.value.map((question) => question.image),
    ]
      .filter((item) => item?.file && !uploaded.has(item.name))
      .map((item) => item.file);

    if (files.length) {
      await uploadFiles(files);
      files.forEach((file) => uploaded.add(file.name));
    }

    await createOlympiad(buildOlympiadPayload(olympiad, questions.value));
    toast.success("Олимпиада создана.");
    router.push({ name: "olympiads" });
  } catch (e) {
    toast.error(
      errorMessage(e, {
        409: "Файл с таким именем уже существует. Выберите файл заново.",
      }),
    );
  } finally {
    publishing.value = false;
  }
}
</script>

<template>
  <div class="page-narrow">
    <h1 class="page-title">Создание олимпиады</h1>

    <section class="card mt-6 flex flex-col gap-5">
      <h2 class="section-title">Основное</h2>

      <FormField v-slot="{ id }" label="Название">
        <input
          :id="id"
          v-model="olympiad.title"
          type="text"
          class="input"
          maxlength="200"
        />
      </FormField>

      <FormField v-slot="{ id }" label="Описание">
        <textarea
          :id="id"
          v-model="olympiad.describe"
          rows="4"
          class="input"
          maxlength="5000"
        />
      </FormField>

      <div class="grid gap-4 sm:grid-cols-2">
        <FormField v-slot="{ id }" label="Дата проведения">
          <input
            :id="id"
            v-model="olympiad.accessDate"
            type="date"
            class="input"
            :min="todayIso()"
          />
        </FormField>
        <FormField
          v-slot="{ id }"
          label="Время на тест, минут"
          hint="От 1 до 1440."
        >
          <input
            :id="id"
            v-model.number="olympiad.passageTime"
            type="number"
            min="1"
            max="1440"
            step="1"
            class="input"
          />
        </FormField>
      </div>

      <div>
        <FormField v-slot="{ id }" label="Дисциплина">
          <select :id="id" v-model="olympiad.discipline" class="input">
            <option :value="null" disabled>Выберите дисциплину</option>
            <option
              v-for="item in disciplines.data.value"
              :key="item.id"
              :value="item.id"
            >
              «{{ item.subject }}» на базе {{ item.level }} кл.
            </option>
          </select>
        </FormField>
        <button
          type="button"
          class="btn btn-ghost btn-sm mt-2"
          @click="disciplineModal = true"
        >
          <Plus class="size-4" />
          Новая дисциплина
        </button>
      </div>

      <div class="flex flex-col gap-3">
        <span class="label mb-0!">Обложка</span>
        <div class="flex flex-wrap items-center gap-3">
          <FilePicker
            label="Выбрать изображение"
            :accept="IMAGE_ACCEPT"
            @pick="pickImage"
          />
          <button
            v-if="olympiad.image"
            type="button"
            class="btn btn-ghost btn-sm"
            @click="removeImage"
          >
            <X class="size-4" />Убрать
          </button>
        </div>
        <img
          v-if="olympiad.image"
          :src="olympiad.image.preview"
          alt="Обложка олимпиады"
          class="max-h-56 rounded-lg object-cover"
        />
      </div>

      <div class="flex flex-col gap-3">
        <span class="label mb-0!">Положение (документ)</span>
        <div class="flex flex-wrap items-center gap-3">
          <FilePicker
            label="Выбрать документ"
            :accept="DOCUMENT_ACCEPT"
            @pick="pickDocument"
          />
          <span
            v-if="olympiad.document"
            class="flex items-center gap-2 text-sm text-slate-600"
          >
            <FileText class="size-4" />{{ olympiad.document.title }}
            <button
              type="button"
              class="btn btn-ghost btn-sm"
              aria-label="Убрать документ"
              @click="olympiad.document = null"
            >
              <X class="size-4" />
            </button>
          </span>
        </div>
      </div>
    </section>

    <div
      class="sticky top-16 z-20 mt-6 flex items-center justify-between gap-3 rounded-xl border border-slate-200 bg-white/95 px-4 py-3 backdrop-blur"
    >
      <span class="text-sm text-slate-600"
        >Вопросов: <strong>{{ questions.length }}</strong></span
      >
      <span
        class="text-sm"
        :class="total === 100 ? 'text-emerald-700' : 'text-amber-700'"
        >Сумма баллов: <strong>{{ total }}</strong> / 100</span
      >
    </div>

    <div class="mt-6 flex flex-col gap-6">
      <QuestionEditor
        v-for="(question, index) in questions"
        :key="question.key"
        v-model="questions[index]"
        :index="index"
        @remove="questions.splice(index, 1)"
      />
    </div>

    <div class="mt-6 flex flex-wrap gap-3">
      <button type="button" class="btn btn-secondary" @click="addQuestion">
        <Plus class="size-4" />Добавить вопрос
      </button>
    </div>

    <p
      v-if="questions.length && total !== 100"
      class="alert alert-warning mt-6"
    >
      Сумма баллов равна {{ total }}, а в таблицах результатов максимум указан
      как 100. Рекомендуется распределить ровно 100 баллов.
    </p>

    <ul
      v-if="problems.length"
      id="problems"
      class="alert alert-error mt-6 flex-col gap-1"
      role="alert"
    >
      <li v-for="problem in problems" :key="problem">{{ problem }}</li>
    </ul>

    <div class="mt-6 flex justify-end">
      <button
        type="button"
        class="btn btn-primary btn-lg"
        :disabled="publishing"
        @click="publish"
      >
        <LoaderCircle v-if="publishing" class="size-4 animate-spin" />
        Опубликовать олимпиаду
      </button>
    </div>

    <BaseModal v-model="disciplineModal" title="Новая дисциплина">
      <div class="flex flex-col gap-4">
        <FormField v-slot="{ id }" label="Предмет">
          <input
            :id="id"
            v-model="newDiscipline.subject"
            type="text"
            class="input"
            maxlength="200"
          />
        </FormField>
        <FormField
          v-slot="{ id }"
          label="Категория (класс)"
          hint="Число или диапазон, например 5 или 5-7."
        >
          <input
            :id="id"
            v-model="newDiscipline.level"
            type="text"
            class="input"
            maxlength="20"
          />
        </FormField>
      </div>
      <template #footer>
        <button
          type="button"
          class="btn btn-secondary"
          @click="disciplineModal = false"
        >
          Отмена
        </button>
        <button
          type="button"
          class="btn btn-primary"
          :disabled="disciplineSaving"
          @click="saveDiscipline"
        >
          Создать
        </button>
      </template>
    </BaseModal>
  </div>
</template>
