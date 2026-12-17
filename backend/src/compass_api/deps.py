"""Request dependencies: resolve the Principal and hand out an RLS-scoped connection."""

from __future__ import annotations

import uuid
from collections.abc import Iterator
from typing import Annotated, Any

from fastapi import Depends, HTTPException, status
from sqlalchemy import Connection, text

from compass_api.auth import Principal, bearer_claims
from compass_api.db import get_engine, scoped_connection


def principal(claims: Annotated[dict[str, Any], Depends(bearer_claims)]) -> Iterator[Principal]:
    # Identity lookup runs as a trusted system step (not as the caller) to map sub -> user and roles.
    with get_engine().connect() as conn:
        row = conn.execute(
            text("SELECT id, university_id FROM core.app_user WHERE auth_subject = :s AND is_active"),
            {"s": claims["sub"]},
        ).first()
        if row is None:
            raise HTTPException(status.HTTP_403_FORBIDDEN, detail="No active KCST Compass account")
        roles = conn.execute(text("SELECT role_code FROM core.user_role WHERE user_id = :u"), {"u": row.id}).scalars()
        yield Principal(user_id=row.id, university_id=row.university_id, subject=claims["sub"], roles=frozenset(roles))


CurrentPrincipal = Annotated[Principal, Depends(principal)]


def connection(p: CurrentPrincipal) -> Iterator[Connection]:
    yield from scoped_connection(get_engine(), str(p.user_id), p.primary_role)


Conn = Annotated[Connection, Depends(connection)]


def require_roles(*roles: str):  # type: ignore[no-untyped-def]
    """Dependency factory: deny by default unless the caller holds one of `roles`."""

    def check(p: CurrentPrincipal) -> Principal:
        if not p.has(*roles):
            raise HTTPException(status.HTTP_403_FORBIDDEN, detail="Not permitted")
        return p

    return Depends(check)


def as_uuid(value: str) -> uuid.UUID:
    try:
        return uuid.UUID(value)
    except ValueError:
        raise HTTPException(status.HTTP_404_NOT_FOUND) from None
