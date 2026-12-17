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
      <header className="sticky top-0 z-10 border-b border-border bg-card shadow-card">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center gap-x-4 px-4 pt-3 xl:flex-nowrap xl:pb-3">
          {/* Official KCST logo goes here once supplied (register Q-BRAND-01). */}
          <Link href="/" dir="ltr" className="flex shrink-0 items-baseline gap-1.5 text-lg leading-none" aria-label="KCST Compass">
            <span className="font-bold tracking-tight text-brand">KCST</span>{" "}
            <span className="font-medium text-text">Compass</span>
          </Link>
          <nav className="order-last -mx-4 mt-2 w-[calc(100%+2rem)] overflow-x-auto px-4 pb-2 no-scrollbar xl:order-none xl:mx-0 xl:mt-0 xl:w-auto xl:flex-1 xl:min-w-0 xl:px-0 xl:pb-0">
            <ul className="flex w-max gap-1 text-sm xl:w-auto">
              {items.map((i) => {
                const active = current === i.key;
                return (
                  <li key={i.key}>
                    <Link
                      href={i.href}
                      aria-current={active ? "page" : undefined}
                      className={`inline-flex min-h-9 items-center whitespace-nowrap rounded-full px-2.5 transition-colors duration-150 ${
                        active
                          ? "bg-brand-soft font-semibold text-brand"
                          : "text-muted hover:bg-surface-2 hover:text-text"
                      }`}
                    >
                      {t(i.key)}
                    </Link>
                  </li>
                );
              })}
            </ul>
          </nav>
          <div className="ms-auto flex shrink-0 items-center gap-1 text-sm xl:ms-0">
            <Link
              href="/"
              locale={other}
              className="inline-flex min-h-9 items-center whitespace-nowrap rounded-full border border-border px-3 text-muted transition-colors duration-150 hover:bg-surface-2 hover:text-text"
            >
              {t("language")}
            </Link>
            <ThemeToggle label={t("theme")} />
            <form action={signOutAction}>
              <button className="inline-flex min-h-9 items-center whitespace-nowrap rounded-full px-3 text-muted transition-colors duration-150 hover:bg-surface-2 hover:text-text">
                {t("signOut")}
              </button>
            </form>
          </div>
        </div>
      </header>
      <main id="main" className="mx-auto max-w-6xl px-4 py-8">
        {children}
      </main>
    </>
  );
}

/** Page title + optional subtitle and trailing aside. Exactly one per page (renders the h1). */
export function PageHeader({
  title,
  subtitle,
  aside,
}: {
  title: string;
  subtitle?: React.ReactNode;
  aside?: React.ReactNode;
}) {
  return (
    <div className="mb-6 flex flex-wrap items-end justify-between gap-x-4 gap-y-2">
      <div className="min-w-0">
        <h1 className="text-2xl font-semibold tracking-tight">{title}</h1>
        {subtitle ? <p className="mt-1 text-sm text-muted">{subtitle}</p> : null}
      </div>
      {aside ? <div className="text-sm text-muted">{aside}</div> : null}
    </div>
  );
}

/** The single card level. Never nest a Card inside a Card; use dividers or surface-2 rows inside. */
export function Card({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <section className="min-w-0 rounded-xl border border-border bg-card p-5 shadow-card">
      <h2 className="mb-3 text-base font-semibold">{title}</h2>
      {children}
    </section>
  );
}

/** Stat tile: small label, large value. Same card level as Card. `emphasis` tints it with the brand-soft surface. */
export function Stat({
  label,
  children,
  emphasis,
}: {
  label: string;
  children: React.ReactNode;
  emphasis?: boolean;
}) {
  return (
    <section
      className={`rounded-xl border p-5 shadow-card ${
        emphasis ? "border-brand/30 bg-brand-soft" : "border-border bg-card"
      }`}
    >
      <h2 className="mb-2 text-sm font-medium text-muted">{label}</h2>
      {children}
    </section>
  );
}

const BADGE_TONES = {
  neutral: "bg-surface-2 text-muted",
  brand: "bg-brand-soft text-brand",
  success: "bg-success-soft text-success",
  warning: "bg-warning-soft text-warning",
  danger: "bg-danger-soft text-danger",
} as const;

export type BadgeTone = keyof typeof BADGE_TONES;

/** Status badge. Colour is never the only signal: always carries a text label. */
export function Badge({ tone = "neutral", children }: { tone?: BadgeTone; children: React.ReactNode }) {
  return (
    <span className={`inline-flex items-center whitespace-nowrap rounded-full px-2.5 py-0.5 text-xs font-medium ${BADGE_TONES[tone]}`}>
      {children}
    </span>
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
    <label className="flex flex-col gap-1.5 text-sm">
      <span className="font-medium">
        {label}
        {!required && optionalLabel ? <span className="font-normal text-muted"> ({optionalLabel})</span> : null}
      </span>
      <input name={name} required={required} className="input" {...rest} />
    </label>
  );
}
