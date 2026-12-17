import "server-only";
import { currentToken } from "./session";

/** Types mirror backend/openapi.json. Replace with a generated client once the contract stabilises (T-010). */
export type Me = {
  user_id: string;
  roles: string[];
  display_name_en: string | null;
  display_name_ar: string | null;
  university_student_id: string | null;
  locale: string;
};
export type Course = {
  attempt_id: string;
  course_code: string;
  course_name: string;
  section: string | null;
  instructor: string | null;
  credit_units: string | null;
  status: string;
  source: string;
};
export type HistoryItem = {
  attempt_id: string;
  course_code: string;
  course_name: string;
  credit_units: string | null;
  final_grade: string | null;
  term_label: string | null;
  status: string;
  source: string;
};
export type Gpa = { gpa: string | null; gpa_credits: string; earned_credits: string; policy_confirmed: boolean };

export type CalendarEvent = {
  academic_year: string;
  season: "fall" | "spring" | "summer";
  starts_on: string | null;
  ends_on: string;
  category: string;
  title_en: string;
  title_ar: string | null;
  audience: string;
};
export type Term = {
  code: string;
  name_en: string | null;
  name_ar: string | null;
  starts_on: string | null;
  ends_on: string | null;
  timetable_published: boolean;
};
export type Meeting = { weekday: number; start_time: string; end_time: string; room: string | null };
export type Section = {
  course_code: string;
  course_name: string;
  credit_units: string | null;
  component: "lecture" | "lab" | "tutorial";
  section: string;
  instructor: string | null;
  meetings: Meeting[];
};
export type CatalogCourse = {
  code: string;
  name_en: string;
  name_ar: string | null;
  credit_units: string | null;
  has_lab: boolean;
};
export type PlanCourse = {
  code: string;
  name_en: string;
  credit_units: string | null;
  note: string | null;
  requirements: { relation: "prerequisite" | "corequisite"; any_of: string[] }[];
  status: "done" | "in_progress" | null;
};
export type Plan = {
  program_code: string;
  program_name_en: string;
  program_name_ar: string;
  version: string;
  total_credits_required: string | null;
  total_is_derived: boolean;
  grading_policy_confirmed: boolean;
  groups: {
    code: string;
    name_en: string;
    kind: "foundation" | "required" | "elective" | "general";
    min_credits: string | null;
    done_credits: string | null;
    courses: PlanCourse[];
  }[];
};

export class ApiError extends Error {
  constructor(
    public status: number,
    public detail: string,
    public code?: string,
  ) {
    super(`API ${status}: ${detail}`);
  }
}

const base = () => process.env.COMPASS_API_URL ?? "http://127.0.0.1:8000";

/** `path` is relative to /api/v1/me unless it starts with "/v1/" (shared reference data under /api/v1). */
export async function api<T>(path: string, init: RequestInit = {}): Promise<T> {
  const token = await currentToken();
  if (!token) throw new ApiError(401, "Not signed in");
  const url = path.startsWith("/v1/") ? `${base()}/api${path}` : `${base()}/api/v1/me${path}`;
  const res = await fetch(url, {
    ...init,
    cache: "no-store",
    headers: { ...(init.headers ?? {}), Authorization: `Bearer ${token}`, "Content-Type": "application/json" },
  });
  if (!res.ok) {
    let detail = res.statusText;
    let code: string | undefined;
    try {
      const body = (await res.json()) as { detail?: unknown };
      if (typeof body.detail === "string") detail = body.detail;
      else if (body.detail && typeof body.detail === "object" && "code" in body.detail) {
        const d = body.detail as { code: string; message?: string };
        code = d.code;
        detail = d.message ?? d.code;
      } else detail = JSON.stringify(body.detail);
    } catch {}
    throw new ApiError(res.status, detail, code);
  }
  return (await res.json()) as T;
}
