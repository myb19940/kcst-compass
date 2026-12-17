# KCST Compass — Master Specification (v1.0, normalised)

Source: owner's master development prompt, 2026-12-17. This file restates it as numbered requirements so tasks can cite them. Where this file and the owner's prompt differ, the owner's prompt wins and this file must be corrected. Status of each university fact lives in knowledge/university/REQUIREMENTS_REGISTER.md.

## 0. Product definition
- REQ-000 KCST Compass is the university-facing product for Kuwait College of Science and Technology. AAIE is an independent, multi-university academic intelligence engine underneath it.
- REQ-001 Long-term, modular, secure, commercially viable product; not a demo.
- REQ-002 Three integration modes: Manual, File-based (Excel/CSV/PDF with validation, preview, approval), Integrated (future authorised adapters: SIS, LMS, registration, records, SSO, timetable). Fully functional without integration.
- REQ-003 Every academic datum carries provenance: student_entered, admin_entered, imported, official_integration. Student-entered data never silently overwrites verified official records.

## 1. Roles (REQ-010..)
Student, Professor, Registration, University Administration, Finance, Library Staff, Clinic Staff, Security, Student Life, Club Management, Super Administrator. Each has its own dashboard. RBAC + server-side authorization + row-level restrictions. Students see only their own private records. Medical and financial data strictly separated.

## 2. Programs and configuration (REQ-020..)
- Initial programs: Electronics & Communications Engineering, Computer Engineering, Computer Science.
- Admin-configurable: programs, degree plans (versioned), course categories, graduation requirements, prereqs, coreqs, credit requirements, grading policies, electives, foundation requirements. Nothing hardcoded.

## 3. Student experience
- REQ-030 Home: name, university ID, next lecture, next exam, current GPA, current courses, important notifications, emergency support. Nothing else by default.
- REQ-031 Digital ID: official logo, photo (when authorised), name, ID, program, status. Must not claim to replace the official ID without university approval.
- REQ-032 My Courses (موادي): records courses already officially registered. Assisted entry (2-char code prefix → course → section → auto-fill code, name, credits, instructor, section, days, time, room, lab). Manual entry (required: code, name; everything else optional, fillable later). No conflict checks, no section suggestions. Card shows essentials + two actions: Grades (الدرجات), Details (التفاصيل).
- REQ-033 Grade tracking per course: quiz, midterm, final, assignment, report, lab, project, presentation, participation, custom. Fields: name, obtained, max, weight?, date?, deadline?, submitted_at?, notes?. Compute recorded marks, recorded %, weighted performance (when weights known), remaining opportunities (when structure known). Missing ≠ zero. Partial ≠ final. Distinguish recorded / expected / official.
- REQ-034 Academic History (السجل الأكاديمي): by semester; manual, bulk, autocomplete, edit, delete, attempts. Preserve code, name, category, credits, final grade, numeric grade, semester, instructor, section, lecture/lab/exam schedule, assessments, provenance. Completing a current course moves it into history without information loss.
- REQ-035 Transfer grade T: satisfies requirement, counts graduation credits, satisfies prereqs, excluded from GPA and from grade-based analysis. Comparable verified grades may be stored as supporting evidence only.
- REQ-036 Foundation: Pass / Fail / Exempt; multiple courses; no artificial GPA points; official regulations govern credits and GPA; weak influence on advanced predictions.
- REQ-037 Unified academic data: one source of truth; any final-grade change recomputes history, semester and cumulative GPA, graduation plan, completed/remaining, prereq eligibility, smart registration, AAIE. No duplicates, no double counting; attempts preserved; official retake policy applied.
- REQ-038 GPA calculator (deterministic): cumulative, semester, target, scenarios, required future grades, retakes, remaining credits, improvement planning. GPA = Σ eligible quality points / Σ eligible GPA credits; QP = grade points × credits. Handles T, foundation, F, repeats, W and other official statuses. Configurable mapping. No LLM.
- REQ-039 Graduation planning: degree plan as dependency graph; required, electives, prereq, coreq, min grades, foundation, credits; completed/remaining/available/blocked; bottlenecks; unlock ranking (direct + indirect, required, verified offering frequency, critical path); no double counting; cycle detection.
- REQ-040 Smart Registration: CP optimisation over published sections. Hard: no lecture/lab conflicts, valid prereqs/coreqs, credit limits, real availability. Soft: preferences, time-performance history, difficulty, workload balance, graduation efficiency, exam spacing, category mix. Morning 08:00–14:00, Evening after 14:00. Multiple valid options with full section details. Alternatives on conflict. Unpublished timetable → "قيد التنزيل" / "Schedule not yet published". No LLM-generated schedules.

## 4. AAIE (REQ-050..)
- REQ-050 Combines deterministic rules, mathematical scoring, statistics, constraint optimisation, adaptive personalisation, evidence quality, uncertainty. Separate from the LLM; the LLM only explains validated outputs.
- REQ-051 Configurable, normalised factor scoring; documented factor cards; no arbitrary weights presented as proven; hard vs soft separation; no double counting of correlated factors; missing data neutral; all internals hidden from students.
- REQ-052 Cold start: AnalyzableCourseCount (internal). Stages A (0–1), B (2–3), C (4–7), D (8+) as configurable starting rules; per-factor evidence and confidence.
- REQ-053 Evidence quality from count, relevance, completeness, recency, comparability, source, assessment/schedule/exam availability; shrinkage; abstention; T without comparable grades adds no grade evidence; foundation P/F adds no performance score; profile updates on every reliable record; no permanent labels.
- REQ-054 Course categories (multi-label): Mathematics, Physics, Basic Sciences, Programming, Electronics, Communications, Computer Engineering, Computer Science, General Engineering, Business, English, General Education, Foundation. No naive cross-category transfer.
- REQ-055 Class-time analysis (08:00, morning, midday, afternoon, evening) controlling for difficulty, category, load; no conclusions from one course; no causal claims.
- REQ-056 Assignment/report timing analysis; no penalty for missing info; late ≠ low ability; excused delays distinguished.
- REQ-057 Exams: admin upload (Excel/CSV/PDF/manual) with validation and preview; per-student seat matching; never expose another student's seat; student view with countdown; manual fallback.
- REQ-058 Exam pressure: same-day, consecutive, clustered, short gaps, duration, time, difficulty, prep time; history kept with exam grades; individual effects; no fixed unvalidated penalties.
- REQ-059 Grade prediction: current-course forecasting and future-course prediction, ranges only with sufficient evidence, intervals, interpretable baselines first, advanced models only if they beat baselines, chronological validation, leakage prevention, evaluated for error, coverage, calibration, per-category, per-data-quality, stability, bias; independent validation.
- REQ-060 Positive guidance language; never label students; never expose penalties, weights, stages, counts, formulas, rankings.

## 5. Assistant (REQ-070..)
Bilingual RAG assistant over approved documents with source references, connected to engine outputs via scoped tools. Never invents regulations, grades, dates, timetables, requirements or rooms. Uploaded documents are untrusted; prompt-injection defences.

## 6. Personal schedule (REQ-080)
Lectures, labs, quizzes, exams, study sessions, clubs, personal events, custom reminders; multi-day and daily recurrence; optional reminders; first-lecture travel-time reminder; navigation with permission; no continuous location tracking.

## 7. Services (REQ-090..)
- Navigation: multi-floor indoor map from verified plans only; rooms, labs, halls, offices, registration, cafeteria, library, clinic; search; routes; accessible routes; positioning-ready.
- Parking: multi-floor, availability, accessible/faculty/visitor, event reservations, alternatives, assignment, nearest to chosen entrance; admin reservations; sensor/gate/controller adapters; no real-time claims without verified data; labelled simulation mode.
- Library: study rooms, availability, borrowed books, deadlines, robotics facilities (authorised); admin management; no overlapping reservations.
- Clinic: staff search by ID, visits, observations, recommendations; student sees own authorised info; isolated from professors, clubs, general admins and AAIE.
- Clubs: admin creates and assigns; club managers approve members, publish events/announcements/articles/photos, manage registrations; public page shows name, leadership, member count, public events/content only.
- Security & lockers: incidents, lost & found, map, emergency; lockers (number, location, availability, student, payment, renewal); annual fee 5 KWD configurable.
- Finance: tuition 175 KWD per credit configurable; semester cost, installments (estimates, not invoices), balance and history when available, review requests; finance admin views.
- Professor portal: courses, authorised student lists, announcements, materials, communication, attendance, office visit requests (student, date, time, office, reason, notes), notifications; QR attendance with expiring codes, membership checks, replay prevention, no unnecessary location tracking.
- Announcements: target individual, major, course, section, department, university; notification categories; preferences; authorisation.
- Reports and inquiries: academic, suggestion, complaint, campus issue, service request; anonymous when permitted; Submitted → Under review → In progress → Resolved → Closed; reporter identity protected.
- Admin dashboard: users, roles, permissions, programs, catalog, plans, prereqs, timetables, exams, grading, foundation, services, clubs, announcements, reports, settings, audit logs; aggregate analytics; AAIE parameter configuration; version history for policies and model configs.
- Simulation platform (separate web app): Arduino, logic gates, circuits, electronics, programming, networks, oscilloscope, multimeter; levels, objectives, progress, challenges.
- Public landing page: bilingual, light/dark, restrained animation, no false store claims.

## 8. Design (REQ-100..)
KCST logo and maroon palette. Light: bg #FFFFFF, cards #FFFFFF, secondary #F6F4F1, borders #ECECEC. Dark: bg #161616, cards #222222, borders #303030, secondary #1C1C1C. Semantic colours only for states. Arabic RTL, English LTR, desktop/tablet/mobile, light/dark. Modern, premium, minimal, student-first, progressive disclosure. Avoid clutter, nested cards, excessive icons/animations, poor dark contrast.

## 9. Security and privacy (REQ-110..)
Secure auth, RBAC, server-side authz, RLS, TLS, encryption at rest where appropriate, password handling, sessions, rate limits, validation, secure uploads, audit logs, backups, secret management, dependency scanning, vulnerability testing. Data-source tracking, consent, minimisation, retention, export, deletion, sensitive-data separation. Synthetic data in development. No real student data to AI providers without authorisation and safeguards. No protected characteristics in predictions. Predictions are guidance only, never for disciplinary or admission decisions.

## 10. Cost (REQ-120)
No LLM calls for deterministic work. LLM only for conversation, explanation, document understanding. Caching. AI usage and cost tracking. The 30 agents are development-time only.

## 11. Testing (REQ-130)
Automated tests for every item in spec §49, including scenario Students A–G (see docs/TESTING_STRATEGY.md).

## 12. IP and research (REQ-140)
AAIE research records in docs/research/ distinguishing known methods, proposed improvements, implementation decisions, unvalidated hypotheses and supported findings. No patentability or uniqueness claims without prior-art and legal review.

## 13. Non-negotiable rules
Spec §52 rules 1–21 apply verbatim; summarised in CLAUDE.md.
