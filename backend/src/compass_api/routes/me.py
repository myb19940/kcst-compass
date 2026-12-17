"""Student self-service endpoints. Every query is scoped to the caller; no endpoint accepts another student's id."""

from __future__ import annotations

import uuid
from datetime import date
from decimal import Decimal
from functools import lru_cache
from typing import Annotated

from aaie.rules import Attempt, GradingPolicy, PolicyError, cumulative_gpa, load_policy
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import text

from compass_api.auth import Principal
from compass_api.deps import Conn, CurrentPrincipal, require_roles
from compass_api.settings import get_settings

router = APIRouter(prefix="/api/v1/me", tags=["me"])
Student = Annotated[Principal, require_roles("student")]


@lru_cache
def grading_policy() -> GradingPolicy:
    return load_policy(get_settings().grading_policy_path)


class MeOut(BaseModel):
    user_id: uuid.UUID
    roles: list[str]
    display_name_en: str | None
    display_name_ar: str | None
    university_student_id: str | None
    locale: str


@router.get("", response_model=MeOut)
def get_me(p: CurrentPrincipal, conn: Conn) -> MeOut:
    row = conn.execute(
        text("""SELECT u.display_name_en, u.display_name_ar, u.locale, s.university_student_id
                FROM core.app_user u LEFT JOIN core.student s ON s.user_id = u.id WHERE u.id = :u"""),
        {"u": p.user_id},
    ).one()
    return MeOut(
        user_id=p.user_id,
        roles=sorted(p.roles),
        display_name_en=row.display_name_en,
        display_name_ar=row.display_name_ar,
        university_student_id=row.university_student_id,
        locale=row.locale,
    )


class CourseIn(BaseModel):
    """Manual entry of a course the student is already officially registered in (REQ-032).
    Only code and name are required; everything else can be added later."""

    course_code: str = Field(min_length=2, max_length=16, pattern=r"^[A-Za-z]{1,6}\s?-?\d{2,4}[A-Za-z]?$")
    course_name: str = Field(min_length=1, max_length=200)
    section: str | None = Field(default=None, max_length=16)
    instructor: str | None = Field(default=None, max_length=120)
    credit_units: Decimal | None = Field(default=None, ge=0, le=12)
    term_label: str | None = Field(default=None, max_length=40)


class CourseOut(BaseModel):
    attempt_id: uuid.UUID
    course_code: str
    course_name: str
    section: str | None
    instructor: str | None
    credit_units: Decimal | None
    status: str
    source: str


_COURSE_SELECT = """
  SELECT a.id AS attempt_id,
         coalesce(c.code, a.manual_course_code) AS course_code,
         coalesce(c.name_en, a.manual_course_name) AS course_name,
         coalesce(sec.section_code, a.manual_section) AS section,
         coalesce(sec.instructor_name, a.manual_instructor) AS instructor,
         coalesce(c.credit_units, a.manual_credit_units) AS credit_units,
         a.status::text AS status, a.source::text AS source
  FROM core.course_attempt a
  LEFT JOIN core.course c ON c.id = a.course_id
  LEFT JOIN core.section sec ON sec.id = a.section_id
"""


@router.get("/courses", response_model=list[CourseOut])
def list_courses(p: Student, conn: Conn) -> list[CourseOut]:
    rows = conn.execute(
        text(_COURSE_SELECT + " WHERE a.student_id = :u AND a.status = 'in_progress' ORDER BY 2"),
        {"u": p.user_id},
    ).mappings()
    return [CourseOut(**r) for r in rows]


@router.post("/courses", response_model=CourseOut, status_code=status.HTTP_201_CREATED)
def add_course(body: CourseIn, p: Student, conn: Conn) -> CourseOut:
    code = body.course_code.upper().replace(" ", "").replace("-", "")
    dup = conn.execute(
        text("""SELECT 1 FROM core.course_attempt WHERE student_id = :u AND status = 'in_progress'
                AND upper(manual_course_code) = :c"""),
        {"u": p.user_id, "c": code},
    ).first()
    if dup:
        raise HTTPException(status.HTTP_409_CONFLICT, detail="This course is already in My Courses")
    new_id = conn.execute(
        text("""INSERT INTO core.course_attempt
                (student_id, manual_course_code, manual_course_name, manual_section, manual_instructor,
                 manual_credit_units, manual_term_label, status, source)
                VALUES (:u, :code, :name, :sec, :ins, :cr, :term, 'in_progress', 'student_entered')
                RETURNING id"""),
        {
            "u": p.user_id,
            "code": code,
            "name": body.course_name.strip(),
            "sec": body.section,
            "ins": body.instructor,
            "cr": body.credit_units,
            "term": body.term_label,
        },
    ).scalar_one()
    conn.execute(
        text("""INSERT INTO audit.event (actor_id, actor_role, action, object_type, object_id)
                VALUES (:u, 'student', 'create', 'course_attempt', :id)"""),
        {"u": p.user_id, "id": str(new_id)},
    )
    row = conn.execute(text(_COURSE_SELECT + " WHERE a.id = :id"), {"id": new_id}).mappings().one()
    return CourseOut(**row)


class HistoryIn(BaseModel):
    """A completed historical course (REQ-034). The grade symbol must exist in the grading policy."""

    course_code: str = Field(min_length=2, max_length=16, pattern=r"^[A-Za-z]{1,6}\s?-?\d{2,4}[A-Za-z]?$")
    course_name: str = Field(min_length=1, max_length=200)
    credit_units: Decimal = Field(ge=0, le=12)
    final_grade: str = Field(min_length=1, max_length=4)
    term_label: str = Field(min_length=1, max_length=40)
    instructor: str | None = Field(default=None, max_length=120)
    section: str | None = Field(default=None, max_length=16)


class HistoryOut(BaseModel):
    attempt_id: uuid.UUID
    course_code: str
    course_name: str
    credit_units: Decimal | None
    final_grade: str | None
    term_label: str | None
    status: str
    source: str


_STATUS_FOR_KIND = {"transfer": "transferred", "exempt": "exempted"}


@router.get("/history", response_model=list[HistoryOut])
def list_history(p: Student, conn: Conn) -> list[HistoryOut]:
    rows = conn.execute(
        text("""SELECT a.id AS attempt_id, coalesce(c.code, a.manual_course_code) AS course_code,
                       coalesce(c.name_en, a.manual_course_name) AS course_name,
                       coalesce(c.credit_units, a.manual_credit_units) AS credit_units,
                       a.final_grade_symbol AS final_grade, coalesce(t.code, a.manual_term_label) AS term_label,
                       a.status::text AS status, a.source::text AS source
                FROM core.course_attempt a
                LEFT JOIN core.course c ON c.id = a.course_id
                LEFT JOIN core.term t ON t.id = a.term_id
                WHERE a.student_id = :u AND a.status <> 'in_progress'
                ORDER BY t.starts_on NULLS LAST, a.manual_term_label, a.created_at"""),
        {"u": p.user_id},
    ).mappings()
    return [HistoryOut(**r) for r in rows]


@router.post("/history", response_model=HistoryOut, status_code=status.HTTP_201_CREATED)
def add_history(body: HistoryIn, p: Student, conn: Conn) -> HistoryOut:
    policy = grading_policy()
    grade = body.final_grade.strip().upper()
    try:
        sym = policy.symbol(grade)
    except PolicyError:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, detail=f"Unknown grade {grade!r}") from None
    code = body.course_code.upper().replace(" ", "").replace("-", "")
    dup = conn.execute(
        text("""SELECT 1 FROM core.course_attempt WHERE student_id = :u AND upper(manual_course_code) = :c
                AND manual_term_label = :t AND status <> 'in_progress'"""),
        {"u": p.user_id, "c": code, "t": body.term_label},
    ).first()
    if dup:
        raise HTTPException(status.HTTP_409_CONFLICT, detail="This course is already recorded for that semester")
    st = _STATUS_FOR_KIND.get(sym.kind.value, "withdrawn" if grade == "W" else "completed")
    new_id = conn.execute(
        text("""INSERT INTO core.course_attempt
                (student_id, manual_course_code, manual_course_name, manual_credit_units, manual_term_label,
                 manual_instructor, manual_section, status, final_grade_symbol, source)
                VALUES (:u, :code, :name, :cr, :term, :ins, :sec, CAST(:st AS core.attempt_status), :g,
                        'student_entered')
                RETURNING id"""),
        {
            "u": p.user_id,
            "code": code,
            "name": body.course_name.strip(),
            "cr": body.credit_units,
            "term": body.term_label,
            "ins": body.instructor,
            "sec": body.section,
            "st": st,
            "g": grade,
        },
    ).scalar_one()
    conn.execute(
        text("""INSERT INTO audit.event (actor_id, actor_role, action, object_type, object_id)
                VALUES (:u, 'student', 'create', 'course_attempt', :id)"""),
        {"u": p.user_id, "id": str(new_id)},
    )
    return HistoryOut(
        attempt_id=new_id,
        course_code=code,
        course_name=body.course_name.strip(),
        credit_units=body.credit_units,
        final_grade=grade,
        term_label=body.term_label,
        status=st,
        source="student_entered",
    )


class GpaOut(BaseModel):
    gpa: Decimal | None = Field(description="null when no GPA credits exist; never shown as 0.00")
    gpa_credits: Decimal
    earned_credits: Decimal
    policy_confirmed: bool = Field(description="false while KCST's grading policy is a placeholder")


@router.get("/gpa", response_model=GpaOut)
def get_gpa(p: Student, conn: Conn) -> GpaOut:
    policy = grading_policy()
    rows = conn.execute(
        text("""SELECT a.id, coalesce(c.code, a.manual_course_code) AS code,
                       coalesce(c.credit_units, a.manual_credit_units) AS credits,
                       a.final_grade_symbol AS grade, t.starts_on, a.created_at
                FROM core.course_attempt a
                LEFT JOIN core.course c ON c.id = a.course_id
                LEFT JOIN core.term t ON t.id = a.term_id
                WHERE a.student_id = :u AND a.status IN ('completed', 'transferred', 'exempted', 'withdrawn')
                  AND a.final_grade_symbol IS NOT NULL"""),
        {"u": p.user_id},
    ).all()
    terms = sorted({r.starts_on or date.min for r in rows})
    order = {d: i for i, d in enumerate(terms)}
    attempts = [
        Attempt(
            course_code=r.code,
            credits=Decimal(r.credits or 0),
            term_order=order[r.starts_on or date.min],
            grade=r.grade,
            attempt_id=str(r.id),
        )
        for r in rows
    ]
    try:
        res = cumulative_gpa(policy, attempts)
    except PolicyError as e:
        raise HTTPException(status.HTTP_409_CONFLICT, detail=str(e)) from None
    return GpaOut(
        gpa=res.gpa, gpa_credits=res.gpa_credits, earned_credits=res.earned_credits, policy_confirmed=policy.confirmed
    )
