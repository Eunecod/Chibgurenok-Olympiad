import { ref } from "vue";

import { errorMessage } from "@/api/client.js";

/**
 * Обёртка над асинхронной загрузкой: хранит data, loading и error.
 * run() не бросает исключений - ошибка попадает в error.
 */
export function useRequest(fn, initial = null) {
  const data = ref(initial);
  const loading = ref(false);
  const error = ref("");

  async function run(...args) {
    loading.value = true;
    error.value = "";
    try {
      data.value = await fn(...args);
    } catch (e) {
      error.value = errorMessage(e);
    } finally {
      loading.value = false;
    }
    return data.value;
  }

  return { data, loading, error, run };
}
