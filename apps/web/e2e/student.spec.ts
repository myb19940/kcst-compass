import { expect, test, type Page } from "@playwright/test";

const SUBJECT = process.env.E2E_SUBJECT ?? "e2e-student";

async function signIn(page: Page, locale: "ar" | "en") {
  await page.goto(`/${locale}/login`);
  await page.locator('input[name="subject"]').fill(SUBJECT);
  await page.locator("form button").click();
  await page.waitForURL(new RegExp(`/${locale}$`));
}

test("Arabic is RTL and English is LTR", async ({ page }) => {
  await signIn(page, "ar");
  await expect(page.locator("html")).toHaveAttribute("dir", "rtl");
  await expect(page.locator("html")).toHaveAttribute("lang", "ar");
  await expect(page.getByRole("heading", { level: 1 })).toContainText("طالب تجريبي");
  await page.goto("/en");
  await expect(page.locator("html")).toHaveAttribute("dir", "ltr");
  await expect(page.getByRole("heading", { level: 1 })).toContainText("Test Student");
});

test("dark mode toggles and persists", async ({ page }) => {
  await signIn(page, "en");
  const before = await page.locator("html").getAttribute("data-theme");
  await page.getByRole("button", { name: "Theme" }).click();
  const after = await page.locator("html").getAttribute("data-theme");
  expect(after).not.toBe(before);
  await page.reload();
  await expect(page.locator("html")).toHaveAttribute("data-theme", after!);
  const bg = await page.evaluate(() => getComputedStyle(document.documentElement).backgroundColor);
  expect(bg).toBe(after === "dark" ? "rgb(22, 22, 22)" : "rgb(255, 255, 255)");
});

test("add a current course and a past course; GPA updates", async ({ page }, info) => {
  // Unique per project and run: the same code in another semester would be a retake, which the GPA
  // correctly refuses to compute until KCST confirms its retake policy.
  const tag = `${info.project.name === "mobile" ? "M" : "D"}${String(Date.now() % 10000).padStart(4, "0")}`;
  const code = `CS${tag}`;
  await signIn(page, "en");
  await page.goto("/en/courses");
  await page.locator('input[name="course_code"]').fill(code);
  await page.locator('input[name="course_name"]').fill("Data Structures");
  await page.getByRole("button", { name: "Add course" }).click();
  await expect(page.getByText(`${code}`).first()).toBeVisible();

  await page.goto("/en/history");
  await page.locator('input[name="course_code"]').fill(`MA${tag}`);
  await page.locator('input[name="course_name"]').fill("Calculus");
  await page.locator('input[name="credit_units"]').fill("3");
  await page.locator('input[name="final_grade"]').fill("A");
  await page.locator('input[name="term_label"]').fill(info.project.name === "mobile" ? "Spring 2025" : "Fall 2025");
  await page.getByRole("button", { name: "Add past course" }).click();
  await expect(page.getByRole("cell", { name: "Calculus" }).first()).toBeVisible();

  await page.goto("/en/gpa");
  await expect(page.getByText("provisional grading scale")).toBeVisible();
  await expect(page.locator("main p.text-3xl")).not.toHaveText("—");
});

test("signed-out visitors are sent to sign-in", async ({ page }) => {
  await page.goto("/en/gpa");
  await expect(page).toHaveURL(/\/en\/login$/);
});

test("academic calendar shows official KCST dates in both languages", async ({ page }) => {
  await signIn(page, "en");
  await page.goto("/en/calendar");
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("Academic calendar");
  await expect(page.getByText("Final exams for all students").first()).toBeVisible();
  await expect(page.getByText("Spring 2026-27")).toBeVisible();
  await expect(page.getByText("invigilation")).toHaveCount(0); // staff-only rows are hidden from students
  await page.goto("/ar/calendar");
  await expect(page.getByText("الاختبارات النهائية لجميع الطلبة").first()).toBeVisible();
});

test("timetable search finds sections with days, times and rooms", async ({ page }) => {
  await signIn(page, "en");
  await page.goto("/en/timetable");
  await page.getByLabel("Course, title or instructor").fill("BM111");
  await page.getByRole("button", { name: "Show" }).click();
  await expect(page).toHaveURL(/q=BM111/);
  const card = page.locator("section", { hasText: "BM111 · Introduction to Management" });
  await expect(card).toBeVisible();
  await expect(card.getByText("F-212").first()).toBeVisible();
  await expect(card.getByText("Monday").first()).toBeVisible();
});

test("study plan lists the ECE groups with prerequisites", async ({ page }) => {
  await signIn(page, "en");
  await page.goto("/en/plan");
  await expect(page.getByText("Electronics and Communications Engineering")).toBeVisible();
  await expect(page.getByText("Engineering (Required)")).toBeVisible();
  const row = page.getByRole("row", { name: /^MA102 Mathematics II/ });
  await expect(row).toContainText("MA101");
});

test("picking a catalog code fills the course name", async ({ page }) => {
  await signIn(page, "en");
  await page.goto("/en/history");
  await page.locator('input[name="course_code"]').fill("MA101");
  await expect(page.locator('input[name="course_name"]')).toHaveValue("Mathematics I");
  await expect(page.locator('input[name="credit_units"]')).toHaveValue("3");
});
