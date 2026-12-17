"""Authentication: validate bearer JWTs and resolve the caller to a Principal.

Tokens prove identity only. Roles always come from core.user_role in our database, never from token claims,
so a compromised or misconfigured identity provider cannot grant itself staff privileges.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from typing import Annotated, Any

import jwt
from fastapi import Depends, Header, HTTPException, status
from jwt import PyJWKClient
from jwt.types import Options

from compass_api.settings import Settings, get_settings

STAFF_ROLES = frozenset(
    {
        "professor",
        "registration",
        "administration",
        "finance",
        "library",
        "clinic",
        "security",
        "student_life",
        "club_manager",
        "super_admin",
    }
)


@dataclass(frozen=True, slots=True)
class Principal:
    user_id: uuid.UUID
    university_id: uuid.UUID
    subject: str
    roles: frozenset[str] = field(default_factory=frozenset)

    def has(self, *roles: str) -> bool:
        return bool(self.roles.intersection(roles))

    @property
    def primary_role(self) -> str:
        """Most privileged role, used only to inform RLS. Authorization decisions use `roles`."""
        for r in ("super_admin", "registration", "administration", "professor", "student"):
            if r in self.roles:
                return r
        return next(iter(sorted(self.roles)), "anonymous")


def _unauthorized(detail: str) -> HTTPException:
    return HTTPException(status.HTTP_401_UNAUTHORIZED, detail=detail, headers={"WWW-Authenticate": "Bearer"})


_jwks_clients: dict[str, PyJWKClient] = {}
DEV_ENVIRONMENTS = frozenset({"development", "test"})


def decode_token(token: str, settings: Settings) -> dict[str, Any]:
    options: Options = {"require": ["exp", "iat", "sub", "iss", "aud"]}
    try:
        if settings.jwt_jwks_url:
            client = _jwks_clients.setdefault(settings.jwt_jwks_url, PyJWKClient(settings.jwt_jwks_url))
            key = client.get_signing_key_from_jwt(token).key
            return jwt.decode(
                token,
                key,
                algorithms=["RS256", "ES256"],
                audience=settings.jwt_audience,
                issuer=settings.jwt_issuer,
                options=options,
            )
        # Dev tokens only in explicitly named non-production environments, with a strong secret (T-013).
        secret = settings.jwt_dev_secret.get_secret_value() if settings.jwt_dev_secret else ""
        if settings.environment not in DEV_ENVIRONMENTS or len(secret) < 32:
            raise _unauthorized("Authentication is not configured")
        return jwt.decode(
            token,
            secret,
            algorithms=["HS256"],
            audience=settings.jwt_audience,
            issuer=settings.jwt_issuer,
            options=options,
        )
    except jwt.PyJWTError:
        raise _unauthorized("Invalid or expired token") from None


def bearer_claims(
    authorization: Annotated[str | None, Header()] = None,
    settings: Annotated[Settings, Depends(get_settings)] = None,  # type: ignore[assignment]
) -> dict[str, Any]:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise _unauthorized("Missing bearer token")
    return decode_token(authorization.split(" ", 1)[1].strip(), settings)
