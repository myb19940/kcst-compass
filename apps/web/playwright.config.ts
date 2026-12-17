import { defineConfig } from "@playwright/test";

// Expects the API on :8000 and `next dev` on :3000 with the same COMPASS_JWT_DEV_SECRET, and a synthetic
// student whose auth subject is E2E_SUBJECT (default "e2e-student"). CHROME_PATH lets CI or a dev box reuse Chrome.
export default defineConfig({
  testDir: "e2e",
  use: {
    baseURL: process.env.E2E_BASE_URL ?? "http://localhost:3000",
    launchOptions: process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {},
  },
  projects: [
    { name: "desktop", use: { viewport: { width: 1280, height: 800 } } },
    { name: "mobile", use: { viewport: { width: 390, height: 844 }, isMobile: true } },
  ],
});
