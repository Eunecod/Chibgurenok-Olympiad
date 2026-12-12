<script setup>
import { onMounted, watch } from "vue";
import { FileSpreadsheet, Search } from "lucide-vue-next";

import { getAdminResults } from "@/api/admin.js";
import { getDisciplines } from "@/api/catalog.js";
import ResultsFilters from "@/components/results/ResultsFilters.vue";
import ResultsTable from "@/components/results/ResultsTable.vue";
import EmptyState from "@/components/ui/EmptyState.vue";
import ErrorAlert from "@/components/ui/ErrorAlert.vue";
import LoadingSpinner from "@/components/ui/LoadingSpinner.vue";
import PaginationBar from "@/components/ui/PaginationBar.vue";
import { useRequest } from "@/composables/useRequest.js";
import { useResultsTable } from "@/composables/useResultsTable.js";
import { downloadCsv } from "@/utils/csv.js";

const results = useRequest(getAdminResults, []);
const disciplines = useRequest(getDisciplines, []);
const table = useResultsTable(results.data);

const load = () =>
  results.run({ subject: table.subject.value, level: table.level.value });

onMounted(() => {
  load();
  disciplines.run();
});

// Предмет и категорию фильтрует сервер, логин - браузер.
watch([table.subject, table.level], load);

function exportCsv() {
  downloadCsv("Отчет", table.filtered.value, [
    { key: "class", title: "Класс" },
    { key: "login", title: "Логин" },
    { key: "subject", title: "Дисциплина" },
    { key: "level", title: "Категория" },
    { key: "assessed", title: "Балл" },
  ]);
}
</script>

<template>
  <div class="page">
    <div class="flex flex-wrap items-end justify-between gap-4">
      <div>
        <h1 class="page-title">Результаты олимпиад</h1>
        <p class="page-subtitle">
          Откройте ответы участника, чтобы проверить или исправить баллы.
        </p>
      </div>
      <button
        type="button"
        class="btn btn-secondary"
        :disabled="table.filtered.value.length === 0"
        @click="exportCsv"
      >
        <FileSpreadsheet class="size-4" />
        Выгрузить отчёт
      </button>
    </div>

    <div class="mt-6 flex flex-col gap-4">
      <ResultsFilters
        v-model:subject="table.subject.value"
        v-model:level="table.level.value"
        v-model:login="table.login.value"
        :disciplines="disciplines.data.value"
      />

      <LoadingSpinner v-if="results.loading.value" />
      <ErrorAlert
        v-else-if="results.error.value"
        :message="results.error.value"
        retry
        @retry="load"
      />
      <EmptyState
        v-else-if="table.filtered.value.length === 0"
        title="Результатов нет"
        text="Попробуйте изменить фильтры."
      >
        <template #icon><Search class="size-10" /></template>
      </EmptyState>

      <template v-else>
        <ResultsTable
          :rows="table.pageRows.value"
          :offset="table.offset.value"
          actions-title="Ответы"
        >
          <template #actions="{ row }">
            <RouterLink
              :to="{ name: 'admin-reply', params: { id: row.id } }"
              class="btn btn-secondary btn-sm"
              >Открыть</RouterLink
            >
          </template>
        </ResultsTable>
        <PaginationBar
          v-model="table.page.value"
          :total-pages="table.totalPages.value"
        />
      </template>
    </div>
  </div>
</template>
