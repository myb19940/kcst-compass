-- KCST Compass — proposed schema v0.1 (PostgreSQL 16)
-- Reference snapshot of the full schema, owned by 04 Database Architect. The source of truth is database/migrations/ (0001 + 0002...).
-- Conventions: uuid PKs, university_id on tenant-owned rows, provenance on academic rows,
-- soft history via versioned config tables. Finance and clinic live in isolated schemas.

CREATE EXTENSION IF NOT EXISTS pgcrypto;
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS btree_gist;

CREATE SCHEMA IF NOT EXISTS core;      -- identity, tenancy, academic, services
CREATE SCHEMA IF NOT EXISTS finance;   -- isolated: finance roles only
CREATE SCHEMA IF NOT EXISTS clinic;    -- isolated: clinic roles only
CREATE SCHEMA IF NOT EXISTS kb;        -- assistant knowledge base
CREATE SCHEMA IF NOT EXISTS audit;

CREATE TYPE core.data_source AS ENUM ('student_entered','admin_entered','imported','official_integration');
CREATE TYPE core.attempt_status AS ENUM ('in_progress','completed','withdrawn','incomplete','transferred','exempted');
CREATE TYPE core.grade_kind AS ENUM ('letter','pass_fail','transfer','exempt','status');
CREATE TYPE core.assessment_type AS ENUM ('quiz','midterm','final','assignment','report','lab','project','presentation','participation','custom');

-- ============ Tenancy & identity ============
CREATE TABLE core.university (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  code text UNIQUE NOT NULL,            -- 'KCST'
  name_en text NOT NULL, name_ar text NOT NULL,
  timezone text NOT NULL DEFAULT 'Asia/Kuwait',
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE core.app_user (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  university_id uuid NOT NULL REFERENCES core.university(id),
  auth_subject text UNIQUE NOT NULL,    -- id from the auth provider; no passwords stored here
  email text NOT NULL,
  display_name_en text, display_name_ar text,
  locale text NOT NULL DEFAULT 'ar' CHECK (locale IN ('ar','en')),
  theme text NOT NULL DEFAULT 'system' CHECK (theme IN ('light','dark','system')),
  is_active boolean NOT NULL DEFAULT true,
  created_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (university_id, email)
);

CREATE TABLE core.role (
  code text PRIMARY KEY  -- student, professor, registration, administration, finance, library, clinic, security, student_life, club_manager, super_admin
);
CREATE TABLE core.user_role (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id uuid NOT NULL REFERENCES core.app_user(id) ON DELETE CASCADE,
  role_code text REFERENCES core.role(code),
  scope_type text,  -- null = university-wide; 'department','club','course_section'
  scope_id uuid,
  granted_by uuid REFERENCES core.app_user(id),
  granted_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE NULLS NOT DISTINCT (user_id, role_code, scope_type, scope_id)
);

-- ============ Programs, catalog, degree plans ============
CREATE TABLE core.program (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  university_id uuid NOT NULL REFERENCES core.university(id),
  code text NOT NULL, name_en text NOT NULL, name_ar text NOT NULL,
  UNIQUE (university_id, code)
);

CREATE TABLE core.student (
  user_id uuid PRIMARY KEY REFERENCES core.app_user(id) ON DELETE CASCADE,
  university_id uuid NOT NULL REFERENCES core.university(id),
  university_student_id text NOT NULL,
  program_id uuid REFERENCES core.program(id),
  degree_plan_version_id uuid,          -- FK added below
  enrollment_status text,               -- official values OPEN (register Q-ACAD-07)
  photo_object_key text,                -- shown only when authorised
  UNIQUE (university_id, university_student_id)
);

CREATE TABLE core.course_category (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  university_id uuid NOT NULL REFERENCES core.university(id),
  code text NOT NULL, name_en text NOT NULL, name_ar text NOT NULL,
  UNIQUE (university_id, code)
);

CREATE TABLE core.course (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  university_id uuid NOT NULL REFERENCES core.university(id),
  code text NOT NULL,                   -- 'EE201'
  name_en text NOT NULL, name_ar text,
  credit_units numeric(4,1) NOT NULL CHECK (credit_units >= 0),
  is_foundation boolean NOT NULL DEFAULT false,
  has_lab boolean NOT NULL DEFAULT false,
  difficulty_prior numeric(4,3),        -- internal, admin-configurable, null = unknown
  source core.data_source NOT NULL,
  UNIQUE (university_id, code)
);
CREATE INDEX course_code_prefix ON core.course (university_id, code text_pattern_ops);

CREATE TABLE core.course_category_map (   -- multi-label categories
  course_id uuid REFERENCES core.course(id) ON DELETE CASCADE,
  category_id uuid REFERENCES core.course_category(id),
  weight numeric(3,2) NOT NULL DEFAULT 1.0 CHECK (weight > 0 AND weight <= 1),
  PRIMARY KEY (course_id, category_id)
);

CREATE TABLE core.grading_policy_version (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  university_id uuid NOT NULL REFERENCES core.university(id),
  version int NOT NULL,
  effective_from date NOT NULL,
  rules jsonb NOT NULL,                 -- retake policy, foundation GPA rule, W/I handling, max credits
  confirmed boolean NOT NULL DEFAULT false, -- false until KCST confirms
  UNIQUE (university_id, version)
);
CREATE TABLE core.grade_scale_entry (
  policy_version_id uuid REFERENCES core.grading_policy_version(id) ON DELETE CASCADE,
  symbol text NOT NULL,                 -- 'A','B+','F','T','P','FL','EX','W'
  kind core.grade_kind NOT NULL,
  grade_points numeric(3,2),            -- null for non-GPA symbols
  counts_in_gpa boolean NOT NULL,
  earns_credit boolean NOT NULL,
  satisfies_requirement boolean NOT NULL,
  min_numeric numeric(5,2), max_numeric numeric(5,2),
  PRIMARY KEY (policy_version_id, symbol)
);

CREATE TABLE core.degree_plan_version (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  program_id uuid NOT NULL REFERENCES core.program(id),
  version_label text NOT NULL,          -- e.g. catalog year
  total_credits_required numeric(5,1),
  confirmed boolean NOT NULL DEFAULT false,
  UNIQUE (program_id, version_label)
);
ALTER TABLE core.student ADD FOREIGN KEY (degree_plan_version_id) REFERENCES core.degree_plan_version(id);

CREATE TABLE core.requirement_group (    -- required core, elective group, foundation, gen-ed...
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  plan_version_id uuid NOT NULL REFERENCES core.degree_plan_version(id) ON DELETE CASCADE,
  code text NOT NULL, name_en text NOT NULL, name_ar text,
  kind text NOT NULL CHECK (kind IN ('required','elective','foundation','general')),
  min_credits numeric(5,1), min_courses int,
  UNIQUE (plan_version_id, code)
);
CREATE TABLE core.requirement_course (
  group_id uuid REFERENCES core.requirement_group(id) ON DELETE CASCADE,
  course_id uuid REFERENCES core.course(id),
  recommended_term int,
  PRIMARY KEY (group_id, course_id)
);
CREATE TABLE core.course_relation (       -- graph edges, per plan version
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  plan_version_id uuid NOT NULL REFERENCES core.degree_plan_version(id) ON DELETE CASCADE,
  course_id uuid NOT NULL REFERENCES core.course(id),
  required_course_id uuid NOT NULL REFERENCES core.course(id),
  relation text NOT NULL CHECK (relation IN ('prerequisite','corequisite')),
  min_grade_symbol text,
  alt_group int,                        -- edges sharing alt_group are OR-ed
  CHECK (course_id <> required_course_id),
  UNIQUE (plan_version_id, course_id, required_course_id, relation)
);

-- ============ Terms, sections, schedules ============
CREATE TABLE core.term (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  university_id uuid NOT NULL REFERENCES core.university(id),
  code text NOT NULL, name_en text, name_ar text,
  starts_on date, ends_on date,
  timetable_published boolean NOT NULL DEFAULT false,
  UNIQUE (university_id, code)
);
CREATE TABLE core.room (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  university_id uuid NOT NULL REFERENCES core.university(id),
  code text NOT NULL, building text, floor text, kind text, capacity int,
  verified boolean NOT NULL DEFAULT false,
  UNIQUE (university_id, code)
);
CREATE TABLE core.section (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  term_id uuid NOT NULL REFERENCES core.term(id),
  course_id uuid NOT NULL REFERENCES core.course(id),
  section_code text NOT NULL,
  instructor_name text, instructor_user_id uuid REFERENCES core.app_user(id),
  capacity int,
  source core.data_source NOT NULL,
  UNIQUE (term_id, course_id, section_code)
);
CREATE TABLE core.section_meeting (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  section_id uuid NOT NULL REFERENCES core.section(id) ON DELETE CASCADE,
  kind text NOT NULL CHECK (kind IN ('lecture','lab','tutorial')),
  weekday smallint NOT NULL CHECK (weekday BETWEEN 0 AND 6),
  start_time time NOT NULL, end_time time NOT NULL CHECK (end_time > start_time),
  room_id uuid REFERENCES core.room(id)
);

-- ============ Student academic record (single source of truth) ============
-- One row per attempt. Current courses (My Courses) are attempts with status in_progress.
CREATE TABLE core.course_attempt (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  student_id uuid NOT NULL REFERENCES core.student(user_id) ON DELETE CASCADE,
  course_id uuid REFERENCES core.course(id),          -- null when manually entered and not in catalog
  manual_course_code text, manual_course_name text,
  term_id uuid REFERENCES core.term(id), manual_term_label text,
  section_id uuid REFERENCES core.section(id),
  manual_section text, manual_instructor text, manual_credit_units numeric(4,1),
  status core.attempt_status NOT NULL DEFAULT 'in_progress',
  final_grade_symbol text, numeric_grade numeric(5,2),
  attempt_number int NOT NULL DEFAULT 1,
  counts_toward_gpa boolean,            -- computed by rules engine per retake policy, never user-set
  source core.data_source NOT NULL,
  source_ref text, verified_at timestamptz,
  record_version int NOT NULL DEFAULT 1,
  created_at timestamptz NOT NULL DEFAULT now(), updated_at timestamptz NOT NULL DEFAULT now(),
  CHECK (course_id IS NOT NULL OR (manual_course_code IS NOT NULL AND manual_course_name IS NOT NULL))
);
CREATE UNIQUE INDEX attempt_unique_per_term ON core.course_attempt (student_id, course_id, term_id) WHERE course_id IS NOT NULL AND term_id IS NOT NULL;
CREATE INDEX attempt_student ON core.course_attempt (student_id, status);

-- Snapshot of schedule/exam conditions at the time of the attempt (AAIE input; survives section edits)
CREATE TABLE core.attempt_meeting_snapshot (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  attempt_id uuid NOT NULL REFERENCES core.course_attempt(id) ON DELETE CASCADE,
  kind text NOT NULL, weekday smallint, start_time time, end_time time, room_code text
);
-- Pending conflicts when a lower-precedence source tries to change a verified value
CREATE TABLE core.record_conflict (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  attempt_id uuid NOT NULL REFERENCES core.course_attempt(id) ON DELETE CASCADE,
  field text NOT NULL, current_value text, proposed_value text,
  proposed_source core.data_source NOT NULL,
  status text NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','accepted','rejected')),
  created_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE core.transfer_evidence (     -- supporting grades behind a T, never used in GPA
  attempt_id uuid PRIMARY KEY REFERENCES core.course_attempt(id) ON DELETE CASCADE,
  origin_institution text, origin_course text, origin_grade text, verified boolean NOT NULL DEFAULT false
);

CREATE TABLE core.assessment (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  attempt_id uuid NOT NULL REFERENCES core.course_attempt(id) ON DELETE CASCADE,
  type core.assessment_type NOT NULL, name text NOT NULL,
  obtained numeric(7,2) CHECK (obtained >= 0), max_marks numeric(7,2) CHECK (max_marks > 0),
  weight_pct numeric(5,2) CHECK (weight_pct BETWEEN 0 AND 100),
  assessed_on date, deadline_at timestamptz, submitted_at timestamptz,
  excused boolean, notes text,
  source core.data_source NOT NULL,
  CHECK (obtained IS NULL OR obtained <= max_marks * 1.5)  -- allows bonus; tighten when policy known
);
CREATE TABLE core.grading_structure (     -- known weights for a section/course, used for "remaining"
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  attempt_id uuid REFERENCES core.course_attempt(id) ON DELETE CASCADE,
  section_id uuid REFERENCES core.section(id),
  type core.assessment_type NOT NULL, label text, weight_pct numeric(5,2) NOT NULL,
  CHECK (attempt_id IS NOT NULL OR section_id IS NOT NULL)
);

-- ============ Exams ============
CREATE TABLE core.exam (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  term_id uuid NOT NULL REFERENCES core.term(id),
  course_id uuid NOT NULL REFERENCES core.course(id),
  section_id uuid REFERENCES core.section(id),         -- null = all sections
  exam_type text NOT NULL, starts_at timestamptz NOT NULL, ends_at timestamptz NOT NULL,
  room_id uuid REFERENCES core.room(id),
  import_batch_id uuid, published boolean NOT NULL DEFAULT false,
  CHECK (ends_at > starts_at)
);
CREATE TABLE core.exam_seat (             -- RLS: student sees only own row
  exam_id uuid REFERENCES core.exam(id) ON DELETE CASCADE,
  student_id uuid REFERENCES core.student(user_id) ON DELETE CASCADE,
  seat_label text NOT NULL, room_id uuid REFERENCES core.room(id),
  PRIMARY KEY (exam_id, student_id)
);
CREATE TABLE core.personal_exam (         -- manual student-entered exams
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  attempt_id uuid NOT NULL REFERENCES core.course_attempt(id) ON DELETE CASCADE,
  exam_type text, starts_at timestamptz, ends_at timestamptz, room_text text, seat_text text,
  obtained numeric(7,2), max_marks numeric(7,2)
);

-- ============ AAIE persistence (internal only, never exposed to student APIs) ============
CREATE TABLE core.aaie_config_version (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  university_id uuid NOT NULL REFERENCES core.university(id),
  version int NOT NULL, params jsonb NOT NULL, approved_by uuid REFERENCES core.app_user(id),
  created_at timestamptz NOT NULL DEFAULT now(), UNIQUE (university_id, version)
);
CREATE TABLE core.student_profile_snapshot (
  student_id uuid REFERENCES core.student(user_id) ON DELETE CASCADE,
  record_version_hash text NOT NULL,
  config_version_id uuid REFERENCES core.aaie_config_version(id),
  analyzable_course_count int NOT NULL,
  stage char(1) NOT NULL CHECK (stage IN ('A','B','C','D')),
  factors jsonb NOT NULL,                -- per-factor estimate, evidence, confidence
  computed_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (student_id, record_version_hash)
);
CREATE TABLE core.prediction_log (        -- for calibration / drift; pseudonymised in exports
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  student_id uuid REFERENCES core.student(user_id) ON DELETE CASCADE,
  attempt_id uuid REFERENCES core.course_attempt(id) ON DELETE CASCADE,
  model_version text NOT NULL, predicted_low numeric, predicted_mid numeric, predicted_high numeric,
  abstained boolean NOT NULL, created_at timestamptz NOT NULL DEFAULT now()
);

-- ============ Personal schedule, notifications ============
CREATE TABLE core.personal_event (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id uuid NOT NULL REFERENCES core.app_user(id) ON DELETE CASCADE,
  kind text NOT NULL, title text NOT NULL,
  starts_at timestamptz NOT NULL, ends_at timestamptz,
  rrule text,                            -- RFC 5545 recurrence
  reminder_minutes int[], travel_minutes int,
  attempt_id uuid REFERENCES core.course_attempt(id) ON DELETE SET NULL
);
CREATE TABLE core.announcement (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  university_id uuid NOT NULL REFERENCES core.university(id),
  author_id uuid NOT NULL REFERENCES core.app_user(id),
  title_en text, title_ar text, body_en text, body_ar text,
  category text NOT NULL, published_at timestamptz
);
CREATE TABLE core.announcement_target (
  announcement_id uuid REFERENCES core.announcement(id) ON DELETE CASCADE,
  target_type text NOT NULL CHECK (target_type IN ('user','program','course','section','department','university')),
  target_id uuid,
  PRIMARY KEY (announcement_id, target_type, target_id)
);
CREATE TABLE core.notification (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id uuid NOT NULL REFERENCES core.app_user(id) ON DELETE CASCADE,
  category text NOT NULL, payload jsonb NOT NULL, read_at timestamptz,
  created_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE core.notification_preference (
  user_id uuid REFERENCES core.app_user(id) ON DELETE CASCADE,
  category text, channel text, enabled boolean NOT NULL,
  PRIMARY KEY (user_id, category, channel)
);

-- ============ Services ============
CREATE TABLE core.facility (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  university_id uuid NOT NULL REFERENCES core.university(id),
  kind text NOT NULL,                    -- study_room, robotics_lab, ...
  name text NOT NULL, capacity int, requires_authorization boolean NOT NULL DEFAULT false
);
CREATE TABLE core.reservation (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  facility_id uuid NOT NULL REFERENCES core.facility(id),
  user_id uuid NOT NULL REFERENCES core.app_user(id),
  during tstzrange NOT NULL,
  status text NOT NULL DEFAULT 'confirmed',
  EXCLUDE USING gist (facility_id WITH =, during WITH &&) WHERE (status = 'confirmed')  -- no overlaps
);
CREATE TABLE core.book_loan (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id uuid NOT NULL REFERENCES core.app_user(id),
  title text NOT NULL, barcode text, borrowed_on date NOT NULL, due_on date NOT NULL, returned_on date
);
CREATE TABLE core.locker (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  university_id uuid NOT NULL REFERENCES core.university(id),
  number text NOT NULL, location text, UNIQUE (university_id, number)
);
CREATE TABLE core.locker_assignment (
  locker_id uuid REFERENCES core.locker(id), student_id uuid REFERENCES core.student(user_id),
  valid tstzrange NOT NULL, payment_status text NOT NULL, renewal_on date,
  EXCLUDE USING gist (locker_id WITH =, valid WITH &&)
);
CREATE TABLE core.parking_space (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  university_id uuid NOT NULL REFERENCES core.university(id),
  zone text NOT NULL, floor text, label text NOT NULL,
  space_type text NOT NULL CHECK (space_type IN ('general','accessible','faculty','visitor','reserved')),
  nearest_entrance text, distance_m numeric
);
CREATE TABLE core.parking_reading (        -- sensor or simulator
  space_id uuid REFERENCES core.parking_space(id), observed_at timestamptz NOT NULL,
  occupied boolean NOT NULL, is_simulated boolean NOT NULL, PRIMARY KEY (space_id, observed_at)
);
CREATE TABLE core.club (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  university_id uuid NOT NULL REFERENCES core.university(id),
  name_en text NOT NULL, name_ar text, is_public boolean NOT NULL DEFAULT true
);
CREATE TABLE core.club_membership (
  club_id uuid REFERENCES core.club(id) ON DELETE CASCADE, user_id uuid REFERENCES core.app_user(id),
  status text NOT NULL CHECK (status IN ('pending','approved','rejected','left')),
  role text NOT NULL DEFAULT 'member', PRIMARY KEY (club_id, user_id)
);
CREATE TABLE core.office_visit_request (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  student_id uuid NOT NULL REFERENCES core.student(user_id), professor_id uuid NOT NULL REFERENCES core.app_user(id),
  requested_at timestamptz NOT NULL, office text, reason text NOT NULL, notes text,
  status text NOT NULL DEFAULT 'pending'
);
CREATE TABLE core.attendance_session (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  section_id uuid NOT NULL REFERENCES core.section(id),
  opened_by uuid NOT NULL REFERENCES core.app_user(id),
  code_secret bytea NOT NULL, expires_at timestamptz NOT NULL
);
CREATE TABLE core.attendance_record (
  session_id uuid REFERENCES core.attendance_session(id), student_id uuid REFERENCES core.student(user_id),
  recorded_at timestamptz NOT NULL DEFAULT now(), nonce text NOT NULL UNIQUE,  -- replay prevention
  PRIMARY KEY (session_id, student_id)
);
CREATE TABLE core.student_report (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  university_id uuid NOT NULL REFERENCES core.university(id),
  reporter_id uuid REFERENCES core.app_user(id),    -- null when anonymous
  is_anonymous boolean NOT NULL DEFAULT false,
  kind text NOT NULL, body text NOT NULL,
  status text NOT NULL DEFAULT 'submitted' CHECK (status IN ('submitted','under_review','in_progress','resolved','closed')),
  CHECK (NOT is_anonymous OR reporter_id IS NULL)
);
CREATE TABLE core.import_batch (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  university_id uuid NOT NULL REFERENCES core.university(id),
  kind text NOT NULL, file_object_key text NOT NULL, uploaded_by uuid NOT NULL REFERENCES core.app_user(id),
  status text NOT NULL CHECK (status IN ('uploaded','validated','previewed','approved','published','rejected')),
  report jsonb, created_at timestamptz NOT NULL DEFAULT now()
);

-- ============ Isolated: finance ============
CREATE TABLE finance.tuition_policy_version (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(), university_id uuid NOT NULL,
  version int NOT NULL, per_credit_kwd numeric(8,3) NOT NULL,   -- initial 175.000
  rules jsonb NOT NULL, effective_from date NOT NULL, UNIQUE (university_id, version)
);
CREATE TABLE finance.account_entry (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(), student_id uuid NOT NULL,
  term_code text, kind text NOT NULL, amount_kwd numeric(10,3) NOT NULL,
  posted_on date NOT NULL, source core.data_source NOT NULL
);
CREATE TABLE finance.review_request (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(), student_id uuid NOT NULL,
  body text NOT NULL, status text NOT NULL DEFAULT 'submitted'
);

-- ============ Isolated: clinic ============
CREATE TABLE clinic.visit (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(), student_id uuid NOT NULL,
  staff_id uuid NOT NULL, visited_at timestamptz NOT NULL,
  observations_enc bytea, recommendations_enc bytea,   -- application-level encryption
  student_visible boolean NOT NULL DEFAULT true
);

-- ============ Knowledge base ============
CREATE TABLE kb.document (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(), university_id uuid NOT NULL,
  title text NOT NULL, lang text NOT NULL, approved boolean NOT NULL DEFAULT false,
  source_url text, version text, approved_by uuid
);
CREATE TABLE kb.chunk (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(), document_id uuid NOT NULL REFERENCES kb.document(id) ON DELETE CASCADE,
  ordinal int NOT NULL, content text NOT NULL, embedding vector(1024)  -- dimension set by chosen embedding model
);

-- ============ Audit ============
CREATE TABLE audit.event (
  id bigserial PRIMARY KEY, at timestamptz NOT NULL DEFAULT now(),
  actor_id uuid, actor_role text, action text NOT NULL,
  object_type text NOT NULL, object_id text, ip inet, details jsonb
);  -- append-only: app role has INSERT only

-- ============ Row-level security (examples; full matrix in docs/SECURITY_ARCHITECTURE.md) ============
ALTER TABLE core.course_attempt ENABLE ROW LEVEL SECURITY;
CREATE POLICY attempt_owner ON core.course_attempt
  USING (student_id = current_setting('app.user_id')::uuid
         OR current_setting('app.role', true) IN ('registration','super_admin'));
ALTER TABLE core.exam_seat ENABLE ROW LEVEL SECURITY;
CREATE POLICY seat_owner ON core.exam_seat
  USING (student_id = current_setting('app.user_id')::uuid
         OR current_setting('app.role', true) IN ('registration','super_admin'));
ALTER TABLE core.assessment ENABLE ROW LEVEL SECURITY;
CREATE POLICY assessment_owner ON core.assessment
  USING (EXISTS (SELECT 1 FROM core.course_attempt a WHERE a.id = attempt_id
                 AND a.student_id = current_setting('app.user_id')::uuid));
-- finance.* and clinic.* : no grants to the core app role; separate DB roles per isolated module.
