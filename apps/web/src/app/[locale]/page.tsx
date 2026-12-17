import { getLocale, getTranslations, setRequestLocale } from "next-intl/server";
import { Card, PageHeader, Shell, Stat } from "@/components/Shell";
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
      <PageHeader
        title={t("hello", { name: displayName(me, locale) })}
        aside={
          <>
            {t("universityId")}: <span dir="ltr" className="num">{me.university_student_id ?? "—"}</span>
          </>
        }
      />
      <div className="grid gap-4 sm:grid-cols-3">
        <Stat label={t("currentGpa")} emphasis>
          <Link href="/gpa" className="num inline-block text-4xl font-bold tracking-tight text-brand hover:underline" dir="ltr">
            {gpaText}
          </Link>
        </Stat>
        <Stat label={t("nextLecture")}>
          <p className="text-muted">{t("notSet")}</p>
        </Stat>
        <Stat label={t("nextExam")}>
          <p className="text-muted">{t("notSet")}</p>
        </Stat>
      </div>
      <div className="mt-4 grid gap-4 sm:grid-cols-3">
        <div className="sm:col-span-2">
          <Card title={t("currentCourses")}>
            {courses.length === 0 ? (
              <p className="text-muted">
                {t("noCourses")} <Link href="/courses" className="font-medium text-brand underline underline-offset-2">{tc("add")}</Link>
              </p>
            ) : (
              <ul className="divide-y divide-border">
                {courses.map((c) => (
                  <li key={c.attempt_id} className="flex items-center justify-between gap-3 py-2.5 first:pt-0 last:pb-0">
                    <span>
                      <span dir="ltr" className="font-medium">{c.course_code}</span> · {c.course_name}
                    </span>
                    {c.section ? <span className="num text-sm text-muted">{c.section}</span> : null}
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
