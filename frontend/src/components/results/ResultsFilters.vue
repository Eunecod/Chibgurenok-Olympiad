<script setup>
import { computed } from "vue";
import { Search } from "lucide-vue-next";

import FormField from "@/components/ui/FormField.vue";

const props = defineProps({
  disciplines: { type: Array, required: true },
});

const subject = defineModel("subject", { type: String, default: "" });
const level = defineModel("level", { type: String, default: "" });
const login = defineModel("login", { type: String, default: "" });

// В списке дисциплин предметы и классы повторяются - показываем уникальные.
const subjects = computed(() => [
  ...new Set(props.disciplines.map((d) => d.subject)),
]);
const levels = computed(() => [
  ...new Set(props.disciplines.map((d) => d.level)),
]);
</script>

<template>
  <div class="grid gap-4 sm:grid-cols-3">
    <FormField v-slot="{ id }" label="Дисциплина">
      <select :id="id" v-model="subject" class="input">
        <option value="">Все дисциплины</option>
        <option v-for="item in subjects" :key="item" :value="item">
          {{ item }}
        </option>
      </select>
    </FormField>

    <FormField v-slot="{ id }" label="Категория">
      <select :id="id" v-model="level" class="input">
        <option value="">Все категории</option>
        <option v-for="item in levels" :key="item" :value="item">
          {{ item }}
        </option>
      </select>
    </FormField>

    <FormField v-slot="{ id }" label="Поиск по логину">
      <div class="relative">
        <Search
          class="pointer-events-none absolute top-1/2 left-3 size-4 -translate-y-1/2 text-slate-400"
        />
        <input
          :id="id"
          v-model="login"
          type="search"
          class="input pl-9"
          placeholder="Логин участника"
        />
      </div>
    </FormField>
  </div>
</template>
