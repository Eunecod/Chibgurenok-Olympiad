/** Дата на сервере хранится числом ГГГГММДД. */

/** 20250131 -> '31.01.2025' */
export function formatDatestamp(datestamp) {
  const text = String(datestamp ?? "");
  if (text.length !== 8) return "—";
  return `${text.slice(6, 8)}.${text.slice(4, 6)}.${text.slice(0, 4)}`;
}

/** '2025-01-31' -> 20250131 */
export function toDatestamp(isoDate) {
  return parseInt(String(isoDate).replace(/-/g, ""), 10);
}

/** Сегодняшняя дата в виде ГГГГММДД (по локальному времени браузера). */
export function todayDatestamp() {
  return toDatestamp(todayIso());
}

/** Сегодняшняя дата для <input type="date">. */
export function todayIso() {
  const now = new Date();
  const month = String(now.getMonth() + 1).padStart(2, "0");
  const day = String(now.getDate()).padStart(2, "0");
  return `${now.getFullYear()}-${month}-${day}`;
}

/** 'upcoming' | 'today' | 'past' относительно сегодняшнего дня. */
export function datestampStatus(datestamp, today = todayDatestamp()) {
  if (datestamp > today) return "upcoming";
  if (datestamp === today) return "today";
  return "past";
}

/** 3725 -> '01:02:05' */
export function formatDuration(totalSeconds) {
  const seconds = Math.max(0, Math.floor(totalSeconds));
  const h = String(Math.floor(seconds / 3600)).padStart(2, "0");
  const m = String(Math.floor((seconds % 3600) / 60)).padStart(2, "0");
  const s = String(seconds % 60).padStart(2, "0");
  return `${h}:${m}:${s}`;
}

/** plural(5, ['минута', 'минуты', 'минут']) -> 'минут' */
export function plural(count, forms) {
  const n = Math.abs(count) % 100;
  const last = n % 10;
  if (n > 10 && n < 20) return forms[2];
  if (last > 1 && last < 5) return forms[1];
  if (last === 1) return forms[0];
  return forms[2];
}

export function formatMinutes(count) {
  return `${count} ${plural(count, ["минута", "минуты", "минут"])}`;
}
