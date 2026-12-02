import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// base "./" so the built screen works both behind the API and under the Pages demo (docs/app/)
export default defineConfig({
  plugins: [react()],
  base: "./",
  server: { proxy: { "/api": "http://localhost:8000" } },
});
