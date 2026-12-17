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

export async function api<T>(path: string, init: RequestInit = {}): Promise<T> {
  const token = await currentToken();
  if (!token) throw new ApiError(401, "Not signed in");
  const res = await fetch(`${base()}/api/v1/me${path}`, {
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
