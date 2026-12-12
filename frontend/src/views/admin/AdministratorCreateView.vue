<script setup>
import { ref } from "vue";
import { Eye, EyeOff, LoaderCircle } from "lucide-vue-next";

import { createAdministrator } from "@/api/admin.js";
import { errorMessage } from "@/api/client.js";
import FormField from "@/components/ui/FormField.vue";
import { useToast } from "@/composables/useToast.js";

const toast = useToast();

const fullname = ref("");
const login = ref("");
const password = ref("");
const showPassword = ref(false);
const loading = ref(false);
const error = ref("");

const loginError = () =>
  login.value && login.value.length < 3 ? "Не короче 3 символов." : "";
const passwordError = () =>
  password.value && password.value.length < 8 ? "Не короче 8 символов." : "";

async function submit() {
  if (
    !fullname.value.trim() ||
    login.value.length < 3 ||
    password.value.length < 8
  ) {
    error.value = "Заполните все поля: логин — от 3 символов, пароль — от 8.";
    return;
  }

  loading.value = true;
  error.value = "";
  try {
    await createAdministrator({
      fullname: fullname.value.trim(),
      login: login.value,
      password: password.value,
    });
    toast.success("Администратор добавлен.");
    fullname.value = "";
    login.value = "";
    password.value = "";
  } catch (e) {
    error.value = errorMessage(e, {
      409: "Этот логин уже занят.",
      422: "Проверьте поля: логин — от 3 символов, пароль — от 8 до 72.",
    });
  } finally {
    loading.value = false;
  }
}
</script>

<template>
  <div class="page-narrow">
    <div class="card">
      <h1 class="page-title">Новый администратор</h1>
      <p class="page-subtitle">
        Администратор получает полный доступ к управлению олимпиадами и
        результатами.
      </p>

      <form
        class="mt-6 flex flex-col gap-4"
        novalidate
        @submit.prevent="submit"
      >
        <FormField v-slot="{ id }" label="ФИО">
          <input
            :id="id"
            v-model="fullname"
            type="text"
            class="input"
            maxlength="200"
            autocomplete="off"
          />
        </FormField>

        <FormField v-slot="{ id, invalid }" label="Логин" :error="loginError()">
          <input
            :id="id"
            v-model="login"
            type="text"
            class="input"
            maxlength="64"
            autocomplete="off"
            :aria-invalid="invalid"
          />
        </FormField>

        <FormField
          v-slot="{ id, invalid }"
          label="Пароль"
          hint="От 8 до 72 символов."
          :error="passwordError()"
        >
          <div class="relative">
            <input
              :id="id"
              v-model="password"
              :type="showPassword ? 'text' : 'password'"
              class="input pr-11"
              maxlength="72"
              autocomplete="new-password"
              :aria-invalid="invalid"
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
          Добавить администратора
        </button>
      </form>
    </div>
  </div>
</template>
