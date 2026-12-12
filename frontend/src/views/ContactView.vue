<script setup>
import { Mail, MapPin, Phone } from "lucide-vue-next";

import logoBgu from "@/assets/logo_BGU.png";

const MAP_URL =
  "https://yandex.ru/map-widget/v1/?ll=113.506827%2C52.029055&z=17&pt=113.506827%2C52.029055%2Cpm2rdm";

const CONTACTS = [
  { icon: MapPin, label: "Адрес", value: "ул. Анохина, д. 56, г. Чита" },
  {
    icon: Phone,
    label: "Телефон",
    value: "(3022) 32-34-21",
    href: "tel:+73022323421",
  },
  {
    icon: Mail,
    label: "Email",
    value: "abit@bgu-chita.ru",
    href: "mailto:abit@bgu-chita.ru",
  },
];
</script>

<template>
  <div class="page">
    <h1 class="page-title">Контакты</h1>

    <div class="mt-8 grid gap-6 lg:grid-cols-2">
      <section class="card flex flex-col gap-5">
        <img
          :src="logoBgu"
          alt="Читинский институт БГУ"
          class="mx-auto h-40 object-contain"
        />
        <div>
          <h2 class="section-title">Читинский институт БГУ</h2>
          <p class="text-sm text-slate-500">Организатор «ЧИБГУрёнка»</p>
          <p class="mt-3 text-slate-700">
            Эта олимпиада — отличная возможность продемонстрировать свои знания
            и раскрыть творческий потенциал. Не бойтесь ставить перед собой
            высокие цели и стремиться к их достижению.
          </p>
        </div>
      </section>

      <section class="card">
        <h2 class="section-title">Как с нами связаться</h2>
        <ul class="mt-4 flex flex-col gap-4">
          <li
            v-for="contact in CONTACTS"
            :key="contact.label"
            class="flex items-start gap-3"
          >
            <span
              class="flex size-10 shrink-0 items-center justify-center rounded-xl bg-brand-100 text-brand-700"
            >
              <component :is="contact.icon" class="size-5" />
            </span>
            <div>
              <p class="text-sm text-slate-500">{{ contact.label }}</p>
              <a
                v-if="contact.href"
                :href="contact.href"
                class="font-medium text-brand-700 hover:underline"
                >{{ contact.value }}</a
              >
              <p v-else class="font-medium text-slate-800">
                {{ contact.value }}
              </p>
            </div>
          </li>
        </ul>
      </section>
    </div>

    <section class="card mt-6 overflow-hidden p-0!">
      <iframe
        :src="MAP_URL"
        title="Читинский институт БГУ на карте"
        class="h-96 w-full border-0"
        loading="lazy"
        referrerpolicy="no-referrer-when-downgrade"
        allowfullscreen
      />
    </section>
  </div>
</template>
