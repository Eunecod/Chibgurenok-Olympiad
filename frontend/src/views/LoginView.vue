<script setup>
import { ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import { Eye, EyeOff, LoaderCircle } from "lucide-vue-next";

import { login } from "@/api/auth.js";
import { errorMessage } from "@/api/client.js";
import FormField from "@/components/ui/FormField.vue";
import { useSessionStore } from "@/stores/session.js";

const route = useRoute();
const router = useRouter();
const session = useSessionStore();

const username = ref("");
const password = ref("");
const showPassword = ref(false);
const loading = ref(false);
const error = ref("");

/** Переходим только по внутренним путям: защита от открытого редиректа. */
function redirectTarget() {
  const target = String(route.query.redirect ?? "");
  return target.startsWith("/") && !target.startsWith("//")
    ? target
    : "/profile";
}

async function submit() {
  loading.value = true;
  error.value = "";
  try {
    session.signIn(await login(username.value.trim(), password.value));
    router.push(redirectTarget());
  } catch (e) {
    error.value = errorMessage(e, { 401: "Неверный логин или пароль." });
  } finally {
    loading.value = false;
  }
}
</script>

<template>
  <div class="page-narrow max-w-md">
    <div class="card">
      <h1 class="page-title text-center">Вход</h1>
      <p class="page-subtitle text-center">
        Введите логин и пароль, полученные при регистрации.
      </p>

      <form class="mt-6 flex flex-col gap-4" @submit.prevent="submit">
        <FormField v-slot="{ id }" label="Логин">
          <input
            :id="id"
            v-model="username"
            type="text"
            class="input"
            autocomplete="username"
            required
            autofocus
          />
        </FormField>

        <FormField v-slot="{ id }" label="Пароль">
          <div class="relative">
            <input
              :id="id"
              v-model="password"
              :type="showPassword ? 'text' : 'password'"
              class="input pr-11"
              autocomplete="current-password"
              required
            />
            <button
              type="button"
              class="absolute top-1/2 right-2 -translate-y-1/2 rounded p-1 text-slate-500 hover:text-slate-800"
              :aria-label="showPassword ? 'Скрыть пароль' : 'Показать пароль'"
              @click="showPassword = !showPassword"
            >
              <EyeOff v-if="showPassword" class="size-4" />
              <Eye v-else class="size-4" />
            </button>
          </div>
        </FormField>

        <p v-if="error" class="alert alert-error" role="alert">{{ error }}</p>

        <button
          type="submit"
          class="btn btn-primary btn-lg btn-block"
          :disabled="loading"
        >
          <LoaderCircle v-if="loading" class="size-4 animate-spin" />
          Войти
        </button>
      </form>

      <p class="mt-6 text-center text-sm text-slate-600">
        Нет учётной записи?
        <RouterLink
          to="/signup"
          class="font-medium text-brand-700 hover:underline"
          >Зарегистрируйтесь</RouterLink
        >
      </p>
    </div>
  </div>
</template>
