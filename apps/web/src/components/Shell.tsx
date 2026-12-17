import { getLocale, getTranslations } from "next-intl/server";
import { Link } from "@/i18n/navigation";
import { ThemeToggle } from "./ThemeToggle";
import { signOutAction } from "@/app/[locale]/actions";

export async function Shell({ children, current }: { children: React.ReactNode; current: string }) {
  const t = await getTranslations("nav");
  const locale = await getLocale();
  const other = locale === "ar" ? "en" : "ar";
  const items = [
    { href: "/", key: "home" },
    { href: "/courses", key: "courses" },
    { href: "/history", key: "history" },
    { href: "/gpa", key: "gpa" },
    { href: "/plan", key: "plan" },
    { href: "/timetable", key: "timetable" },
    { href: "/calendar", key: "calendar" },
  ] as const;
  return (
    <>
      <header className="border-b border-border bg-card">
        <nav className="mx-auto flex max-w-5xl flex-wrap items-center gap-x-5 gap-y-2 px-4 py-3">
          {/* Official KCST logo goes here once supplied (register Q-BRAND-01). */}
          <span className="font-semibold text-brand">KCST Compass</span>
          <ul className="flex flex-wrap gap-4 text-sm">
            {items.map((i) => (
              <li key={i.key}>
                <Link
                  href={i.href}
                  aria-current={current === i.key ? "page" : undefined}
                  className={current === i.key ? "font-semibold text-brand" : "text-muted hover:text-text"}
                >
                  {t(i.key)}
                </Link>
              </li>
            ))}
          </ul>
          <div className="ms-auto flex items-center gap-3 text-sm">
            <Link href="/" locale={other} className="text-muted hover:text-text">
              {t("language")}
            </Link>
            <ThemeToggle label={t("theme")} />
            <form action={signOutAction}>
              <button className="text-muted hover:text-text">{t("signOut")}</button>
            </form>
          </div>
        </nav>
      </header>
      <main id="main" className="mx-auto max-w-5xl px-4 py-6">
        {children}
      </main>
    </>
  );
}

export function Card({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <section className="rounded-xl border border-border bg-card p-4">
      <h2 className="mb-2 text-sm text-muted">{title}</h2>
      {children}
    </section>
  );
}

export function Field({
  name,
  label,
  required,
  optionalLabel,
  ...rest
}: { name: string; label: string; required?: boolean; optionalLabel?: string } & React.InputHTMLAttributes<HTMLInputElement>) {
  return (
    <label className="flex flex-col gap-1 text-sm">
      <span>
        {label}
        {!required && optionalLabel ? <span className="text-muted"> ({optionalLabel})</span> : null}
      </span>
      <input
        name={name}
        required={required}
        className="rounded-md border border-border bg-bg px-3 py-2 text-text"
        {...rest}
      />
    </label>
  );
}
