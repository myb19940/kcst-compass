"""Authentication checks that need no database."""

from __future__ import annotations

from conftest import make_token
from fastapi.testclient import TestClient


def test_health(client: TestClient) -> None:
    assert client.get("/api/health").json() == {"status": "ok"}


def test_missing_token_is_401(client: TestClient) -> None:
    assert client.get("/api/v1/me").status_code == 401


def test_garbage_token_is_401(client: TestClient) -> None:
    assert client.get("/api/v1/me", headers={"Authorization": "Bearer nope"}).status_code == 401


def test_expired_token_is_401(client: TestClient) -> None:
    t = make_token("x", exp_in=-10)
    assert client.get("/api/v1/me", headers={"Authorization": f"Bearer {t}"}).status_code == 401


def test_wrong_audience_is_401(client: TestClient) -> None:
    t = make_token("x", aud="someone-else")
    assert client.get("/api/v1/me", headers={"Authorization": f"Bearer {t}"}).status_code == 401


def test_wrong_signing_key_is_401(client: TestClient) -> None:
    t = make_token("x", secret="an-attacker-chosen-secret-of-sufficient-length")
    assert client.get("/api/v1/me", headers={"Authorization": f"Bearer {t}"}).status_code == 401


def test_dev_secret_refused_in_production() -> None:
    import pytest
    from compass_api.auth import decode_token
    from compass_api.settings import Settings
    from fastapi import HTTPException
    from pydantic import SecretStr

    s = Settings(environment="production", jwt_dev_secret=SecretStr("x" * 40), jwt_jwks_url=None)
    with pytest.raises(HTTPException) as e:
        decode_token(make_token("x"), s)
    assert e.value.status_code == 401


def test_dev_secret_refused_outside_dev_environments() -> None:
    """T-013 #2: a misspelt environment name must not enable dev tokens."""
    import pytest
    from compass_api.auth import decode_token
    from compass_api.settings import Settings
    from conftest import DEV_SECRET
    from fastapi import HTTPException
    from pydantic import SecretStr

    for env, secret in (("prod", DEV_SECRET), ("staging", DEV_SECRET), ("test", "short-secret")):
        s = Settings(environment=env, jwt_dev_secret=SecretStr(secret), jwt_jwks_url=None)
        with pytest.raises(HTTPException):
            decode_token(make_token("x", secret=secret), s)
