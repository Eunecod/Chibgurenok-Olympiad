/**
 * Тип вопроса:
 *   single   - один вариант (ответ - id варианта или null)
 *   multiple - несколько вариантов (ответ - массив id)
 *   text     - короткий ответ (строка)
 *   detailed - развёрнутый ответ (строка), проверяется администратором
 */
export const QUESTION_TYPES = [
  { value: "single", label: "Один ответ" },
  { value: "multiple", label: "Несколько ответов" },
  { value: "text", label: "Короткий ответ" },
  { value: "detailed", label: "Развёрнутый ответ" },
];

export function emptyAnswer(type) {
  if (type === "single") return null;
  if (type === "multiple") return [];
  return "";
}

/** Приводит сохранённый ответ к форме, ожидаемой типом вопроса. */
export function normalizeAnswer(type, value) {
  if (type === "single") return typeof value === "number" ? value : null;
  if (type === "multiple")
    return Array.isArray(value)
      ? value.filter((id) => typeof id === "number")
      : [];
  return typeof value === "string" ? value : "";
}

export function isAnswered(type, value) {
  if (type === "single") return typeof value === "number";
  if (type === "multiple") return Array.isArray(value) && value.length > 0;
  return typeof value === "string" && value.trim() !== "";
}
