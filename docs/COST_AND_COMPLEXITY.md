# Complexity and operating-cost assessment (estimates, not quotes)

## Development complexity
| Area | Complexity | Main risk |
|---|---|---|
| Identity, RBAC, RLS | Medium | getting scoped roles right early |
| Academic records + GPA rules | Medium | unknown official policies |
| Graduation graph | Medium | data quality of degree plans |
| Smart Registration (CP-SAT) | High | constraint modelling, performance with many sections |
| AAIE evidence/profile/prediction | High | small data; validation burden |
| Assistant (RAG + tools) | Medium-High | grounding, injection, cost |
| Services (library, clinic, finance, clubs, lockers, reports) | Medium each, large in total | breadth |
| Navigation | High | depends on verified floor plans |
| Parking + IoT | Medium (simulated) / High (real sensors) | hardware |
| Simulation platform | High (separate product) | scope |
| Mobile app | Medium | store review, notifications |

Rough effort for a solo developer driving the agent team: M1 4–6 weeks; M1–M5 (the academic core + assistant) 5–8 months; full scope 12–18 months. Agents speed up implementation, but review, data gathering from KCST and validation stay human-paced.

## Operating cost (pilot of ~1–3k students)
- Hosting: one small container host + managed Postgres + object storage + backups: low tens to ~150 USD/month depending on provider and Kuwait-residency needs.
- LLM: only for the assistant. Cost scales with conversations × tokens; cut by prompt caching, short retrieved context, a smaller model for routing/simple answers, and no LLM for deterministic work. Budget caps and per-user rate limits are built in from M5. Exact per-token pricing must be checked when the model is chosen.
- Development: Claude Code usage for the agent team is the main development cost; parallel subagents multiply token use, so the Orchestrator should run at most a few in parallel.
- Push notifications, email: free tiers suffice for a pilot.
