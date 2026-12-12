<script setup>
const LINKS = [
  { label: "Сайт института", href: "https://bgu-chita.ru/" },
  { label: "ВКонтакте", href: "https://vk.com/bguchita" },
  { label: "Telegram", href: "https://t.me/s/bguchita" },
];
</script>

<template>
  <footer class="border-t border-slate-200 bg-white">
    <div
      class="mx-auto flex max-w-6xl flex-col items-center justify-between gap-3 px-4 py-6 text-sm text-slate-500 sm:flex-row sm:px-6"
    >
      <p>
        <strong class="font-semibold text-brand-900">«ЧИБГУрёнок»</strong> ©
        2025. Все права защищены.
      </p>
      <nav
        class="flex flex-wrap justify-center gap-x-5 gap-y-2"
        aria-label="Ссылки института"
      >
        <a
          v-for="link in LINKS"
          :key="link.href"
          :href="link.href"
          target="_blank"
          rel="noopener noreferrer"
          class="hover:text-brand-700 hover:underline"
        >
          {{ link.label }}
        </a>
      </nav>
    </div>
  </footer>
</template>
