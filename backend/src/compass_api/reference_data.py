"""Load official KCST reference data from knowledge/ into the database.

Sources are public KCST documents uploaded by the owner (knowledge/university/sources/README.md):
the academic calendar, the ECE study plan and the Spring 2026-27 timetable. No personal data.
The load is idempotent: running it again replaces imported rows with the current files.

Usage:  uv run python -m compass_api.reference_data            (uses COMPASS_DATABASE_URL)
"""

from __future__ import annotations

import csv
import re
import uuid
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any

import yaml
from sqlalchemy import Connection, text

from compass_api.db import get_engine
from compass_api.settings import REPO_ROOT

KNOWLEDGE = REPO_ROOT / "knowledge"
CALENDAR_CSV = KNOWLEDGE / "university/academic-calendar-2025-26.csv"
PLAN_FILES = [KNOWLEDGE / "degree-plans/ece-plan-v_all.yaml"]
TIMETABLES = [
    # (file, academic year, season, first day, last day). Dates are printed on the timetable header.
    (
        KNOWLEDGE / "course-catalog/timetable-spring-2026-27.csv",
        "2026-27",
        "spring",
        date(2027, 1, 31),
        date(2027, 6, 3),
    ),
]
PROGRAMS = {"EC": ("Electronics and Communications Engineering", "هندسة الإلكترونيات والاتصالات")}
_SEASON_AR = {"fall": "الفصل الخريفي", "spring": "الفصل الربيعي", "summer": "الفصل الصيفي"}
_WEEKDAY = {"Sunday": 0, "Monday": 1, "Tuesday": 2, "Wednesday": 3, "Thursday": 4, "Friday": 5, "Saturday": 6}
_CODE = re.compile(r"^[A-Z]{2,4}\d{3}$")


@dataclass
class LoadReport:
    courses: int = 0
    calendar_events: int = 0
    terms: int = 0
    plan_courses: int = 0
    relations: int = 0
    sections: int = 0
    meetings: int = 0
    warnings: list[str] = field(default_factory=list)


def term_code(academic_year: str, season: str) -> str:
    return f"{season}-{academic_year}"


def term_name(academic_year: str, season: str) -> tuple[str, str]:
    return f"{season.capitalize()} {academic_year}", f"{_SEASON_AR[season]} {academic_year}"


def _upsert_term(
    conn: Connection,
    uni: uuid.UUID,
    ay: str,
    season: str,
    start: date | None,
    end: date | None,
    published: bool | None = None,
) -> uuid.UUID:
    en, ar = term_name(ay, season)
    tid: uuid.UUID = conn.execute(
        text("""INSERT INTO core.term (university_id, code, name_en, name_ar, starts_on, ends_on, academic_year, season,
                                       timetable_published)
                VALUES (:u, :c, :en, :ar, :s, :e, :ay, :se, coalesce(:p, false))
                ON CONFLICT (university_id, code) DO UPDATE SET name_en = EXCLUDED.name_en, name_ar = EXCLUDED.name_ar,
                  starts_on = coalesce(EXCLUDED.starts_on, core.term.starts_on),
                  ends_on = coalesce(EXCLUDED.ends_on, core.term.ends_on),
                  academic_year = EXCLUDED.academic_year, season = EXCLUDED.season,
                  timetable_published = coalesce(:p, core.term.timetable_published)
                RETURNING id"""),
        {
            "u": uni,
            "c": term_code(ay, season),
            "en": en,
            "ar": ar,
            "s": start,
            "e": end,
            "ay": ay,
            "se": season,
            "p": published,
        },
    ).scalar_one()
    return tid


def _upsert_course(
    conn: Connection,
    uni: uuid.UUID,
    code: str,
    name: str,
    credits: Any,
    *,
    authoritative: bool,
    foundation: bool = False,
) -> uuid.UUID:
    """authoritative=True (degree plan) overwrites name and credits; False (timetable) only fills gaps."""
    update = (
        "name_en = EXCLUDED.name_en, credit_units = EXCLUDED.credit_units, is_foundation = EXCLUDED.is_foundation"
        if authoritative
        else "name_en = core.course.name_en"
    )
    cid: uuid.UUID = conn.execute(
        text(f"""INSERT INTO core.course (university_id, code, name_en, credit_units, is_foundation, source)
                 VALUES (:u, :c, :n, :cr, :f, 'imported')
                 ON CONFLICT (university_id, code) DO UPDATE SET {update}
                 RETURNING id"""),
        {"u": uni, "c": code, "n": name, "cr": credits, "f": foundation},
    ).scalar_one()
    return cid


def load_calendar(conn: Connection, uni: uuid.UUID, path: Path, report: LoadReport) -> None:
    rows = list(csv.DictReader(path.open(encoding="utf-8")))
    years = {r["academic_year"] for r in rows}
    conn.execute(
        text(
            "DELETE FROM core.calendar_event WHERE university_id = :u AND source = 'imported' "
            "AND academic_year = ANY(:y)"
        ),
        {"u": uni, "y": list(years)},
    )
    for r in rows:
        conn.execute(
            text("""INSERT INTO core.calendar_event (university_id, academic_year, season, starts_on, ends_on, audience,
                                                     category, title_en, title_ar, source)
                    VALUES (:u, :ay, :s, :st, :en, :a, :c, :t, :ar, 'imported')"""),
            {
                "u": uni,
                "ay": r["academic_year"],
                "s": r["term"],
                "st": r["starts_on"] or None,
                "en": r["ends_on"],
                "a": r["audience"],
                "c": r["category"],
                "t": r["title_en"],
                "ar": r["title_ar"] or None,
            },
        )
        report.calendar_events += 1
        if r["title_en"].startswith("Semester period"):
            _upsert_term(
                conn,
                uni,
                r["academic_year"],
                r["term"],
                date.fromisoformat(r["starts_on"]),
                date.fromisoformat(r["ends_on"]),
            )
            report.terms += 1


def _split_alternatives(items: list[str]) -> list[tuple[str, int | None]]:
    """['A', 'B|C'] -> [('A', None), ('B', 1), ('C', 1)]: codes sharing an alt_group are OR-ed."""
    out: list[tuple[str, int | None]] = []
    for n, item in enumerate(items, start=1):
        alts = item.split("|")
        out += [(a.strip(), n if len(alts) > 1 else None) for a in alts]
    return out


def load_plan(conn: Connection, uni: uuid.UUID, path: Path, report: LoadReport) -> None:
    plan = yaml.safe_load(path.read_text(encoding="utf-8"))
    en, ar = PROGRAMS[plan["program"]]
    prog = conn.execute(
        text("""INSERT INTO core.program (university_id, code, name_en, name_ar) VALUES (:u, :c, :en, :ar)
                ON CONFLICT (university_id, code) DO UPDATE SET name_en = EXCLUDED.name_en, name_ar = EXCLUDED.name_ar
                RETURNING id"""),
        {"u": uni, "c": plan["program"], "en": en, "ar": ar},
    ).scalar_one()
    ver = conn.execute(
        text("""INSERT INTO core.degree_plan_version (program_id, version_label, total_credits_required, confirmed,
                                                      source_note)
                VALUES (:p, :v, :t, true, :s)
                ON CONFLICT (program_id, version_label) DO UPDATE SET
                  total_credits_required = EXCLUDED.total_credits_required, confirmed = true,
                  source_note = EXCLUDED.source_note
                RETURNING id"""),
        {"p": prog, "v": plan["plan"], "t": plan.get("derived_total_credits"), "s": plan.get("source")},
    ).scalar_one()
    conn.execute(text("DELETE FROM core.requirement_group WHERE plan_version_id = :v"), {"v": ver})
    conn.execute(text("DELETE FROM core.course_relation WHERE plan_version_id = :v"), {"v": ver})

    ids: dict[str, uuid.UUID] = {}
    edges: list[tuple[str, str, str, int | None]] = []
    for g in plan["groups"]:
        gid = conn.execute(
            text("""INSERT INTO core.requirement_group (plan_version_id, code, name_en, kind, min_credits)
                    VALUES (:v, :c, :n, :k, :m) RETURNING id"""),
            {"v": ver, "c": g["code"], "n": g["name_en"], "k": g["kind"], "m": g.get("min_credits")},
        ).scalar_one()
        for c in g["courses"]:
            cid = _upsert_course(
                conn, uni, c["code"], c["name"], c["credits"], authoritative=True, foundation=g["kind"] == "foundation"
            )
            ids[c["code"]] = cid
            conn.execute(
                text("INSERT INTO core.requirement_course (group_id, course_id, note) VALUES (:g, :c, :n)"),
                {"g": gid, "c": cid, "n": c.get("note")},
            )
            report.plan_courses += 1
            for rel, key in (("prerequisite", "prereqs"), ("corequisite", "coreqs")):
                edges += [(c["code"], req, rel, alt) for req, alt in _split_alternatives(c.get(key, []))]
    for code, req, rel, alt in edges:
        if not _CODE.match(req):
            report.warnings.append(f"{code}: skipped non-course requirement {req!r}")
            continue
        if req not in ids:  # referenced by the plan but not listed in it; credits unknown
            ids[req] = _upsert_course(conn, uni, req, req, None, authoritative=False)
        conn.execute(
            text("""INSERT INTO core.course_relation (plan_version_id, course_id, required_course_id, relation,
                                                      alt_group)
                    VALUES (:v, :c, :r, :rel, :a) ON CONFLICT DO NOTHING"""),
            {"v": ver, "c": ids[code], "r": ids[req], "rel": rel, "a": alt},
        )
        report.relations += 1


def load_timetable(
    conn: Connection, uni: uuid.UUID, path: Path, ay: str, season: str, start: date, end: date, report: LoadReport
) -> None:
    tid = _upsert_term(conn, uni, ay, season, start, end, published=True)
    conn.execute(
        text("""DELETE FROM core.section_meeting WHERE section_id IN
                (SELECT id FROM core.section WHERE term_id = :t AND source = 'imported')"""),
        {"t": tid},
    )
    sections: dict[tuple[str, str, str], uuid.UUID] = {}
    rooms: dict[str, uuid.UUID] = {}
    lab_courses: set[uuid.UUID] = set()
    for r in csv.DictReader(path.open(encoding="utf-8")):
        cid = _upsert_course(conn, uni, r["course_code"], r["course_title"], None, authoritative=False)
        key = (r["course_code"], r["component"], r["section"])
        if key not in sections:
            sections[key] = conn.execute(
                text("""INSERT INTO core.section (term_id, course_id, section_code, component, instructor_name, source)
                        VALUES (:t, :c, :s, :k, :i, 'imported')
                        ON CONFLICT (term_id, course_id, component, section_code)
                        DO UPDATE SET instructor_name = EXCLUDED.instructor_name
                        RETURNING id"""),
                {"t": tid, "c": cid, "s": r["section"], "k": r["component"], "i": r["instructor"] or None},
            ).scalar_one()
            report.sections += 1
        if r["component"] == "lab":
            lab_courses.add(cid)
        room_id = None
        if r["room"]:
            if r["room"] not in rooms:
                rooms[r["room"]] = conn.execute(
                    text("""INSERT INTO core.room (university_id, code, building) VALUES (:u, :c, :b)
                            ON CONFLICT (university_id, code) DO UPDATE SET building = EXCLUDED.building
                            RETURNING id"""),
                    {"u": uni, "c": r["room"], "b": r["room"].split("-")[0]},
                ).scalar_one()
            room_id = rooms[r["room"]]
        conn.execute(
            text("""INSERT INTO core.section_meeting (section_id, kind, weekday, start_time, end_time, room_id)
                    VALUES (:s, :k, :d, :st, :en, :r)"""),
            {
                "s": sections[key],
                "k": r["component"],
                "d": _WEEKDAY[r["day"]],
                "st": r["start"],
                "en": r["end"],
                "r": room_id,
            },
        )
        report.meetings += 1
    if lab_courses:
        conn.execute(text("UPDATE core.course SET has_lab = true WHERE id = ANY(:ids)"), {"ids": list(lab_courses)})


def load_all(conn: Connection, university_id: uuid.UUID) -> LoadReport:
    report = LoadReport()
    load_calendar(conn, university_id, CALENDAR_CSV, report)
    for plan in PLAN_FILES:
        load_plan(conn, university_id, plan, report)
    for path, ay, season, start, end in TIMETABLES:
        load_timetable(conn, university_id, path, ay, season, start, end, report)
    report.courses = conn.execute(
        text("SELECT count(*) FROM core.course WHERE university_id = :u AND source = 'imported'"),
        {"u": university_id},
    ).scalar_one()
    return report


def ensure_university(conn: Connection) -> uuid.UUID:
    uid: uuid.UUID = conn.execute(
        text("""INSERT INTO core.university (code, name_en, name_ar)
                VALUES ('KCST', 'Kuwait College of Science and Technology', 'كلية الكويت للعلوم والتكنولوجيا')
                ON CONFLICT (code) DO UPDATE SET code = EXCLUDED.code RETURNING id"""),
    ).scalar_one()
    return uid


def main() -> None:
    with get_engine().begin() as conn:
        report = load_all(conn, ensure_university(conn))
    print(report)


if __name__ == "__main__":
    main()
