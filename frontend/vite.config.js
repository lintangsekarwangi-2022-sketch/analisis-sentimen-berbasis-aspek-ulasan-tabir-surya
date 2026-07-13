import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5175,
    proxy: {
      // semua panggilan /api diteruskan ke backend Flask di port 5004
      "/api": "http://localhost:5004",
    },
  },
});
