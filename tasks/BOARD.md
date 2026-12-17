# Task board (owned by 01 Master Orchestrator)

Owner approved M1 on 2026-12-17 (private GitHub repo). Evidence for VERIFIED tasks is in tasks/evidence/.

| ID | Title | Agent | Reviewers | Depends | Status |
|---|---|---|---|---|---|
| T-001 | Monorepo tooling (pnpm, uv, ruff, mypy, pre-commit) | 29 DevOps | 30 | – | IN_REVIEW |
| T-002 | Docker compose: Postgres 16 + pgvector, API, web | 29 DevOps | 25 | T-001 | IN_REVIEW (db only) |
| T-003 | CI: lint, typecheck, tests, secret + dependency scan | 29 DevOps | 25, 30 | T-001 | VERIFIED (CI green) |
| T-004 | Schema v0.1 migration (identity, tenancy, catalog, enrolment, history) | 04 DB | 03, 26 | T-002 | IN_REVIEW |
| T-005 | RLS policies + authorization test matrix | 04 DB | 25, 26 | T-004 | IN_REVIEW |
| T-006 | Auth integration + RBAC middleware | 05 Backend | 25 | T-004 | IN_REVIEW |
| T-007 | Grading-policy config format + GPA engine | 12 GPA | 11, 27, 28 | T-001 | IN_REVIEW |
| T-008 | Synthetic data generator + Students A–G fixtures | 27 QA | 11 | T-004 | IN_REVIEW (engine + API fixtures; DB seed script pending) |
| T-009 | Design tokens + base components (RTL/LTR, dark) | 08 UI/UX + 06 FE | 02 | T-001 | IN_REVIEW |
| T-010 | OpenAPI v0.1 (auth, me, courses, history, gpa) | 03 Architect | 05 | T-004 | IN_PROGRESS (generated contract for implemented endpoints) |
| T-011 | Student shell: login, home, My Courses (manual entry), Academic History, GPA | 06 FE | 08, 27 | T-006, T-009, T-010 | IN_REVIEW |
| T-012 | Academic recompute pipeline (history → GPA → progress) | 05 Backend | 12, 27 | T-007, T-011 | PROPOSED |
| T-013 | Security review of M1 | 25 Security | 01 | T-006, T-011 | VERIFIED (docs/reviews/2026-12-17-T-013-security-M1.md) |
| T-014 | Code review of M1 | 30 Code Review | 01 | T-006, T-011 | VERIFIED (docs/reviews/2026-12-17-T-014-code-review-M1.md) |
| T-015 | Fix T-013/T-014 high + medium findings | 05 Backend, 12 GPA, 04 DB | 25, 30 | T-013, T-014 | IN_REVIEW |
| T-016 | Remaining low findings: role scopes in RLS, column-level UPDATE grants, non-superuser API login, CSP/HSTS, hide /api/docs in prod, token revocation, SHA-pinned actions, keep form values on error | 05, 06, 29 | 25, 30 | T-015 | PROPOSED |
| T-017 | Bring the 4 KCST documents into the app: register, migration 0004, reference loader, calendar/timetable/plan/catalog endpoints and pages | 09 Integration, 04 DB, 05 Backend, 06 Frontend | 25, 27, 30 | T-015 | DONE |
