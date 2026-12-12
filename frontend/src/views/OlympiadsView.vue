<script setup>
import { onMounted } from "vue";
import { GraduationCap } from "lucide-vue-next";

import { getOlympiads } from "@/api/catalog.js";
import OlympiadCard from "@/components/olympiad/OlympiadCard.vue";
import EmptyState from "@/components/ui/EmptyState.vue";
import ErrorAlert from "@/components/ui/ErrorAlert.vue";
import LoadingSpinner from "@/components/ui/LoadingSpinner.vue";
import { useRequest } from "@/composables/useRequest.js";

const { data: olympiads, loading, error, run } = useRequest(getOlympiads, []);
onMounted(run);
</script>

<template>
  <div class="page">
    <h1 class="page-title">Олимпиады</h1>
    <p class="page-subtitle">Текущие и предстоящие олимпиады конкурса.</p>

    <div class="mt-8">
      <LoadingSpinner v-if="loading" />
      <ErrorAlert v-else-if="error" :message="error" retry @retry="run" />
      <EmptyState
        v-else-if="olympiads.length === 0"
        title="Олимпиад пока нет"
        text="Загляните позже — новые олимпиады появятся здесь."
      >
        <template #icon><GraduationCap class="size-10" /></template>
      </EmptyState>

      <div v-else class="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
        <OlympiadCard
          v-for="(olympiad, index) in olympiads"
          :key="index"
          :olympiad="olympiad"
        />
      </div>
    </div>
  </div>
</template>
