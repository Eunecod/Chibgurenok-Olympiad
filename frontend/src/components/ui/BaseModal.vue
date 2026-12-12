<script setup>
import { nextTick, ref, watch } from "vue";
import { X } from "lucide-vue-next";

const props = defineProps({
  title: { type: String, required: true },
});
const open = defineModel({ type: Boolean, default: false });

const dialog = ref(null);

// Нативный <dialog> сам управляет фокусом, Escape и затемнением фона.
watch(
  open,
  async (value) => {
    await nextTick();
    if (!dialog.value) return;
    if (value && !dialog.value.open) dialog.value.showModal();
    if (!value && dialog.value.open) dialog.value.close();
  },
  { immediate: true, flush: "post" },
);

function onBackdropClick(event) {
  if (event.target === dialog.value) open.value = false;
}
</script>

<template>
  <dialog
    ref="dialog"
    class="modal m-auto w-full max-w-lg rounded-2xl p-0 shadow-xl max-sm:h-dvh max-sm:max-h-none max-sm:max-w-none max-sm:rounded-none"
    :aria-label="props.title"
    @close="open = false"
    @click="onBackdropClick"
  >
    <div
      v-if="open"
      class="flex max-h-[90dvh] flex-col max-sm:max-h-dvh max-sm:h-full"
    >
      <header
        class="flex items-center justify-between gap-4 border-b border-slate-200 px-5 py-4"
      >
        <h2 class="section-title">{{ props.title }}</h2>
        <button
          type="button"
          class="btn btn-ghost btn-sm"
          aria-label="Закрыть"
          @click="open = false"
        >
          <X class="size-4" />
        </button>
      </header>

      <div class="flex-1 overflow-y-auto px-5 py-4 text-sm text-slate-700">
        <slot />
      </div>

      <footer
        v-if="$slots.footer"
        class="flex flex-wrap justify-end gap-2 border-t border-slate-200 px-5 py-3"
      >
        <slot name="footer" />
      </footer>
    </div>
  </dialog>
</template>
