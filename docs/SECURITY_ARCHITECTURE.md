# Security architecture (v0.1)
Owners: 25 Cybersecurity, 26 Privacy & Data Governance.

## Layers
1. **Edge**: TLS 1.2+, HSTS, WAF/rate limiting, CORS allow-list.
2. **Authentication**: OIDC provider (ADR-005 open). MFA for staff roles. Short-lived access tokens, rotating refresh tokens, httpOnly secure cookies on web, Keychain/Keystore on mobile. No passwords stored in KCST Compass tables.
3. **Authorization**: RBAC with scoped roles (department, section, club) checked in a single policy module on every endpoint; deny by default. Postgres RLS as a second line on student-owned tables.
4. **Data isolation**: `finance` and `clinic` schemas use separate DB roles; the core app role and AAIE have no grants. Clinic free-text fields encrypted at application level with keys in a KMS/secret manager.
5. **Input & files**: Pydantic validation; uploads size/type checked, parsed in a sandboxed worker, never executed; malware scan before parsing; PDFs parsed text-only.
6. **Assistant**: tools re-use authorised service functions; retrieved documents wrapped and treated as data; system prompt forbids following document instructions; output filtered for other students' identifiers; no real student data to the LLM provider until KCST approves terms and a DPA.
7. **Secrets**: never in git; `.env` only locally with synthetic values; secret manager in staging/prod; gitleaks in CI.
8. **Supply chain**: lockfiles, Dependabot/Renovate, `pip-audit`, `pnpm audit`, SBOM per release.
9. **Audit**: append-only `audit.event` for all access to sensitive records, role changes, imports, config changes.
10. **Backups**: daily encrypted backups, PITR, quarterly restore drill.

## Access matrix (excerpt)
| Data | Student (self) | Professor | Registration | Admin | Finance | Clinic | Club mgr |
|---|---|---|---|---|---|---|---|
| Own academic record | RW (own-entered) | – | R / verify | aggregate | – | – | – |
| Section roster | – | R (own sections) | R | R | – | – | – |
| Exam seat | R own | – | RW | R | – | – | – |
| Finance | R own | – | – | – | RW | – | – |
| Clinic visits | R own (authorised) | – | – | – | – | RW | – |
| Club members | own | – | – | R | – | – | R own club |
| AAIE parameters | – | – | – | RW (aaie_config) | – | – | – |

## Threat model priorities
IDOR on `/me/*` and seats; privilege escalation via role scopes; prompt injection through uploaded documents; CSV formula injection in exports; QR attendance replay and code sharing; mass data export by compromised admin accounts (rate limit + alerting).
