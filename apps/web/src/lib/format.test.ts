import { describe, expect, it } from "vitest";
import { displayName, groupByTerm } from "./format";

describe("displayName", () => {
  it("prefers Arabic name in Arabic and falls back", () => {
    expect(displayName({ display_name_ar: "محمد", display_name_en: "Mohammad" }, "ar")).toBe("محمد");
    expect(displayName({ display_name_ar: null, display_name_en: "Mohammad" }, "ar")).toBe("Mohammad");
    expect(displayName({ display_name_ar: "محمد", display_name_en: null }, "en")).toBe("محمد");
  });
});

describe("groupByTerm", () => {
  it("keeps semester order and groups courses", () => {
    const g = groupByTerm([
      { term_label: "Fall 2025", c: 1 },
      { term_label: "Spring 2026", c: 2 },
      { term_label: "Fall 2025", c: 3 },
    ]);
    expect(g.map(([t, xs]) => [t, xs.length])).toEqual([["Fall 2025", 2], ["Spring 2026", 1]]);
  });
});
