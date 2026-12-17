# Testing strategy (v0.1)
Owner: 27 QA. Independent validation of models: 28 AI Validation.

| Level | Tooling | Scope |
|---|---|---|
| Unit | pytest + hypothesis | rules, GPA, graph, evidence, scoring, optimiser constraints |
| Property | hypothesis | GPA invariants (order-independence, T/P/F never change GPA, no double counting), schedule outputs never conflict |
| Integration | pytest + Postgres container | API + DB + RLS, recompute pipeline, imports |
| Authorization | generated matrix | every endpoint × every role × own/other resource |
| E2E | Playwright | student journeys in ar/RTL + en/LTR, light + dark, 3 viewports |
| Accessibility | axe-core | WCAG 2.2 AA on every page |
| Visual | Playwright snapshots | RTL/LTR, dark contrast |
| Mobile | Jest + Maestro/Detox (Phase 7) | |
| Model | offline eval harness | chronological backtests on synthetic cohorts |
| Assistant | eval set + injection corpus | grounding, citations, refusals |

## Scenario fixtures (synthetic)
| Student | Setup | Expected |
|---|---|---|
| A | no history | progression recommendations only; prediction abstains |
| B | 1 graded course | stage A, prediction abstains, progression prioritised |
| C | 2 graded + 6 T | 8 courses satisfy requirements/credits; AnalyzableCourseCount = 2; T excluded from GPA |
| D | Foundation Pass + Fail | Pass satisfies, Fail leaves requirement open; no GPA points from either |
| E | edits a historical final grade | GPA, progress, eligibility, recommendations recomputed once; no duplicates |
| F | 2 exams same day | pressure info displayed; no grade penalty applied |
| G | missing lecture times | time-band factor neutral (abstains); score unchanged vs. same student with no time factor |
| H | retake of a failed course | retake policy applied per config; credits counted once |
| I | student-entered grade conflicts with official | official kept; conflict queued |
| J | two students in one exam | each sees only own seat (API + RLS) |

CI gate: unit + property + integration + authorization must pass on every PR; E2E on main and nightly. Results are reported from CI logs only.
