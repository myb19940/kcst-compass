"""Grading policy configuration.

Policies are data, never code: every university (and every policy version) supplies its own
grade scale, retake rule and rounding. KCST's official values are still OPEN (register Q-ACAD-01..04),
so the shipped KCST file is a flagged placeholder.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from enum import StrEnum
from pathlib import Path
from typing import Any

import yaml


class GradeKind(StrEnum):
    LETTER = "letter"
    PASS_FAIL = "pass_fail"
    TRANSFER = "transfer"
    EXEMPT = "exempt"
    STATUS = "status"


class RetakePolicy(StrEnum):
    LATEST = "latest"  # only the most recent completed attempt counts in cumulative GPA
    HIGHEST = "highest"  # only the highest-point attempt counts
    ALL = "all"  # every attempt counts in cumulative GPA


class PolicyError(ValueError):
    """Raised for invalid or incomplete policy configuration."""


@dataclass(frozen=True, slots=True)
class GradeSymbol:
    symbol: str
    kind: GradeKind
    grade_points: Decimal | None
    counts_in_gpa: bool
    earns_credit: bool
    satisfies_requirement: bool

    def __post_init__(self) -> None:
        if self.counts_in_gpa and self.grade_points is None:
            raise PolicyError(f"{self.symbol}: counts_in_gpa requires grade_points")
        if self.counts_in_gpa and self.kind is not GradeKind.LETTER:
            raise PolicyError(f"{self.symbol}: only letter grades may count in GPA")


@dataclass(frozen=True, slots=True)
class GradingPolicy:
    university: str
    version: int
    confirmed: bool
    scale: dict[str, GradeSymbol]
    retake_policy: RetakePolicy | None  # None = not yet confirmed; retakes then raise
    gpa_decimals: int = 2
    max_grade_points: Decimal = Decimal("4.0")

    def symbol(self, s: str) -> GradeSymbol:
        try:
            return self.scale[s]
        except KeyError:
            raise PolicyError(f"Unknown grade symbol {s!r} for {self.university} v{self.version}") from None

    def round_gpa(self, value: Decimal) -> Decimal:
        q = Decimal(1).scaleb(-self.gpa_decimals)
        return value.quantize(q, rounding=ROUND_HALF_UP)


def policy_from_dict(data: dict[str, Any]) -> GradingPolicy:
    scale: dict[str, GradeSymbol] = {}
    for sym, entry in data["scale"].items():
        pts = entry.get("grade_points")
        scale[str(sym)] = GradeSymbol(
            symbol=str(sym),
            kind=GradeKind(entry["kind"]),
            grade_points=None if pts is None else Decimal(str(pts)),
            counts_in_gpa=bool(entry["counts_in_gpa"]),
            earns_credit=bool(entry["earns_credit"]),
            satisfies_requirement=bool(entry["satisfies_requirement"]),
        )
    rp = data.get("retake_policy")
    max_pts = max(
        (g.grade_points for g in scale.values() if g.grade_points is not None),
        default=Decimal("4.0"),
    )
    return GradingPolicy(
        university=str(data["university"]),
        version=int(data["version"]),
        confirmed=bool(data.get("confirmed", False)),
        scale=scale,
        retake_policy=None if rp in (None, "OPEN") else RetakePolicy(rp),
        gpa_decimals=int(data.get("gpa_decimals", 2)),
        max_grade_points=max_pts,
    )


def load_policy(path: str | Path) -> GradingPolicy:
    with open(path, encoding="utf-8") as f:
        return policy_from_dict(yaml.safe_load(f))
