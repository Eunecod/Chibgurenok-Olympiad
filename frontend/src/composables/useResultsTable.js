import { computed, ref, watch } from "vue";

/** Фильтрация, сортировка по баллам и постраничный вывод таблицы результатов. */
export function useResultsTable(rows, pageSize = 10) {
  const subject = ref("");
  const level = ref("");
  const login = ref("");
  const page = ref(1);

  const filtered = computed(() => {
    const query = login.value.trim().toLowerCase();
    return [...rows.value]
      .filter((row) => !subject.value || row.subject === subject.value)
      .filter((row) => !level.value || row.level === level.value)
      .filter((row) => !query || row.login.toLowerCase().includes(query))
      .sort((a, b) => b.assessed - a.assessed);
  });

  const totalPages = computed(() =>
    Math.max(1, Math.ceil(filtered.value.length / pageSize)),
  );
  const offset = computed(() => (page.value - 1) * pageSize);
  const pageRows = computed(() =>
    filtered.value.slice(offset.value, offset.value + pageSize),
  );

  watch([subject, level, login, rows], () => {
    page.value = 1;
  });

  return {
    subject,
    level,
    login,
    page,
    filtered,
    totalPages,
    offset,
    pageRows,
  };
}
