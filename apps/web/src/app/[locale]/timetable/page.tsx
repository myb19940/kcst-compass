import { getTranslations, setRequestLocale } from "next-intl/server";
import { Card, PageHeader, Shell } from "@/components/Shell";
import type { Section, Term } from "@/lib/api";
import { hhmm, weekdayName } from "@/lib/format";
import { load } from "@/lib/load";

const TEACHING_DAYS = [0, 1, 2, 3, 4];

type Search = { term?: string; q?: string; day?: string };

export default async function TimetablePage({
  params,
  searchParams,
}: {
  params: Promise<{ locale: string }>;
  searchParams: Promise<Search>;
}) {
  const { locale } = await params;
  setRequestLocale(locale);
  const t = await getTranslations("timetable");
  const sp = await searchParams;
  const terms = (await load<Term[]>("/v1/terms")).filter((x) => x.timetable_published);
  const term = terms.find((x) => x.code === sp.term) ?? terms[terms.length - 1];
  const q = (sp.q ?? "").slice(0, 60);
  const day = sp.day && /^[0-6]$/.test(sp.day) ? sp.day : "";
  const query = new URLSearchParams({ term: term?.code ?? "" });
  if (q) query.set("q", q);
  if (day) query.set("weekday", day);
  const sections = term ? await load<Section[]>(`/v1/timetable?${query}`) : [];
  const byCourse = new Map<string, Section[]>();
  for (const s of sections) byCourse.set(s.course_code, [...(byCourse.get(s.course_code) ?? []), s]);

  return (
    <Shell current="timetable">
      <PageHeader title={t("title")} subtitle={t("source")} />
      {!term ? (
        <p className="text-muted">{t("noTimetable")}</p>
      ) : (
        <>
          <form className="mb-5 flex flex-wrap items-end gap-3 text-sm" role="search">
            <label className="flex flex-col gap-1.5">
              <span className="font-medium">{t("term")}</span>
              <select name="term" defaultValue={term.code} className="input">
                {terms.map((x) => (
                  <option key={x.code} value={x.code}>
                    {locale === "ar" ? x.name_ar : x.name_en}
                  </option>
                ))}
              </select>
            </label>
            <label className="flex min-w-56 flex-1 flex-col gap-1.5">
              <span className="font-medium">{t("search")}</span>
              <input name="q" defaultValue={q} placeholder={t("searchHint")} className="input" />
            </label>
            <label className="flex flex-col gap-1.5">
              <span className="font-medium">{t("day")}</span>
              <select name="day" defaultValue={day} className="input">
                <option value="">{t("anyDay")}</option>
                {TEACHING_DAYS.map((d) => (
                  <option key={d} value={d}>
                    {weekdayName(d, locale)}
                  </option>
                ))}
              </select>
            </label>
            <button className="btn btn-primary">{t("show")}</button>
          </form>
          <p className="mb-4 text-sm text-muted">{t("count", { courses: byCourse.size, sections: sections.length })}</p>
          <div className="grid gap-4">
            {[...byCourse.entries()].map(([code, rows]) => (
              <Card key={code} title={`${code} · ${rows[0].course_name}`}>
                <div className="table-wrap">
                  <table className="data-table">
                    <thead>
                      <tr>
                        <th>{t("section")}</th>
                        <th>{t("type")}</th>
                        <th>{t("when")}</th>
                        <th>{t("room")}</th>
                        <th>{t("instructor")}</th>
                      </tr>
                    </thead>
                    <tbody>
                      {rows.map((s) => (
                        <tr key={`${s.component}-${s.section}`}>
                          <td className="num font-medium"><span dir="ltr">{s.section}</span></td>
                          <td>{t(`component.${s.component}`)}</td>
                          <td className="num">
                            {s.meetings.map((m, i) => (
                              <div key={i}>
                                {weekdayName(m.weekday, locale)}{" "}
                                <span dir="ltr">
                                  {hhmm(m.start_time)}–{hhmm(m.end_time)}
                                </span>
                              </div>
                            ))}
                          </td>
                          <td className="num">
                            <span dir="ltr">{[...new Set(s.meetings.map((m) => m.room ?? "—"))].join(", ")}</span>
                          </td>
                          <td>{s.instructor ?? t("tba")}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </Card>
            ))}
          </div>
        </>
      )}
    </Shell>
  );
}
