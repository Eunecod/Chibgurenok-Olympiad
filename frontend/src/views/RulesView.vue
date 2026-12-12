<script setup>
import { RULES_SECTIONS } from "@/content/rules.js";
</script>

<template>
  <div class="page-narrow">
    <h1 class="page-title">Правила</h1>

    <section
      v-for="section in RULES_SECTIONS"
      :key="section.title"
      class="card mt-6"
    >
      <h2 class="section-title">{{ section.title }}</h2>
      <ol
        class="mt-4 flex list-decimal flex-col gap-3 pl-5 marker:font-semibold marker:text-brand-600"
      >
        <li
          v-for="item in section.items"
          :key="item.lead"
          class="pl-1 text-slate-700"
        >
          <strong class="font-semibold text-slate-900">{{ item.lead }}</strong>
          {{ item.text }}
        </li>
      </ol>
    </section>
  </div>
</template>
