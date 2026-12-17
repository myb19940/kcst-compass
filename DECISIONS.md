# Decision log

Status: PROPOSED decisions need owner approval; ACCEPTED are in force; OPEN are waiting on information.

| ADR | Decision | Status |
|---|---|---|
| 001 | Clean implementation (no existing code found in project, device folders or repos on 2026-12-17) | ACCEPTED |
| 002 | Modular monolith (FastAPI) + AAIE as pure Python libraries; extract later if needed | PROPOSED |
| 003 | PostgreSQL 16 single cluster; finance and clinic in isolated schemas/roles; RLS defence-in-depth | PROPOSED |
| 004 | Monorepo (pnpm workspaces + uv), OpenAPI as the contract, generated TS client | PROPOSED |
| 005 | Auth provider: OIDC interface; choose between Supabase Auth, self-hosted Keycloak, or KCST SSO (e.g. Microsoft Entra if KCST uses it) | OPEN |
| 006 | Deterministic engines never call an LLM; assistant explains via tool results only | ACCEPTED (spec) |
| 007 | Schedule optimisation with OR-Tools CP-SAT; hard constraints as constraints, soft factors in objective | PROPOSED |
| 008 | Hosting and data residency (Kuwait vs regional cloud) | OPEN |
| 009 | Grade prediction starts with empirical-Bayes shrinkage baselines; ML only after it beats baselines on chronological validation | PROPOSED |
| 010 | Academic policies, grade scales, AAIE weights stored as versioned per-university config | PROPOSED |
| 011 | Postgres-backed job queue instead of Redis initially | PROPOSED |
| 012 | Student-facing explanations come from an approved bilingual phrase catalogue keyed by explanation codes | PROPOSED |
| 013 | Claude Code native subagents in `.claude/agents/` with worktree isolation for parallel tasks | ACCEPTED |

Full ADR texts go in docs/adr/NNN-title.md as each is accepted.
