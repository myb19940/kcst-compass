# CLAUDE.md — KCST Compass

KCST Compass is the student/faculty/admin platform for Kuwait College of Science and Technology.
AAIE (Adaptive Academic Intelligence Engine) is the university-agnostic academic intelligence core underneath it.
Project owner: Mohammad. Current phase: **M1 (foundation + student core slice), approved 2026-12-17.** Later milestones still need owner approval (ROADMAP.md).

## Read first
1. MASTER_SPECIFICATION.md (requirements, IDs `REQ-*`)
2. ARCHITECTURE.md and docs/adr/
3. DECISIONS.md
4. agents/COLLABORATION.md and agents/REGISTRY.md
5. knowledge/university/REQUIREMENTS_REGISTER.md (what is confirmed vs assumed vs OPEN)

## Repository map
| Path | Purpose |
|---|---|
| `.claude/agents/` | 30 native subagent definitions |
| `agents/` | Registry, collaboration rules, task template |
| `tasks/BOARD.md` | Task board owned by the Master Orchestrator |
| `knowledge/` | Shared knowledge: university facts, rules, plans, catalog, math models, design system, security policies |
| `apps/web` | Next.js web app (all roles) |
| `apps/mobile` | Expo app (Phase 7) |
| `backend/` | FastAPI modular monolith (API, auth, services) |
| `academic-engine/` | AAIE core: rules, GPA, graph, evidence, profiles, exams, patterns (pure Python, no I/O) |
| `schedule-engine/` | OR-Tools CP-SAT timetable optimiser (pure Python) |
| `prediction-engine/` | Grade forecasting baselines and models |
| `ai-assistant/` | RAG + LLM explanation layer (calls engines via tools) |
| `university-services/` | Library, clinic, finance, parking, clubs, admin, navigation |
| `integrations/` | File imports and future SIS/LMS adapters |
| `database/` | schema.sql, migrations, RLS policies, seed (synthetic only) |
| `tests/` | Cross-module, E2E, scenario tests |

## Non-negotiable rules (summary of spec §52)
- Deterministic logic (GPA, credits, prereqs, conflicts, scheduling, scoring) never uses an LLM.
- Never fabricate regulations, records, schedules, rooms or test results. Unknown = OPEN in the register.
- Hard constraints always beat soft scores. Missing optional data never lowers a student's score.
- Students never see internal scores, weights, penalties, learning stages or AnalyzableCourseCount.
- Medical and financial data are isolated; never AAIE inputs by default.
- Synthetic data only in development. No secrets in git or frontend code.
- Arabic RTL + English LTR, light + dark mode, KCST logo and maroon palette preserved.
- Owner approval required for: destructive changes, paid services, production deploys, real university system access, removing functionality.

## Conventions
- Python 3.12, `uv`, `ruff`, `mypy --strict` for engines, `pytest`.
- TypeScript strict, pnpm workspaces, ESLint, Vitest, Playwright.
- Conventional commits; one task ID per branch: `task/T-XXX-short-name`.
- Every academic formula needs a factor card in `knowledge/mathematical-models/factors/`.
