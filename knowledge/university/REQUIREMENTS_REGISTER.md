# Requirements register: confirmed vs assumed vs OPEN
Nothing here is invented. OPEN items block only the features listed; development continues with clearly marked placeholder config.

## Confirmed by the owner (master prompt, 2026-12-17)
- Programs: ECE, CE, CS. Tuition 175 KWD/credit (configurable). Locker fee 5 KWD/year (configurable). Morning 08:00–14:00, evening after 14:00. Brand palette values. T and Foundation semantics as described in the spec.

## OPEN — needed from KCST
| ID | Question | Blocks |
|---|---|---|
| Q-ACAD-01 | Official letter-grade scale and grade points (A…F, +/−?) | GPA (M1 uses a placeholder 4.0 scale flagged UNCONFIRMED) |
| Q-ACAD-02 | Retake policy: replace, average, or best attempt? Limits? | GPA with repeats |
| Q-ACAD-03 | PARTIAL: Foundation courses carry 0 credits on the ECE plan (sources #3). Still OPEN: GPA treatment, placement rules | Foundation rules |
| Q-ACAD-04 | PARTIAL: W exists, with separate deadlines for PUC and self-funded students (sources #2). Still OPEN: GPA/credit effect of W, I, AU | GPA, credits |
| Q-ACAD-05 | Credit limits per term (min/max, probation, honours, summer) | Smart Registration |
| Q-ACAD-06 | PARTIAL: ECE plan v_all captured in `knowledge/degree-plans/ece-plan-v_all.yaml` (sources #3). Still OPEN: CE, CS and other plans; minimum grades; recommended term per course | Graduation plan, registration |
| Q-ACAD-07 | Official student status values (active, probation, …) | Digital ID |
| Q-ACAD-08 | OPEN. ECE total 144 credits is derived from group minimums, not stated. GPA and residency rules unknown | Graduation plan |
| Q-ACAD-09 | PARTIAL: ECE plan courses (codes, English names, credits) and Spring 2026-27 timetable courses (codes, titles, lab sections). Still OPEN: Arabic names, credits for non-ECE courses | Assisted entry |
| Q-ACAD-10 | RESOLVED for structure: Fall and Spring (~15–16 weeks) and Summer (~8 weeks), named by academic year, e.g. "Spring 2026-27" (sources #2, #4). Still OPEN: how often each course is offered | Critical path |
| Q-ACAD-11 | ECE engineering-required group lists 77 credits against a 73 minimum. Are CE100 and CS100 alternatives? | ECE graduation plan |
| Q-ACAD-12 | Make-up midterms: the 2023/24 guidelines say none (midterm weight moves to the final); the 2025-26 calendar lists make-up dates. Which applies? | Grade calculator |
| Q-ACAD-13 | Timetable: what do the three seat numbers and the "(x,y,z)" figures mean (capacity, enrolled, remaining)? | Registration, seat display |
| Q-ACAD-14 | Timetable: how is a lab section ("-H" code) tied to its lecture section? Must they be taken together? | Schedule engine |
| Q-ACAD-15 | Official Arabic titles for calendar events and courses (ours are translations) | Arabic UI |
| Q-DATA-01 | PARTIAL: timetable is published as a PDF (parsed into `knowledge/course-catalog/timetable-spring-2026-27.csv`). Still OPEN: exam timetables, a machine-readable export | Imports |
| Q-DATA-02 | PARTIAL: an SIS with student and faculty portals exists (registration page, sources #3). Still OPEN: vendor and API access | Integrated mode |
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
- A1 KCST time zone Asia/Kuwait. CONFIRMED: teaching week Sunday–Thursday; midterms and some exams use Saturdays (sources #2, #4).
- A2 Placeholder 4.0 grade scale for development only.
- A3 Students may self-enter data; official data overrides when available.
- A4 Arabic is the default locale.
- A5 Semester labels: KCST uses "<Fall|Spring|Summer> YYYY-YY" (academic year, sources #2, #4). Also accepted: "<Season> <year>" and Arabic equivalents. Within academic year Y-(Y+1): Fall (Y) < Spring (Y+1) < Summer (Y+1).

## Sources
The four documents uploaded by the owner on 2026-12-17 are summarised in `sources/README.md` (#1 Academic Guidelines 2023/24,
#2 Academic Calendar 2025-26, #3 registration study-plan page, #4 Spring 2026-27 timetable).
