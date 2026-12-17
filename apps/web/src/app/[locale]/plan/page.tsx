import { getTranslations, setRequestLocale } from "next-intl/server";
import { Card, Shell } from "@/components/Shell";
import type { Plan, PlanCourse } from "@/lib/api";
import { load } from "@/lib/load";

// Only the ECE plan has been supplied so far (register Q-ACAD-06). Other programs appear when KCST provides them.
const PLAN = "/v1/plans/EC/v_all";

function Requirements({ c, t }: { c: PlanCourse; t: (k: string) => string }) {
  if (c.requirements.length === 0) return <span className="text-muted">—</span>;
  return (
    <span dir="ltr" className="inline-flex flex-wrap gap-x-2">
      {c.requirements.map((r, i) => (
        <span key={i} title={t(r.relation)}>
          {r.relation === "corequisite" ? `${t("coreqShort")} ` : ""}
          {r.any_of.join(" / ")}
        </span>
      ))}
    </span>
  );
}

export default async function PlanPage({ params }: { params: Promise<{ locale: string }> }) {
  const { locale } = await params;
  setRequestLocale(locale);
  const t = await getTranslations("plan");
  const plan = await load<Plan>(PLAN);
  const isStudent = plan.groups.some((g) => g.done_credits !== null);
  return (
    <Shell current="plan">
      <h1 className="mb-1 text-2xl font-semibold">{t("title")}</h1>
      <p className="mb-1 font-medium">{locale === "ar" ? plan.program_name_ar : plan.program_name_en}</p>
      <p className="mb-5 text-sm text-muted">
        {t("total", { credits: Number(plan.total_credits_required ?? 0) })}
        {plan.total_is_derived ? ` ${t("derived")}` : ""}
      </p>
      {isStudent && !plan.grading_policy_confirmed ? <p className="mb-4 text-sm text-warning">{t("provisional")}</p> : null}
      <div className="grid gap-4">
        {plan.groups.map((g) => {
          const min = g.min_credits ? Number(g.min_credits) : null;
          const done = g.done_credits ? Number(g.done_credits) : 0;
          return (
            <Card key={g.code} title={t(`group.${g.code}`)}>
              <p className="mb-2 text-sm">
                {t(`kind.${g.kind}`)}
                {min !== null ? ` · ${t("minCredits", { credits: min })}` : ""}
                {isStudent && min !== null ? ` · ${t("doneCredits", { done, min })}` : ""}
              </p>
              {isStudent && min ? (
                <div
                  className="mb-3 h-2 rounded-full bg-surface-2"
                  role="progressbar"
                  aria-valuemin={0}
                  aria-valuemax={min}
                  aria-valuenow={Math.min(done, min)}
                  aria-label={t(`group.${g.code}`)}
                >
                  <div className="h-2 rounded-full bg-brand" style={{ width: `${Math.min(100, (done / min) * 100)}%` }} />
                </div>
              ) : null}
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead className="text-muted">
                    <tr>
                      <th className="py-1 text-start font-normal">{t("code")}</th>
                      <th className="py-1 text-start font-normal">{t("name")}</th>
                      <th className="py-1 text-start font-normal">{t("credits")}</th>
                      <th className="py-1 text-start font-normal">{t("requires")}</th>
                      {isStudent ? <th className="py-1 text-start font-normal">{t("status")}</th> : null}
                    </tr>
                  </thead>
                  <tbody>
                    {g.courses.map((c) => (
                      <tr key={c.code} className="border-t border-border">
                        <td className="py-2"><span dir="ltr">{c.code}</span></td>
                        <td className="py-2">{c.name_en}</td>
                        <td className="py-2"><span dir="ltr">{c.credit_units === null ? "—" : Number(c.credit_units)}</span></td>
                        <td className="py-2"><Requirements c={c} t={t} /></td>
                        {isStudent ? (
                          <td className="py-2">
                            {c.status === "done" ? (
                              <span className="font-medium text-brand">{t("done")}</span>
                            ) : c.status === "in_progress" ? (
                              <span>{t("inProgress")}</span>
                            ) : null}
                          </td>
                        ) : null}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Card>
          );
        })}
      </div>
      <p className="mt-4 text-xs text-muted">{t("source")}</p>
    </Shell>
  );
}
