---
title: "M1 Build Progress & Changelog"
type: progress
tags: [build, changelog, milestone-1]
branch: spine/m1
updated: 2026-06-01
---

# M1 Build Progress & Changelog

Tracker for executing [[spine-m1-auth]] on branch `spine/m1`. Code in `ai-sdlc-platform/`. Code reference: [[code-shared-package]], [[code-control-api]].

## Task status
| Task | Description | Status | Commits |
|---|---|---|---|
| 1 | shared.auth — Principal + JWT verification (PyJWT) | ✅ done | `79d80fb` |
| 2 | control-api auth dependencies (get_principal, require) | ✅ done | `8bbd7f7` |
| 3 | tenant-scoped endpoint + RBAC matrix tests | ✅ done | `dd684d5` |
| 4 | Keycloak in Compose + realm import + auth smoke | ✅ done | `616c2d3` |

> **M1 COMPLETE ✅ — merged to `main` and pushed** (commit `a994e9d`). 17 unit/component tests green (Docker-free auth + RBAC); live Keycloak smoke: same-tenant **200**, cross-tenant **403**. Verified security-critical: RS256-only, aud+iss validation, 401-before-403 ordering, tenant claim trusted only post-verification.

## What M1 delivered
- **`shared.auth`**: `Principal(subject, username, roles, tenant)`, `decode_token`, `principal_from_claims`, `TokenVerifier` (RS256 via JWKS). OIDC settings added to `Settings`.
- **control-api `deps.py`**: `get_verifier`, `get_session`, `get_principal` (401 on bad/missing token), `require(*roles)` (403 on wrong role or `tenant claim != path tenant_id`).
- **`GET /v1/tenants/{tenant_id}`**: 200 same-tenant w/ allowed role · 403 cross-tenant · 403 wrong role · 401 no token. Plus temporary `/v1/whoami`.
- **Keycloak** in Compose via realm import (`ai-sdlc` realm, `cli` public client, `tenant` claim mapper, `control-api` audience mapper, users alice/tenant-a + bob/tenant-b) + `smoke-auth.sh`.

## Plan corrections / adaptations during execution
- **Token timestamps:** plan hard-coded `2026-01-01` for `iat/exp` → already expired → tokens rejected. Corrected to `datetime.now(tz=dt.UTC)` (Task 1 + conftest).
- **ruff noqa:** added `# noqa: B008` on FastAPI `Depends()` defaults and `# noqa: B904`/`BLE001` where appropriate.
- **Keycloak 25 issuer alignment:** added `KC_HOSTNAME_URL=http://localhost:8080` + `KC_HOSTNAME_STRICT=false` so token `iss` matches `AISDLC_OIDC_ISSUER`; JWKS fetched over the internal `keycloak:8080` network.
- **Keycloak 25 user profile:** realm JSON sets `declarative-user-profile` with `unmanagedAttributePolicy: ENABLED` + `emailVerified/requiredActions` so the custom `tenant` attribute and password-only users import cleanly.

## Deferred to later milestones
- Tenant **provisioning** (M1 smoke seeds `tenant-a` manually via psql) → [[subproject-g-tenant-provisioning]].
- Two-person approval for privileged ops, kill-switch enforcement → [[subproject-c-governance-plane]].
- Keycloak production hostname/proxy hardening; per-env realm config.
