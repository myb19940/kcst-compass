# Agent collaboration rules

## Hierarchy
```
Owner (Mohammad) — approvals for irreversible / paid / production / real-data actions
└── 01 Master Orchestrator — assigns, sequences, integrates, reports
    ├── Group A leads: 02 Product Manager (what), 03 System Architect (how)
    │   └── 04 DB Architect, 05 Backend, 06 Frontend, 07 Mobile, 08 UI/UX, 09 Integration
    ├── Group B lead: 10 Academic Intelligence Architect
    │   └── 11 Math Modeling, 12 GPA & Rules, 13 Prereq Graph, 14 Schedule Opt, 15 Grade Prediction,
    │       16 Exam Intelligence, 17 Behavior Analysis, 18 AI Assistant & RAG
    ├── Group C (services): 19-24, coordinated by 05 Backend for shared APIs
    └── Group D (independent gates): 25 Security, 26 Privacy, 27 QA, 28 AI Validation, 29 DevOps, 30 Code Review
```
Group D agents are independent reviewers and do not report to the agents they review.

## Task lifecycle
`PROPOSED → READY → IN_PROGRESS → IN_REVIEW → VERIFIED → INTEGRATED` (or `BLOCKED`).
Only the Master Orchestrator moves a task to READY or INTEGRATED. Only reviewers move it to VERIFIED.

## Mandatory reviews
| Change | Required reviewers |
|---|---|
| Academic formula, weight, normalisation | 11 Math Modeling + 28 AI Validation |
| Database migration | 04 DB Architect (+ 26 Privacy if personal data) |
| API contract (OpenAPI) | 03 System Architect + 05 Backend |
| Auth, RLS, uploads, medical, financial, assistant | 25 Cybersecurity + 26 Privacy |
| Any merge to main | 30 Code Review + passing CI |
| GPA / rules | 12 owner, reviewed by 11 + 27 |

## Parallel work
- Each task gets its own git worktree/branch (`task/T-XXX-*`); Claude Code subagents run with `isolation: worktree`.
- A task card lists the files it may touch. Two READY tasks may not share a path; the Orchestrator checks before dispatch.
- Shared contracts (`database/schema.sql`, `backend/openapi.yaml`, `knowledge/academic-rules/*.yaml`) are locked files: one change at a time.

## Evidence
A task is VERIFIED only with: the exact commands run, their real output (or CI link), reviewer sign-off. "Should pass" is not evidence.

## Persistent knowledge
Agents do not rely on chat memory. Decisions go to DECISIONS.md, facts to knowledge/, open questions to the requirements register.
