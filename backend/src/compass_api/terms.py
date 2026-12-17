"""Semester labels -> chronological order.

KCST names terms by academic year, e.g. "Fall 2025-26", "Spring 2026-27" (calendar and timetable, register A5).
The API accepts that form (also "2025/26" and "2025-2026") and the plain "<Season> <Year>" form, in English or
Arabic, and stores a canonical English label. Unknown formats are rejected rather than guessed, because GPA retake
rules need a reliable order.

Academic year Y-(Y+1): Fall runs in calendar year Y, Spring and Summer in Y+1.
"""

from __future__ import annotations

import re

# Order within a calendar year: Spring, Summer, Fall (assumption A5, to confirm with KCST).
_SEASONS = {
    "spring": ("Spring", 1),
    "ربيع": ("Spring", 1),
    "الربيعي": ("Spring", 1),
    "summer": ("Summer", 2),
    "صيف": ("Summer", 2),
    "الصيفي": ("Summer", 2),
    "صيفي": ("Summer", 2),
    "fall": ("Fall", 3),
    "autumn": ("Fall", 3),
    "خريف": ("Fall", 3),
    "الخريفي": ("Fall", 3),
}
_YEAR = r"(\d{4})(?:\s*[-/]\s*(\d{2}|\d{4}))?"
_PATTERN = re.compile(rf"^\s*(?:الفصل\s+)?(?P<s1>\S+)\s+{_YEAR}\s*$|^\s*{_YEAR}\s+(?P<s2>\S+)\s*$", re.IGNORECASE)


def parse_term(label: str) -> tuple[str, tuple[int, int]] | None:
    """Return (canonical label, sort key) or None if the label is not recognised."""
    m = _PATTERN.match(label.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")))
    if not m:
        return None
    if m.group("s1"):
        season_raw, year_s, end_s = m.group("s1"), m.group(2), m.group(3)
    else:
        season_raw, year_s, end_s = m.group("s2"), m.group(4), m.group(5)
    season = _SEASONS.get(season_raw.lower())
    if season is None:
        return None
    name, idx = season
    year = int(year_s)
    if end_s is None:
        return f"{name} {year}", (year, idx)
    end = int(end_s) if len(end_s) == 4 else (year // 100) * 100 + int(end_s)
    if end != year + 1:
        return None
    calendar_year = year if name == "Fall" else year + 1
    return f"{name} {year}-{end % 100:02d}", (calendar_year, idx)
