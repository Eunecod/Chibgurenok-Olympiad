<script setup>
import { computed, onMounted, ref, watch } from "vue";
import {
  Copy,
  Download,
  FileSpreadsheet,
  LoaderCircle,
  UserPlus,
} from "lucide-vue-next";

import { signup, signupCsv } from "@/api/auth.js";
import { getCsvTemplate, getDisciplines } from "@/api/catalog.js";
import { errorMessage } from "@/api/client.js";
import BaseModal from "@/components/ui/BaseModal.vue";
import ErrorAlert from "@/components/ui/ErrorAlert.vue";
import FilePicker from "@/components/ui/FilePicker.vue";
import FormField from "@/components/ui/FormField.vue";
import LoadingSpinner from "@/components/ui/LoadingSpinner.vue";
import { useRequest } from "@/composables/useRequest.js";
import { useToast } from "@/composables/useToast.js";
import { CONSENT_SECTIONS } from "@/content/consent.js";
import { downloadCsv, readCsvFile } from "@/utils/csv.js";
import { gradeFitsLevel } from "@/utils/grades.js";

const MAX_ROWS = 500;
const CSV_FIELDS = ["Школа", "Класс", "ФИО"];

const toast = useToast();
const disciplines = useRequest(getDisciplines, []);

const mode = ref("single"); // 'single' | 'csv'
const school = ref("");
const grade = ref("");
const fullname = ref("");

const csvFile = ref(null);
const csvRows = ref([]);
const csvError = ref("");

const selected = ref([]);
const consent = ref(false);
const consentOpen = ref(false);

const submitting = ref(false);
const submitError = ref("");
const submitted = ref(false);
const credentials = ref([]);

onMounted(disciplines.run);

/** Классы участников, по которым проверяется совместимость дисциплин. */
const grades = computed(() =>
  mode.value === "single"
    ? [grade.value]
    : csvRows.value.map((row) => row["Класс"]),
);

/** Для каждой дисциплины - почему её нельзя выбрать (или пустая строка). */
function incompatibility(discipline) {
  const filled = grades.value.filter(
    (item) => String(item ?? "").trim() !== "",
  );
  if (filled.length === 0) return "";
  const misfit = filled.filter(
    (item) => !gradeFitsLevel(item, discipline.level),
  );
  if (misfit.length === 0) return "";
  return mode.value === "single"
    ? "Не подходит под указанный класс"
    : `Не подходит для ${misfit.length} уч. из файла`;
}

// Выбранные дисциплины, ставшие несовместимыми после смены класса или файла, снимаются.
watch(grades, () => {
  selected.value = selected.value.filter((id) => {
    const discipline = disciplines.data.value.find((item) => item.id === id);
    return discipline && !incompatibility(discipline);
  });
});

function switchMode(next) {
  mode.value = next;
  selected.value = [];
  submitError.value = "";
}

async function pickCsv(file) {
  csvFile.value = file;
  csvRows.value = [];
  csvError.value = "";

  try {
    const { rows, fields } = await readCsvFile(file);
    const missing = CSV_FIELDS.filter((field) => !fields.includes(field));
    if (missing.length)
      throw new Error(`В файле нет столбцов: ${missing.join(", ")}.`);
    if (rows.length === 0) throw new Error("В файле нет данных.");
    if (rows.length > MAX_ROWS)
      throw new Error(`В файле слишком много строк (максимум ${MAX_ROWS}).`);

    const bad = rows.findIndex((row) =>
      CSV_FIELDS.some((field) => !row[field]),
    );
    if (bad !== -1)
      throw new Error(`Строка ${bad + 2}: заполните школу, класс и ФИО.`);

    csvRows.value = rows;
  } catch (e) {
    csvError.value = e.message || "Не удалось прочитать файл.";
  }
}

async function downloadTemplate() {
  try {
    const blob = await getCsvTemplate();
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "Шаблон.csv";
    link.click();
    URL.revokeObjectURL(url);
  } catch {
    toast.error("Не удалось скачать шаблон.");
  }
}

const problems = computed(() => {
  const list = [];
  if (mode.value === "single") {
    if (!school.value.trim() || !grade.value.trim() || !fullname.value.trim())
      list.push("Заполните все поля анкеты.");
  } else if (csvRows.value.length === 0) {
    list.push("Загрузите корректный CSV-файл.");
  }
  if (selected.value.length === 0)
    list.push("Выберите хотя бы одну дисциплину.");
  if (!consent.value)
    list.push("Необходимо согласие на обработку персональных данных.");
  return list;
});

const showProblems = ref(false);

async function submit() {
  showProblems.value = true;
  if (problems.value.length) return;

  submitting.value = true;
  submitError.value = "";
  const subscribers = selected.value.map((id) => ({ id }));

  try {
    credentials.value =
      mode.value === "single"
        ? await signup({
            school: school.value.trim(),
            level: grade.value.trim(),
            fullname: fullname.value.trim(),
            subscribers,
          })
        : await signupCsv({
            rows: csvRows.value.map((row) => ({
              Школа: row["Школа"],
              Класс: row["Класс"],
              ФИО: row["ФИО"],
            })),
            subscribers,
          });
    submitted.value = true;
  } catch (e) {
    submitError.value = errorMessage(e, {
      422: "Проверьте поля анкеты: возможно, какое-то из значений слишком длинное.",
    });
  } finally {
    submitting.value = false;
  }
}

function downloadCredentials() {
  downloadCsv("Пользователи", credentials.value, [
    { key: "ФИО", title: "ФИО" },
    { key: "Логин", title: "Логин" },
    { key: "Пароль", title: "Пароль" },
  ]);
}

async function copyCredentials(item) {
  try {
    await navigator.clipboard.writeText(
      `Логин: ${item["Логин"]}\nПароль: ${item["Пароль"]}`,
    );
    toast.success("Скопировано.");
  } catch {
    toast.warning("Не удалось скопировать. Выделите данные вручную.");
  }
}
</script>

<template>
  <div class="page-narrow">
    <!-- Результат регистрации: пароль показывается один раз -->
    <section v-if="submitted" class="card">
      <h1 class="page-title">Заявка подана</h1>
      <p class="alert alert-warning mt-4">
        Сохраните логин и пароль сейчас: пароль показывается только один раз и
        не может быть восстановлен.
      </p>

      <div class="table-wrap mt-4">
        <table class="table">
          <thead>
            <tr>
              <th>ФИО</th>
              <th>Логин</th>
              <th>Пароль</th>
              <th v-if="credentials.length === 1">
                <span class="sr-only">Копировать</span>
              </th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in credentials" :key="item['Логин']">
              <td>{{ item["ФИО"] }}</td>
              <td class="font-mono text-xs">{{ item["Логин"] }}</td>
              <td class="font-mono text-xs">{{ item["Пароль"] }}</td>
              <td v-if="credentials.length === 1">
                <button
                  type="button"
                  class="btn btn-ghost btn-sm"
                  @click="copyCredentials(item)"
                >
                  <Copy class="size-4" />Копировать
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div class="mt-6 flex flex-wrap gap-3">
        <button
          type="button"
          class="btn btn-primary"
          @click="downloadCredentials"
        >
          <Download class="size-4" />Скачать CSV
        </button>
        <RouterLink to="/login" class="btn btn-secondary"
          >Перейти ко входу</RouterLink
        >
      </div>
    </section>

    <section v-else class="card">
      <h1 class="page-title">Регистрация</h1>
      <p class="page-subtitle">
        Подайте заявку на участие: после регистрации вы получите логин и пароль.
      </p>

      <div
        class="mt-6 grid grid-cols-2 gap-1 rounded-xl bg-slate-100 p-1"
        role="tablist"
        aria-label="Способ регистрации"
      >
        <button
          type="button"
          role="tab"
          :aria-selected="mode === 'single'"
          class="flex items-center justify-center gap-2 rounded-lg px-3 py-2 text-sm font-medium transition-colors"
          :class="
            mode === 'single'
              ? 'bg-white text-brand-800 shadow-sm'
              : 'text-slate-600 hover:text-slate-900'
          "
          @click="switchMode('single')"
        >
          <UserPlus class="size-4" />Один участник
        </button>
        <button
          type="button"
          role="tab"
          :aria-selected="mode === 'csv'"
          class="flex items-center justify-center gap-2 rounded-lg px-3 py-2 text-sm font-medium transition-colors"
          :class="
            mode === 'csv'
              ? 'bg-white text-brand-800 shadow-sm'
              : 'text-slate-600 hover:text-slate-900'
          "
          @click="switchMode('csv')"
        >
          <FileSpreadsheet class="size-4" />Список из файла
        </button>
      </div>

      <form
        class="mt-6 flex flex-col gap-5"
        novalidate
        @submit.prevent="submit"
      >
        <template v-if="mode === 'single'">
          <FormField v-slot="{ id }" label="Школа">
            <input
              :id="id"
              v-model="school"
              type="text"
              class="input"
              maxlength="200"
              autocomplete="organization"
            />
          </FormField>
          <FormField v-slot="{ id }" label="Класс" hint="Например: 5">
            <input
              :id="id"
              v-model="grade"
              type="text"
              inputmode="numeric"
              class="input"
              maxlength="10"
            />
          </FormField>
          <FormField v-slot="{ id }" label="ФИО участника">
            <input
              :id="id"
              v-model="fullname"
              type="text"
              class="input"
              maxlength="200"
              autocomplete="name"
            />
          </FormField>
        </template>

        <template v-else>
          <div class="alert alert-info flex-col">
            <p>
              Файл CSV со столбцами <strong>Школа</strong>,
              <strong>Класс</strong>, <strong>ФИО</strong> (до
              {{ MAX_ROWS }} строк).
            </p>
            <button
              type="button"
              class="btn btn-secondary btn-sm"
              @click="downloadTemplate"
            >
              <Download class="size-4" />Скачать шаблон
            </button>
          </div>
          <div>
            <FilePicker
              label="Выбрать CSV-файл"
              accept=".csv,text/csv"
              :filename="csvFile?.name ?? ''"
              @pick="pickCsv"
            />
            <p v-if="csvError" class="field-error" role="alert">
              {{ csvError }}
            </p>
            <p v-else-if="csvRows.length" class="hint">
              Найдено участников: {{ csvRows.length }}.
            </p>
          </div>
        </template>

        <fieldset>
          <legend class="label">Дисциплины</legend>
          <LoadingSpinner v-if="disciplines.loading.value" />
          <ErrorAlert
            v-else-if="disciplines.error.value"
            :message="disciplines.error.value"
            retry
            @retry="disciplines.run"
          />
          <p
            v-else-if="disciplines.data.value.length === 0"
            class="text-sm text-slate-500"
          >
            Дисциплины пока не добавлены.
          </p>

          <div v-else class="flex flex-col gap-2">
            <label
              v-for="discipline in disciplines.data.value"
              :key="discipline.id"
              class="choice"
              :class="{ 'opacity-60': incompatibility(discipline) }"
            >
              <input
                v-model="selected"
                type="checkbox"
                class="check mt-0.5"
                :value="discipline.id"
                :disabled="Boolean(incompatibility(discipline))"
              />
              <span>
                «{{ discipline.subject }}» на базе {{ discipline.level }} кл.
                <span
                  v-if="incompatibility(discipline)"
                  class="block text-xs text-amber-700"
                  >{{ incompatibility(discipline) }}</span
                >
              </span>
            </label>
          </div>
        </fieldset>

        <div>
          <label class="flex items-start gap-3 text-sm">
            <input v-model="consent" type="checkbox" class="check mt-0.5" />
            <span>
              Я даю
              <button
                type="button"
                class="font-medium text-brand-700 underline"
                @click="consentOpen = true"
              >
                согласие на обработку персональных данных</button
              >.
            </span>
          </label>
        </div>

        <ul
          v-if="showProblems && problems.length"
          class="alert alert-error flex-col gap-1"
          role="alert"
        >
          <li v-for="problem in problems" :key="problem">{{ problem }}</li>
        </ul>
        <p v-if="submitError" class="alert alert-error" role="alert">
          {{ submitError }}
        </p>

        <button
          type="submit"
          class="btn btn-primary btn-lg btn-block"
          :disabled="submitting"
        >
          <LoaderCircle v-if="submitting" class="size-4 animate-spin" />
          Подать заявку
        </button>
      </form>
    </section>

    <BaseModal
      v-model="consentOpen"
      title="Согласие на обработку персональных данных"
    >
      <section
        v-for="section in CONSENT_SECTIONS"
        :key="section.title"
        class="mb-4"
      >
        <h3 class="font-semibold text-slate-900">{{ section.title }}</h3>
        <ul class="mt-1 list-disc pl-5">
          <li v-for="item in section.items" :key="item">{{ item }}</li>
        </ul>
      </section>
      <template #footer>
        <button
          type="button"
          class="btn btn-secondary"
          @click="consentOpen = false"
        >
          Закрыть
        </button>
        <button
          type="button"
          class="btn btn-primary"
          @click="
            consent = true;
            consentOpen = false;
          "
        >
          Принимаю
        </button>
      </template>
    </BaseModal>
  </div>
</template>
