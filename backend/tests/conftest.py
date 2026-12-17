"""Test setup. Integration tests need COMPASS_TEST_DATABASE_URL pointing at an empty database
with database/migrations applied; they are skipped otherwise. All data here is synthetic."""

from __future__ import annotations

import os
import time
import uuid
from collections.abc import Iterator

import jwt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine, text

DEV_SECRET = "test-only-secret-not-used-anywhere-else-0123456789"
UNI = uuid.UUID("00000000-0000-0000-0000-000000000001")

os.environ["COMPASS_JWT_DEV_SECRET"] = DEV_SECRET
os.environ["COMPASS_ENVIRONMENT"] = "test"
DB_URL = os.environ.get("COMPASS_TEST_DATABASE_URL")
if DB_URL:
    os.environ["COMPASS_DATABASE_URL"] = DB_URL


def make_token(
    sub: str,
    *,
    exp_in: int = 300,
    aud: str = "kcst-compass-api",
    iss: str = "kcst-compass-dev",
    secret: str = DEV_SECRET,
) -> str:
    now = int(time.time())
    return jwt.encode({"sub": sub, "iat": now, "exp": now + exp_in, "aud": aud, "iss": iss}, secret, "HS256")


def auth(sub: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {make_token(sub)}"}


@pytest.fixture(scope="session")
def client() -> Iterator[TestClient]:
    from compass_api.db import get_engine
    from compass_api.settings import get_settings

    get_settings.cache_clear()
    get_engine.cache_clear()
    from compass_api.main import create_app

    with TestClient(create_app()) as c:
        yield c


@pytest.fixture(scope="session")
def engine() -> Engine:
    if not DB_URL:
        pytest.skip("COMPASS_TEST_DATABASE_URL not set")
    return create_engine(DB_URL)


def _user(conn, sub: str, roles: list[str], student_id: str | None = None) -> uuid.UUID:  # type: ignore[no-untyped-def]
    uid = uuid.uuid4()
    conn.execute(
        text(
            "INSERT INTO core.app_user(id, university_id, auth_subject, email, display_name_en) "
            "VALUES (:id, :uni, :s, :e, :n)"
        ),
        {"id": uid, "uni": UNI, "s": sub, "e": f"{sub}@example.test", "n": sub},
    )
    for r in roles:
        conn.execute(text("INSERT INTO core.user_role(user_id, role_code) VALUES (:u, :r)"), {"u": uid, "r": r})
    if student_id:
        conn.execute(
            text("INSERT INTO core.student(user_id, university_id, university_student_id) VALUES (:u, :uni, :sid)"),
            {"u": uid, "uni": UNI, "sid": student_id},
        )
    return uid


@pytest.fixture(scope="session")
def people(engine: Engine) -> dict[str, uuid.UUID]:
    """Synthetic users. Student C: 2 graded courses + 6 transfer (T) courses. Student H: a retaken course."""
    tag = uuid.uuid4().hex[:8]
    with engine.begin() as conn:
        conn.execute(
            text(
                "INSERT INTO core.university(id, code, name_en, name_ar) VALUES (:id, 'KCST', "
                "'Kuwait College of Science and Technology', 'KCST') ON CONFLICT DO NOTHING"
            ),
            {"id": UNI},
        )
        ids = {
            "a": _user(conn, f"student-a-{tag}", ["student"], f"A{tag}"),
            "c": _user(conn, f"student-c-{tag}", ["student"], f"C{tag}"),
            "h": _user(conn, f"student-h-{tag}", ["student"], f"H{tag}"),
            "prof": _user(conn, f"prof-{tag}", ["professor"]),
        }
        hist = [("c", "CS101", "B"), ("c", "MATH101", "A")] + [("c", f"GE10{i}", "T") for i in range(6)]
        hist += [("h", "EE201", "F"), ("h", "EE201", "B")]
        for who, code, grade in hist:
            status = "transferred" if grade == "T" else "completed"
            conn.execute(
                text("""INSERT INTO core.course_attempt (student_id, manual_course_code, manual_course_name,
                                 manual_credit_units, status, final_grade_symbol, source)
                                 VALUES (:u, :c, :c, 3, CAST(:st AS core.attempt_status), :g, 'student_entered')"""),
                {"u": ids[who], "c": code, "st": status, "g": grade},
            )
    ids["tag"] = tag  # type: ignore[assignment]
    return ids


@pytest.fixture(scope="session")
def reference(engine: Engine, people: dict[str, uuid.UUID]) -> None:
    """Official KCST reference data (public documents in knowledge/), loaded the same way as in deployment."""
    from compass_api.reference_data import load_all

    with engine.begin() as conn:
        load_all(conn, UNI)
