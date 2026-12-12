import { createRouter, createWebHistory } from "vue-router";

import { useSessionStore } from "@/stores/session.js";

/*
 * meta.access:
 *   (нет)  - открыто всем
 *   'guest' - только для гостей (вход, регистрация)
 *   'user'  - только для участников
 *   'admin' - только для администраторов
 * Пути остались прежними, чтобы не ломать закладки и ссылки.
 */
const routes = [
  {
    path: "/",
    name: "home",
    component: () => import("@/views/HomeView.vue"),
    meta: { title: "Главная" },
  },
  {
    path: "/olympiad",
    name: "olympiads",
    component: () => import("@/views/OlympiadsView.vue"),
    meta: { title: "Олимпиады" },
  },
  {
    path: "/rules",
    name: "rules",
    component: () => import("@/views/RulesView.vue"),
    meta: { title: "Правила" },
  },
  {
    path: "/result",
    name: "results",
    component: () => import("@/views/ResultsView.vue"),
    meta: { title: "Итоги" },
  },
  {
    path: "/contact",
    name: "contact",
    component: () => import("@/views/ContactView.vue"),
    meta: { title: "Контакты" },
  },
  {
    path: "/login",
    name: "login",
    component: () => import("@/views/LoginView.vue"),
    meta: { title: "Вход", access: "guest" },
  },
  {
    path: "/signup",
    name: "signup",
    component: () => import("@/views/SignupView.vue"),
    meta: { title: "Регистрация", access: "guest" },
  },
  {
    path: "/profile",
    name: "profile",
    component: () => import("@/views/ProfileView.vue"),
    meta: { title: "Профиль", access: "auth" },
  },
  {
    path: "/quiz/:id",
    name: "quiz",
    component: () => import("@/views/QuizView.vue"),
    props: true,
    meta: { title: "Тестирование", access: "user" },
  },
  {
    path: "/admin/olympiad",
    name: "admin-olympiad",
    component: () => import("@/views/admin/OlympiadCreateView.vue"),
    meta: { title: "Создание олимпиады", access: "admin" },
  },
  {
    path: "/admin/result",
    name: "admin-results",
    component: () => import("@/views/admin/ResultsAdminView.vue"),
    meta: { title: "Результаты олимпиад", access: "admin" },
  },
  {
    path: "/admin/reply/:id",
    name: "admin-reply",
    component: () => import("@/views/admin/ReplyReviewView.vue"),
    props: true,
    meta: { title: "Проверка ответов", access: "admin" },
  },
  {
    path: "/admin/signup/administrator",
    name: "admin-create",
    component: () => import("@/views/admin/AdministratorCreateView.vue"),
    meta: { title: "Новый администратор", access: "admin" },
  },
  {
    path: "/:pathMatch(.*)*",
    name: "not-found",
    component: () => import("@/views/NotFoundView.vue"),
    meta: { title: "Страница не найдена" },
  },
];

export const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior: (to, from, saved) => saved ?? { top: 0 },
});

router.beforeEach((to) => {
  const session = useSessionStore();
  const access = to.meta.access;

  if (access === "guest" && session.authorized) return { name: "profile" };

  if (access && access !== "guest" && !session.authorized) {
    return { name: "login", query: { redirect: to.fullPath } };
  }

  // Администратор не участвует в тестах, участник не заходит в админку.
  if (access === "admin" && !session.administrator) return { name: "profile" };
  if (access === "user" && session.administrator) return { name: "profile" };
});

router.afterEach((to) => {
  document.title = to.meta.title
    ? `${to.meta.title} — ЧИБГУрёнок`
    : "ЧИБГУрёнок";
});
