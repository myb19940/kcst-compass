"""Official KCST reference data: academic calendar, terms, timetable, course catalog and degree plans.

Read-only for every signed-in user. Rows come from knowledge/ via compass_api.reference_data.
Staff-only calendar rows are filtered by row-level security, not only here.
"""

from __future__ import annotations

import uuid
from datetime import date, time
from decimal import Decimal
from typing import Annotated

from aaie.rules import Attempt, PolicyError, satisfied_courses
from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel
from sqlalchemy import text

from compass_api.deps import Conn, CurrentPrincipal
from compass_api.routes.me import grading_policy

router = APIRouter(prefix="/api/v1", tags=["reference"])


class CalendarEventOut(BaseModel):
    academic_year: str
    season: str
    starts_on: date | None
    ends_on: date
    category: str
    title_en: str
    title_ar: str | None
    audience: str


@router.get("/calendar", response_model=list[CalendarEventOut])
def calendar(
    p: CurrentPrincipal,
    conn: Conn,
    academic_year: Annotated[str | None, Query(pattern=r"^\d{4}-\d{2}$")] = None,
    season: Annotated[str | None, Query(pattern=r"^(fall|spring|summer)$")] = None,
) -> list[CalendarEventOut]:
    rows = conn.execute(
        text("""SELECT academic_year, season, starts_on, ends_on, category, title_en, title_ar, audience
                FROM core.calendar_event
                WHERE university_id = :u AND (CAST(:ay AS text) IS NULL OR academic_year = :ay)
                  AND (CAST(:s AS text) IS NULL OR season = :s)
                ORDER BY coalesce(starts_on, ends_on), ends_on, title_en"""),
        {"u": p.university_id, "ay": academic_year, "s": season},
    ).mappings()
    return [CalendarEventOut(**r) for r in rows]


class TermOut(BaseModel):
    code: str
    name_en: str | None
    name_ar: str | None
    starts_on: date | None
    ends_on: date | None
    timetable_published: bool


@router.get("/terms", response_model=list[TermOut])
def terms(p: CurrentPrincipal, conn: Conn) -> list[TermOut]:
    rows = conn.execute(
        text("""SELECT code, name_en, name_ar, starts_on, ends_on, timetable_published FROM core.term
                WHERE university_id = :u ORDER BY starts_on NULLS LAST"""),
        {"u": p.university_id},
    ).mappings()
    return [TermOut(**r) for r in rows]


class MeetingOut(BaseModel):
    weekday: int  # 0 = Sunday ... 6 = Saturday
    start_time: time
    end_time: time
    room: str | None


class SectionOut(BaseModel):
    course_code: str
    course_name: str
    credit_units: Decimal | None
    component: str
    section: str
    instructor: str | None
    meetings: list[MeetingOut]


@router.get("/timetable", response_model=list[SectionOut])
def timetable(
    p: CurrentPrincipal,
    conn: Conn,
    term: Annotated[str, Query(max_length=40)],
    q: Annotated[str | None, Query(max_length=60)] = None,
    weekday: Annotated[int | None, Query(ge=0, le=6)] = None,
) -> list[SectionOut]:
    like = f"%{q.strip().replace(' ', '')}%" if q and q.strip() else None
    rows = conn.execute(
        text("""SELECT s.id, c.code, c.name_en, c.credit_units, s.component, s.section_code, s.instructor_name,
                       m.weekday, m.start_time, m.end_time, r.code AS room
                FROM core.section s
                JOIN core.term t ON t.id = s.term_id AND t.university_id = :u AND t.code = :t
                JOIN core.course c ON c.id = s.course_id
                JOIN core.section_meeting m ON m.section_id = s.id
                LEFT JOIN core.room r ON r.id = m.room_id
                WHERE (CAST(:q AS text) IS NULL OR replace(c.code, ' ', '') ILIKE :q OR c.name_en ILIKE :qn
                       OR s.instructor_name ILIKE :qn)
                  AND (CAST(:d AS int) IS NULL OR s.id IN
                       (SELECT section_id FROM core.section_meeting WHERE weekday = :d))
                ORDER BY c.code, s.component DESC, length(s.section_code), s.section_code, m.weekday, m.start_time"""),
        {"u": p.university_id, "t": term, "q": like, "qn": f"%{q.strip()}%" if like and q else None, "d": weekday},
    ).all()
    out: dict[uuid.UUID, SectionOut] = {}
    for r in rows:
        sec = out.get(r.id)
        if sec is None:
            sec = out[r.id] = SectionOut(
                course_code=r.code,
                course_name=r.name_en,
                credit_units=r.credit_units,
                component=r.component,
                section=r.section_code,
                instructor=r.instructor_name,
                meetings=[],
            )
        sec.meetings.append(MeetingOut(weekday=r.weekday, start_time=r.start_time, end_time=r.end_time, room=r.room))
    return list(out.values())


class CatalogCourseOut(BaseModel):
    code: str
    name_en: str
    name_ar: str | None
    credit_units: Decimal | None
    has_lab: bool


@router.get("/catalog/courses", response_model=list[CatalogCourseOut])
def catalog(
    p: CurrentPrincipal, conn: Conn, q: Annotated[str | None, Query(max_length=60)] = None
) -> list[CatalogCourseOut]:
    term = q.strip() if q else ""
    rows = conn.execute(
        text("""SELECT code, name_en, name_ar, credit_units, has_lab FROM core.course
                WHERE university_id = :u AND (:q = '' OR code ILIKE :qc OR name_en ILIKE :qn)
                ORDER BY code LIMIT 200"""),
        {"u": p.university_id, "q": term, "qc": f"{term.replace(' ', '')}%", "qn": f"%{term}%"},
    ).mappings()
    return [CatalogCourseOut(**r) for r in rows]


class Requirement(BaseModel):
    relation: str  # prerequisite | corequisite
    any_of: list[str]  # one code, or alternatives (OR)


class PlanCourseOut(BaseModel):
    code: str
    name_en: str
    credit_units: Decimal | None
    note: str | None
    requirements: list[Requirement]
    status: str | None  # for students: done | in_progress | null


class PlanGroupOut(BaseModel):
    code: str
    name_en: str
    kind: str
    min_credits: Decimal | None
    done_credits: Decimal | None  # for students: credits of done courses in this group
    courses: list[PlanCourseOut]


class PlanOut(BaseModel):
    program_code: str
    program_name_en: str
    program_name_ar: str
    version: str
    total_credits_required: Decimal | None
    total_is_derived: bool  # true: computed from group minimums, not printed by KCST (Q-ACAD-08)
    grading_policy_confirmed: bool
    groups: list[PlanGroupOut]


def _student_progress(p: CurrentPrincipal, conn: Conn) -> tuple[set[str], set[str]]:
    if not p.has("student"):
        return set(), set()
    rows = conn.execute(
        text("""SELECT upper(coalesce(c.code, a.manual_course_code)) AS code, a.status::text AS status,
                       a.final_grade_symbol AS grade
                FROM core.course_attempt a LEFT JOIN core.course c ON c.id = a.course_id
                WHERE a.student_id = :u"""),
        {"u": p.user_id},
    ).all()
    policy = grading_policy()
    attempts = [
        Attempt(course_code=r.code, credits=Decimal(0), term_order=0, grade=r.grade)
        for r in rows
        if r.status in ("completed", "transferred", "exempted") and r.grade in policy.scale
    ]
    try:
        done = satisfied_courses(policy, attempts)
    except PolicyError:
        done = set()
    return done, {r.code for r in rows if r.status == "in_progress"}


@router.get("/plans/{program}/{version}", response_model=PlanOut)
def plan(program: str, version: str, p: CurrentPrincipal, conn: Conn) -> PlanOut:
    head = conn.execute(
        text("""SELECT v.id, pr.code, pr.name_en, pr.name_ar, v.version_label, v.total_credits_required
                FROM core.degree_plan_version v JOIN core.program pr ON pr.id = v.program_id
                WHERE pr.university_id = :u AND pr.code = :p AND v.version_label = :v"""),
        {"u": p.university_id, "p": program.upper(), "v": version},
    ).first()
    if head is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Plan not found")
    reqs: dict[str, dict[tuple[str, int | str], list[str]]] = {}
    for r in conn.execute(
        text("""SELECT c.code, rc.code AS req, cr.relation, cr.alt_group FROM core.course_relation cr
                JOIN core.course c ON c.id = cr.course_id JOIN core.course rc ON rc.id = cr.required_course_id
                WHERE cr.plan_version_id = :v ORDER BY c.code, cr.relation DESC, cr.alt_group NULLS FIRST, rc.code"""),
        {"v": head.id},
    ):
        key = (r.relation, r.alt_group if r.alt_group is not None else r.req)
        reqs.setdefault(r.code, {}).setdefault(key, []).append(r.req)
    done, current = _student_progress(p, conn)
    is_student = p.has("student")
    groups: dict[str, PlanGroupOut] = {}
    for r in conn.execute(
        text("""SELECT g.code AS gcode, g.name_en AS gname, g.kind, g.min_credits, c.code, c.name_en,
                       c.credit_units, rq.note
                FROM core.requirement_group g
                JOIN core.requirement_course rq ON rq.group_id = g.id JOIN core.course c ON c.id = rq.course_id
                WHERE g.plan_version_id = :v
                ORDER BY CASE g.kind WHEN 'foundation' THEN 0 WHEN 'required' THEN 1 ELSE 2 END, g.code, c.code"""),
        {"v": head.id},
    ):
        g = groups.get(r.gcode)
        if g is None:
            g = groups[r.gcode] = PlanGroupOut(
                code=r.gcode,
                name_en=r.gname,
                kind=r.kind,
                min_credits=r.min_credits,
                done_credits=Decimal(0) if is_student else None,
                courses=[],
            )
        st = "done" if r.code in done else "in_progress" if r.code in current else None
        if st == "done" and g.done_credits is not None and r.credit_units is not None:
            g.done_credits += r.credit_units
        g.courses.append(
            PlanCourseOut(
                code=r.code,
                name_en=r.name_en,
                credit_units=r.credit_units,
                note=r.note,
                status=st,
                requirements=[Requirement(relation=k[0], any_of=v) for k, v in reqs.get(r.code, {}).items()],
            )
        )
    return PlanOut(
        program_code=head.code,
        program_name_en=head.name_en,
        program_name_ar=head.name_ar,
        version=head.version_label,
        total_credits_required=head.total_credits_required,
        total_is_derived=True,
        grading_policy_confirmed=grading_policy().confirmed,
        groups=list(groups.values()),
    )
