# Roadmap

Gate rule: a phase starts only when the previous phase's critical acceptance criteria are verified and the owner approves.

| Milestone | Phase | Scope | Exit criteria |
|---|---|---|---|
| **M0** | 0 Planning | This package: agents, knowledge base, architecture, schema, AAIE framework, report | Owner approval |
| **M1 Foundation + student core slice** | 1 + start of 2 | Tooling, CI, docker, schema v0.1, auth + RBAC + RLS, design tokens, student shell, My Courses (manual), Academic History, deterministic GPA with configurable scale, synthetic Students A–E | Authorization matrix tests pass; GPA suite passes incl. T, foundation, retakes; RTL/LTR + dark Playwright snapshots; CI green |
| M2 Core academic | 2 | Course catalog admin + CSV import, assisted entry, grade tracking, degree plans, graduation plan, unified recompute, academic history migration from current courses | Students A–E scenarios pass end to end; no double counting under property tests |
| M3 Academic intelligence | 3 | Prerequisite graph analytics, evidence quality, cold-start stages, profile, category intelligence, progression recommendations | AI Validation sign-off on factor cards and synthetic backtests |
| M4 Registration + exams | 4 | Timetable import, CP-SAT optimiser, exam import + seat matching, exam pressure, time-band analysis, prediction baselines | Zero invalid schedules in fuzz tests; seat isolation tests; baseline evaluation report |
| M5 Assistant | 5 | Knowledge base of approved docs, RAG, engine tools, bilingual assistant, cost metering | Injection test suite passes; citation required for policy answers; no hallucinated records in eval |
| M6 Services | 6 | Library, clinic, finance, clubs, security, lockers, faculty portal, admin, announcements, reports | Sensitive-data access tests; privacy review |
| M7 Advanced | 7 | Navigation (needs floor plans), parking + simulator, simulation platform, mobile app, landing page | Per-module acceptance |
| M8 Release | 8 | Security, privacy, academic verification, model validation, performance, UAT, deployment, docs | Owner + KCST approval |

## Recommended first milestone: M1
It proves the riskiest foundations (authorization, provenance, the deterministic GPA rules and bilingual UI) on a thin end-to-end slice, without needing any official KCST data beyond a grading scale. Estimated 4–6 weeks of focused work for one developer working with the agent team.
