<script setup>
import {
  computed,
  onBeforeUnmount,
  onMounted,
  reactive,
  ref,
  watch,
} from "vue";
import { onBeforeRouteLeave, useRouter } from "vue-router";
import { LoaderCircle, Send } from "lucide-vue-next";

import { errorMessage } from "@/api/client.js";
import { getQuiz, submitQuiz } from "@/api/quiz.js";
import QuestionCard from "@/components/quiz/QuestionCard.vue";
import QuizNavigator from "@/components/quiz/QuizNavigator.vue";
import QuizTimer from "@/components/quiz/QuizTimer.vue";
import ConfirmDialog from "@/components/ui/ConfirmDialog.vue";
import ErrorAlert from "@/components/ui/ErrorAlert.vue";
import LoadingSpinner from "@/components/ui/LoadingSpinner.vue";
import { useCountdown } from "@/composables/useCountdown.js";
import { useToast } from "@/composables/useToast.js";
import { useDraftsStore } from "@/stores/drafts.js";
import { emptyAnswer, isAnswered, normalizeAnswer } from "@/utils/quiz.js";

const props = defineProps({
  id: { type: String, required: true },
});

const router = useRouter();
const toast = useToast();
const drafts = useDraftsStore();

const questions = ref([]);
const answers = reactive({});
const loading = ref(true);
const loadError = ref("");

const confirmOpen = ref(false);
const submitting = ref(false);
const timeUp = ref(false);
const submitError = ref("");
let submitted = false;

const { remaining, start } = useCountdown(() => {
  timeUp.value = true;
  submit();
});

const navigatorItems = computed(() =>
  questions.value.map((question) => ({
    id: question.id,
    answered: isAnswered(question.type, answers[question.id]),
  })),
);
const answeredCount = computed(
  () => navigatorItems.value.filter((item) => item.answered).length,
);
const unansweredCount = computed(
  () => questions.value.length - answeredCount.value,
);

const LOAD_ERRORS = {
  403: "Эта олимпиада вам недоступна: вы не записаны на неё или она проходит в другой день.",
  404: "Тест не найден.",
};

async function load() {
  loading.value = true;
  loadError.value = "";
  try {
    const quiz = await getQuiz(props.id);
    questions.value = quiz.questions;

    // Черновик подходит, только если ответ совпадает по форме с типом вопроса.
    const draft = drafts.get(props.id);
    for (const question of quiz.questions) {
      answers[question.id] =
        question.id in draft
          ? normalizeAnswer(question.type, draft[question.id])
          : emptyAnswer(question.type);
    }

    start(quiz.remaining);
  } catch (e) {
    if (e.response?.status === 409) {
      toast.info("Вы уже прошли эту олимпиаду.");
      router.replace({ name: "profile" });
      return;
    }
    loadError.value = errorMessage(e, LOAD_ERRORS);
  } finally {
    loading.value = false;
  }
}

// Ответы сохраняются при каждом изменении: страница может закрыться в любой момент.
watch(
  answers,
  () => {
    if (!submitted) drafts.save(props.id, answers);
  },
  { deep: true },
);

async function submit() {
  if (submitted || submitting.value) return;
  submitting.value = true;
  submitError.value = "";

  const replyBody = questions.value.map((question) => ({
    id: question.id,
    answer: answers[question.id],
  }));
  try {
    await submitQuiz(props.id, replyBody);
    submitted = true;
    drafts.remove(props.id);
    toast.success("Ответы отправлены.");
    router.push({ name: "profile" });
  } catch (e) {
    if (e.response?.status === 409) {
      submitted = true;
      drafts.remove(props.id);
      toast.info("Ответы уже были отправлены.");
      router.push({ name: "profile" });
      return;
    }
    submitError.value = errorMessage(e);
  } finally {
    submitting.value = false;
  }
}

// Таймер на сервере продолжает идти, поэтому случайный уход со страницы подтверждаем.
function warnBeforeUnload(event) {
  if (!submitted) event.preventDefault();
}
onMounted(() => {
  load();
  window.addEventListener("beforeunload", warnBeforeUnload);
});
onBeforeUnmount(() =>
  window.removeEventListener("beforeunload", warnBeforeUnload),
);

onBeforeRouteLeave(() => {
  if (submitted || loadError.value || loading.value) return true;
  return window.confirm(
    "Тест не завершён, время продолжает идти. Покинуть страницу?",
  );
});
</script>

<template>
  <div>
    <div v-if="loading" class="page"><LoadingSpinner /></div>

    <div
      v-else-if="loadError"
      class="page-narrow flex flex-col items-start gap-4"
    >
      <ErrorAlert :message="loadError" />
      <RouterLink to="/profile" class="btn btn-secondary">В профиль</RouterLink>
    </div>

    <template v-else>
      <div
        class="sticky top-16 z-30 border-b border-slate-200 bg-white/95 backdrop-blur"
      >
        <div
          class="mx-auto flex max-w-6xl items-center justify-between gap-4 px-4 py-3 sm:px-6"
        >
          <QuizTimer :seconds="remaining" />
          <span class="hidden text-sm text-slate-600 sm:block"
            >Отвечено: {{ answeredCount }} из {{ questions.length }}</span
          >
          <button
            type="button"
            class="btn btn-primary"
            :disabled="submitting"
            @click="confirmOpen = true"
          >
            <Send class="size-4" />
            Завершить
          </button>
        </div>
      </div>

      <div class="page grid items-start gap-6 lg:grid-cols-[1fr_16rem]">
        <div class="flex flex-col gap-6">
          <QuestionCard
            v-for="(question, index) in questions"
            :key="question.id"
            v-model:answer="answers[question.id]"
            :question="question"
            :index="index"
          />
        </div>

        <aside class="card order-first lg:sticky lg:top-40 lg:order-last">
          <h2 class="section-title mb-3">Вопросы</h2>
          <QuizNavigator :items="navigatorItems" />
          <p class="mt-3 text-sm text-slate-500 sm:hidden">
            Отвечено: {{ answeredCount }} из {{ questions.length }}
          </p>
        </aside>
      </div>

      <ConfirmDialog
        v-model="confirmOpen"
        title="Завершить тестирование?"
        confirm-text="Завершить"
        @confirm="submit"
      >
        <p v-if="unansweredCount > 0" class="alert alert-warning mb-3">
          Вы не ответили на вопросов: {{ unansweredCount }}.
        </p>
        <p>Ответы будут записаны без возможности исправления.</p>
      </ConfirmDialog>

      <div
        v-if="timeUp"
        class="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/60 p-4"
        role="alertdialog"
        aria-modal="true"
        aria-labelledby="time-up-title"
      >
        <div class="card w-full max-w-md text-center">
          <h2 id="time-up-title" class="section-title">Время вышло</h2>
          <template v-if="submitError">
            <p class="alert alert-error mt-4 text-left" role="alert">
              {{ submitError }}
            </p>
            <button
              type="button"
              class="btn btn-primary btn-block mt-4"
              :disabled="submitting"
              @click="submit"
            >
              Отправить ещё раз
            </button>
          </template>
          <p
            v-else
            class="mt-4 flex items-center justify-center gap-2 text-slate-600"
          >
            <LoaderCircle class="size-4 animate-spin" />
            Отправляем ваши ответы…
          </p>
        </div>
      </div>

      <p v-if="submitError && !timeUp" class="sr-only" role="alert">
        {{ submitError }}
      </p>
    </template>
  </div>
</template>
