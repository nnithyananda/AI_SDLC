---
title: "Code Reference — control-api service"
type: code-reference
tags: [code, control-api]
package: control-api
updated: 2026-05-30
---

# Code Reference — `control-api`

FastAPI control-plane service (`services/control-api/`). Depends on [[code-shared-package]]. Built from [[spine-m0-bootstrap]] Tasks 5–9. Endpoint surface (full spine) in [[spine-checkpoint-2-contracts]].

## Implemented in M0
- `control_api.app:create_app() -> FastAPI` — app factory; `app` module-level instance.
- Routes (`control_api.routes.health`):
  - `GET /healthz` → `{"status":"ok"}` (liveness).
  - `GET /readyz` → `{"status":"ready"}` (200) or 503 if `ai_sdlc_shared.db.check_database()` fails.

## Implemented in M1 (auth & tenancy)
- `control_api.deps` (`deps.py`):
  - `get_verifier() -> TokenVerifier` (cached) · `get_session()` async DB session.
  - `get_principal(request, verifier)` — extracts `Bearer` token, verifies → `Principal`; **401** on missing/invalid.
  - `require(*roles)` — dependency factory; **403** unless the principal has an allowed role AND `principal.tenant == path tenant_id`.
- Routes (`control_api.routes.tenants`):
  - `GET /v1/tenants/{tenant_id}` — `require("tm","principal-architect","auditor")` + DB lookup → 200 / 404; 403 cross-tenant or wrong role; 401 no token.
- `GET /v1/whoami` (temporary) — echoes the authenticated principal.
- Tests (Docker-free, RS256 + SQLite override): `test_auth_dep.py` (401 paths), `test_tenant_rbac.py` (200/403/403/401). Live token flow proven by `deploy/compose/smoke-auth.sh` against Keycloak.

See [[m1-progress]]. *(Next: M2 engagement endpoints + Temporal.)*
