# Changelog
## [Unreleased]
- KCST documents (guidelines 2023/24, calendar 2025-26, ECE study plan, Spring 2026-27 timetable) added to knowledge/ and
  the requirements register (resolved, partial and new questions).
- Migration 0004: calendar events (staff rows hidden by RLS), section component (lecture/lab), term academic year, nullable
  course credits for courses seen only in the timetable.
- `python -m compass_api.reference_data` loads calendar, ECE plan and timetable (idempotent).
- API: /api/v1/calendar, /terms, /timetable, /catalog/courses, /plans/{program}/{version} (with student progress).
- Web: Academic calendar, Course timetable and Study plan pages (ar/en); course-code suggestions in My Courses and
  Academic History; terms accept KCST's "Fall 2025-26" form. Fixed RTL alignment of LTR table cells.
## [0.0.1] - 2026-12-17
- Phase 0 planning package: 30 agent definitions, knowledge base structure, specification, architecture, schema v0.1 (proposed), AAIE framework, roadmap.
