# Agent registry

Native definitions live in `.claude/agents/`. Each runs as a Claude Code subagent invoked by the Master Orchestrator. The 30 agents are development specialists only; none of them run inside the student-facing product.


## Group A: Management & Software Engineering

| ID | Agent | Model | Owns | Reviewed by |
|---|---|---|---|---|
| 01 | Master Orchestrator (`master-orchestrator`) | opus | `tasks/`, `DECISIONS.md`, `ROADMAP.md`, `CHANGELOG.md` | Product Manager (scope), System Architect (architecture) |
| 02 | Product Manager (`product-manager`) | opus | `docs/product/`, `knowledge/university/REQUIREMENTS_REGISTER.md` | Master Orchestrator, UI/UX Designer |
| 03 | System Architect (`system-architect`) | opus | `ARCHITECTURE.md`, `docs/adr/`, `docs/diagrams/` | Code Review & Documentation, Cybersecurity |
| 04 | Database Architect (`database-architect`) | opus | `database/` | System Architect, Privacy & Data Governance, Cybersecurity |
| 05 | Backend Engineer (`backend-engineer`) | sonnet | `backend/` | Code Review & Documentation, Cybersecurity |
| 06 | Frontend Engineer (`frontend-engineer`) | sonnet | `apps/web/` | UI/UX Designer, QA & Testing, Code Review & Documentation |
| 07 | Mobile Engineer (`mobile-engineer`) | sonnet | `apps/mobile/` | QA & Testing, Cybersecurity |
| 08 | UI/UX Designer (`ui-ux-designer`) | sonnet | `knowledge/design-system/` | Product Manager, Frontend Engineer |
| 09 | Integration Engineer (`integration-engineer`) | sonnet | `integrations/` | Cybersecurity, Privacy & Data Governance |

## Group B: Academic Intelligence & Mathematical Engineering

| ID | Agent | Model | Owns | Reviewed by |
|---|---|---|---|---|
| 10 | Academic Intelligence Architect (`academic-intelligence-architect`) | opus | `docs/aaie/`, `knowledge/mathematical-models/AAIE_ARCHITECTURE.md` | Mathematical Modeling, AI Validation |
| 11 | Mathematical Modeling Agent (`mathematical-modeling`) | opus | `knowledge/mathematical-models/` | AI Validation |
| 12 | GPA & Academic Rules Agent (`gpa-academic-rules`) | sonnet | `academic-engine/rules/`, `knowledge/academic-rules/` | Mathematical Modeling, AI Validation, QA & Testing |
| 13 | Prerequisite Graph Agent (`prerequisite-graph`) | sonnet | `academic-engine/graph/` | Mathematical Modeling, QA & Testing |
| 14 | Schedule Optimization Agent (`schedule-optimization`) | sonnet | `schedule-engine/` | Mathematical Modeling, AI Validation |
| 15 | Grade Prediction Agent (`grade-prediction`) | opus | `prediction-engine/` | AI Validation |
| 16 | Exam Intelligence Agent (`exam-intelligence`) | sonnet | `academic-engine/exams/` | Mathematical Modeling, AI Validation |
| 17 | Student Behavior Analysis Agent (`student-behavior-analysis`) | sonnet | `academic-engine/patterns/` | AI Validation, Privacy & Data Governance |
| 18 | AI Assistant & RAG Agent (`ai-assistant-rag`) | sonnet | `ai-assistant/` | Cybersecurity, Privacy & Data Governance, AI Validation |

## Group C: University Services

| ID | Agent | Model | Owns | Reviewed by |
|---|---|---|---|---|
| 19 | University Services Agent (`university-services`) | sonnet | `university-services/library/`, `university-services/requests/` | QA & Testing, Cybersecurity |
| 20 | Campus Navigation Agent (`campus-navigation`) | sonnet | `university-services/navigation/` | QA & Testing |
| 21 | Smart Parking & IoT Agent (`smart-parking-iot`) | sonnet | `university-services/parking/` | Cybersecurity |
| 22 | Finance Agent (`finance`) | sonnet | `university-services/finance/` | Privacy & Data Governance, Cybersecurity |
| 23 | Administration & Faculty Agent (`administration-faculty`) | sonnet | `university-services/admin/`, `university-services/clubs/`, `university-services/faculty/` | Cybersecurity, Privacy & Data Governance |
| 24 | Educational Simulation Agent (`educational-simulation`) | sonnet | `simulations/` | QA & Testing |

## Group D: Security, Quality & Operations

| ID | Agent | Model | Owns | Reviewed by |
|---|---|---|---|---|
| 25 | Cybersecurity Agent (`cybersecurity`) | opus | `security/`, `knowledge/security-policies/` | Privacy & Data Governance |
| 26 | Privacy & Data Governance Agent (`privacy-data-governance`) | opus | `knowledge/security-policies/PRIVACY.md`, `knowledge/security-policies/DATA_CLASSIFICATION.md` | Cybersecurity |
| 27 | QA & Testing Agent (`qa-testing`) | sonnet | `tests/`, `docs/TESTING_STRATEGY.md` | Code Review & Documentation |
| 28 | AI Validation Agent (`ai-validation`) | opus | `docs/validation/` | Master Orchestrator |
| 29 | DevOps & Performance Agent (`devops-performance`) | sonnet | `infrastructure/`, `.github/` | Cybersecurity |
| 30 | Code Review & Documentation Agent (`code-review-documentation`) | opus | `docs/`, `CHANGELOG.md` | Master Orchestrator |
