import { describe, expect, it } from "vitest";
import { displayName, groupByTerm, formatDate, formatRange, weekdayName, todayInKuwait } from "./format";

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

describe("calendar formatting", () => {
  it("formats date-only values without shifting the day", () => {
    expect(formatDate("2026-01-04", "en")).toBe("4 Jan 2026");
    expect(formatRange("2026-01-04", "2026-01-11", "en")).toBe("4 Jan 2026 – 11 Jan 2026");
    expect(formatRange(null, "2025-09-14", "en")).toBe(formatDate("2025-09-14", "en"));
  });
  it("names weekdays from Sunday = 0", () => {
    expect(weekdayName(0, "en")).toBe("Sunday");
    expect(weekdayName(4, "en")).toBe("Thursday");
    expect(weekdayName(0, "ar")).toBe("الأحد");
  });
  it("gives today's date in Kuwait", () => {
    expect(todayInKuwait(new Date("2026-12-17T22:30:00Z"))).toBe("2026-12-18");
  });
});
