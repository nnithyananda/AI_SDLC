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

*(Populated as M0 Tasks 5–9 land — see [[m0-progress]].)*
