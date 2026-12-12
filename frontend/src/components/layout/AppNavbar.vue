<script setup>
import { ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import { ChevronDown, LogOut, Menu, ShieldCheck, X } from "lucide-vue-next";

import logo from "@/assets/logo.png";
import { useClickOutside } from "@/composables/useClickOutside.js";
import { useToast } from "@/composables/useToast.js";
import { useSessionStore } from "@/stores/session.js";

const session = useSessionStore();
const route = useRoute();
const router = useRouter();
const toast = useToast();

const LINKS = [
  { to: "/olympiad", label: "Олимпиады" },
  { to: "/rules", label: "Правила" },
  { to: "/result", label: "Итоги" },
  { to: "/contact", label: "Контакты" },
];

const ADMIN_LINKS = [
  { to: "/admin/olympiad", label: "Создать олимпиаду" },
  { to: "/admin/result", label: "Результаты олимпиад" },
  { to: "/admin/signup/administrator", label: "Добавить администратора" },
];

const mobileOpen = ref(false);
const adminOpen = ref(false);
const adminMenu = ref(null);

useClickOutside(adminMenu, () => (adminOpen.value = false));

// Меню закрывается при любом переходе.
watch(
  () => route.fullPath,
  () => {
    mobileOpen.value = false;
    adminOpen.value = false;
  },
);

async function logout() {
  try {
    await session.signOut();
  } catch {
    toast.warning(
      "Не удалось связаться с сервером, но выход выполнен на этом устройстве.",
    );
  }
  router.push({ name: "home" });
}
</script>

<template>
  <header
    class="sticky top-0 z-40 border-b border-slate-200 bg-white/90 backdrop-blur"
  >
    <div class="mx-auto flex h-16 max-w-6xl items-center gap-4 px-4 sm:px-6">
      <RouterLink to="/" class="flex items-center gap-3">
        <img :src="logo" alt="" class="size-10 object-contain" />
        <span class="leading-tight">
          <span class="block text-base font-bold tracking-tight text-brand-900"
            >ЧИБГУРЁНОК</span
          >
          <span class="hidden text-xs text-slate-500 sm:block"
            >Региональный конкурс</span
          >
        </span>
      </RouterLink>

      <nav
        class="ml-6 hidden items-center gap-1 lg:flex"
        aria-label="Основная навигация"
      >
        <RouterLink
          v-for="link in LINKS"
          :key="link.to"
          :to="link.to"
          class="nav-link"
          >{{ link.label }}</RouterLink
        >

        <div v-if="session.administrator" ref="adminMenu" class="relative">
          <button
            type="button"
            class="nav-link flex items-center gap-1"
            :aria-expanded="adminOpen"
            aria-haspopup="true"
            @click="adminOpen = !adminOpen"
          >
            <ShieldCheck class="size-4" />
            Администратор
            <ChevronDown
              class="size-4 transition-transform"
              :class="{ 'rotate-180': adminOpen }"
            />
          </button>
          <div
            v-if="adminOpen"
            class="absolute left-0 mt-2 w-64 rounded-xl border border-slate-200 bg-white p-1 shadow-lg"
          >
            <RouterLink
              v-for="link in ADMIN_LINKS"
              :key="link.to"
              :to="link.to"
              class="nav-link block"
              >{{ link.label }}</RouterLink
            >
          </div>
        </div>
      </nav>

      <div class="ml-auto hidden items-center gap-2 lg:flex">
        <template v-if="session.authorized">
          <RouterLink to="/profile" class="btn btn-secondary"
            >Профиль</RouterLink
          >
          <button type="button" class="btn btn-ghost" @click="logout">
            <LogOut class="size-4" />
            Выйти
          </button>
        </template>
        <template v-else>
          <RouterLink to="/login" class="btn btn-secondary">Войти</RouterLink>
          <RouterLink to="/signup" class="btn btn-primary"
            >Регистрация</RouterLink
          >
        </template>
      </div>

      <button
        type="button"
        class="btn btn-ghost ml-auto lg:hidden"
        :aria-expanded="mobileOpen"
        aria-controls="mobile-menu"
        :aria-label="mobileOpen ? 'Закрыть меню' : 'Открыть меню'"
        @click="mobileOpen = !mobileOpen"
      >
        <X v-if="mobileOpen" class="size-5" />
        <Menu v-else class="size-5" />
      </button>
    </div>

    <div
      v-if="mobileOpen"
      id="mobile-menu"
      class="border-t border-slate-200 bg-white px-4 py-3 lg:hidden"
    >
      <nav class="flex flex-col gap-1" aria-label="Мобильная навигация">
        <RouterLink
          v-for="link in LINKS"
          :key="link.to"
          :to="link.to"
          class="nav-link"
          >{{ link.label }}</RouterLink
        >

        <template v-if="session.administrator">
          <p
            class="mt-3 px-3 text-xs font-semibold uppercase tracking-wide text-slate-400"
          >
            Администратор
          </p>
          <RouterLink
            v-for="link in ADMIN_LINKS"
            :key="link.to"
            :to="link.to"
            class="nav-link"
            >{{ link.label }}</RouterLink
          >
        </template>
      </nav>

      <div class="mt-4 grid grid-cols-2 gap-2 border-t border-slate-100 pt-4">
        <template v-if="session.authorized">
          <RouterLink to="/profile" class="btn btn-secondary"
            >Профиль</RouterLink
          >
          <button type="button" class="btn btn-primary" @click="logout">
            Выйти
          </button>
        </template>
        <template v-else>
          <RouterLink to="/login" class="btn btn-secondary">Войти</RouterLink>
          <RouterLink to="/signup" class="btn btn-primary"
            >Регистрация</RouterLink
          >
        </template>
      </div>
    </div>
  </header>
</template>
