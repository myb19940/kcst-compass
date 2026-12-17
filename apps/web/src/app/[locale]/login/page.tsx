import { getTranslations, setRequestLocale } from "next-intl/server";
import { Field } from "@/components/Shell";
import { devSignInEnabled } from "@/lib/session";
import { devSignInAction } from "../actions";

export default async function Login({ params }: { params: Promise<{ locale: string }> }) {
  setRequestLocale((await params).locale);
  const t = await getTranslations("login");
  return (
    <main id="main" className="mx-auto mt-20 max-w-sm px-4">
      <h1 className="mb-1 text-2xl font-semibold text-brand">KCST Compass</h1>
      <p className="mb-6 text-muted">{t("title")}</p>
      {devSignInEnabled() ? (
        <form action={devSignInAction} className="grid gap-3 rounded-xl border border-border bg-card p-4">
          <p className="text-sm text-warning">{t("dev")}</p>
          <Field name="subject" label={t("subject")} required dir="ltr" />
          <button className="rounded-md bg-brand px-4 py-2 text-sm font-medium text-brand-contrast">{t("submit")}</button>
        </form>
      ) : (
        <p className="text-muted">{t("unavailable")}</p>
      )}
    </main>
  );
}
