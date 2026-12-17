import { getTranslations, setRequestLocale } from "next-intl/server";
import { PageHeader, Shell, Stat } from "@/components/Shell";
import type { Gpa } from "@/lib/api";
import { loadOrStatus } from "@/lib/load";

export default async function GpaPage({ params }: { params: Promise<{ locale: string }> }) {
  setRequestLocale((await params).locale);
  const t = await getTranslations("gpa");
  const res = await loadOrStatus<Gpa>("/gpa");
  return (
    <Shell current="gpa">
      <PageHeader title={t("title")} />
      {"gpa" in res ? (
        <>
          <div className="grid gap-4 sm:grid-cols-3">
            <Stat label={t("cumulative")} emphasis>
              <p className="num text-3xl font-bold tracking-tight text-brand" dir="ltr">{res.gpa ?? "—"}</p>
              {res.gpa === null ? <p className="mt-1 text-sm text-muted">{t("none")}</p> : null}
            </Stat>
            <Stat label={t("gpaCredits")}>
              <p className="num text-2xl font-semibold" dir="ltr">{res.gpa_credits}</p>
            </Stat>
            <Stat label={t("earnedCredits")}>
              <p className="num text-2xl font-semibold" dir="ltr">{res.earned_credits}</p>
            </Stat>
          </div>
          {!res.policy_confirmed ? (
            <p className="mt-4 rounded-lg bg-warning-soft px-4 py-3 text-sm text-warning">{t("placeholder")}</p>
          ) : null}
        </>
      ) : (
        <p className="rounded-lg bg-warning-soft px-4 py-3 text-warning">
          {res.code === "retake_policy_open"
            ? t("retake")
            : res.code === "missing_credits"
              ? t("missingCredits")
              : res.code === "term_order_unknown"
                ? t("termOrder")
                : t("unavailable")}
        </p>
      )}
    </Shell>
  );
}
