import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import path from "path";

export default defineConfig({
  base: "./",
  plugins: [react()],
  resolve: {
    alias: {
      "@": path.resolve(__dirname, "./"),
    },
  },
  server: {
    port: 3000,
    open: "/demo.html",
  },
  build: {
    rollupOptions: {
      input: path.resolve(__dirname, "demo.html"),
    },
    outDir: "dist-react",
  },
});
