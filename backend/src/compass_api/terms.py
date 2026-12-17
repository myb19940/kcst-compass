"""Semester labels -> chronological order.

KCST's official term naming is still OPEN (register Q-ACAD-10). Until then the API accepts
"<Season> <Year>" in English or Arabic and stores a canonical English label. Unknown formats are rejected rather
than guessed, because GPA retake rules need a reliable order.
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
_PATTERN = re.compile(r"^\s*(?:الفصل\s+)?(\S+)\s+(\d{4})\s*$|^\s*(\d{4})\s+(\S+)\s*$", re.IGNORECASE)


def parse_term(label: str) -> tuple[str, tuple[int, int]] | None:
    """Return (canonical label, sort key) or None if the label is not recognised."""
    m = _PATTERN.match(label.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")))
    if not m:
        return None
    season_raw, year = (m.group(1), m.group(2)) if m.group(1) else (m.group(4), m.group(3))
    season = _SEASONS.get(season_raw.lower())
    if season is None:
        return None
    name, idx = season
    return f"{name} {year}", (int(year), idx)
