# backend — KCST Compass API (FastAPI)

```
uv sync
docker compose -f infrastructure/docker-compose.yml up -d db     # Postgres 16 + pgvector, migrations applied on first start
COMPASS_JWT_DEV_SECRET=<any 32+ char local value> uv run uvicorn compass_api.main:app --reload
```
- Auth: bearer JWT. OIDC via `COMPASS_JWT_JWKS_URL` (provider still open, ADR-005); HS256 dev secret only outside production.
- Roles come from `core.user_role`, never from token claims.
- Every request runs as `compass_app` with `app.user_id`/`app.role` set, so RLS applies behind the endpoint checks.
- Contract: `backend/openapi.json`, regenerate with `uv run python -m compass_api.export_openapi` (CI checks it).
- Tests: `COMPASS_TEST_DATABASE_URL=... uv run pytest` (integration tests skip without it).

## Reference data
After applying migrations, load the official KCST reference data (calendar, ECE plan, timetable) from `knowledge/`:

    uv run python -m compass_api.reference_data

It is idempotent. Integration tests load the same data through the `reference` fixture.
