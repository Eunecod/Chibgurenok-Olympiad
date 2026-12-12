<script setup>
import { computed, onMounted, reactive, ref } from "vue";
import { useRouter } from "vue-router";
import { ArrowLeft, LoaderCircle, Save } from "lucide-vue-next";

import { getReply, updateReply } from "@/api/admin.js";
import { errorMessage } from "@/api/client.js";
import QuestionCard from "@/components/quiz/QuestionCard.vue";
import ErrorAlert from "@/components/ui/ErrorAlert.vue";
import LoadingSpinner from "@/components/ui/LoadingSpinner.vue";
import { useToast } from "@/composables/useToast.js";

const props = defineProps({
  id: { type: String, required: true },
});

const router = useRouter();
const toast = useToast();

const questions = ref([]);
const answers = reactive({});
const points = reactive({});
const loading = ref(true);
const loadError = ref("");
const saving = ref(false);

const total = computed(() =>
  questions.value.reduce(
    (sum, question) => sum + (Number(points[question.id]) || 0),
    0,
  ),
);
const maxTotal = computed(() =>
  questions.value.reduce((sum, question) => sum + question.score, 0),
);

async function load() {
  loading.value = true;
  loadError.value = "";
  try {
    const { quiz, reply } = await getReply(props.id);
    questions.value = quiz;
    for (const question of quiz) {
      // Ответа может не быть (участник пропустил вопрос или сдал частично).
      const item = reply.find((entry) => entry.id === question.id);
      answers[question.id] =
        item?.answer ?? (question.type === "multiple" ? [] : null);
      points[question.id] = item?.point ?? 0;
    }
  } catch (e) {
    loadError.value = errorMessage(e);
  } finally {
    loading.value = false;
  }
}

function invalidPoints() {
  return questions.value.find((question) => {
    const value = points[question.id];
    return !Number.isInteger(value) || value < 0 || value > question.score;
  });
}

async function save() {
  const bad = invalidPoints();
  if (bad) {
    toast.error(
      `Баллы за вопрос ${questions.value.indexOf(bad) + 1} должны быть целым числом от 0 до ${bad.score}.`,
    );
    document
      .getElementById(`question-${bad.id}`)
      ?.scrollIntoView({ behavior: "smooth" });
    return;
  }

  saving.value = true;
  // Ответы возвращаются как есть - администратор меняет только баллы.
  const body = questions.value.map((question) => ({
    id: question.id,
    answer: answers[question.id],
    point: points[question.id],
  }));
  try {
    await updateReply(props.id, total.value, body);
    toast.success("Оценки сохранены.");
    router.push({ name: "admin-results" });
  } catch (e) {
    toast.error(errorMessage(e));
  } finally {
    saving.value = false;
  }
}

onMounted(load);
</script>

<template>
  <div class="page-narrow">
    <RouterLink
      :to="{ name: 'admin-results' }"
      class="btn btn-ghost btn-sm mb-4"
    >
      <ArrowLeft class="size-4" />
      К результатам
    </RouterLink>

    <h1 class="page-title">Проверка ответов</h1>

    <div class="mt-6">
      <LoadingSpinner v-if="loading" />
      <ErrorAlert
        v-else-if="loadError"
        :message="loadError"
        retry
        @retry="load"
      />

      <template v-else>
        <p class="alert alert-info">
          Итого: <strong>{{ total }}</strong> из {{ maxTotal }} баллов
        </p>

        <div class="mt-6 flex flex-col gap-6">
          <QuestionCard
            v-for="(question, index) in questions"
            :key="question.id"
            v-model:answer="answers[question.id]"
            v-model:point="points[question.id]"
            :question="question"
            :index="index"
            mode="review"
          />
        </div>

        <div class="mt-6 flex justify-end">
          <button
            type="button"
            class="btn btn-primary btn-lg"
            :disabled="saving"
            @click="save"
          >
            <LoaderCircle v-if="saving" class="size-4 animate-spin" />
            <Save v-else class="size-4" />
            Сохранить
          </button>
        </div>
      </template>
    </div>
  </div>
</template>
