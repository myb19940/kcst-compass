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
