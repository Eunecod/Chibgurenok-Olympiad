<script setup>
import { onMounted } from "vue";
import { Search } from "lucide-vue-next";

import { getDisciplines, getResults } from "@/api/catalog.js";
import ResultsFilters from "@/components/results/ResultsFilters.vue";
import ResultsTable from "@/components/results/ResultsTable.vue";
import EmptyState from "@/components/ui/EmptyState.vue";
import ErrorAlert from "@/components/ui/ErrorAlert.vue";
import LoadingSpinner from "@/components/ui/LoadingSpinner.vue";
import PaginationBar from "@/components/ui/PaginationBar.vue";
import { useRequest } from "@/composables/useRequest.js";
import { useResultsTable } from "@/composables/useResultsTable.js";

const results = useRequest(getResults, []);
const disciplines = useRequest(getDisciplines, []);
const table = useResultsTable(results.data);

onMounted(() => {
  results.run();
  disciplines.run();
});
</script>

<template>
  <div class="page">
    <h1 class="page-title">Итоги</h1>
    <p class="page-subtitle">
      Результаты участников, отсортированные по баллам.
    </p>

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
        @retry="results.run"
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
        />
        <PaginationBar
          v-model="table.page.value"
          :total-pages="table.totalPages.value"
        />
      </template>
    </div>
  </div>
</template>
