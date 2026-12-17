"""Reference data endpoints over the official KCST documents in knowledge/ (public, no personal data)."""

from __future__ import annotations

import uuid
from typing import Any

import pytest
from conftest import auth
from fastapi.testclient import TestClient
from sqlalchemy import Engine, text

pytestmark = pytest.mark.usefixtures("reference")
People = dict[str, uuid.UUID]


def sub(people: People, who: str) -> str:
    names = {"a": "student-a", "c": "student-c", "h": "student-h", "prof": "prof"}
    return f"{names[who]}-{people['tag']}"


def get(client: TestClient, people: People, who: str, url: str) -> Any:
    r = client.get(url, headers=auth(sub(people, who)))
    assert r.status_code == 200, r.text
    return r.json()


def test_requires_sign_in(client: TestClient) -> None:
    assert client.get("/api/v1/calendar").status_code == 401


def test_calendar_hides_staff_rows_from_students(client: TestClient, people: People) -> None:
    student = get(client, people, "a", "/api/v1/calendar?academic_year=2025-26")
    prof = get(client, people, "prof", "/api/v1/calendar?academic_year=2025-26")
    assert student and all(e["audience"] == "student" for e in student)
    assert any(e["audience"] == "staff" for e in prof)
    assert len(prof) > len(student)
    finals = [e for e in student if e["season"] == "fall" and e["title_en"] == "Final exams for all students"]
    assert finals == [finals[0]] and (finals[0]["starts_on"], finals[0]["ends_on"]) == ("2026-01-04", "2026-01-11")
    assert finals[0]["title_ar"]


def test_rls_also_filters_staff_rows(engine: Engine, people: People) -> None:
    with engine.begin() as conn:
        conn.execute(text("SET LOCAL ROLE compass_app"))
        conn.execute(
            text("SELECT set_config('app.user_id', :u, true), set_config('app.role', 'student', true)"),
            {"u": str(people["a"])},
        )
        staff = conn.execute(text("SELECT count(*) FROM core.calendar_event WHERE audience = 'staff'")).scalar_one()
    assert staff == 0


def test_terms_follow_calendar_and_timetable(client: TestClient, people: People) -> None:
    terms = {t["code"]: t for t in get(client, people, "a", "/api/v1/terms")}
    assert terms["fall-2025-26"]["starts_on"] == "2025-09-14"
    assert terms["spring-2026-27"]["timetable_published"] is True
    assert terms["spring-2026-27"]["name_en"] == "Spring 2026-27"


def test_timetable_search_groups_meetings(client: TestClient, people: People) -> None:
    rows = get(client, people, "a", "/api/v1/timetable?term=spring-2026-27&q=bm111")
    assert rows and {r["course_code"] for r in rows} == {"BM111"}
    s1 = next(r for r in rows if r["section"] == "1" and r["component"] == "lecture")
    assert [(m["weekday"], m["start_time"]) for m in s1["meetings"]] == [(1, "09:30:00"), (3, "09:30:00")]
    assert s1["meetings"][0]["room"] == "F-212"
    labs = get(client, people, "a", "/api/v1/timetable?term=spring-2026-27&q=CE100")
    assert {r["component"] for r in labs} == {"lecture", "lab"}


def test_timetable_unknown_term_is_empty(client: TestClient, people: People) -> None:
    assert get(client, people, "a", "/api/v1/timetable?term=fall-1999-00") == []


def test_catalog_unknown_credits_stay_null(client: TestClient, people: People) -> None:
    by_code = {c["code"]: c for c in get(client, people, "a", "/api/v1/catalog/courses?q=")}
    assert by_code["MA101"]["credit_units"] == "3.0"
    assert by_code["CE100"]["has_lab"] is True
    timetable_only = [c for c in by_code.values() if c["credit_units"] is None]
    assert timetable_only, "courses seen only in the timetable must not get invented credits"


def test_plan_structure(client: TestClient, people: People) -> None:
    plan = get(client, people, "prof", "/api/v1/plans/ec/v_all")
    groups = {g["code"]: g for g in plan["groups"]}
    assert groups["gen_eng_req"]["min_credits"] == "73.0"
    assert all(c["credit_units"] == "0.0" for c in groups["foundation"]["courses"])
    courses = {c["code"]: c for g in plan["groups"] for c in g["courses"]}
    assert len(courses) == 105
    assert {"relation": "prerequisite", "any_of": ["MA101"]} in courses["MA102"]["requirements"]
    assert {"relation": "prerequisite", "any_of": ["CE100", "CS100"]} in courses["CS101"]["requirements"]
    assert groups["gen_eng_req"]["done_credits"] is None  # not a student: no progress overlay


def test_plan_progress_for_student(client: TestClient, people: People) -> None:
    plan = get(client, people, "c", "/api/v1/plans/EC/v_all")
    courses = {c["code"]: c for g in plan["groups"] for c in g["courses"]}
    assert courses["CS101"]["status"] == "done"
    assert courses["MA101"]["status"] is None
    assert plan["grading_policy_confirmed"] is False


def test_unknown_plan_is_404(client: TestClient, people: People) -> None:
    assert client.get("/api/v1/plans/XX/v1", headers=auth(sub(people, "a"))).status_code == 404
