<script setup>
import { computed, onMounted } from "vue";
import { GraduationCap, ShieldCheck } from "lucide-vue-next";

import { getProfile } from "@/api/catalog.js";
import OlympiadCard from "@/components/olympiad/OlympiadCard.vue";
import EmptyState from "@/components/ui/EmptyState.vue";
import ErrorAlert from "@/components/ui/ErrorAlert.vue";
import LoadingSpinner from "@/components/ui/LoadingSpinner.vue";
import { useRequest } from "@/composables/useRequest.js";
import { useSessionStore } from "@/stores/session.js";

const session = useSessionStore();
const {
  data: profile,
  loading,
  error,
  run,
} = useRequest(getProfile, { fullname: "", olympiads: [] });

onMounted(run);

// Доступные сейчас олимпиады показываем первыми, затем ближайшие по дате.
const olympiads = computed(() =>
  [...profile.value.olympiads].sort(
    (a, b) => b.active - a.active || a.access_date - b.access_date,
  ),
);

const ADMIN_LINKS = [
  { to: "/admin/olympiad", label: "Создать олимпиаду" },
  { to: "/admin/result", label: "Результаты олимпиад" },
  { to: "/admin/signup/administrator", label: "Добавить администратора" },
];
</script>

<template>
  <div class="page">
    <h1 class="page-title">Профиль</h1>
    <p v-if="profile.fullname" class="page-subtitle">
      Здравствуйте, {{ profile.fullname }}!
    </p>

    <div class="mt-8">
      <LoadingSpinner v-if="loading" />
      <ErrorAlert v-else-if="error" :message="error" retry @retry="run" />

      <section v-else-if="session.administrator" class="card">
        <div class="flex items-center gap-3">
          <span
            class="flex size-10 items-center justify-center rounded-xl bg-brand-100 text-brand-700"
            ><ShieldCheck class="size-5"
          /></span>
          <h2 class="section-title">Панель администратора</h2>
        </div>
        <div class="mt-4 flex flex-wrap gap-3">
          <RouterLink
            v-for="link in ADMIN_LINKS"
            :key="link.to"
            :to="link.to"
            class="btn btn-secondary"
            >{{ link.label }}</RouterLink
          >
        </div>
      </section>

      <EmptyState
        v-else-if="olympiads.length === 0"
        title="Вы пока не записаны на олимпиады"
        text="Олимпиады, выбранные при регистрации, появятся здесь."
      >
        <template #icon><GraduationCap class="size-10" /></template>
        <RouterLink to="/olympiad" class="btn btn-secondary mt-2"
          >Смотреть олимпиады</RouterLink
        >
      </EmptyState>

      <div v-else class="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
        <OlympiadCard
          v-for="olympiad in olympiads"
          :key="olympiad.quiz"
          :olympiad="olympiad"
          mode="profile"
        />
      </div>
    </div>
  </div>
</template>
