import { getTranslations, setRequestLocale } from "next-intl/server";
import { Card, Shell } from "@/components/Shell";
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
      <h1 className="mb-2 text-2xl font-semibold">{t("title")}</h1>
      <p className="mb-5 text-sm text-muted">{t("source")}</p>
      {!term ? (
        <p className="text-muted">{t("noTimetable")}</p>
      ) : (
        <>
          <form className="mb-5 flex flex-wrap items-end gap-3 text-sm" role="search">
            <label className="flex flex-col gap-1">
              <span>{t("term")}</span>
              <select name="term" defaultValue={term.code} className="rounded-md border border-border bg-bg px-3 py-2">
                {terms.map((x) => (
                  <option key={x.code} value={x.code}>
                    {locale === "ar" ? x.name_ar : x.name_en}
                  </option>
                ))}
              </select>
            </label>
            <label className="flex min-w-56 flex-1 flex-col gap-1">
              <span>{t("search")}</span>
              <input
                name="q"
                defaultValue={q}
                placeholder={t("searchHint")}
                className="rounded-md border border-border bg-bg px-3 py-2"
              />
            </label>
            <label className="flex flex-col gap-1">
              <span>{t("day")}</span>
              <select name="day" defaultValue={day} className="rounded-md border border-border bg-bg px-3 py-2">
                <option value="">{t("anyDay")}</option>
                {TEACHING_DAYS.map((d) => (
                  <option key={d} value={d}>
                    {weekdayName(d, locale)}
                  </option>
                ))}
              </select>
            </label>
            <button className="rounded-md bg-brand px-4 py-2 text-brand-contrast">{t("show")}</button>
          </form>
          <p className="mb-3 text-sm text-muted">{t("count", { courses: byCourse.size, sections: sections.length })}</p>
          <div className="grid gap-4">
            {[...byCourse.entries()].map(([code, rows]) => (
              <Card key={code} title={`${code} · ${rows[0].course_name}`}>
                <div className="overflow-x-auto">
                  <table className="w-full text-sm">
                    <thead className="text-muted">
                      <tr>
                        <th className="py-1 text-start font-normal">{t("section")}</th>
                        <th className="py-1 text-start font-normal">{t("type")}</th>
                        <th className="py-1 text-start font-normal">{t("when")}</th>
                        <th className="py-1 text-start font-normal">{t("room")}</th>
                        <th className="py-1 text-start font-normal">{t("instructor")}</th>
                      </tr>
                    </thead>
                    <tbody>
                      {rows.map((s) => (
                        <tr key={`${s.component}-${s.section}`} className="border-t border-border align-top">
                          <td className="py-2"><span dir="ltr">{s.section}</span></td>
                          <td className="py-2">{t(`component.${s.component}`)}</td>
                          <td className="py-2">
                            {s.meetings.map((m, i) => (
                              <div key={i}>
                                {weekdayName(m.weekday, locale)}{" "}
                                <span dir="ltr">
                                  {hhmm(m.start_time)}–{hhmm(m.end_time)}
                                </span>
                              </div>
                            ))}
                          </td>
                          <td className="py-2">
                            <span dir="ltr">{[...new Set(s.meetings.map((m) => m.room ?? "—"))].join(", ")}</span>
                          </td>
                          <td className="py-2">{s.instructor ?? t("tba")}</td>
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
