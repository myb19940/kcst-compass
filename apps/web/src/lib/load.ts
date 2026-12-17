import "server-only";
import { getLocale } from "next-intl/server";
import { redirect } from "@/i18n/navigation";
import { api, ApiError } from "./api";

/** Fetch for a page; unauthenticated callers go to sign-in instead of seeing an error. */
export async function load<T>(path: string): Promise<T> {
  try {
    return await api<T>(path);
  } catch (e) {
    if (e instanceof ApiError && (e.status === 401 || e.status === 403)) {
      redirect({ href: "/login", locale: await getLocale() });
    }
    throw e;
  }
}

/** Like load, but returns the API status instead of throwing for expected domain states (e.g. 409). */
export async function loadOrStatus<T>(
  path: string,
): Promise<T | { status: number; detail: string; code?: string }> {
  try {
    return await load<T>(path);
  } catch (e) {
    if (e instanceof ApiError && e.status === 409) return { status: 409, detail: e.detail, code: e.code };
    throw e;
  }
}
