<script setup>
defineProps({
  rows: { type: Array, required: true },
  /** Смещение для сквозной нумерации между страницами. */
  offset: { type: Number, default: 0 },
  /** Подпись столбца с действиями; если пусто - столбца нет. */
  actionsTitle: { type: String, default: "" },
});
</script>

<template>
  <div class="table-wrap">
    <table class="table">
      <thead>
        <tr>
          <th scope="col">№</th>
          <th scope="col">Класс</th>
          <th scope="col">Дисциплина</th>
          <th scope="col">Категория</th>
          <th scope="col">Логин</th>
          <th scope="col">Балл</th>
          <th v-if="actionsTitle" scope="col">{{ actionsTitle }}</th>
        </tr>
      </thead>
      <tbody>
        <tr
          v-for="(row, index) in rows"
          :key="row.id ?? `${row.login}-${row.subject}-${index}`"
        >
          <td class="text-slate-500">{{ offset + index + 1 }}</td>
          <td>{{ row.class }}</td>
          <td>{{ row.subject }}</td>
          <td>{{ row.level }}</td>
          <td class="font-mono text-xs">{{ row.login }}</td>
          <td class="font-semibold text-brand-800">
            {{ row.assessed
            }}<span class="font-normal text-slate-400"> / 100</span>
          </td>
          <td v-if="actionsTitle"><slot name="actions" :row="row" /></td>
        </tr>
      </tbody>
    </table>
  </div>
</template>
