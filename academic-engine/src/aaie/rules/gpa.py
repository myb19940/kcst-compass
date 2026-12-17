"""Deterministic GPA and credit calculation (REQ-035..038). No LLM, no I/O.

GPA = total eligible quality points / total eligible GPA credit units
Quality points = grade points x credit units

Rules applied here:
- Only completed attempts with a symbol whose policy entry has counts_in_gpa contribute to GPA.
  T, Pass/Fail, exemptions, withdrawals contribute nothing (no artificial points).
- In-progress attempts are ignored (partial results are never a final grade).
- Earned credits are counted once per course, however many attempts exist.
- Cumulative GPA applies the policy's retake rule; semester GPA uses every GPA attempt of that term.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from decimal import ROUND_CEILING, Decimal

from aaie.rules.policy import GradingPolicy, PolicyError, RetakePolicy

ZERO = Decimal(0)


@dataclass(frozen=True, slots=True)
class Attempt:
    course_code: str
    credits: Decimal
    term_order: int  # chronological ordering of terms (higher = later)
    grade: str | None  # None while in progress
    completed: bool = True
    attempt_id: str = ""

    def __post_init__(self) -> None:
        if self.credits < 0:
            raise ValueError("credits must be non-negative")
        if self.completed and self.grade is None:
            raise ValueError(f"completed attempt of {self.course_code} needs a grade")


@dataclass(frozen=True, slots=True)
class GpaResult:
    gpa: Decimal | None  # None when there are no GPA credits (never shown as 0.00)
    quality_points: Decimal
    gpa_credits: Decimal
    earned_credits: Decimal
    counted_attempt_ids: tuple[str, ...] = field(default=())


def _gpa(policy: GradingPolicy, qp: Decimal, credits: Decimal) -> Decimal | None:
    return policy.round_gpa(qp / credits) if credits > 0 else None


def _completed(attempts: Iterable[Attempt]) -> list[Attempt]:
    return [a for a in attempts if a.completed and a.grade is not None]


def gpa_attempts_for_cumulative(policy: GradingPolicy, attempts: Sequence[Attempt]) -> list[Attempt]:
    """Select the attempts whose grades count in cumulative GPA, per the retake policy."""
    by_course: dict[str, list[Attempt]] = defaultdict(list)
    for a in _completed(attempts):
        assert a.grade is not None
        if policy.symbol(a.grade).counts_in_gpa:
            by_course[a.course_code].append(a)
    chosen: list[Attempt] = []
    for code, group in by_course.items():
        if len(group) == 1:
            chosen.extend(group)
            continue
        rp = policy.retake_policy
        if rp is None:
            raise PolicyError(f"{code} has {len(group)} graded attempts but the retake policy is unconfirmed")
        if rp is RetakePolicy.ALL:
            chosen.extend(group)
        elif rp is RetakePolicy.LATEST:
            chosen.append(max(group, key=lambda a: a.term_order))
        else:  # HIGHEST; ties broken by latest
            chosen.append(max(group, key=lambda a: (_points(policy, a), a.term_order)))
    return chosen


def _points(policy: GradingPolicy, a: Attempt) -> Decimal:
    assert a.grade is not None
    pts = policy.symbol(a.grade).grade_points
    assert pts is not None
    return pts


def earned_credits(policy: GradingPolicy, attempts: Sequence[Attempt]) -> Decimal:
    """Credits earned toward graduation, counted once per course (includes T and Pass when the policy says so)."""
    best: dict[str, Decimal] = {}
    for a in _completed(attempts):
        assert a.grade is not None
        if policy.symbol(a.grade).earns_credit:
            best[a.course_code] = max(best.get(a.course_code, ZERO), a.credits)
    return sum(best.values(), ZERO)


def cumulative_gpa(policy: GradingPolicy, attempts: Sequence[Attempt]) -> GpaResult:
    counted = gpa_attempts_for_cumulative(policy, attempts)
    qp = sum((_points(policy, a) * a.credits for a in counted), ZERO)
    cr = sum((a.credits for a in counted), ZERO)
    return GpaResult(
        gpa=_gpa(policy, qp, cr),
        quality_points=qp,
        gpa_credits=cr,
        earned_credits=earned_credits(policy, attempts),
        counted_attempt_ids=tuple(a.attempt_id for a in counted),
    )


def semester_gpa(policy: GradingPolicy, attempts: Sequence[Attempt], term_order: int) -> GpaResult:
    term = [a for a in _completed(attempts) if a.term_order == term_order]
    counted = [a for a in term if a.grade is not None and policy.symbol(a.grade).counts_in_gpa]
    qp = sum((_points(policy, a) * a.credits for a in counted), ZERO)
    cr = sum((a.credits for a in counted), ZERO)
    return GpaResult(
        gpa=_gpa(policy, qp, cr),
        quality_points=qp,
        gpa_credits=cr,
        earned_credits=earned_credits(policy, term),
        counted_attempt_ids=tuple(a.attempt_id for a in counted),
    )


def scenario_gpa(policy: GradingPolicy, attempts: Sequence[Attempt], hypothetical: Sequence[Attempt]) -> GpaResult:
    """Cumulative GPA if the hypothetical attempts were added (retakes handled by the same policy)."""
    return cumulative_gpa(policy, [*attempts, *hypothetical])


@dataclass(frozen=True, slots=True)
class TargetResult:
    required_average_points: Decimal | None  # None when already guaranteed or no credits remain
    feasible: bool


def required_for_target(
    policy: GradingPolicy,
    attempts: Sequence[Attempt],
    target: Decimal,
    remaining_gpa_credits: Decimal,
) -> TargetResult:
    """Average grade points needed on new (non-retake) GPA credits to reach a target cumulative GPA."""
    cur = cumulative_gpa(policy, attempts)
    if remaining_gpa_credits <= 0:
        reached = cur.gpa is not None and cur.gpa >= target
        return TargetResult(None, reached)
    need = (target * (cur.gpa_credits + remaining_gpa_credits) - cur.quality_points) / remaining_gpa_credits
    need = max(need, ZERO)
    # Round UP: a rounded-down requirement could leave the student just short of the target.
    q = Decimal(1).scaleb(-policy.gpa_decimals)
    return TargetResult(need.quantize(q, rounding=ROUND_CEILING), need <= policy.max_grade_points)
