import { getTranslations, setRequestLocale } from "next-intl/server";
import { AddForm } from "@/components/AddForm";
import { Card, Field, Shell } from "@/components/Shell";
import type { CatalogCourse, HistoryItem } from "@/lib/api";
import { groupByTerm } from "@/lib/format";
import { load } from "@/lib/load";
import { CatalogCode } from "@/components/CatalogCode";
import { addHistoryAction } from "../actions";

export default async function History({ params }: { params: Promise<{ locale: string }> }) {
  setRequestLocale((await params).locale);
  const t = await getTranslations("history");
  const tc = await getTranslations("courses");
  const tcm = await getTranslations("common");
  const [items, catalog] = await Promise.all([load<HistoryItem[]>("/history"), load<CatalogCourse[]>("/v1/catalog/courses")]);
  return (
    <Shell current="history">
      <h1 className="mb-5 text-2xl font-semibold">{t("title")}</h1>
      {items.length === 0 ? (
        <p className="mb-6 text-muted">{t("empty")}</p>
      ) : (
        <div className="mb-6 grid gap-4">
          {groupByTerm(items).map(([term, rows]) => (
            <Card key={term} title={term}>
              <table className="w-full text-sm">
                <thead className="text-muted">
                  <tr>
                    <th className="py-1 text-start font-normal">{tc("code")}</th>
                    <th className="py-1 text-start font-normal">{tc("name")}</th>
                    <th className="py-1 text-start font-normal">{tc("credits")}</th>
                    <th className="py-1 text-start font-normal">{t("grade")}</th>
                  </tr>
                </thead>
                <tbody>
                  {rows.map((r) => (
                    <tr key={r.attempt_id} className="border-t border-border">
                      <td className="py-2"><span dir="ltr">{r.course_code}</span></td>
                      <td className="py-2">{r.course_name}</td>
                      <td className="py-2"><span dir="ltr">{r.credit_units ?? "—"}</span></td>
                      <td className="py-2 font-medium"><span dir="ltr">{r.final_grade ?? "—"}</span></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </Card>
          ))}
        </div>
      )}
      <Card title={t("add")}>
        <AddForm
          action={addHistoryAction}
          submitLabel={t("add")}
          messages={{ duplicate: t("duplicate"), invalid: t("invalid"), generic: tcm("error"), inMyCourses: t("inMyCourses") }}
        >
          <CatalogCode catalog={catalog} label={tc("code")} hint={tc("catalogHint")} />
          <Field name="course_name" label={tc("name")} required />
          <Field name="credit_units" label={tc("credits")} required type="number" min={0} max={12} step="0.5" dir="ltr" />
          <Field name="final_grade" label={t("grade")} required dir="ltr" maxLength={4} />
          <Field name="term_label" label={t("term")} required placeholder={t("termHint")} />
        </AddForm>
      </Card>
    </Shell>
  );
}
