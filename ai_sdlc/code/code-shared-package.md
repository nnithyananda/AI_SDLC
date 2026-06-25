---
title: "Code Reference — shared package (ai_sdlc_shared)"
type: code-reference
tags: [code, shared]
package: ai-sdlc-shared
updated: 2026-05-30
---

# Code Reference — `ai_sdlc_shared`

The shared Python package (`packages/shared/`) consumed by control-api, workflow-worker, agent-runtime. Implemented in M0 ([[m0-progress]]). Built from [[spine-m0-bootstrap]] Tasks 2–4.

## Module: `ai_sdlc_shared.config`
File: `packages/shared/src/ai_sdlc_shared/config.py`
```python
class Settings(BaseSettings):        # env prefix AISDLC_, reads .env, extra="ignore"
    environment: str = "local"
    database_url: str = "postgresql+asyncpg://aisdlc:aisdlc@localhost:5432/aisdlc"

def get_settings() -> Settings
```
- Env override: e.g. `AISDLC_DATABASE_URL=...`. Tests reload the module to re-read env.

## Module: `ai_sdlc_shared.models`
File: `packages/shared/src/ai_sdlc_shared/models.py` — SQLAlchemy 2.0 declarative (`Mapped`/`mapped_column`).
- `Base(DeclarativeBase)`
- **`Tenant`** (`tenants`): `tenant_id` PK, `display_name`, `gitea_org`, `vault_path`, `pg_schema`, `minio_prefix`, `kms_key_id?`, `created_at`.
- **`Engagement`** (`engagements`): `engagement_id` PK (uuid4 default), `tenant_id` (indexed), `name`, `status` (default `created`), `gitea_repo_url?`, `workflow_id?`, `created_by`, `created_at`.
- **`AgentKillFlag`** (`agent_kill_flags`): composite PK (`agent_id`, `tenant_id` default `"*"`), `enabled` (default True), `updated_by?`, `updated_at`.
- Maps to data model in [[spine-checkpoint-2-contracts]]. Task 7's Alembic migration mirrors these columns.

## Module: `ai_sdlc_shared.db`
File: `packages/shared/src/ai_sdlc_shared/db.py` — async SQLAlchemy (asyncpg).
- `get_engine() -> AsyncEngine` — lazily creates and caches a module-level `_engine` (`pool_pre_ping=True`).
- `get_sessionmaker() -> async_sessionmaker[AsyncSession]` (`expire_on_commit=False`).
- `check_database() -> bool` — runs `SELECT 1`; used by control-api `/readyz`. See [[code-control-api]].
- Reset behavior: `importlib.reload(db)` clears `_engine` (tests rely on this).

## Module: `ai_sdlc_shared.auth` *(M1)*
File: `packages/shared/src/ai_sdlc_shared/auth.py` — Keycloak OIDC token verification (PyJWT, RS256).
- `Principal(subject, username, roles: frozenset[str], tenant: str | None)` — frozen dataclass.
- `principal_from_claims(claims)` — maps `realm_access.roles` → roles, custom `tenant` claim → tenant.
- `decode_token(token, *, signing_key, audience, issuer)` — RS256 decode requiring `exp/iat/sub`.
- `TokenVerifier(jwks_url?, audience?, issuer?)` — fetches signing key via `PyJWKClient`, returns a `Principal`. Defaults from `Settings.oidc_*`.
- `Settings` gained `oidc_issuer`, `oidc_jwks_url`, `oidc_audience`. Consumed by [[code-control-api]] `deps.py`.

## Tests
- `tests/test_config.py` — default + env override (unit).
- `tests/test_auth.py` — RS256 sign/verify, audience rejection, tenant→None mapping (unit, Docker-free).
- `tests/test_models.py` — `create_all` + defaults on in-memory SQLite (unit).
- `tests/test_db_integration.py` — `check_database()` against a real `postgres:16-alpine` via testcontainers (needs Docker).
