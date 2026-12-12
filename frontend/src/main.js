import { createApp } from "vue";
import { createPinia } from "pinia";

import App from "@/App.vue";
import { onUnauthorized } from "@/api/client.js";
import { router } from "@/router/index.js";
import { useSessionStore } from "@/stores/session.js";
import { useToastsStore } from "@/stores/toasts.js";

import "@/assets/main.css";

const app = createApp(App);
const pinia = createPinia();
app.use(pinia);

const session = useSessionStore();
const toasts = useToastsStore();

// Сервер ответил 401: сессия истекла. Сбрасываем состояние и отправляем на вход.
onUnauthorized(() => {
  if (!session.authorized) return;
  session.reset();
  toasts.push("Сессия истекла. Войдите снова.", "warning");
  router.push({
    name: "login",
    query: { redirect: router.currentRoute.value.fullPath },
  });
});

// Сессия проверяется до первой навигации, чтобы охранники роутера знали, кто пользователь.
session.init().finally(() => {
  app.use(router);
  app.mount("#app");
});
