-- Migration 0003 (from security review T-013): least-privilege grants for compass_app.
-- Deny by default: compass_app gets only what shipped endpoints use. Each new feature adds its own grants
-- (and RLS) in its migration, reviewed by 04 Database Architect + 25 Cybersecurity.

REVOKE ALL ON ALL TABLES IN SCHEMA core FROM compass_app;

-- Reference data (read-only)
GRANT SELECT ON core.university, core.program, core.course, core.course_category, core.course_category_map,
  core.term, core.section, core.section_meeting, core.room, core.grading_policy_version, core.grade_scale_entry,
  core.degree_plan_version, core.requirement_group, core.requirement_course, core.course_relation TO compass_app;

-- Identity: read own rows only; never writable by the app role (roles cannot be self-granted)
GRANT SELECT ON core.app_user, core.student TO compass_app;
ALTER TABLE core.app_user ENABLE ROW LEVEL SECURITY;
CREATE POLICY app_user_self ON core.app_user FOR SELECT
  USING (id = core.app_user_id() OR core.app_role() IN ('registration', 'super_admin'));
ALTER TABLE core.student ENABLE ROW LEVEL SECURITY;
CREATE POLICY student_self ON core.student FOR SELECT
  USING (user_id = core.app_user_id() OR core.app_role() IN ('registration', 'super_admin'));

-- Student academic records: read + insert own rows. No UPDATE/DELETE grant until edit endpoints exist;
-- when they do, grant column-level UPDATE that excludes source, verified_at and counts_toward_gpa.
GRANT SELECT, INSERT ON core.course_attempt TO compass_app;
GRANT SELECT ON core.assessment, core.exam_seat, core.exam TO compass_app;

-- Explicit WITH CHECK so inserted rows must belong to the caller
DROP POLICY IF EXISTS attempt_owner ON core.course_attempt;
CREATE POLICY attempt_owner ON core.course_attempt
  USING (student_id = core.app_user_id() OR core.app_role() IN ('registration', 'super_admin'))
  WITH CHECK (student_id = core.app_user_id());
