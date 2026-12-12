import { fileURLToPath, URL } from "node:url";
import { defineConfig } from "vite";

import tailwindcss from "@tailwindcss/vite";
import vue from "@vitejs/plugin-vue";

const BACKEND = process.env.BACKEND_URL || "http://127.0.0.1:5000";

// https://vite.dev/config/
export default defineConfig({
  plugins: [vue(), tailwindcss()],
  server: {
    port: 8000,
    // В проде /api и /storage проксирует nginx, в dev - Vite.
    proxy: {
      "/api": BACKEND,
      "/storage": BACKEND,
    },
  },
  resolve: {
    alias: {
      "@": fileURLToPath(new URL("./src", import.meta.url)),
    },
  },
  test: {
    environment: "node",
    include: ["src/**/*.test.js"],
  },
});
