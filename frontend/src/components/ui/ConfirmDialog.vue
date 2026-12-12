<script setup>
import BaseModal from "./BaseModal.vue";

defineProps({
  title: { type: String, required: true },
  confirmText: { type: String, default: "Подтвердить" },
  cancelText: { type: String, default: "Отмена" },
  danger: { type: Boolean, default: false },
});
const open = defineModel({ type: Boolean, default: false });
const emit = defineEmits(["confirm"]);

function confirm() {
  open.value = false;
  emit("confirm");
}
</script>

<template>
  <BaseModal v-model="open" :title="title">
    <slot />
    <template #footer>
      <button type="button" class="btn btn-secondary" @click="open = false">
        {{ cancelText }}
      </button>
      <button
        type="button"
        class="btn"
        :class="danger ? 'btn-danger' : 'btn-primary'"
        @click="confirm"
      >
        {{ confirmText }}
      </button>
    </template>
  </BaseModal>
</template>
