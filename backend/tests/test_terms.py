from compass_api.terms import parse_term


def test_calendar_year_form() -> None:
    assert parse_term("Fall 2024") == ("Fall 2024", (2024, 3))
    assert parse_term("الفصل الربيعي ٢٠٢٥") == ("Spring 2025", (2025, 1))


def test_kcst_academic_year_form() -> None:
    assert parse_term("Fall 2025-26") == ("Fall 2025-26", (2025, 3))
    assert parse_term("Spring 2026-27") == ("Spring 2026-27", (2027, 1))
    assert parse_term("summer 2025/2026") == ("Summer 2025-26", (2026, 2))


def test_academic_year_order() -> None:
    labels = ["Summer 2025-26", "Fall 2025-26", "Spring 2025-26", "Fall 2026-27"]
    keys = [parse_term(x) for x in labels]
    assert all(keys)
    ordered = [k[0] for k in sorted(keys, key=lambda k: k[1])]  # type: ignore[index]
    assert ordered == ["Fall 2025-26", "Spring 2025-26", "Summer 2025-26", "Fall 2026-27"]


def test_rejects_bad_labels() -> None:
    assert parse_term("Fall 2025-27") is None
    assert parse_term("Term 2025") is None
    assert parse_term("2025") is None
