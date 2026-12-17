# apps/web — KCST Compass web app (Next.js)

Arabic (RTL, default) and English (LTR), light and dark mode, tokens from knowledge/design-system/TOKENS.md.

```
pnpm install
cp apps/web/.env.example apps/web/.env.local     # set COMPASS_JWT_DEV_SECRET to the API's value
pnpm web:dev
```
Sign-in: the identity provider is not chosen yet (ADR-005). Until then a development-only sign-in page mints a
short-lived token for a synthetic account; it is disabled in production builds.

Tests: `pnpm web:test` (unit). End-to-end: start the API and `next dev`, seed a synthetic student with auth
subject `e2e-student`, then `CHROME_PATH=/usr/bin/google-chrome npx playwright test` in apps/web
(desktop + mobile viewports: RTL/LTR, dark mode persistence, add course, add past course, GPA, sign-in redirect).
