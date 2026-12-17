"""Course requirement satisfaction (T, Foundation Pass/Fail/Exempt, letter grades)."""

from __future__ import annotations

from collections.abc import Sequence

from aaie.rules.gpa import Attempt
from aaie.rules.policy import GradingPolicy


def satisfied_courses(policy: GradingPolicy, attempts: Sequence[Attempt]) -> set[str]:
    """Course codes whose requirement is satisfied by at least one completed attempt."""
    return {
        a.course_code
        for a in attempts
        if a.completed and a.grade is not None and policy.symbol(a.grade).satisfies_requirement
    }
