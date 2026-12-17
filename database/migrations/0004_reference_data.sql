-- Migration 0004: structures for official KCST reference data (calendar, degree plans, timetable).
-- Data itself is loaded by `python -m compass_api.reference_data` from knowledge/ (public KCST documents, no
-- personal data). Owners: 04 Database Architect, 09 Integration Engineer. Reviewed with 25 Cybersecurity.

-- Credits are unknown for courses seen only in the timetable. Unknown must not be stored as 0 (spec §52).
ALTER TABLE core.course ALTER COLUMN credit_units DROP NOT NULL;

-- A KCST lecture section 1 and lab section 1 of the same course are different sections (register Q-ACAD-14).
ALTER TABLE core.section ADD COLUMN component text NOT NULL DEFAULT 'lecture'
  CHECK (component IN ('lecture', 'lab', 'tutorial'));
ALTER TABLE core.section DROP CONSTRAINT section_term_id_course_id_section_code_key;
ALTER TABLE core.section ADD CONSTRAINT section_term_course_component_code_key
  UNIQUE (term_id, course_id, component, section_code);

ALTER TABLE core.term ADD COLUMN academic_year text CHECK (academic_year ~ '^\d{4}-\d{2}$'),
  ADD COLUMN season text CHECK (season IN ('fall', 'spring', 'summer'));

ALTER TABLE core.requirement_course ADD COLUMN note text;
ALTER TABLE core.degree_plan_version ADD COLUMN source_note text;

CREATE TABLE core.calendar_event (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  university_id uuid NOT NULL REFERENCES core.university(id),
  academic_year text NOT NULL CHECK (academic_year ~ '^\d{4}-\d{2}$'),
  season text NOT NULL CHECK (season IN ('fall', 'spring', 'summer')),
  starts_on date,                       -- null = "ongoing" in the source
  ends_on date NOT NULL,
  audience text NOT NULL CHECK (audience IN ('student', 'staff')),
  category text NOT NULL,
  title_en text NOT NULL,
  title_ar text,                        -- our translation until KCST provides one (Q-ACAD-15)
  source core.data_source NOT NULL,
  CHECK (starts_on IS NULL OR starts_on <= ends_on)
);
CREATE INDEX calendar_event_dates ON core.calendar_event (university_id, ends_on);

GRANT SELECT ON core.calendar_event TO compass_app;
ALTER TABLE core.calendar_event ENABLE ROW LEVEL SECURITY;
-- Students see student-facing events only; staff-only rows (invigilation, grade entry) are for staff roles.
CREATE POLICY calendar_event_audience ON core.calendar_event FOR SELECT
  USING (audience = 'student' OR core.app_role() IN ('professor', 'registration', 'administration', 'super_admin'));
