from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

REPO_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    """Runtime configuration. Values come from the environment; nothing secret has a real default."""

    model_config = SettingsConfigDict(env_prefix="COMPASS_", env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://compass:compass_local_dev@127.0.0.1:5432/compass"
    # Auth: the identity provider is still open (ADR-005). Either an OIDC JWKS URL (RS256/ES256) or,
    # for local development only, a shared HS256 secret.
    jwt_issuer: str = "kcst-compass-dev"
    jwt_audience: str = "kcst-compass-api"
    jwt_jwks_url: str | None = None
    jwt_dev_secret: SecretStr | None = None
    environment: str = "development"
    grading_policy_path: Path = REPO_ROOT / "knowledge/academic-rules/kcst-grading-policy.PLACEHOLDER.yaml"


@lru_cache
def get_settings() -> Settings:
    return Settings()
