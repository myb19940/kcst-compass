# Task board (owned by 01 Master Orchestrator)

Phase 0 planning is complete and awaiting owner approval. Milestone M1 tasks below are PROPOSED.

| ID | Title | Agent | Reviewers | Depends | Status |
|---|---|---|---|---|---|
| T-001 | Monorepo tooling (pnpm, uv, ruff, mypy, pre-commit) | 29 DevOps | 30 | – | PROPOSED |
| T-002 | Docker compose: Postgres 16 + pgvector, API, web | 29 DevOps | 25 | T-001 | PROPOSED |
| T-003 | CI: lint, typecheck, tests, secret + dependency scan | 29 DevOps | 25, 30 | T-001 | PROPOSED |
| T-004 | Schema v0.1 migration (identity, tenancy, catalog, enrolment, history) | 04 DB | 03, 26 | T-002 | PROPOSED |
| T-005 | RLS policies + authorization test matrix | 04 DB | 25, 26 | T-004 | PROPOSED |
| T-006 | Auth integration + RBAC middleware | 05 Backend | 25 | T-004 | PROPOSED |
| T-007 | Grading-policy config format + GPA engine | 12 GPA | 11, 27, 28 | T-001 | PROPOSED |
| T-008 | Synthetic data generator + Students A–G fixtures | 27 QA | 11 | T-004 | PROPOSED |
| T-009 | Design tokens + base components (RTL/LTR, dark) | 08 UI/UX + 06 FE | 02 | T-001 | PROPOSED |
| T-010 | OpenAPI v0.1 (auth, me, courses, history, gpa) | 03 Architect | 05 | T-004 | PROPOSED |
| T-011 | Student shell: login, home, My Courses (manual entry), Academic History, GPA | 06 FE | 08, 27 | T-006, T-009, T-010 | PROPOSED |
| T-012 | Academic recompute pipeline (history → GPA → progress) | 05 Backend | 12, 27 | T-007, T-011 | PROPOSED |
