import { getTranslations, setRequestLocale } from "next-intl/server";
import { AddForm } from "@/components/AddForm";
import { Card, Field, PageHeader, Shell } from "@/components/Shell";
import type { CatalogCourse, Course } from "@/lib/api";
import { load } from "@/lib/load";
import { CatalogCode } from "@/components/CatalogCode";
import { addCourseAction } from "../actions";

export default async function Courses({ params }: { params: Promise<{ locale: string }> }) {
  setRequestLocale((await params).locale);
  const t = await getTranslations("courses");
  const tcm = await getTranslations("common");
  const [courses, catalog] = await Promise.all([load<Course[]>("/courses"), load<CatalogCourse[]>("/v1/catalog/courses")]);
  return (
    <Shell current="courses">
      <PageHeader title={t("title")} subtitle={t("intro")} />
      {courses.length === 0 ? (
        <p className="mb-8 text-muted">{t("empty")}</p>
      ) : (
        <ul className="mb-8 grid gap-4 sm:grid-cols-2">
          {courses.map((c) => (
            <li key={c.attempt_id} className="rounded-xl border border-border bg-card p-5 shadow-card">
              <p className="font-semibold">
                <span dir="ltr">{c.course_code}</span> · {c.course_name}
              </p>
              <p className="mt-0.5 text-sm text-muted">
                {[c.section, c.instructor, c.credit_units].filter(Boolean).join(" · ") || "\u00a0"}
              </p>
              <div className="mt-3 flex gap-4 border-t border-border pt-3 text-sm">
                {/* Grades and Details pages arrive in M2 (grade tracking). */}
                <span className="font-medium text-brand">{t("grades")}</span>
                <span className="text-muted">{t("details")}</span>
              </div>
            </li>
          ))}
        </ul>
      )}
      <Card title={t("add")}>
        <AddForm
          action={addCourseAction}
          submitLabel={t("add")}
          messages={{ duplicate: t("duplicate"), invalid: t("invalid"), generic: tcm("error") }}
        >
          <CatalogCode catalog={catalog} label={t("code")} hint={t("catalogHint")} placeholder="EE312" />
          <Field name="course_name" label={t("name")} required />
          <Field name="section" label={t("section")} optionalLabel={t("optional")} dir="ltr" />
          <Field name="instructor" label={t("instructor")} optionalLabel={t("optional")} />
          <Field name="credit_units" label={t("credits")} optionalLabel={t("optional")} type="number" min={0} max={12} step="0.5" dir="ltr" />
        </AddForm>
      </Card>
    </Shell>
  );
}
