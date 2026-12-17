"use client";

import type { CatalogCourse } from "@/lib/api";

/**
 * Course-code input with suggestions from the KCST catalog (assisted entry, REQ-032).
 * Picking a known code fills the course name and credits only when those fields are still empty,
 * so nothing the student typed is overwritten. Unknown codes are still accepted.
 */
export function CatalogCode({
  catalog,
  label,
  hint,
  placeholder,
}: {
  catalog: CatalogCourse[];
  label: string;
  hint: string;
  placeholder?: string;
}) {
  const byCode = new Map(catalog.map((c) => [c.code, c]));
  function onChange(e: React.ChangeEvent<HTMLInputElement>) {
    const c = byCode.get(e.currentTarget.value.toUpperCase().replace(/[\s-]/g, ""));
    const form = e.currentTarget.form;
    if (!c || !form) return;
    const fill = (name: string, value: string | null) => {
      const el = form.elements.namedItem(name);
      if (el instanceof HTMLInputElement && !el.value && value !== null) el.value = value;
    };
    fill("course_name", c.name_en);
    fill("credit_units", c.credit_units === null ? null : String(Number(c.credit_units)));
  }
  return (
    <label className="flex flex-col gap-1 text-sm">
      <span>{label}</span>
      <input
        name="course_code"
        required
        dir="ltr"
        autoComplete="off"
        list="kcst-catalog"
        placeholder={placeholder}
        aria-describedby="kcst-catalog-hint"
        onChange={onChange}
        className="rounded-md border border-border bg-bg px-3 py-2 text-text"
      />
      <span id="kcst-catalog-hint" className="text-xs text-muted">
        {hint}
      </span>
      <datalist id="kcst-catalog">
        {catalog.map((c) => (
          <option key={c.code} value={c.code}>
            {c.name_en}
          </option>
        ))}
      </datalist>
    </label>
  );
}
