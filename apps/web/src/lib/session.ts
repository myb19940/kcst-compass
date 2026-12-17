import "server-only";
import { cookies } from "next/headers";
import { SignJWT } from "jose";

export const TOKEN_COOKIE = "compass_token";

export function devSignInEnabled(): boolean {
  return process.env.NODE_ENV !== "production" && (process.env.COMPASS_JWT_DEV_SECRET ?? "").length >= 32;
}

/** Development only: mint a short-lived token for a synthetic account. Disabled in production builds. */
export async function devSignIn(subject: string): Promise<void> {
  if (!devSignInEnabled()) throw new Error("Development sign-in is disabled");
  const key = new TextEncoder().encode(process.env.COMPASS_JWT_DEV_SECRET);
  const token = await new SignJWT({})
    .setProtectedHeader({ alg: "HS256" })
    .setSubject(subject)
    .setIssuer("kcst-compass-dev")
    .setAudience("kcst-compass-api")
    .setIssuedAt()
    .setExpirationTime("8h")
    .sign(key);
  (await cookies()).set(TOKEN_COOKIE, token, { httpOnly: true, sameSite: "lax", secure: true, path: "/" });
}

export async function signOut(): Promise<void> {
  (await cookies()).delete(TOKEN_COOKIE);
}

export async function currentToken(): Promise<string | undefined> {
  return (await cookies()).get(TOKEN_COOKIE)?.value;
}
