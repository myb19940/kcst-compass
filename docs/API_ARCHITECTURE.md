# API architecture (v0.1)
- REST over HTTPS, JSON, versioned path `/api/v1`. Contract-first: `backend/openapi.yaml` is the source; TS client generated for web and mobile.
- Auth: bearer JWT (OIDC) validated server-side; the backend sets `app.user_id` / `app.role` per DB transaction for RLS.
- Errors: RFC 9457 problem+json with stable `code` and bilingual `title`.
- Pagination: cursor-based. Idempotency-Key header on POSTs that create records or start imports.
- Rate limits per user and per IP; stricter on auth, assistant and uploads.
- Student endpoints are always "me"-scoped; no endpoint accepts another student's id from a student token.

## Resource map (initial)
| Area | Endpoints |
|---|---|
| Identity | `GET /me`, `PATCH /me/preferences`, `GET /me/id-card` |
| Catalog | `GET /courses?prefix=EE`, `GET /courses/{id}/sections?term=` |
| My Courses | `GET/POST /me/courses`, `PATCH/DELETE /me/courses/{attemptId}` |
| Grades | `GET/POST /me/courses/{attemptId}/assessments`, `GET /me/courses/{attemptId}/summary` (recorded vs expected vs official) |
| History | `GET /me/history`, `POST /me/history:bulk`, `PATCH/DELETE /me/history/{attemptId}` |
| GPA | `GET /me/gpa`, `POST /me/gpa:scenario`, `POST /me/gpa:target` |
| Plan | `GET /me/plan` (completed, remaining, available, blocked), `GET /me/plan/recommendations` |
| Registration | `POST /me/registration:generate` → schedule options or `{status:"not_published"}` |
| Exams | `GET /me/exams` (own seats only) |
| Schedule | `GET/POST /me/events`, reminders |
| Assistant | `POST /assistant/messages` (streamed) |
| Services | `/library/*`, `/parking/*`, `/lockers/*`, `/clubs/*`, `/reports/*`, `/finance/me/*`, `/clinic/me/*` |
| Faculty | `/faculty/sections/*`, `/faculty/attendance/*`, `/faculty/office-visits/*` |
| Admin | `/admin/programs`, `/admin/plans`, `/admin/policies`, `/admin/imports` (upload → validate → preview → approve → publish), `/admin/announcements`, `/admin/aaie-config`, `/admin/audit` |

AAIE internals are never serialised into student responses; responses carry `explanation_codes` that the client maps to approved phrases.
