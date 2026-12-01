<script setup lang="ts">
/** Embed a selected local logo so a saved report has no file dependency. */
import AppIcon from "./AppIcon.vue";
import { ref } from "vue";
const logo = defineModel<string>({ required: true });
defineProps<{ label?: string }>();
const error = ref("");
const picker = ref<HTMLInputElement>();
const filename = ref("");
const reading = ref(false);
async function choose(event: Event) {
  const input = event.target as HTMLInputElement;
  const file = input.files?.[0];
  if (!file) return;
  input.value = "";
  error.value = "";
  if (file.size > 384 * 1024) {
    error.value = "Choose a logo up to 384 KiB.";
    return;
  }
  const mime = file.type || (/\.svg$/i.test(file.name) ? "image/svg+xml" : "");
  if (!["image/png", "image/jpeg", "image/gif", "image/webp", "image/svg+xml"].includes(mime)) {
    error.value = "Choose a PNG, JPEG, GIF, WebP or SVG logo.";
    return;
  }
  reading.value = true;
  try {
    const bytes = new Uint8Array(await file.arrayBuffer());
    const chunks: string[] = [];
    for (let start = 0; start < bytes.length; start += 8192) {
      chunks.push(String.fromCharCode(...bytes.subarray(start, start + 8192)));
    }
    filename.value = file.name;
    logo.value = "data:" + mime + ";base64," + btoa(chunks.join(""));
  } catch {
    error.value = "Could not read the logo.";
  } finally {
    reading.value = false;
  }
}
</script>
<template>
  <div class="logo-field">
    <span>Logo</span>
    <div class="logo-picker">
      <button class="button secondary small" type="button" :disabled="reading" @click="picker?.click()">
        <AppIcon name="folder" />Choose file…
      </button>
      <span class="logo-filename">{{ filename || (logo ? "Embedded logo" : "No file selected") }}</span>
      <input
        ref="picker"
        class="logo-input"
        type="file"
        accept="image/png,image/jpeg,image/gif,image/webp,image/svg+xml,.svg"
        :aria-label="label || 'Report logo'"
        :disabled="reading"
        @change="choose"
      />
    </div>
    <div v-if="logo" class="selected-logo">
      <img :src="logo" alt="Selected report logo" />
      <button
        class="button danger small"
        type="button"
        :disabled="reading"
        @click="
          logo = '';
          filename = '';
        "
      >
        <AppIcon name="trash" />Remove logo
      </button>
    </div>
    <p v-if="error" class="dialog-error" role="alert">{{ error }}</p>
  </div>
</template>
<style scoped>
.logo-field {
  display: grid;
  gap: 8px;
  min-inline-size: 0;
}
.logo-picker {
  display: flex;
  gap: 8px;
  align-items: center;
  min-inline-size: 0;
}
.logo-filename {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  color: var(--muted);
}
.logo-input {
  display: none;
}
.selected-logo {
  display: flex;
  align-items: center;
  gap: 8px;
}
img {
  max-inline-size: 120px;
  max-block-size: 56px;
  object-fit: contain;
  padding: 8px;
  background: var(--well);
  border: 1px solid var(--line);
  border-radius: 6px;
  box-shadow: inset 0 1px 3px color-mix(in srgb, var(--text) 10%, transparent);
}
</style>
