import { getLocale, getTranslations, setRequestLocale } from "next-intl/server";
import { Card, Shell } from "@/components/Shell";
import { Link } from "@/i18n/navigation";
import type { Course, Gpa, Me } from "@/lib/api";
import { displayName } from "@/lib/format";
import { load, loadOrStatus } from "@/lib/load";

export default async function Home({ params }: { params: Promise<{ locale: string }> }) {
  setRequestLocale((await params).locale);
  const t = await getTranslations("home");
  const tc = await getTranslations("courses");
  const locale = await getLocale();
  const [me, courses, gpa] = await Promise.all([
    load<Me>(""),
    load<Course[]>("/courses"),
    loadOrStatus<Gpa>("/gpa"),
  ]);
  const gpaText = "gpa" in gpa ? (gpa.gpa ?? "—") : "—";
  return (
    <Shell current="home">
      <div className="mb-6 flex flex-wrap items-baseline justify-between gap-2">
        <h1 className="text-2xl font-semibold">{t("hello", { name: displayName(me, locale) })}</h1>
        <p className="text-sm text-muted">
          {t("universityId")}: <span dir="ltr">{me.university_student_id ?? "—"}</span>
        </p>
      </div>
      <div className="grid gap-4 sm:grid-cols-3">
        <Card title={t("nextLecture")}>
          <p className="text-muted">{t("notSet")}</p>
        </Card>
        <Card title={t("nextExam")}>
          <p className="text-muted">{t("notSet")}</p>
        </Card>
        <Card title={t("currentGpa")}>
          <Link href="/gpa" className="text-3xl font-semibold" dir="ltr">
            {gpaText}
          </Link>
        </Card>
      </div>
      <div className="mt-4 grid gap-4 sm:grid-cols-3">
        <div className="sm:col-span-2">
          <Card title={t("currentCourses")}>
            {courses.length === 0 ? (
              <p className="text-muted">
                {t("noCourses")} <Link href="/courses" className="text-brand underline">{tc("add")}</Link>
              </p>
            ) : (
              <ul className="divide-y divide-border">
                {courses.map((c) => (
                  <li key={c.attempt_id} className="flex justify-between gap-3 py-2">
                    <span>
                      <span dir="ltr" className="font-medium">{c.course_code}</span> · {c.course_name}
                    </span>
                    {c.section ? <span className="text-sm text-muted">{c.section}</span> : null}
                  </li>
                ))}
              </ul>
            )}
          </Card>
        </div>
        <div className="grid gap-4">
          <Card title={t("notifications")}>
            <p className="text-muted">{t("noNotifications")}</p>
          </Card>
          {/* Real emergency contacts must come from KCST (not invented). */}
          <Card title={t("emergency")}>
            <p className="text-muted">{t("notSet")}</p>
          </Card>
        </div>
      </div>
    </Shell>
  );
}
