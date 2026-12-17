# Architecture — KCST Compass / AAIE (v0.1, proposed)

## 1. Shape: modular monolith + pure engines
One FastAPI backend deployable, split into strict internal modules, plus AAIE engines as **pure Python packages** (no DB, no network, no LLM). The backend loads data, calls engines, stores results. This gives one thing to deploy and secure now, and lets AAIE be extracted into its own service (or sold to another university) later without rewriting it.

```mermaid
flowchart LR
  subgraph Clients
    W[Next.js web<br/>student / faculty / admin]
    M[Expo mobile<br/>Phase 7]
    L[Landing site]
    S[Simulation platform<br/>separate app]
  end
  subgraph Backend["FastAPI modular monolith"]
    GW[API layer<br/>auth, RBAC, rate limit, validation]
    ID[identity & tenancy]
    AC[academic records<br/>courses, history, assessments]
    PL[planning<br/>graduation, registration]
    EX[exams]
    SV[services<br/>library, parking, lockers, clubs, reports]
    FI[finance - isolated]
    CL[clinic - isolated]
    NT[notifications & announcements]
    IM[imports & adapters]
    AS[assistant gateway]
    JB[job worker<br/>recompute, imports, reminders]
  end
  subgraph AAIE["AAIE (pure Python libraries)"]
    R[rules & GPA]
    G[prerequisite graph]
    E[evidence & profile]
    SC[scoring]
    O[schedule optimiser<br/>OR-Tools CP-SAT]
    P[prediction]
    XP[exam pressure]
  end
  DB[(PostgreSQL 16<br/>RLS + pgvector)]
  OBJ[(Object storage<br/>uploads, photos)]
  LLM[[Claude API<br/>server-side only]]
  EXT[[Future: SIS / LMS / SSO / sensors]]

  W & M --> GW
  GW --> ID & AC & PL & EX & SV & FI & CL & NT & IM & AS
  AC & PL & EX --> R & G & E & SC & O & P & XP
  ID & AC & PL & EX & SV & FI & CL & NT & IM & JB --> DB
  IM --> OBJ
  AS --> LLM
  AS -->|tool calls, caller-scoped| AC & PL & EX
  IM -.adapters.-> EXT
```

## 2. Module rules
- Modules talk through Python service interfaces, never through each other's tables.
- `finance` and `clinic` live in separate Postgres schemas with separate DB roles; the academic modules and AAIE have **no grants** on them.
- AAIE packages import nothing from `backend/`. Inputs are typed dataclasses; outputs include `confidence`, `evidence`, `abstained` and an internal `explanation_codes` list that the UI maps to approved student-facing sentences.
- The assistant can only call a fixed tool list that reuses the same authorised service functions as the REST API, scoped to the caller's identity.

## 3. Academic recompute pipeline
Any write to `course_attempt` (final grade, status) emits an `academic_record_changed` event → job worker recomputes in order: GPA snapshot → requirement satisfaction → prerequisite eligibility → student evidence profile → cached recommendations invalidated. Each step is idempotent and keyed by `(student_id, record_version)`, so double runs cannot double-count.

## 4. Data provenance and precedence
Every academic row has `source` (student_entered | admin_entered | imported | official_integration), `source_ref`, `verified_at`. Precedence: official_integration > admin_entered/imported (approved) > student_entered. A lower-precedence write to a field that holds a verified value creates a pending conflict instead of overwriting.

## 5. Multi-university readiness
`university_id` on every tenant-owned table; academic policy, grading scale, categories, time bands and AAIE parameters are per-university, versioned config. KCST is tenant #1.

## 6. Technology selection
| Concern | Choice | Notes |
|---|---|---|
| Web | Next.js (App Router) + TypeScript + Tailwind + shadcn/ui | `next-intl` for ar/en; Tailwind logical properties for RTL |
| Mobile | Expo / React Native | Phase 7; shares generated API client and tokens |
| API | Python FastAPI + Pydantic v2 + SQLAlchemy 2 + Alembic | same language as AAIE |
| DB | PostgreSQL 16 + pgvector | RLS as defence-in-depth behind app-layer authz |
| Jobs | Postgres-backed queue (e.g. Procrastinate) | avoids Redis until needed |
| Auth | OIDC/JWT behind an interface | provider decision open (ADR-005) |
| Engines | NumPy, SciPy, pandas, NetworkX, OR-Tools CP-SAT; scikit-learn later | |
| LLM | Claude API via backend only | model choice per task, usage metered |
| Tests | pytest, hypothesis, Vitest, Playwright, axe-core | |
| Infra | Docker, GitHub Actions | hosting decision open (ADR-008) |

Rejected for now: microservices (premature), GraphQL (REST + OpenAPI is enough and generates clients), Redis/Kafka (no load justifying them yet), a separate vector DB (pgvector suffices).

## 7. Deployment (proposed, needs approval)
Local: docker compose (postgres+pgvector, api, worker, web). Staging: one container host + managed Postgres. Production: decided with KCST (data residency in Kuwait may be required — see register).

See also: docs/API_ARCHITECTURE.md, docs/SECURITY_ARCHITECTURE.md, docs/aaie/AAIE_ARCHITECTURE.md, database/schema.sql, docs/diagrams/ERD.md.
