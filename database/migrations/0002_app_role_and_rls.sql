-- Migration 0002: least-privilege application role and null-safe RLS policies.
-- The API connects as the schema owner only for migrations; every request runs under SET LOCAL ROLE compass_app,
-- which has no rights on finance.*, clinic.* or audit reads, and is subject to RLS (it does not own the tables).

DO $$ BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'compass_app') THEN
    CREATE ROLE compass_app NOLOGIN;
  END IF;
END $$;

GRANT USAGE ON SCHEMA core, kb, audit TO compass_app;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA core TO compass_app;
GRANT SELECT ON ALL TABLES IN SCHEMA kb TO compass_app;
GRANT INSERT ON audit.event TO compass_app;
GRANT USAGE ON ALL SEQUENCES IN SCHEMA audit TO compass_app;
REVOKE ALL ON SCHEMA finance, clinic FROM compass_app;
GRANT compass_app TO CURRENT_USER;

CREATE OR REPLACE FUNCTION core.app_user_id() RETURNS uuid LANGUAGE sql STABLE AS
$$ SELECT nullif(current_setting('app.user_id', true), '')::uuid $$;
CREATE OR REPLACE FUNCTION core.app_role() RETURNS text LANGUAGE sql STABLE AS
$$ SELECT coalesce(nullif(current_setting('app.role', true), ''), 'anonymous') $$;

DROP POLICY IF EXISTS attempt_owner ON core.course_attempt;
CREATE POLICY attempt_owner ON core.course_attempt
  USING (student_id = core.app_user_id() OR core.app_role() IN ('registration', 'super_admin'));

DROP POLICY IF EXISTS seat_owner ON core.exam_seat;
CREATE POLICY seat_owner ON core.exam_seat
  USING (student_id = core.app_user_id() OR core.app_role() IN ('registration', 'super_admin'));

DROP POLICY IF EXISTS assessment_owner ON core.assessment;
CREATE POLICY assessment_owner ON core.assessment
  USING (EXISTS (SELECT 1 FROM core.course_attempt a WHERE a.id = attempt_id));  -- inherits attempt visibility

INSERT INTO core.role(code) VALUES
  ('student'), ('professor'), ('registration'), ('administration'), ('finance'), ('library'),
  ('clinic'), ('security'), ('student_life'), ('club_manager'), ('super_admin')
ON CONFLICT DO NOTHING;

-- Fix: user_role primary key contained nullable scope columns (null = university-wide), which a PK forbids.
ALTER TABLE core.user_role DROP CONSTRAINT user_role_pkey;
ALTER TABLE core.user_role ALTER COLUMN scope_type DROP NOT NULL, ALTER COLUMN scope_id DROP NOT NULL;
ALTER TABLE core.user_role ADD COLUMN id uuid PRIMARY KEY DEFAULT gen_random_uuid();
ALTER TABLE core.user_role ADD CONSTRAINT user_role_unique UNIQUE NULLS NOT DISTINCT (user_id, role_code, scope_type, scope_id);
