import axios from "axios";

export const http = axios.create({
  baseURL: "/api",
  withCredentials: true,
});

let unauthorizedHandler = null;

/** Регистрируется в main.js, чтобы клиент не зависел от сторов и роутера. */
export function onUnauthorized(handler) {
  unauthorizedHandler = handler;
}

http.interceptors.response.use(
  (response) => response,
  (error) => {
    // Запросы с silent401 сами решают, что делать с отказом (проверка сессии, вход).
    if (error.response?.status === 401 && !error.config?.silent401) {
      unauthorizedHandler?.();
    }
    return Promise.reject(error);
  },
);

const MESSAGES = {
  400: "Некорректный запрос.",
  401: "Сессия истекла. Войдите снова.",
  403: "Недостаточно прав для этого действия.",
  404: "Не найдено.",
  409: "Такая запись уже существует.",
  413: "Файл слишком большой.",
  422: "Проверьте правильность заполнения полей.",
  429: "Слишком много попыток. Попробуйте позже.",
};

/**
 * Понятное пользователю сообщение об ошибке.
 * overrides: { 409: 'Свой текст' } - тексты для конкретных статусов.
 */
export function errorMessage(error, overrides = {}) {
  const status = error?.response?.status;
  if (!status)
    return "Нет связи с сервером. Проверьте подключение к интернету.";
  if (overrides[status]) return overrides[status];
  if (status >= 500) return "Ошибка сервера. Попробуйте позже.";
  return MESSAGES[status] ?? "Не удалось выполнить запрос.";
}
