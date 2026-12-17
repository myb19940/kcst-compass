"""Database access. Each request runs in one transaction under the least-privilege compass_app role,
with app.user_id / app.role set so Postgres row-level security applies as a second line of defence."""

from __future__ import annotations

from collections.abc import Iterator
from functools import lru_cache

from sqlalchemy import Connection, Engine, create_engine, text

from compass_api.settings import get_settings


@lru_cache
def get_engine() -> Engine:
    return create_engine(get_settings().database_url, pool_pre_ping=True)


def scoped_connection(engine: Engine, user_id: str | None, role: str) -> Iterator[Connection]:
    with engine.begin() as conn:
        conn.execute(text("SET LOCAL ROLE compass_app"))
        conn.execute(
            text("SELECT set_config('app.user_id', :u, true), set_config('app.role', :r, true)"),
            {"u": user_id or "", "r": role},
        )
        yield conn
