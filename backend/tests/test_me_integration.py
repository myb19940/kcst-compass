"""Integration tests against Postgres: authorization, row-level security, My Courses, GPA."""

from __future__ import annotations

import uuid

import pytest
from conftest import auth
from fastapi.testclient import TestClient
from sqlalchemy import Engine, text
from sqlalchemy.exc import ProgrammingError


def sub(people: dict[str, uuid.UUID], who: str) -> str:
    names = {"a": "student-a", "c": "student-c", "h": "student-h", "prof": "prof"}
    return f"{names[who]}-{people['tag']}"


def test_unknown_subject_is_403(client: TestClient, people: dict[str, uuid.UUID]) -> None:
    assert client.get("/api/v1/me", headers=auth("nobody-" + uuid.uuid4().hex)).status_code == 403


def test_me_returns_own_profile(client: TestClient, people: dict[str, uuid.UUID]) -> None:
    r = client.get("/api/v1/me", headers=auth(sub(people, "a")))
    assert r.status_code == 200
    assert r.json()["user_id"] == str(people["a"])
    assert r.json()["roles"] == ["student"]


def test_professor_cannot_use_student_endpoints(client: TestClient, people: dict[str, uuid.UUID]) -> None:
    h = auth(sub(people, "prof"))
    assert client.get("/api/v1/me/courses", headers=h).status_code == 403
    assert client.get("/api/v1/me/gpa", headers=h).status_code == 403


def test_manual_course_entry_needs_only_code_and_name(client: TestClient, people: dict[str, uuid.UUID]) -> None:
    h = auth(sub(people, "a"))
    r = client.post("/api/v1/me/courses", headers=h, json={"course_code": "ee 312", "course_name": "Signals"})
    assert r.status_code == 201, r.text
    body = r.json()
    assert body["course_code"] == "EE312"
    assert body["source"] == "student_entered"
    assert body["section"] is None and body["credit_units"] is None
    again = client.post("/api/v1/me/courses", headers=h, json={"course_code": "EE312", "course_name": "Signals"})
    assert again.status_code == 409
    assert [c["course_code"] for c in client.get("/api/v1/me/courses", headers=h).json()] == ["EE312"]


def test_manual_course_validation(client: TestClient, people: dict[str, uuid.UUID]) -> None:
    h = auth(sub(people, "a"))
    assert client.post("/api/v1/me/courses", headers=h, json={"course_code": "EE312"}).status_code == 422
    bad = {"course_code": "'; DROP TABLE x;--", "course_name": "x"}
    assert client.post("/api/v1/me/courses", headers=h, json=bad).status_code == 422


def test_students_cannot_see_each_others_courses(client: TestClient, people: dict[str, uuid.UUID]) -> None:
    client.post(
        "/api/v1/me/courses", headers=auth(sub(people, "c")), json={"course_code": "CS201", "course_name": "DS"}
    )
    a_codes = {c["course_code"] for c in client.get("/api/v1/me/courses", headers=auth(sub(people, "a"))).json()}
    assert "CS201" not in a_codes


def test_student_a_no_history_gpa_is_null(client: TestClient, people: dict[str, uuid.UUID]) -> None:
    r = client.get("/api/v1/me/gpa", headers=auth(sub(people, "a"))).json()
    assert r["gpa"] is None
    assert r["policy_confirmed"] is False


def test_student_c_gpa_excludes_transfer(client: TestClient, people: dict[str, uuid.UUID]) -> None:
    r = client.get("/api/v1/me/gpa", headers=auth(sub(people, "c"))).json()
    assert r["gpa"] == "3.50"
    assert r["gpa_credits"] == "6.0"
    assert r["earned_credits"] == "24.0"


def test_retake_without_semesters_is_409(client: TestClient, people: dict[str, uuid.UUID]) -> None:
    r = client.get("/api/v1/me/gpa", headers=auth(sub(people, "h")))
    assert r.status_code == 409
    assert r.json()["detail"]["code"] == "term_order_unknown"


def test_rls_blocks_direct_reads_of_other_students(engine: Engine, people: dict[str, uuid.UUID]) -> None:
    with engine.begin() as conn:
        conn.execute(text("SET LOCAL ROLE compass_app"))
        conn.execute(
            text("SELECT set_config('app.user_id', :u, true), set_config('app.role', 'student', true)"),
            {"u": str(people["a"])},
        )
        n = conn.execute(
            text("SELECT count(*) FROM core.course_attempt WHERE student_id = :c"), {"c": people["c"]}
        ).scalar_one()
        assert n == 0


def test_rls_without_user_sees_nothing(engine: Engine, people: dict[str, uuid.UUID]) -> None:
    with engine.begin() as conn:
        conn.execute(text("SET LOCAL ROLE compass_app"))
        assert conn.execute(text("SELECT count(*) FROM core.course_attempt")).scalar_one() == 0


@pytest.mark.parametrize("table", ["finance.account_entry", "clinic.visit"])
def test_app_role_has_no_access_to_isolated_schemas(engine: Engine, table: str) -> None:
    with engine.begin() as conn:
        conn.execute(text("SET LOCAL ROLE compass_app"))
        with pytest.raises(ProgrammingError, match="permission denied"):
            conn.execute(text(f"SELECT 1 FROM {table} LIMIT 1"))


def test_history_entry_updates_gpa(client: TestClient, people: dict[str, uuid.UUID]) -> None:
    """Student E-style flow: one entry updates GPA immediately (no separate sync step)."""
    h = auth(sub(people, "a"))
    entry = {
        "course_code": "MATH101",
        "course_name": "Calculus I",
        "credit_units": "3",
        "final_grade": "b",
        "term_label": "Fall 2025",
    }
    r = client.post("/api/v1/me/history", headers=h, json=entry)
    assert r.status_code == 201, r.text
    assert r.json()["final_grade"] == "B" and r.json()["status"] == "completed"
    assert client.post("/api/v1/me/history", headers=h, json=entry).status_code == 409
    assert client.get("/api/v1/me/gpa", headers=h).json()["gpa"] == "3.00"
    t = {**entry, "course_code": "ENG101", "final_grade": "T"}
    assert client.post("/api/v1/me/history", headers=h, json=t).json()["status"] == "transferred"
    gpa = client.get("/api/v1/me/gpa", headers=h).json()
    assert gpa["gpa"] == "3.00" and gpa["earned_credits"] == "6.0"
    codes = [x["course_code"] for x in client.get("/api/v1/me/history", headers=h).json()]
    assert sorted(codes) == ["ENG101", "MATH101"]


def test_history_rejects_unknown_grade(client: TestClient, people: dict[str, uuid.UUID]) -> None:
    bad = {"course_code": "CS101", "course_name": "x", "credit_units": "3", "final_grade": "Z", "term_label": "F"}
    assert client.post("/api/v1/me/history", headers=auth(sub(people, "a")), json=bad).status_code == 422


def _hist(code: str, grade: str, term: str, credits: str = "3") -> dict[str, str]:
    return {"course_code": code, "course_name": code, "credit_units": credits, "final_grade": grade, "term_label": term}


def test_history_term_labels_are_normalised_and_ordered(client: TestClient, people: dict[str, uuid.UUID]) -> None:
    h = auth(sub(people, "a"))
    assert client.post("/api/v1/me/history", headers=h, json=_hist("PHY101", "C", "fall 2024")).status_code == 201
    # Same course, same semester written differently (case, Arabic, Arabic digits) -> duplicate (T-014 #3)
    for label in ("Fall 2024", "FALL 2024", "خريف 2024", "خريف ٢٠٢٤"):
        r = client.post("/api/v1/me/history", headers=h, json=_hist("PHY101", "B", label))
        assert r.status_code == 409 and r.json()["detail"]["code"] == "duplicate", label
    assert client.post("/api/v1/me/history", headers=h, json=_hist("CHM101", "B", "Spring 2024")).status_code == 201
    assert client.post("/api/v1/me/history", headers=h, json=_hist("BIO101", "B", "Semester X")).status_code == 422
    terms = [x["term_label"] for x in client.get("/api/v1/me/history", headers=h).json()]
    assert terms.index("Spring 2024") < terms.index("Fall 2024")  # chronological, not alphabetical (T-014 #4)


def test_history_blocked_while_course_is_in_my_courses(client: TestClient, people: dict[str, uuid.UUID]) -> None:
    h = auth(sub(people, "a"))
    client.post("/api/v1/me/courses", headers=h, json={"course_code": "STA201", "course_name": "Statistics"})
    r = client.post("/api/v1/me/history", headers=h, json=_hist("STA201", "A", "Fall 2025"))
    assert r.status_code == 409 and r.json()["detail"]["code"] == "in_my_courses"


def test_latest_retake_rule_uses_semester_order(client: TestClient, people: dict[str, uuid.UUID], monkeypatch) -> None:  # type: ignore[no-untyped-def]
    """T-014 #1: with a LATEST policy the later semester must win regardless of entry order."""
    from dataclasses import replace

    from aaie.rules import RetakePolicy
    from compass_api.routes import me

    latest = replace(me.grading_policy(), retake_policy=RetakePolicy.LATEST)
    monkeypatch.setattr(me, "grading_policy", lambda: latest)
    h = auth(sub(people, "c"))
    # Entered newest first on purpose
    assert client.post("/api/v1/me/history", headers=h, json=_hist("EE260", "A", "Spring 2025")).status_code == 201
    assert client.post("/api/v1/me/history", headers=h, json=_hist("EE260", "F", "Fall 2024")).status_code == 201
    gpa = client.get("/api/v1/me/gpa", headers=h).json()
    # Student C: B(3) + A(3) graded, then EE260 latest = A -> (9 + 12 + 12) / 9 = 3.67
    assert gpa["gpa"] == "3.67", gpa


def test_missing_credits_is_not_treated_as_zero(
    client: TestClient, engine: Engine, people: dict[str, uuid.UUID]
) -> None:
    with engine.begin() as conn:
        conn.execute(
            text("""INSERT INTO core.course_attempt (student_id, manual_course_code, manual_course_name,
                             status, final_grade_symbol, source, manual_term_label)
                             VALUES (:u, 'ENG102', 'English', 'completed', 'A', 'imported', 'Fall 2023')"""),
            {"u": people["h"]},
        )
    r = client.get("/api/v1/me/gpa", headers=auth(sub(people, "h")))
    assert r.status_code == 409 and r.json()["detail"]["code"] == "missing_credits"


def test_app_role_cannot_grant_itself_roles(engine: Engine, people: dict[str, uuid.UUID]) -> None:
    """T-013 #1: compass_app has no write access to user_role."""
    with engine.begin() as conn:
        conn.execute(text("SET LOCAL ROLE compass_app"))
        with pytest.raises(ProgrammingError, match="permission denied"):
            conn.execute(
                text("INSERT INTO core.user_role (user_id, role_code) VALUES (:u, 'super_admin')"), {"u": people["a"]}
            )


def test_app_role_cannot_insert_attempt_for_another_student(engine: Engine, people: dict[str, uuid.UUID]) -> None:
    with engine.begin() as conn:
        conn.execute(text("SET LOCAL ROLE compass_app"))
        conn.execute(text("SELECT set_config('app.user_id', :u, true)"), {"u": str(people["a"])})
        with pytest.raises(ProgrammingError, match="row-level security"):
            conn.execute(
                text("""INSERT INTO core.course_attempt (student_id, manual_course_code, manual_course_name,
                                 source) VALUES (:c, 'X101', 'x', 'student_entered')"""),
                {"c": people["c"]},
            )
