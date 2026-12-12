<script setup>
import { computed, ref } from "vue";
import { Clock, Download, GraduationCap, Play } from "lucide-vue-next";

import {
  datestampStatus,
  formatDatestamp,
  formatMinutes,
} from "@/utils/dates.js";
import { downloadUrl, getExtension, uploadUrl } from "@/utils/files.js";

const props = defineProps({
  olympiad: { type: Object, required: true },
  /** 'public' - каталог с положением, 'profile' - личный кабинет с кнопкой запуска. */
  mode: { type: String, default: "public" },
});

const imageFailed = ref(false);

const status = computed(() => datestampStatus(props.olympiad.access_date));

const STATUS_BADGE = {
  upcoming: { text: "Скоро", class: "badge-brand" },
  today: { text: "Сегодня", class: "badge-green" },
  past: { text: "Завершена", class: "badge-gray" },
};

const documentName = computed(() => {
  const extension = getExtension(props.olympiad.document ?? "");
  return extension
    ? `${props.olympiad.title}.${extension}`
    : props.olympiad.title;
});

/** Почему запуск недоступен - показываем вместо безликой неактивной кнопки. */
const unavailableReason = computed(() => {
  if (props.olympiad.active) return "";
  if (status.value === "upcoming")
    return `Откроется ${formatDatestamp(props.olympiad.access_date)}`;
  if (status.value === "past") return "Олимпиада завершена";
  return "Вы уже прошли эту олимпиаду";
});
</script>

<template>
  <article class="card flex h-full flex-col gap-4 overflow-hidden p-0!">
    <div class="aspect-3/2 bg-brand-50">
      <img
        v-if="olympiad.path_preview && !imageFailed"
        :src="uploadUrl(olympiad.path_preview)"
        alt=""
        loading="lazy"
        class="size-full object-cover"
        @error="imageFailed = true"
      />
      <div
        v-else
        class="flex size-full items-center justify-center text-brand-300"
      >
        <GraduationCap class="size-16" />
      </div>
    </div>

    <div class="flex flex-1 flex-col gap-3 px-5 pb-5">
      <div class="flex flex-wrap items-center gap-2">
        <span class="badge badge-brand"
          >{{ olympiad.discipline.subject }},
          {{ olympiad.discipline.level }} кл.</span
        >
        <span class="badge" :class="STATUS_BADGE[status].class">{{
          STATUS_BADGE[status].text
        }}</span>
      </div>

      <h3 class="text-lg font-semibold leading-snug text-brand-900">
        {{ olympiad.title }}
      </h3>
      <p
        class="text-sm text-slate-600"
        :class="{ 'line-clamp-4': mode === 'profile' }"
      >
        {{ olympiad.describe }}
      </p>

      <dl class="mt-auto flex flex-wrap gap-x-5 gap-y-1 text-sm text-slate-600">
        <div class="flex items-center gap-1.5">
          <dt class="sr-only">Дата</dt>
          <dd>{{ formatDatestamp(olympiad.access_date) }}</dd>
        </div>
        <div class="flex items-center gap-1.5">
          <Clock class="size-4 text-slate-400" />
          <dt class="sr-only">Время</dt>
          <dd>{{ formatMinutes(olympiad.passage_time) }}</dd>
        </div>
      </dl>

      <template v-if="mode === 'profile'">
        <RouterLink
          v-if="olympiad.active"
          :to="{ name: 'quiz', params: { id: olympiad.quiz } }"
          class="btn btn-primary btn-block"
        >
          <Play class="size-4" />
          Начать олимпиаду
        </RouterLink>
        <button
          v-else
          type="button"
          class="btn btn-secondary btn-block"
          disabled
        >
          {{ unavailableReason }}
        </button>
      </template>

      <a
        v-else-if="olympiad.document"
        :href="downloadUrl(olympiad.document)"
        :download="documentName"
        class="btn btn-secondary btn-block"
      >
        <Download class="size-4" />
        Получить положение
      </a>
    </div>
  </article>
</template>
