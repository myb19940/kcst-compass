# Entity relationship diagram (schema v0.1, core academic subset)
Full DDL: database/schema.sql. Validated by loading into PostgreSQL 16 on 2026-12-17 (pgvector column swapped for `real[]` locally because the extension was not installed; overlap and anonymity constraints checked with test inserts).

```mermaid
erDiagram
  UNIVERSITY ||--o{ APP_USER : has
  UNIVERSITY ||--o{ PROGRAM : offers
  UNIVERSITY ||--o{ COURSE : catalogs
  UNIVERSITY ||--o{ TERM : schedules
  UNIVERSITY ||--o{ GRADING_POLICY_VERSION : defines
  GRADING_POLICY_VERSION ||--o{ GRADE_SCALE_ENTRY : maps
  APP_USER ||--o{ USER_ROLE : granted
  APP_USER ||--o| STUDENT : "is (if student)"
  PROGRAM ||--o{ DEGREE_PLAN_VERSION : versions
  STUDENT }o--|| DEGREE_PLAN_VERSION : follows
  DEGREE_PLAN_VERSION ||--o{ REQUIREMENT_GROUP : contains
  REQUIREMENT_GROUP ||--o{ REQUIREMENT_COURSE : lists
  DEGREE_PLAN_VERSION ||--o{ COURSE_RELATION : "prereq/coreq edges"
  COURSE ||--o{ COURSE_CATEGORY_MAP : "multi-label"
  COURSE_CATEGORY ||--o{ COURSE_CATEGORY_MAP : ""
  TERM ||--o{ SECTION : has
  COURSE ||--o{ SECTION : "offered as"
  SECTION ||--o{ SECTION_MEETING : meets
  STUDENT ||--o{ COURSE_ATTEMPT : "single source of truth"
  COURSE ||--o{ COURSE_ATTEMPT : ""
  SECTION ||--o{ COURSE_ATTEMPT : ""
  COURSE_ATTEMPT ||--o{ ASSESSMENT : records
  COURSE_ATTEMPT ||--o{ ATTEMPT_MEETING_SNAPSHOT : "keeps class times"
  COURSE_ATTEMPT ||--o| TRANSFER_EVIDENCE : "T support"
  COURSE_ATTEMPT ||--o{ RECORD_CONFLICT : "source precedence"
  TERM ||--o{ EXAM : ""
  EXAM ||--o{ EXAM_SEAT : "per student"
  STUDENT ||--o{ EXAM_SEAT : ""
  STUDENT ||--o{ STUDENT_PROFILE_SNAPSHOT : "AAIE (internal)"
  AAIE_CONFIG_VERSION ||--o{ STUDENT_PROFILE_SNAPSHOT : ""
```

Isolated schemas (no FK into them from academic modules, no grants for the core app role):
- `finance`: tuition_policy_version, account_entry, review_request
- `clinic`: visit (encrypted observation fields)
- `kb`: document, chunk (pgvector)
- `audit`: event (append-only)

Key integrity rules
- `course_attempt` is the only place a final grade lives. My Courses = attempts with status `in_progress`; Academic History = completed/transferred/exempted/withdrawn attempts. Moving a course to history is a status change, so nothing is copied or lost.
- `counts_toward_gpa` is written only by the rules engine (retake policy), never by the client.
- Unique (student, course, term) prevents duplicate entries; multiple attempts across terms are kept.
- Exclusion constraints prevent overlapping reservations and locker assignments.
