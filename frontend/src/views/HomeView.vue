<script setup>
import { ClipboardList, KeyRound, ListChecks, Trophy } from "lucide-vue-next";

import logo from "@/assets/logo.png";
import { useSessionStore } from "@/stores/session.js";

const session = useSessionStore();

const STEPS = [
  {
    icon: ClipboardList,
    title: "Зарегистрируйтесь",
    text: "Заполните короткую анкету и выберите дисциплины, в которых хотите участвовать.",
  },
  {
    icon: KeyRound,
    title: "Получите доступ",
    text: "После регистрации вы получите логин и пароль для входа в личный кабинет.",
  },
  {
    icon: ListChecks,
    title: "Пройдите тест",
    text: "В день олимпиады откройте личный кабинет и нажмите «Начать олимпиаду».",
  },
  {
    icon: Trophy,
    title: "Узнайте результат",
    text: "Итоги публикуются в разделе «Итоги» — ищите свой логин в таблице.",
  },
];
</script>

<template>
  <div>
    <section class="bg-brand-900 text-white">
      <div
        class="mx-auto grid max-w-6xl items-center gap-10 px-4 py-12 sm:px-6 lg:grid-cols-2 lg:py-20"
      >
        <div>
          <p class="text-sm font-medium tracking-wide text-brand-200 uppercase">
            Региональный конкурс
          </p>
          <h1 class="mt-3 text-4xl font-bold tracking-tight sm:text-5xl">
            ЧИБГУрёнок
          </h1>
          <p class="mt-5 max-w-xl text-lg text-brand-100">
            Олимпиады для школьников от Читинского института БГУ. Покажите свои
            знания, углубите их и получите ценный опыт.
          </p>

          <div class="mt-8 flex flex-wrap gap-3">
            <RouterLink
              v-if="session.authorized"
              to="/profile"
              class="btn btn-lg bg-white text-brand-900 hover:bg-brand-50"
              >Личный кабинет</RouterLink
            >
            <RouterLink
              v-else
              to="/signup"
              class="btn btn-lg bg-white text-brand-900 hover:bg-brand-50"
              >Зарегистрироваться</RouterLink
            >
            <RouterLink
              to="/olympiad"
              class="btn btn-lg border border-brand-300 text-white hover:bg-brand-800"
              >Смотреть олимпиады</RouterLink
            >
          </div>
        </div>

        <div class="mx-auto w-full max-w-xs">
          <div class="rounded-3xl bg-white p-6 shadow-2xl">
            <img
              :src="logo"
              alt="Манул — символ конкурса «ЧИБГУрёнок»"
              class="w-full"
            />
          </div>
        </div>
      </div>
    </section>

    <section class="page">
      <h2 class="page-title text-center">Как принять участие</h2>
      <ol class="mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <li v-for="(step, index) in STEPS" :key="step.title" class="card">
          <div class="flex items-center gap-3">
            <span
              class="flex size-10 items-center justify-center rounded-xl bg-brand-100 text-brand-700"
            >
              <component :is="step.icon" class="size-5" />
            </span>
            <span class="text-sm font-semibold text-slate-400"
              >Шаг {{ index + 1 }}</span
            >
          </div>
          <h3 class="mt-4 font-semibold text-brand-900">{{ step.title }}</h3>
          <p class="mt-1 text-sm text-slate-600">{{ step.text }}</p>
        </li>
      </ol>

      <figure class="mx-auto mt-14 max-w-xl text-center">
        <blockquote class="text-lg leading-relaxed text-brand-800 italic">
          «ЧИБГУрёнок? Что за зверь?<br />
          Очень умный он, поверь!<br />
          Финансист, экономист,<br />
          математик, программист.<br />
          Много знает он наук:<br />
          книга его лучший друг!»
        </blockquote>
      </figure>
    </section>
  </div>
</template>
