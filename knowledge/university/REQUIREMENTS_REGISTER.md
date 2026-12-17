# Requirements register: confirmed vs assumed vs OPEN
Nothing here is invented. OPEN items block only the features listed; development continues with clearly marked placeholder config.

## Confirmed by the owner (master prompt, 2026-12-17)
- Programs: ECE, CE, CS. Tuition 175 KWD/credit (configurable). Locker fee 5 KWD/year (configurable). Morning 08:00–14:00, evening after 14:00. Brand palette values. T and Foundation semantics as described in the spec.

## OPEN — needed from KCST
| ID | Question | Blocks |
|---|---|---|
| Q-ACAD-01 | Official letter-grade scale and grade points (A…F, +/−?) | GPA (M1 uses a placeholder 4.0 scale flagged UNCONFIRMED) |
| Q-ACAD-02 | Retake policy: replace, average, or best attempt? Limits? | GPA with repeats |
| Q-ACAD-03 | Do Foundation courses carry credits? Count toward graduation? GPA treatment? | Foundation rules |
| Q-ACAD-04 | W, I, AU and other statuses and their effect | GPA, credits |
| Q-ACAD-05 | Credit limits per term (min/max, probation, honours, summer) | Smart Registration |
| Q-ACAD-06 | Degree plans per program and catalog year: course list, credits, prereqs, coreqs, minimum grades, elective groups | Graduation plan, registration |
| Q-ACAD-07 | Official student status values (active, probation, …) | Digital ID |
| Q-ACAD-08 | Graduation GPA requirements and residency rules | Graduation plan |
| Q-ACAD-09 | Course catalog with codes, names (ar/en), credits, lab flags | Assisted entry |
| Q-ACAD-10 | Term structure (fall, spring, summer) and how often each course is offered | Critical path |
| Q-DATA-01 | Can KCST provide timetables and exam schedules as files? Formats? | Imports |
| Q-DATA-02 | Does KCST have an SIS/LMS (e.g. Banner, Moodle) and is API access possible? | Integrated mode |
| Q-DATA-03 | Does KCST use an SSO provider (e.g. Microsoft 365 / Entra ID)? | ADR-005 |
| Q-LEGAL-01 | Applicable Kuwait data-protection rules for student, medical and financial data; data-residency requirement | Hosting ADR-008, clinic, finance |
| Q-LEGAL-02 | Is KCST an official partner? Who approves use of logo and the digital ID? | Branding, Digital ID |
| Q-LEGAL-03 | May de-identified student data be sent to an LLM provider? Under what agreement? | Assistant with real data |
| Q-CAMPUS-01 | Verified floor plans for all buildings and floors | Navigation |
| Q-CAMPUS-02 | Parking layout, entrances, sensor hardware (if any) | Parking |
| Q-BRAND-01 | Official logo files (SVG) and exact maroon hex values | Design system |
| Q-SVC-01 | Library system (borrowing data source), clinic workflow, finance installment rules | Services |
| Q-SVC-02 | Anonymous reporting permitted? Which categories? | Reports |

## Assumptions (to be confirmed)
- A1 KCST time zone Asia/Kuwait; week Sunday–Thursday.
- A2 Placeholder 4.0 grade scale for development only.
- A3 Students may self-enter data; official data overrides when available.
- A4 Arabic is the default locale.
- A5 Semester labels are "<Fall|Spring|Summer> <year>" (Arabic equivalents accepted), ordered Spring < Summer < Fall within a year. KCST naming OPEN (Q-ACAD-10).
