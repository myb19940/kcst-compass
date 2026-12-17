import { getTranslations, setRequestLocale } from "next-intl/server";
import { Field } from "@/components/Shell";
import { devSignInEnabled } from "@/lib/session";
import { devSignInAction } from "../actions";

export default async function Login({ params }: { params: Promise<{ locale: string }> }) {
  setRequestLocale((await params).locale);
  const t = await getTranslations("login");
  return (
    <main id="main" className="mx-auto mt-16 max-w-sm px-4 sm:mt-24">
      {/* Official KCST logo goes here once supplied (register Q-BRAND-01). */}
      <h1 className="mb-1 flex items-baseline gap-2 text-3xl tracking-tight">
        <span className="font-bold text-brand">KCST</span>{" "}
        <span className="font-medium">Compass</span>
      </h1>
      <p className="mb-6 text-muted">{t("title")}</p>
      {devSignInEnabled() ? (
        <form action={devSignInAction} className="grid gap-4 rounded-xl border border-border bg-card p-5 shadow-card">
          <p className="rounded-lg bg-warning-soft px-3 py-2 text-sm text-warning">{t("dev")}</p>
          <Field name="subject" label={t("subject")} required dir="ltr" />
          <button className="btn btn-primary">{t("submit")}</button>
        </form>
      ) : (
        <p className="text-muted">{t("unavailable")}</p>
      )}
    </main>
  );
}
