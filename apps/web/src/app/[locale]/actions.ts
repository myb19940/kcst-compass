"use server";

import { revalidatePath } from "next/cache";
import { getLocale } from "next-intl/server";
import { redirect } from "@/i18n/navigation";
import { api, ApiError } from "@/lib/api";
import { devSignIn, signOut } from "@/lib/session";

export type FormState = { error?: "duplicate" | "invalid" | "inMyCourses" | "generic"; ok?: boolean };

const val = (f: FormData, k: string) => {
  const v = String(f.get(k) ?? "").trim();
  return v === "" ? null : v;
};

function failure(e: unknown): FormState {
  if (e instanceof ApiError && e.status === 409) return { error: e.code === "in_my_courses" ? "inMyCourses" : "duplicate" };
  if (e instanceof ApiError && e.status === 422) return { error: "invalid" };
  return { error: "generic" };
}

export async function addCourseAction(_: FormState, f: FormData): Promise<FormState> {
  try {
    await api("/courses", {
      method: "POST",
      body: JSON.stringify({
        course_code: val(f, "course_code"),
        course_name: val(f, "course_name"),
        section: val(f, "section"),
        instructor: val(f, "instructor"),
        credit_units: val(f, "credit_units"),
      }),
    });
  } catch (e) {
    return failure(e);
  }
  revalidatePath("/[locale]", "layout");
  return { ok: true };
}

export async function addHistoryAction(_: FormState, f: FormData): Promise<FormState> {
  try {
    await api("/history", {
      method: "POST",
      body: JSON.stringify({
        course_code: val(f, "course_code"),
        course_name: val(f, "course_name"),
        credit_units: val(f, "credit_units"),
        final_grade: val(f, "final_grade"),
        term_label: val(f, "term_label"),
      }),
    });
  } catch (e) {
    return failure(e);
  }
  revalidatePath("/[locale]", "layout");
  return { ok: true };
}

export async function devSignInAction(f: FormData): Promise<void> {
  await devSignIn(String(f.get("subject") ?? "").trim());
  redirect({ href: "/", locale: await getLocale() });
}

export async function signOutAction(): Promise<void> {
  await signOut();
  redirect({ href: "/login", locale: await getLocale() });
}
