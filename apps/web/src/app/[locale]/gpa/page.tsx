import { getTranslations, setRequestLocale } from "next-intl/server";
import { Card, Shell } from "@/components/Shell";
import type { Gpa } from "@/lib/api";
import { loadOrStatus } from "@/lib/load";

export default async function GpaPage({ params }: { params: Promise<{ locale: string }> }) {
  setRequestLocale((await params).locale);
  const t = await getTranslations("gpa");
  const res = await loadOrStatus<Gpa>("/gpa");
  return (
    <Shell current="gpa">
      <h1 className="mb-5 text-2xl font-semibold">{t("title")}</h1>
      {"gpa" in res ? (
        <>
          <div className="grid gap-4 sm:grid-cols-3">
            <Card title={t("cumulative")}>
              <p className="text-3xl font-semibold" dir="ltr">{res.gpa ?? "—"}</p>
              {res.gpa === null ? <p className="text-sm text-muted">{t("none")}</p> : null}
            </Card>
            <Card title={t("gpaCredits")}>
              <p className="text-xl" dir="ltr">{res.gpa_credits}</p>
            </Card>
            <Card title={t("earnedCredits")}>
              <p className="text-xl" dir="ltr">{res.earned_credits}</p>
            </Card>
          </div>
          {!res.policy_confirmed ? <p className="mt-4 text-sm text-warning">{t("placeholder")}</p> : null}
        </>
      ) : (
        <p className="text-warning">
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
