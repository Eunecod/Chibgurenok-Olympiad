/**
 * Подходит ли класс участника под категорию дисциплины.
 * Категория - это число ('5') или диапазон ('5-7').
 */
export function gradeFitsLevel(grade, level) {
  const value = parseFloat(grade);
  if (Number.isNaN(value)) return false;

  const text = String(level ?? "");
  if (text.includes("-")) {
    const [from, to] = text.split("-").map(parseFloat);
    return value >= from && value <= to;
  }
  return value === parseFloat(text);
}
