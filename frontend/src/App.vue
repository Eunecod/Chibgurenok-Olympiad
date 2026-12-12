<script setup>
import AppFooter from "@/components/layout/AppFooter.vue";
import AppNavbar from "@/components/layout/AppNavbar.vue";
import ToastHost from "@/components/ui/ToastHost.vue";
</script>

<template>
  <div class="flex min-h-dvh flex-col">
    <a href="#content" class="skip-link">Перейти к содержимому</a>
    <AppNavbar />

    <main id="content" class="flex-1">
      <RouterView v-slot="{ Component }">
        <Transition name="fade" mode="out-in">
          <component :is="Component" />
        </Transition>
      </RouterView>
    </main>

    <AppFooter />
    <ToastHost />
  </div>
</template>
