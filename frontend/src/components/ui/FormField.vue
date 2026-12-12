<script setup>
import { useId } from "vue";

defineProps({
  label: { type: String, required: true },
  hint: { type: String, default: "" },
  error: { type: String, default: "" },
});

const id = useId();
</script>

<template>
  <div>
    <label :for="id" class="label">{{ label }}</label>
    <slot :id="id" :invalid="Boolean(error)" />
    <p v-if="error" class="field-error" role="alert">{{ error }}</p>
    <p v-else-if="hint" class="hint">{{ hint }}</p>
  </div>
</template>
