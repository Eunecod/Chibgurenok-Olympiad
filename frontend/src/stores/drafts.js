import { defineStore } from "pinia";

const STORAGE_KEY = "quiz-drafts";

function load() {
  try {
    return JSON.parse(localStorage.getItem(STORAGE_KEY)) ?? {};
  } catch {
    return {};
  }
}

/**
 * Черновики ответов хранятся в localStorage: если вкладка закроется или
 * браузер упадёт посреди теста, ответы не пропадут.
 */
export const useDraftsStore = defineStore("drafts", {
  state: () => ({ byQuiz: load() }),
  actions: {
    persist() {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(this.byQuiz));
    },
    get(quizId) {
      return this.byQuiz[quizId] ?? {};
    },
    save(quizId, answers) {
      this.byQuiz[quizId] = { ...answers };
      this.persist();
    },
    remove(quizId) {
      delete this.byQuiz[quizId];
      this.persist();
    },
    clear() {
      this.byQuiz = {};
      localStorage.removeItem(STORAGE_KEY);
    },
  },
});
