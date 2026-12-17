/** Formatting helpers. GPA "null" is shown as an explanatory state, never as 0.00. */
export function displayName(me: { display_name_ar: string | null; display_name_en: string | null }, locale: string) {
  return (locale === "ar" ? me.display_name_ar ?? me.display_name_en : me.display_name_en ?? me.display_name_ar) ?? "";
}

export function groupByTerm<T extends { term_label: string | null }>(items: T[]): [string, T[]][] {
  const groups = new Map<string, T[]>();
  for (const it of items) {
    const key = it.term_label ?? "—";
    groups.set(key, [...(groups.get(key) ?? []), it]);
  }
  return [...groups.entries()];
}

const intlLocale = (locale: string) => (locale === "ar" ? "ar-KW-u-nu-latn" : "en-GB");

/** Dates from the API are calendar dates (no time zone); format them as such. */
export function formatDate(iso: string, locale: string, withWeekday = false): string {
  const [y, m, d] = iso.split("-").map(Number);
  return new Intl.DateTimeFormat(intlLocale(locale), {
    day: "numeric",
    month: "short",
    year: "numeric",
    weekday: withWeekday ? "short" : undefined,
    timeZone: "UTC",
  }).format(new Date(Date.UTC(y, m - 1, d)));
}

export function formatRange(start: string | null, end: string, locale: string): string {
  if (!start || start === end) return formatDate(end, locale);
  return `${formatDate(start, locale)} – ${formatDate(end, locale)}`;
}

/** 0 = Sunday ... 6 = Saturday (KCST teaching week is Sunday–Thursday). */
export function weekdayName(day: number, locale: string): string {
  return new Intl.DateTimeFormat(intlLocale(locale), { weekday: "long", timeZone: "UTC" }).format(
    new Date(Date.UTC(2023, 0, 1 + day)), // 1 Jan 2023 was a Sunday
  );
}

export const hhmm = (t: string) => t.slice(0, 5);

/** Today's date in Kuwait as YYYY-MM-DD. */
export function todayInKuwait(now = new Date()): string {
  return new Intl.DateTimeFormat("en-CA", { timeZone: "Asia/Kuwait" }).format(now);
}
