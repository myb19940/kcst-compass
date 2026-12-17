"""GPA engine tests. Policy values are the UNCONFIRMED placeholder; tests check rule mechanics, not KCST facts."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal as D
from pathlib import Path

import pytest
from aaie.rules import (
    Attempt,
    PolicyError,
    RetakePolicy,
    cumulative_gpa,
    earned_credits,
    load_policy,
    required_for_target,
    satisfied_courses,
    scenario_gpa,
    semester_gpa,
)
from hypothesis import given
from hypothesis import strategies as st

ROOT = Path(__file__).resolve().parents[2]
BASE = load_policy(ROOT / "knowledge/academic-rules/kcst-grading-policy.PLACEHOLDER.yaml")
LATEST = replace(BASE, retake_policy=RetakePolicy.LATEST)
HIGHEST = replace(BASE, retake_policy=RetakePolicy.HIGHEST)
ALL = replace(BASE, retake_policy=RetakePolicy.ALL)


def att(code: str, grade: str | None, credits: str = "3", term: int = 1, done: bool = True) -> Attempt:
    return Attempt(code, D(credits), term, grade, completed=done, attempt_id=f"{code}-{term}")


def test_placeholder_is_flagged_unconfirmed() -> None:
    assert BASE.confirmed is False
    assert BASE.retake_policy is None


def test_basic_gpa_formula() -> None:
    r = cumulative_gpa(BASE, [att("MATH101", "A", "3"), att("PHYS101", "C", "4")])
    # (4*3 + 2*4) / 7 = 20/7 = 2.857...
    assert r.quality_points == D("20.0")
    assert r.gpa_credits == D("7")
    assert r.gpa == D("2.86")


def test_no_history_gpa_is_none_not_zero() -> None:  # Student A
    r = cumulative_gpa(BASE, [])
    assert r.gpa is None
    assert r.earned_credits == 0


def test_in_progress_courses_never_count() -> None:
    r = cumulative_gpa(BASE, [att("EE201", "A"), att("EE312", None, done=False)])
    assert r.gpa == D("4.00")
    assert r.gpa_credits == D("3")


def test_student_c_two_graded_six_transfer() -> None:
    graded = [att("CS101", "B"), att("MATH101", "A")]
    transfers = [att(f"GE10{i}", "T") for i in range(6)]
    allc = graded + transfers
    r = cumulative_gpa(BASE, allc)
    assert r.gpa == D("3.50")  # T excluded from GPA
    assert r.gpa_credits == D("6")
    assert r.earned_credits == D("24")  # 8 courses x 3 credits count toward graduation
    assert len(satisfied_courses(BASE, allc)) == 8


def test_student_d_foundation_pass_and_fail() -> None:
    hist = [att("FND-ENG", "P", "0"), att("FND-MATH", "FL", "0")]
    r = cumulative_gpa(BASE, hist)
    assert r.gpa is None  # no artificial GPA points
    assert satisfied_courses(BASE, hist) == {"FND-ENG"}


def test_exemption_satisfies_without_credit_or_points() -> None:
    hist = [att("FND-ENG", "EX", "3")]
    assert satisfied_courses(BASE, hist) == {"FND-ENG"}
    assert earned_credits(BASE, hist) == 0
    assert cumulative_gpa(BASE, hist).gpa is None


def test_student_e_edit_historical_grade_recomputes() -> None:
    hist = [att("CS101", "C"), att("MATH101", "A")]
    before = cumulative_gpa(BASE, hist)
    edited = [replace(hist[0], grade="A"), hist[1]]
    after = cumulative_gpa(BASE, edited)
    assert before.gpa == D("3.00")
    assert after.gpa == D("4.00")


def test_failed_course_counts_in_gpa_but_earns_no_credit() -> None:
    r = cumulative_gpa(BASE, [att("EE201", "F"), att("MATH101", "A")])
    assert r.gpa == D("2.00")
    assert r.earned_credits == D("3")


def test_retake_requires_confirmed_policy() -> None:
    with pytest.raises(PolicyError, match="retake policy is unconfirmed"):
        cumulative_gpa(BASE, [att("EE201", "F", term=1), att("EE201", "B", term=2)])


@pytest.mark.parametrize(
    ("policy", "expected_gpa", "expected_gpa_credits"),
    [(LATEST, D("2.00"), D("3")), (HIGHEST, D("3.00"), D("3")), (ALL, D("1.67"), D("9"))],
)
def test_retake_policies(policy, expected_gpa, expected_gpa_credits) -> None:  # type: ignore[no-untyped-def]
    hist = [att("EE201", "F", term=1), att("EE201", "B", term=2), att("EE201", "C", term=3)]
    r = cumulative_gpa(policy, hist)
    assert r.gpa == expected_gpa
    assert r.gpa_credits == expected_gpa_credits
    assert r.earned_credits == D("3")  # credits counted once


def test_semester_gpa_uses_only_that_term() -> None:
    hist = [att("A1", "A", term=1), att("B1", "C", term=2), att("B2", "B", term=2)]
    assert semester_gpa(BASE, hist, 2).gpa == D("2.50")
    assert semester_gpa(BASE, hist, 3).gpa is None


def test_scenario_and_target() -> None:
    hist = [att("A1", "C"), att("A2", "C")]  # 2.00 over 6 credits
    s = scenario_gpa(BASE, hist, [att("A3", "A", term=2)])
    assert s.gpa == D("2.67")
    t = required_for_target(BASE, hist, D("3.00"), D("6"))
    assert t.required_average_points == D("4.00")
    assert t.feasible
    assert not required_for_target(BASE, hist, D("3.50"), D("6")).feasible


def test_unknown_symbol_is_rejected() -> None:
    with pytest.raises(PolicyError, match="Unknown grade symbol"):
        cumulative_gpa(BASE, [att("X", "A+")])


letter = st.sampled_from(["A", "B", "C", "D", "F"])
nongpa = st.sampled_from(["T", "P", "FL", "EX", "W"])
credits = st.sampled_from(["1", "2", "3", "4"])


@st.composite
def histories(draw: st.DrawFn) -> list[Attempt]:
    n = draw(st.integers(0, 12))
    return [att(f"C{i}", draw(letter), draw(credits), term=draw(st.integers(1, 8))) for i in range(n)]


@given(histories(), st.randoms())
def test_property_order_independent(h: list[Attempt], rnd) -> None:  # type: ignore[no-untyped-def]
    shuffled = h[:]
    rnd.shuffle(shuffled)
    a, b = cumulative_gpa(BASE, h), cumulative_gpa(BASE, shuffled)
    assert (a.gpa, a.quality_points, a.gpa_credits, a.earned_credits) == (
        b.gpa,
        b.quality_points,
        b.gpa_credits,
        b.earned_credits,
    )


@given(histories(), st.lists(nongpa, max_size=6))
def test_property_non_gpa_symbols_never_change_gpa(h: list[Attempt], extra: list[str]) -> None:
    more = h + [att(f"N{i}", g) for i, g in enumerate(extra)]
    assert cumulative_gpa(BASE, more).gpa == cumulative_gpa(BASE, h).gpa


@given(histories())
def test_property_gpa_within_scale(h: list[Attempt]) -> None:
    g = cumulative_gpa(BASE, h).gpa
    assert g is None or D(0) <= g <= BASE.max_grade_points


def test_required_grade_rounds_up_so_target_is_reached() -> None:
    # Found by code review T-014: half-up rounding returned 3.58, which only reaches 3.497.
    hist = [att("A1", "B")]
    r = required_for_target(BASE, hist, D("3.5"), D("18"))
    assert r.required_average_points == D("3.59")
    achieved = (D("3") * 3 + r.required_average_points * 18) / 21  # type: ignore[operator]
    assert achieved >= D("3.5")
