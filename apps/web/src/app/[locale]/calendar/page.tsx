import { getTranslations, setRequestLocale } from "next-intl/server";
import { Badge, Card, PageHeader, Shell, type BadgeTone } from "@/components/Shell";
import type { CalendarEvent, Term } from "@/lib/api";
import { formatRange, todayInKuwait } from "@/lib/format";
import { load } from "@/lib/load";

const SEASONS = ["fall", "spring", "summer"] as const;
const TONE: Record<string, BadgeTone> = {
  exams: "brand",
  holiday: "success",
  break: "neutral",
  deadline: "warning",
};

export default async function CalendarPage({ params }: { params: Promise<{ locale: string }> }) {
  const { locale } = await params;
  setRequestLocale(locale);
  const t = await getTranslations("calendar");
  const [events, terms] = await Promise.all([load<CalendarEvent[]>("/v1/calendar"), load<Term[]>("/v1/terms")]);
  const today = todayInKuwait();
  const years = [...new Set(events.map((e) => e.academic_year))].sort().reverse();
  const upcoming = terms.filter((x) => x.starts_on && x.starts_on > today);
  return (
    <Shell current="calendar">
      <PageHeader title={t("title")} subtitle={t("source")} />
      {upcoming.length > 0 ? (
        <div className="mb-6">
          <Card title={t("nextTerm")}>
            {upcoming.map((x) => (
              <p key={x.code} className="font-medium">
                <span dir="ltr">{locale === "ar" ? x.name_ar : x.name_en}</span>
                <span className="text-muted"> · {formatRange(x.starts_on, x.ends_on ?? x.starts_on!, locale)}</span>
              </p>
            ))}
            <p className="mt-1 text-sm text-muted">{t("nextTermNote")}</p>
          </Card>
        </div>
      ) : null}
      {years.map((y) => (
        <section key={y} className="mb-8">
          <h2 className="mb-3 text-lg font-semibold tracking-tight" dir="ltr">
            {t("year", { year: y })}
          </h2>
          <div className="grid gap-4">
            {SEASONS.map((s) => {
              const rows = events.filter((e) => e.academic_year === y && e.season === s);
              if (rows.length === 0) return null;
              return (
                <Card key={s} title={`${t(`season.${s}`)} ${y}`}>
                  <ul className="divide-y divide-border text-sm">
                    {rows.map((e, i) => {
                      const past = e.ends_on < today;
                      return (
                        <li key={i} className={`flex flex-wrap items-baseline gap-x-3 gap-y-1 py-2.5 first:pt-0 last:pb-0 ${past ? "opacity-70" : ""}`}>
                          <span className="num w-full shrink-0 text-muted sm:w-56">
                            {e.starts_on === null ? t("until", { date: formatRange(null, e.ends_on, locale) }) : formatRange(e.starts_on, e.ends_on, locale)}
                          </span>
                          <span className="flex-1">{locale === "ar" ? (e.title_ar ?? e.title_en) : e.title_en}</span>
                          <Badge tone={TONE[e.category] ?? "neutral"}>{t(`category.${e.category}`)}</Badge>
                        </li>
                      );
                    })}
                  </ul>
                </Card>
              );
            })}
          </div>
        </section>
      ))}
      <p className="text-xs text-muted">{t("disclaimer")}</p>
    </Shell>
  );
}
