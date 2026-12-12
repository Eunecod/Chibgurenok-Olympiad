import { defineStore } from "pinia";

import { checkSession, logout } from "@/api/auth.js";
import { useDraftsStore } from "@/stores/drafts.js";

/**
 * Состояние входа не хранится в браузере: источник правды - cookie на сервере,
 * поэтому при каждой загрузке страницы сессия проверяется запросом.
 */
export const useSessionStore = defineStore("session", {
  state: () => ({
    ready: false,
    authorized: false,
    administrator: false,
  }),
  actions: {
    async init() {
      try {
        const session = await checkSession();
        this.authorized = session.authorized;
        this.administrator = session.administrator;
      } catch {
        // Сервер недоступен: считаем гостем, страницы покажут собственные ошибки.
        this.reset();
      } finally {
        this.ready = true;
      }
    },
    signIn({ authorized, administrator }) {
      this.authorized = authorized;
      this.administrator = administrator;
    },
    reset() {
      this.authorized = false;
      this.administrator = false;
    },
    async signOut() {
      try {
        await logout();
      } finally {
        this.reset();
        // На общем компьютере не оставляем чужие черновики ответов.
        useDraftsStore().clear();
      }
    },
  },
});
