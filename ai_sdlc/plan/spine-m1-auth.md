---
title: "Spine M1 — Auth & Tenancy (Implementation Plan)"
type: plan
tags: [plan, spine, milestone-1]
branch: spine/m1
updated: 2026-06-01
---

# Spine M1 — Auth & Tenancy Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:subagent-driven-development. Steps use checkbox (`- [ ]`) syntax.

**Goal:** Enforce authenticated, role- and tenant-scoped access on the Control API — a request's Keycloak token must carry an allowed role AND a `tenant` claim matching the path tenant, or it is rejected. Proven by a cross-tenant denial test.

**Architecture:** A `shared.auth` module verifies Keycloak RS256 JWTs via JWKS (PyJWT) and produces a `Principal` (subject, roles, tenant). Control API gains a `get_principal` dependency (401 on bad token) and a `require(*roles)` dependency that checks role membership and `principal.tenant == path tenant_id` (403 otherwise). A new `GET /v1/tenants/{tenant_id}` endpoint exercises the rules. Keycloak runs in Compose via a realm import; a smoke script proves the real token flow.

**Tech Stack:** PyJWT + cryptography, FastAPI dependencies, SQLAlchemy (SQLite for unit tests via dependency override), Keycloak (Compose realm import).

> Branch: `spine/m1`. Repo root `d:/AI SDLC`; code in `ai-sdlc-platform/`. Commit trailer required:
> `Co-Authored-By: Claude Opus 4.8 (1M context) <noreply@anthropic.com>`.
> Builds on [[code-shared-package]] / [[code-control-api]]. Roadmap: [[spine-milestone-roadmap]].

---

## Files produced/modified by M1
```
packages/shared/src/ai_sdlc_shared/
  config.py            (modify: add oidc_* settings)
  auth.py              (create: Principal, principal_from_claims, decode_token, TokenVerifier)
  tests/test_auth.py   (create: RS256 sign/verify, claim mapping)
services/control-api/src/control_api/
  deps.py              (create: get_settings dep, get_session, get_verifier, get_principal, require())
  routes/tenants.py    (create: GET /v1/tenants/{tenant_id})
  app.py               (modify: include tenants router)
  tests/conftest.py    (create: SQLite session override, RSA test keys, token factory, client)
  tests/test_auth_dep.py     (create: 401 paths)
  tests/test_tenant_rbac.py  (create: 200 / 403 cross-tenant / 403 role / 401)
deploy/compose/
  docker-compose.yml   (modify: add keycloak service + control-api OIDC env)
  keycloak/realm-ai-sdlc.json   (create: realm import — clients, roles, users, tenant mapper)
  smoke-auth.sh        (create: obtain token, assert 200 same-tenant + 403 cross-tenant)
```

---

## Task 1: `shared.auth` — Principal + token verification

**Files:**
- Modify: `packages/shared/src/ai_sdlc_shared/config.py`
- Create: `packages/shared/src/ai_sdlc_shared/auth.py`
- Test: `packages/shared/tests/test_auth.py`
- Modify: `packages/shared/pyproject.toml` (add deps)

- [ ] **Step 1: Add dependencies.** In `packages/shared/pyproject.toml`, add to `[project] dependencies`: `"pyjwt[crypto]>=2.8"`. Add to the `test` extra: `"cryptography>=42"`. Then run `uv sync --all-packages --all-extras` (expect exit 0).

- [ ] **Step 2: Write the failing test** → `packages/shared/tests/test_auth.py`:
```python
import datetime as dt

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa

from ai_sdlc_shared.auth import Principal, decode_token, principal_from_claims


@pytest.fixture(scope="module")
def keypair():
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    return key, key.public_key()


def _make_token(private_key, **overrides):
    now = dt.datetime(2026, 1, 1, tzinfo=dt.timezone.utc)
    claims = {
        "sub": "user-1",
        "preferred_username": "alice",
        "iss": "https://kc/realms/ai-sdlc",
        "aud": "control-api",
        "iat": now,
        "exp": now + dt.timedelta(hours=1),
        "realm_access": {"roles": ["tm"]},
        "tenant": "tenant-a",
    }
    claims.update(overrides)
    return jwt.encode(claims, private_key, algorithm="RS256")


def test_decode_and_map_claims(keypair):
    priv, pub = keypair
    token = _make_token(priv)
    claims = decode_token(
        token, signing_key=pub, audience="control-api", issuer="https://kc/realms/ai-sdlc"
    )
    principal = principal_from_claims(claims)
    assert isinstance(principal, Principal)
    assert principal.subject == "user-1"
    assert principal.username == "alice"
    assert "tm" in principal.roles
    assert principal.tenant == "tenant-a"


def test_wrong_audience_rejected(keypair):
    priv, pub = keypair
    token = _make_token(priv, aud="someone-else")
    with pytest.raises(jwt.InvalidAudienceError):
        decode_token(token, signing_key=pub, audience="control-api", issuer="https://kc/realms/ai-sdlc")


def test_missing_tenant_claim_maps_to_none(keypair):
    priv, pub = keypair
    token = _make_token(priv, tenant=None)
    claims = decode_token(token, signing_key=pub, audience="control-api", issuer="https://kc/realms/ai-sdlc")
    assert principal_from_claims(claims).tenant is None
```

- [ ] **Step 3: Run test to verify it fails.**
Run: `uv run pytest packages/shared/tests/test_auth.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'ai_sdlc_shared.auth'`.

- [ ] **Step 4: Add OIDC settings** to `packages/shared/src/ai_sdlc_shared/config.py` — add these fields to `Settings` (after `database_url`):
```python
    oidc_issuer: str = "http://localhost:8080/realms/ai-sdlc"
    oidc_jwks_url: str = "http://localhost:8080/realms/ai-sdlc/protocol/openid-connect/certs"
    oidc_audience: str = "control-api"
```

- [ ] **Step 5: Write `packages/shared/src/ai_sdlc_shared/auth.py`:**
```python
from dataclasses import dataclass
from typing import Any

import jwt
from jwt import PyJWKClient

from .config import get_settings


@dataclass(frozen=True)
class Principal:
    subject: str
    username: str
    roles: frozenset[str]
    tenant: str | None


def principal_from_claims(claims: dict[str, Any]) -> Principal:
    roles = claims.get("realm_access", {}).get("roles", [])
    return Principal(
        subject=claims["sub"],
        username=claims.get("preferred_username", ""),
        roles=frozenset(roles),
        tenant=claims.get("tenant"),
    )


def decode_token(token: str, *, signing_key: Any, audience: str, issuer: str) -> dict[str, Any]:
    return jwt.decode(
        token,
        signing_key,
        algorithms=["RS256"],
        audience=audience,
        issuer=issuer,
        options={"require": ["exp", "iat", "sub"]},
    )


class TokenVerifier:
    """Verifies Keycloak RS256 tokens against the realm JWKS."""

    def __init__(self, jwks_url: str | None = None, audience: str | None = None,
                 issuer: str | None = None) -> None:
        s = get_settings()
        self.audience = audience or s.oidc_audience
        self.issuer = issuer or s.oidc_issuer
        self._jwk_client = PyJWKClient(jwks_url or s.oidc_jwks_url)

    def verify(self, token: str) -> Principal:
        signing_key = self._jwk_client.get_signing_key_from_jwt(token).key
        claims = decode_token(token, signing_key=signing_key, audience=self.audience, issuer=self.issuer)
        return principal_from_claims(claims)
```

- [ ] **Step 6: Run test to verify it passes.**
Run: `uv run pytest packages/shared/tests/test_auth.py -v`
Expected: PASS (3 passed).

- [ ] **Step 7: Lint + commit.**
```
uv run --with ruff ruff check packages/shared && uv run --with ruff ruff format --check packages/shared
git add packages/shared/src/ai_sdlc_shared/auth.py packages/shared/src/ai_sdlc_shared/config.py packages/shared/tests/test_auth.py packages/shared/pyproject.toml uv.lock
git commit -m "feat(shared): JWT verification + Principal (auth module)

Co-Authored-By: Claude Opus 4.8 (1M context) <noreply@anthropic.com>"
```

---

## Task 2: control-api dependencies — `get_principal` (401 paths)

**Files:**
- Create: `services/control-api/src/control_api/deps.py`
- Create: `services/control-api/tests/conftest.py`
- Test: `services/control-api/tests/test_auth_dep.py`

- [ ] **Step 1: Write `tests/conftest.py`** (shared fixtures: RSA keys, token factory, app+client with verifier override) → `services/control-api/tests/conftest.py`:
```python
import datetime as dt

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from httpx import ASGITransport, AsyncClient

from ai_sdlc_shared.auth import Principal, decode_token, principal_from_claims


@pytest.fixture(scope="session")
def keypair():
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    return key, key.public_key()


@pytest.fixture
def make_token(keypair):
    priv, _ = keypair

    def _make(**overrides):
        now = dt.datetime(2026, 1, 1, tzinfo=dt.timezone.utc)
        claims = {
            "sub": "user-1", "preferred_username": "alice",
            "iss": "https://kc/realms/ai-sdlc", "aud": "control-api",
            "iat": now, "exp": now + dt.timedelta(hours=1),
            "realm_access": {"roles": ["tm"]}, "tenant": "tenant-a",
        }
        claims.update(overrides)
        # filter out None so a None override drops the claim
        claims = {k: v for k, v in claims.items() if v is not None}
        return jwt.encode(claims, priv, algorithm="RS256")

    return _make


class _LocalVerifier:
    """Test verifier: decodes with the local public key (no JWKS network)."""

    def __init__(self, public_key):
        self._pub = public_key

    def verify(self, token: str) -> Principal:
        claims = decode_token(
            token, signing_key=self._pub, audience="control-api", issuer="https://kc/realms/ai-sdlc"
        )
        return principal_from_claims(claims)


@pytest.fixture
def app(keypair):
    from control_api.app import create_app
    from control_api.deps import get_verifier

    _, pub = keypair
    application = create_app()
    application.dependency_overrides[get_verifier] = lambda: _LocalVerifier(pub)
    return application


@pytest.fixture
async def client(app):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c
```

- [ ] **Step 2: Write the failing test** → `services/control-api/tests/test_auth_dep.py`:
```python
import pytest


@pytest.mark.asyncio
async def test_no_token_is_401(client):
    resp = await client.get("/v1/whoami")
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_valid_token_returns_principal(client, make_token):
    resp = await client.get("/v1/whoami", headers={"Authorization": f"Bearer {make_token()}"})
    assert resp.status_code == 200
    assert resp.json()["tenant"] == "tenant-a"
    assert "tm" in resp.json()["roles"]


@pytest.mark.asyncio
async def test_garbage_token_is_401(client):
    resp = await client.get("/v1/whoami", headers={"Authorization": "Bearer not-a-jwt"})
    assert resp.status_code == 401
```

- [ ] **Step 3: Run test to verify it fails.**
Run: `uv run pytest services/control-api/tests/test_auth_dep.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'control_api.deps'` (or 404 on /v1/whoami).

- [ ] **Step 4: Write `services/control-api/src/control_api/deps.py`:**
```python
from collections.abc import AsyncIterator

from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from ai_sdlc_shared.auth import Principal, TokenVerifier
from ai_sdlc_shared.db import get_sessionmaker

_verifier: TokenVerifier | None = None


def get_verifier() -> TokenVerifier:
    global _verifier
    if _verifier is None:
        _verifier = TokenVerifier()
    return _verifier


async def get_session() -> AsyncIterator[AsyncSession]:
    async with get_sessionmaker()() as session:
        yield session


def _bearer(request: Request) -> str:
    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="missing bearer token")
    return header[len("Bearer ") :]


async def get_principal(
    request: Request, verifier: TokenVerifier = Depends(get_verifier)
) -> Principal:
    token = _bearer(request)
    try:
        return verifier.verify(token)
    except Exception as exc:  # noqa: BLE001 - any verification failure is a 401
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid token") from exc


def require(*roles: str):
    """Dependency factory: require an allowed role AND tenant-claim == path tenant_id."""

    async def _dep(tenant_id: str, principal: Principal = Depends(get_principal)) -> Principal:
        if roles and not (principal.roles & set(roles)):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="role not permitted")
        if principal.tenant != tenant_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="cross-tenant access denied")
        return principal

    return _dep
```

- [ ] **Step 5: Add a temporary `/v1/whoami` route** to verify the principal dependency. Append to `services/control-api/src/control_api/routes/health.py` is wrong — instead create the route inline in `app.py` for now. In `app.py`, after `app.include_router(health.router)`, add:
```python
    from control_api.deps import get_principal
    from ai_sdlc_shared.auth import Principal

    @app.get("/v1/whoami")
    async def whoami(principal: Principal = Depends(get_principal)) -> dict:
        return {"subject": principal.subject, "roles": sorted(principal.roles), "tenant": principal.tenant}
```
And add the imports at the top of `app.py`: `from fastapi import Depends`.

- [ ] **Step 6: Run test to verify it passes.**
Run: `uv run pytest services/control-api/tests/test_auth_dep.py -v`
Expected: PASS (3 passed).

- [ ] **Step 7: Lint + commit.**
```
uv run --with ruff ruff check services/control-api && uv run --with ruff ruff format --check services/control-api
git add services/control-api/src/control_api/deps.py services/control-api/src/control_api/app.py services/control-api/tests/conftest.py services/control-api/tests/test_auth_dep.py
git commit -m "feat(control-api): auth dependencies (get_principal, get_verifier, require)

Co-Authored-By: Claude Opus 4.8 (1M context) <noreply@anthropic.com>"
```

---

## Task 3: Tenant-scoped endpoint + RBAC tests

**Files:**
- Create: `services/control-api/src/control_api/routes/tenants.py`
- Modify: `services/control-api/src/control_api/app.py` (include tenants router; remove the temporary whoami if desired — keep it, it's harmless)
- Test: `services/control-api/tests/test_tenant_rbac.py`

- [ ] **Step 1: Write the failing test** → `services/control-api/tests/test_tenant_rbac.py`:
```python
import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from ai_sdlc_shared.models import Base, Tenant


@pytest_asyncio.fixture
async def seeded_session_factory():
    engine = create_async_engine("sqlite+aiosqlite://")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    factory = async_sessionmaker(engine, expire_on_commit=False)
    async with factory() as s:
        s.add(Tenant(tenant_id="tenant-a", display_name="Tenant A", gitea_org="tenant-a",
                     vault_path="tenants/tenant-a", pg_schema="tenant_a", minio_prefix="tenant-a/"))
        await s.commit()
    return factory


@pytest_asyncio.fixture
async def client_with_db(app, seeded_session_factory):
    from control_api.deps import get_session

    async def _override():
        async with seeded_session_factory() as s:
            yield s

    app.dependency_overrides[get_session] = _override
    from httpx import ASGITransport, AsyncClient
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


@pytest.mark.asyncio
async def test_same_tenant_ok(client_with_db, make_token):
    r = await client_with_db.get("/v1/tenants/tenant-a",
                                 headers={"Authorization": f"Bearer {make_token(tenant='tenant-a')}"})
    assert r.status_code == 200
    assert r.json()["display_name"] == "Tenant A"


@pytest.mark.asyncio
async def test_cross_tenant_denied(client_with_db, make_token):
    r = await client_with_db.get("/v1/tenants/tenant-a",
                                 headers={"Authorization": f"Bearer {make_token(tenant='tenant-b')}"})
    assert r.status_code == 403


@pytest.mark.asyncio
async def test_missing_role_denied(client_with_db, make_token):
    token = make_token(tenant="tenant-a", realm_access={"roles": ["engineer-junior"]})
    r = await client_with_db.get("/v1/tenants/tenant-a", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 403


@pytest.mark.asyncio
async def test_no_token_denied(client_with_db):
    r = await client_with_db.get("/v1/tenants/tenant-a")
    assert r.status_code == 401
```

- [ ] **Step 2: Add `aiosqlite` to the control-api test extra.** In `services/control-api/pyproject.toml` `test` extra add `"aiosqlite>=0.20"` and `"pytest-asyncio>=0.23"` (already present). Run `uv sync --all-packages --all-extras`.

- [ ] **Step 3: Run test to verify it fails.**
Run: `uv run pytest services/control-api/tests/test_tenant_rbac.py -v`
Expected: FAIL — 404 (route missing) or import error.

- [ ] **Step 4: Write `services/control-api/src/control_api/routes/tenants.py`:**
```python
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ai_sdlc_shared.models import Tenant

from control_api.deps import get_session, require

router = APIRouter(prefix="/v1/tenants", tags=["tenants"])

ALLOWED_ROLES = ("tm", "principal-architect", "auditor")


@router.get("/{tenant_id}")
async def get_tenant(
    tenant_id: str,
    _principal=Depends(require(*ALLOWED_ROLES)),
    session: AsyncSession = Depends(get_session),
) -> dict:
    row = (await session.execute(select(Tenant).where(Tenant.tenant_id == tenant_id))).scalar_one_or_none()
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="tenant not found")
    return {"tenant_id": row.tenant_id, "display_name": row.display_name}
```

- [ ] **Step 5: Register the router** in `app.py`: add `from control_api.routes import tenants` and `app.include_router(tenants.router)` inside `create_app()`.

- [ ] **Step 6: Run test to verify it passes.**
Run: `uv run pytest services/control-api/tests/test_tenant_rbac.py -v`
Expected: PASS (4 passed). Note: `require()` resolves `tenant_id` from the path and compares to the token claim; the role check runs first, then the tenant check.

- [ ] **Step 7: Run the FULL suite + lint, then commit.**
```
uv run pytest packages services -q
uv run --with ruff ruff check . && uv run --with ruff ruff format --check .
git add services/control-api/src/control_api/routes/tenants.py services/control-api/src/control_api/app.py services/control-api/tests/test_tenant_rbac.py services/control-api/pyproject.toml uv.lock
git commit -m "feat(control-api): tenant-scoped GET /v1/tenants/{id} with RBAC + cross-tenant denial

Co-Authored-By: Claude Opus 4.8 (1M context) <noreply@anthropic.com>"
```

---

## Task 4: Keycloak in Compose + realm import + smoke

**Files:**
- Create: `deploy/compose/keycloak/realm-ai-sdlc.json`
- Modify: `deploy/compose/docker-compose.yml` (add keycloak; add control-api OIDC env)
- Modify: `deploy/compose/.env.example` (Keycloak admin creds)
- Create: `deploy/compose/smoke-auth.sh`

- [ ] **Step 1: Write the realm import** → `deploy/compose/keycloak/realm-ai-sdlc.json`. Minimum contents:
  - `realm: "ai-sdlc"`, `enabled: true`.
  - Realm roles: `tm`, `principal-architect`, `auditor`, `engineer-junior`, `devsecops`.
  - Client `control-api`: `publicClient: false` is not needed for password grant; use a public client `cli` with `directAccessGrantsEnabled: true` for the smoke (resource owner password grant). Set client `cli` audience mapper so tokens carry `aud: control-api` (add an "Audience" protocol mapper `included.client.audience = control-api`).
  - A **User attribute → token claim mapper** named `tenant`: maps user attribute `tenant` to token claim `tenant` (add to the `cli` client's protocol mappers, `claim.name=tenant`, `jsonType.label=String`, `access.token.claim=true`).
  - Users:
    - `alice` / password `alice` — realm role `tm`, attribute `tenant=tenant-a`.
    - `bob` / password `bob` — realm role `tm`, attribute `tenant=tenant-b`.

  Full JSON (use exactly):
```json
{
  "realm": "ai-sdlc",
  "enabled": true,
  "roles": { "realm": [
    {"name": "tm"}, {"name": "principal-architect"}, {"name": "auditor"},
    {"name": "engineer-junior"}, {"name": "devsecops"}
  ]},
  "clients": [{
    "clientId": "cli",
    "enabled": true,
    "publicClient": true,
    "directAccessGrantsEnabled": true,
    "standardFlowEnabled": false,
    "protocolMappers": [
      {
        "name": "tenant",
        "protocol": "openid-connect",
        "protocolMapper": "oidc-usermodel-attribute-mapper",
        "config": {
          "user.attribute": "tenant",
          "claim.name": "tenant",
          "jsonType.label": "String",
          "access.token.claim": "true",
          "id.token.claim": "false"
        }
      },
      {
        "name": "control-api-audience",
        "protocol": "openid-connect",
        "protocolMapper": "oidc-audience-mapper",
        "config": {
          "included.client.audience": "control-api",
          "access.token.claim": "true"
        }
      }
    ]
  }],
  "users": [
    {
      "username": "alice", "enabled": true,
      "attributes": {"tenant": ["tenant-a"]},
      "credentials": [{"type": "password", "value": "alice", "temporary": false}],
      "realmRoles": ["tm"]
    },
    {
      "username": "bob", "enabled": true,
      "attributes": {"tenant": ["tenant-b"]},
      "credentials": [{"type": "password", "value": "bob", "temporary": false}],
      "realmRoles": ["tm"]
    }
  ]
}
```

- [ ] **Step 2: Add Keycloak admin vars** to `deploy/compose/.env.example`:
```env
KEYCLOAK_ADMIN=admin
KEYCLOAK_ADMIN_PASSWORD=admin
AISDLC_OIDC_ISSUER=http://keycloak:8080/realms/ai-sdlc
AISDLC_OIDC_JWKS_URL=http://keycloak:8080/realms/ai-sdlc/protocol/openid-connect/certs
AISDLC_OIDC_AUDIENCE=control-api
```

- [ ] **Step 3: Add the keycloak service + control-api OIDC env** to `deploy/compose/docker-compose.yml`:
```yaml
  keycloak:
    image: quay.io/keycloak/keycloak:25.0
    command: ["start-dev", "--import-realm"]
    environment:
      KEYCLOAK_ADMIN: ${KEYCLOAK_ADMIN}
      KEYCLOAK_ADMIN_PASSWORD: ${KEYCLOAK_ADMIN_PASSWORD}
    volumes:
      - ./keycloak:/opt/keycloak/data/import:ro
    ports: ["8080:8080"]
    healthcheck:
      test: ["CMD-SHELL", "exec 3<>/dev/tcp/localhost/8080 && echo -e 'GET /realms/ai-sdlc HTTP/1.0\\r\\n\\r\\n' >&3 && cat <&3 | grep -q ai-sdlc"]
      interval: 10s
      timeout: 5s
      retries: 30
```
  And add to the existing `control-api` service `environment:` block:
```yaml
      AISDLC_OIDC_ISSUER: ${AISDLC_OIDC_ISSUER}
      AISDLC_OIDC_JWKS_URL: ${AISDLC_OIDC_JWKS_URL}
      AISDLC_OIDC_AUDIENCE: ${AISDLC_OIDC_AUDIENCE}
```
  And add `keycloak` to control-api `depends_on` with `condition: service_healthy`.

- [ ] **Step 4: Write `deploy/compose/smoke-auth.sh`:**
```bash
#!/usr/bin/env bash
set -euo pipefail
KC=http://localhost:8080
API=http://localhost:8000

get_token() {
  curl -fsS -X POST "$KC/realms/ai-sdlc/protocol/openid-connect/token" \
    -d "grant_type=password" -d "client_id=cli" -d "username=$1" -d "password=$2" \
    | python -c "import sys,json;print(json.load(sys.stdin)['access_token'])"
}

ALICE=$(get_token alice alice)   # tenant-a
BOB=$(get_token bob bob)         # tenant-b

echo "alice -> tenant-a (expect 200):"
curl -fsS -o /dev/null -w "%{http_code}\n" -H "Authorization: Bearer $ALICE" "$API/v1/tenants/tenant-a"

echo "bob -> tenant-a (expect 403):"
code=$(curl -s -o /dev/null -w "%{http_code}" -H "Authorization: Bearer $BOB" "$API/v1/tenants/tenant-a")
echo "$code"
test "$code" = "403"
echo "SMOKE OK"
```

- [ ] **Step 5: Run the smoke** (needs Docker; tenant-a must be seeded — seed it via a quick psql insert, since M1 has no provisioning yet):
```bash
cd ai-sdlc-platform
cp -n deploy/compose/.env.example deploy/compose/.env || true
docker compose -f deploy/compose/docker-compose.yml --env-file deploy/compose/.env up -d --build
sleep 40
# seed tenant-a (provisioning arrives in a later sub-project)
docker compose -f deploy/compose/docker-compose.yml exec -T postgres \
  psql -U aisdlc -d aisdlc -c "INSERT INTO tenants (tenant_id,display_name,gitea_org,vault_path,pg_schema,minio_prefix) VALUES ('tenant-a','Tenant A','tenant-a','tenants/tenant-a','tenant_a','tenant-a/') ON CONFLICT DO NOTHING;"
bash deploy/compose/smoke-auth.sh
docker compose -f deploy/compose/docker-compose.yml down -v
```
Expected: prints `200`, then `403`, then `SMOKE OK`.

- [ ] **Step 6: Commit.**
```
git add deploy/compose/keycloak/realm-ai-sdlc.json deploy/compose/docker-compose.yml deploy/compose/.env.example deploy/compose/smoke-auth.sh
git commit -m "feat(deploy): keycloak realm import + auth smoke (same-tenant 200, cross-tenant 403)

Co-Authored-By: Claude Opus 4.8 (1M context) <noreply@anthropic.com>"
```

---

## M1 Definition of Done
- `shared.auth` verifies Keycloak RS256 tokens (JWKS) → `Principal(subject, roles, tenant)`.
- Control API: `get_principal` returns 401 on missing/invalid token; `require(*roles)` enforces role membership AND `tenant claim == path tenant_id` (403 otherwise).
- `GET /v1/tenants/{tenant_id}`: 200 same-tenant w/ allowed role; 403 cross-tenant; 403 wrong role; 401 no token.
- Full unit/component suite green (Docker-free).
- Compose Keycloak smoke: same-tenant 200, cross-tenant 403.
- CI stays green (new deps resolve; tests pass).

**Next:** [[spine-milestone-roadmap|M2 — Engagement lifecycle + Temporal]].
