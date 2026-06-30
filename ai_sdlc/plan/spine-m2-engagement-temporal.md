---
title: "Spine M2 — Engagement Lifecycle + Temporal (Implementation Plan)"
type: plan
tags: [plan, spine, milestone-2]
branch: spine/m2
updated: 2026-07-01
---

# Spine M2 — Engagement Lifecycle + Temporal Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:subagent-driven-development. Steps use checkbox (`- [ ]`) syntax.

**Goal:** `POST /v1/engagements` creates a tenant-scoped engagement and starts a durable `EngagementSpineWorkflow` that provisions a Gitea repo, waits at a human-approval gate, and completes when the `spec_approved` signal arrives.

**Architecture:** A new `workflow-worker` service runs a Temporal worker hosting `EngagementSpineWorkflow` + activities (`set_status`, `provision_repo`). The Control API gets a Temporal client dependency and engagement endpoints (create→start, get state, approve→signal). The Intake Analyst **agent is deferred to M3** — M2 leaves a clean seam between `provision_repo` and the approval gate.

**Tech Stack:** `temporalio` Python SDK; Temporal time-skipping `WorkflowEnvironment` for workflow tests; httpx Gitea client; FastAPI; SQLAlchemy.

> Branch `spine/m2`. Repo root `d:/AI SDLC`; code in `ai-sdlc-platform/`. Commit trailer required:
> `Co-Authored-By: Claude Opus 4.8 (1M context) <noreply@anthropic.com>`.
> Builds on M0/M1. Roadmap: [[spine-milestone-roadmap]]. Status: [[m2-progress]].

---

## State machine
```
CREATED ──start──▶ PROVISIONING ──provision_repo──▶ AWAITING_APPROVAL ──spec_approved signal──▶ SPEC_APPROVED ──▶ COMPLETED
                                                                         (FAILED on activity exhaustion)
```
(The Intake Analyst agent step, M3, slots between PROVISIONING and AWAITING_APPROVAL.)

## Files produced/modified
```
packages/shared/src/ai_sdlc_shared/config.py     (modify: temporal_target, gitea_base_url, gitea_admin_token)
services/workflow-worker/                         (NEW uv-workspace member)
  pyproject.toml
  src/workflow_worker/{__init__,workflows,activities,gitea,worker}.py
  tests/{test_workflow.py,test_gitea.py}
services/control-api/src/control_api/
  deps.py                 (modify: get_temporal_client)
  routes/engagements.py   (create)
  app.py                  (modify: include engagements router)
  tests/test_engagements.py (create; fake Temporal client + SQLite override)
deploy/compose/
  docker-compose.yml      (modify: add temporal, temporal-ui, gitea, workflow-worker)
  .env.example            (modify: temporal + gitea vars)
  smoke-engagement.sh     (create)
```

---

## Task 1: workspace member `workflow-worker` + config + compose infra

**Files:** create `services/workflow-worker/pyproject.toml`, `src/workflow_worker/__init__.py`, `src/workflow_worker/worker.py`; modify `packages/shared/.../config.py`; modify `deploy/compose/docker-compose.yml` + `.env.example`.

- [ ] **Step 1: Add config fields** to `Settings` (after `oidc_audience`):
```python
    temporal_target: str = "localhost:7233"
    temporal_task_queue: str = "engagement-spine"
    gitea_base_url: str = "http://localhost:3000"
    gitea_admin_token: str = ""
```

- [ ] **Step 2: Create `services/workflow-worker/pyproject.toml`:**
```toml
[project]
name = "workflow-worker"
version = "0.1.0"
requires-python = ">=3.12"
dependencies = ["ai-sdlc-shared", "temporalio>=1.7", "httpx>=0.27"]

[project.optional-dependencies]
test = ["pytest>=8", "pytest-asyncio>=0.23", "aiosqlite>=0.20", "respx>=0.21"]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["src/workflow_worker"]
```
Create empty `src/workflow_worker/__init__.py`. Then `uv sync --all-packages --all-extras`.

- [ ] **Step 3: Write `src/workflow_worker/worker.py`** (entrypoint; imports filled by later tasks):
```python
import asyncio

from temporalio.client import Client
from temporalio.worker import Worker

from ai_sdlc_shared.config import get_settings

from workflow_worker.activities import provision_repo, set_status
from workflow_worker.workflows import EngagementSpineWorkflow


async def main() -> None:
    s = get_settings()
    client = await Client.connect(s.temporal_target)
    worker = Worker(
        client,
        task_queue=s.temporal_task_queue,
        workflows=[EngagementSpineWorkflow],
        activities=[set_status, provision_repo],
    )
    await worker.run()


if __name__ == "__main__":
    asyncio.run(main())
```

- [ ] **Step 4: Add compose services** to `deploy/compose/docker-compose.yml` and vars to `.env.example`. Add `gitea` (image `gitea/gitea:1.22`, ports 3000), a Temporal dev server (`temporalio/auto-setup` + its postgres, or `temporalio/temporal` dev — implementer has latitude to use a working minimal Temporal dev setup exposing `7233`), `temporal-ui` (optional), and a `workflow-worker` service built from a new `services/workflow-worker/Dockerfile` (mirror the control-api Dockerfile; CMD `uv run python -m workflow_worker.worker`). Add env: `AISDLC_TEMPORAL_TARGET=temporal:7233`, `AISDLC_GITEA_BASE_URL=http://gitea:3000`, `AISDLC_GITEA_ADMIN_TOKEN=${GITEA_ADMIN_TOKEN}`. **Latitude:** Temporal/Gitea compose wiring is fiddly; the goal is the Task 5 smoke passing. Do not block unit tests on this.

- [ ] **Step 5: Commit.** `git add -A && git commit` (trailer). (No tests yet — infra scaffold.)

---

## Task 2: `EngagementSpineWorkflow` + activities + time-skipping tests

**Files:** create `src/workflow_worker/workflows.py`, `src/workflow_worker/activities.py`, `tests/test_workflow.py`.

- [ ] **Step 1: Write the failing test** → `services/workflow-worker/tests/test_workflow.py`:
```python
import uuid

import pytest
from temporalio.testing import WorkflowEnvironment
from temporalio.worker import Worker

from workflow_worker.workflows import EngagementSpineWorkflow


@pytest.mark.asyncio
async def test_workflow_provisions_then_waits_then_completes():
    calls: list = []

    # mocked activities recorded via name-matched stubs
    from temporalio import activity

    @activity.defn(name="set_status")
    async def set_status_mock(engagement_id: str, status: str) -> None:
        calls.append(("status", status))

    @activity.defn(name="provision_repo")
    async def provision_repo_mock(engagement_id: str, tenant_id: str, name: str) -> str:
        calls.append(("provision", tenant_id))
        return "http://gitea/x/engagement.git"

    async with await WorkflowEnvironment.start_time_skipping() as env:
        eid = str(uuid.uuid4())
        async with Worker(
            env.client, task_queue="t", workflows=[EngagementSpineWorkflow],
            activities=[set_status_mock, provision_repo_mock],
        ):
            handle = await env.client.start_workflow(
                EngagementSpineWorkflow.run, args=[eid, "tenant-a", "demo"],
                id=f"e-{eid}", task_queue="t",
            )
            # before approval: workflow is waiting
            await env.client.get_workflow_handle(handle.id).signal(
                EngagementSpineWorkflow.spec_approved
            )
            result = await handle.result()

    assert result == "http://gitea/x/engagement.git"
    assert ("provision", "tenant-a") in calls
    assert ("status", "awaiting_approval") in calls
    assert calls[-1] == ("status", "spec_approved")
```

- [ ] **Step 2: Run → fail** (`ModuleNotFoundError: workflow_worker.workflows`).
Run: `uv run pytest services/workflow-worker/tests/test_workflow.py -v`

- [ ] **Step 3: Write `src/workflow_worker/activities.py`:**
```python
from sqlalchemy import update
from temporalio import activity

from ai_sdlc_shared.db import get_sessionmaker
from ai_sdlc_shared.models import Engagement


@activity.defn
async def set_status(engagement_id: str, status: str) -> None:
    async with get_sessionmaker()() as session:
        await session.execute(
            update(Engagement).where(Engagement.engagement_id == engagement_id).values(status=status)
        )
        await session.commit()


@activity.defn
async def provision_repo(engagement_id: str, tenant_id: str, name: str) -> str:
    from workflow_worker.gitea import create_repo

    clone_url = await create_repo(org=tenant_id, repo=f"engagement-{engagement_id[:8]}")
    async with get_sessionmaker()() as session:
        await session.execute(
            update(Engagement)
            .where(Engagement.engagement_id == engagement_id)
            .values(gitea_repo_url=clone_url)
        )
        await session.commit()
    return clone_url
```

- [ ] **Step 4: Write `src/workflow_worker/workflows.py`:**
```python
from datetime import timedelta

from temporalio import workflow
from temporalio.common import RetryPolicy

with workflow.unsafe.imports_passed_through():
    from workflow_worker.activities import provision_repo, set_status

_RETRY = RetryPolicy(maximum_attempts=5)
_TIMEOUT = timedelta(seconds=60)


@workflow.defn
class EngagementSpineWorkflow:
    def __init__(self) -> None:
        self._approved = False

    @workflow.run
    async def run(self, engagement_id: str, tenant_id: str, name: str) -> str:
        await workflow.execute_activity(
            set_status, args=[engagement_id, "provisioning"],
            start_to_close_timeout=_TIMEOUT, retry_policy=_RETRY,
        )
        clone_url = await workflow.execute_activity(
            provision_repo, args=[engagement_id, tenant_id, name],
            start_to_close_timeout=_TIMEOUT, retry_policy=_RETRY,
        )
        await workflow.execute_activity(
            set_status, args=[engagement_id, "awaiting_approval"],
            start_to_close_timeout=_TIMEOUT, retry_policy=_RETRY,
        )
        await workflow.wait_condition(lambda: self._approved)
        await workflow.execute_activity(
            set_status, args=[engagement_id, "spec_approved"],
            start_to_close_timeout=_TIMEOUT, retry_policy=_RETRY,
        )
        return clone_url

    @workflow.signal
    def spec_approved(self) -> None:
        self._approved = True
```

- [ ] **Step 5: Run → pass** (1 passed). The mocked activities are registered by `name=` to match the real activity names the workflow calls.
- [ ] **Step 6: Lint + commit.**

---

## Task 3: Gitea client + `provision_repo` integration

**Files:** create `src/workflow_worker/gitea.py`, `tests/test_gitea.py`.

- [ ] **Step 1: Write the failing test** (mock HTTP with `respx`) → `services/workflow-worker/tests/test_gitea.py`:
```python
import httpx
import pytest
import respx

from workflow_worker.gitea import create_repo


@pytest.mark.asyncio
@respx.mock
async def test_create_repo_creates_org_then_repo(monkeypatch):
    monkeypatch.setenv("AISDLC_GITEA_BASE_URL", "http://gitea:3000")
    monkeypatch.setenv("AISDLC_GITEA_ADMIN_TOKEN", "tok")
    import importlib

    from ai_sdlc_shared import config
    importlib.reload(config)

    respx.post("http://gitea:3000/api/v1/orgs").mock(return_value=httpx.Response(201))
    repo_route = respx.post("http://gitea:3000/api/v1/orgs/tenant-a/repos").mock(
        return_value=httpx.Response(201, json={"clone_url": "http://gitea:3000/tenant-a/engagement-x.git"})
    )

    url = await create_repo(org="tenant-a", repo="engagement-x")
    assert url == "http://gitea:3000/tenant-a/engagement-x.git"
    assert repo_route.called
```

- [ ] **Step 2: Run → fail.**

- [ ] **Step 3: Write `src/workflow_worker/gitea.py`:**
```python
import httpx

from ai_sdlc_shared.config import get_settings


async def create_repo(*, org: str, repo: str) -> str:
    s = get_settings()
    headers = {"Authorization": f"token {s.gitea_admin_token}"}
    async with httpx.AsyncClient(base_url=s.gitea_base_url, headers=headers, timeout=30) as client:
        # create org (idempotent: 201 created, 422 already exists)
        resp = await client.post("/api/v1/orgs", json={"username": org})
        if resp.status_code not in (201, 422):
            resp.raise_for_status()
        # create repo
        resp = await client.post(
            f"/api/v1/orgs/{org}/repos",
            json={"name": repo, "private": True, "auto_init": True},
        )
        resp.raise_for_status()
        return resp.json()["clone_url"]
```

- [ ] **Step 4: Run → pass. Lint + commit.**

---

## Task 4: Control API engagement endpoints

**Files:** modify `deps.py`; create `routes/engagements.py`; modify `app.py`; create `tests/test_engagements.py`.

- [ ] **Step 1: Add Temporal client dep** to `services/control-api/src/control_api/deps.py`:
```python
from temporalio.client import Client

_temporal: Client | None = None


async def get_temporal_client() -> Client:
    global _temporal
    if _temporal is None:
        from ai_sdlc_shared.config import get_settings
        _temporal = await Client.connect(get_settings().temporal_target)
    return _temporal
```
Add `temporalio>=1.7` to `services/control-api/pyproject.toml` dependencies; `uv sync --all-packages --all-extras`.

- [ ] **Step 2: Write the failing test** → `services/control-api/tests/test_engagements.py` (fake Temporal client + SQLite session; reuses `app`/`make_token` from conftest):
```python
import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from ai_sdlc_shared.models import Base


class _FakeHandle:
    def __init__(self, wid): self.id = wid
    async def signal(self, *a, **k): _FakeClient.signals.append((self.id, a, k))


class _FakeClient:
    started: list = []
    signals: list = []
    async def start_workflow(self, *a, **k):
        _FakeClient.started.append(k.get("id"))
        return _FakeHandle(k.get("id"))
    def get_workflow_handle(self, wid): return _FakeHandle(wid)


@pytest_asyncio.fixture
async def client_db(app, make_token):
    from control_api.deps import get_session, get_temporal_client
    engine = create_async_engine("sqlite+aiosqlite://")
    async with engine.begin() as c:
        await c.run_sync(Base.metadata.create_all)
    factory = async_sessionmaker(engine, expire_on_commit=False)

    async def _sess():
        async with factory() as s:
            yield s

    app.dependency_overrides[get_session] = _sess
    app.dependency_overrides[get_temporal_client] = lambda: _FakeClient()
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


@pytest.mark.asyncio
async def test_create_engagement_starts_workflow(client_db, make_token):
    r = await client_db.post("/v1/engagements", json={"name": "demo", "tenant": "tenant-a"},
                             headers={"Authorization": f"Bearer {make_token(tenant='tenant-a')}"})
    assert r.status_code == 201
    body = r.json()
    assert body["status"] == "created"
    assert body["engagement_id"]
    assert _FakeClient.started  # a workflow was started


@pytest.mark.asyncio
async def test_create_cross_tenant_denied(client_db, make_token):
    r = await client_db.post("/v1/engagements", json={"name": "x", "tenant": "tenant-b"},
                             headers={"Authorization": f"Bearer {make_token(tenant='tenant-a')}"})
    assert r.status_code == 403


@pytest.mark.asyncio
async def test_get_and_approve(client_db, make_token):
    tok = make_token(tenant="tenant-a")
    created = (await client_db.post("/v1/engagements", json={"name": "demo", "tenant": "tenant-a"},
                                    headers={"Authorization": f"Bearer {tok}"})).json()
    eid = created["engagement_id"]
    g = await client_db.get(f"/v1/engagements/{eid}", headers={"Authorization": f"Bearer {tok}"})
    assert g.status_code == 200 and g.json()["tenant_id"] == "tenant-a"
    pa = make_token(tenant="tenant-a", realm_access={"roles": ["principal-architect"]})
    a = await client_db.post(f"/v1/engagements/{eid}/spec/approve",
                             headers={"Authorization": f"Bearer {pa}"})
    assert a.status_code == 202
    assert _FakeClient.signals  # signal sent
```

- [ ] **Step 3: Run → fail.**

- [ ] **Step 4: Write `services/control-api/src/control_api/routes/engagements.py`:**
```python
import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from temporalio.client import Client

from ai_sdlc_shared.auth import Principal
from ai_sdlc_shared.models import Engagement

from control_api.deps import get_principal, get_session, get_temporal_client

router = APIRouter(prefix="/v1/engagements", tags=["engagements"])
_ROLES = {"tm", "principal-architect", "auditor"}


class CreateEngagement(BaseModel):
    name: str
    tenant: str


def _check(principal: Principal, tenant: str, *, roles: set[str]) -> None:
    if not (principal.roles & roles):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "role not permitted")
    if principal.tenant != tenant:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "cross-tenant access denied")


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_engagement(
    body: CreateEngagement,
    principal: Principal = Depends(get_principal),  # noqa: B008
    session: AsyncSession = Depends(get_session),  # noqa: B008
    temporal: Client = Depends(get_temporal_client),  # noqa: B008
) -> dict:
    _check(principal, body.tenant, roles={"tm"})
    eid = str(uuid.uuid4())
    wid = f"engagement-{eid}"
    session.add(Engagement(engagement_id=eid, tenant_id=body.tenant, name=body.name,
                           status="created", created_by=principal.subject, workflow_id=wid))
    await session.commit()
    from workflow_worker.workflows import EngagementSpineWorkflow  # noqa: PLC0415

    await temporal.start_workflow(
        EngagementSpineWorkflow.run, args=[eid, body.tenant, body.name],
        id=wid, task_queue="engagement-spine",
    )
    return {"engagement_id": eid, "status": "created"}


@router.get("/{engagement_id}")
async def get_engagement(
    engagement_id: str,
    principal: Principal = Depends(get_principal),  # noqa: B008
    session: AsyncSession = Depends(get_session),  # noqa: B008
) -> dict:
    row = (await session.execute(
        select(Engagement).where(Engagement.engagement_id == engagement_id)
    )).scalar_one_or_none()
    if row is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "engagement not found")
    _check(principal, row.tenant_id, roles=_ROLES)
    return {"engagement_id": row.engagement_id, "tenant_id": row.tenant_id,
            "name": row.name, "status": row.status, "gitea_repo_url": row.gitea_repo_url}


@router.post("/{engagement_id}/spec/approve", status_code=status.HTTP_202_ACCEPTED)
async def approve_spec(
    engagement_id: str,
    principal: Principal = Depends(get_principal),  # noqa: B008
    session: AsyncSession = Depends(get_session),  # noqa: B008
    temporal: Client = Depends(get_temporal_client),  # noqa: B008
) -> dict:
    row = (await session.execute(
        select(Engagement).where(Engagement.engagement_id == engagement_id)
    )).scalar_one_or_none()
    if row is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "engagement not found")
    _check(principal, row.tenant_id, roles={"principal-architect"})
    from workflow_worker.workflows import EngagementSpineWorkflow  # noqa: PLC0415

    await temporal.get_workflow_handle(row.workflow_id).signal(
        EngagementSpineWorkflow.spec_approved
    )
    return {"engagement_id": engagement_id, "decision": "approved"}
```
> Note: control-api imports `workflow_worker.workflows` for the workflow/signal handles. Add `workflow-worker` to `services/control-api/pyproject.toml` dependencies (`"workflow-worker"`, workspace source) so the type/handle is importable. Re-sync.

- [ ] **Step 5: Register router** in `app.py` (`from control_api.routes import engagements`; `app.include_router(engagements.router)`).
- [ ] **Step 6: Run → pass (3). Run full suite + lint. Commit.**

---

## Task 5: End-to-end Compose smoke

**Files:** create `deploy/compose/smoke-engagement.sh`; ensure `services/workflow-worker/Dockerfile`.

- [ ] **Step 1: Dockerfile** for workflow-worker (mirror control-api's; `--package workflow-worker`; CMD `uv run python -m workflow_worker.worker`).
- [ ] **Step 2: smoke-engagement.sh** — bring up the stack; seed a Gitea admin token (`gitea admin user create` + generate token, or set `GITEA_ADMIN_TOKEN`); get an `alice` Keycloak token; `POST /v1/engagements`; poll `GET /v1/engagements/{id}` until `status == awaiting_approval` and `gitea_repo_url` set (repo exists in Gitea); `POST .../spec/approve`; poll until `status == spec_approved`. Print `SMOKE OK`. **Latitude** on Gitea token bootstrap + Temporal readiness waits.
- [ ] **Step 3: Run smoke** (Docker). Tear down. **Step 4: Commit.**

---

## M2 Definition of Done
- `POST /v1/engagements` (role tm, tenant match) creates an engagement and starts `EngagementSpineWorkflow`; cross-tenant create → 403.
- Workflow: provisions a Gitea repo, sets statuses, waits at the gate, completes on `spec_approved`. Proven by time-skipping `WorkflowEnvironment` test.
- `GET /v1/engagements/{id}` returns state (tenant-scoped); `POST .../spec/approve` (principal-architect) signals the workflow (202).
- Gitea client unit-tested (respx); full unit/component suite green (Docker-free); CI green.
- Compose smoke: create → real Gitea repo provisioned → approve → `spec_approved`.

**Next:** [[spine-milestone-roadmap|M3 — JobRunner + agent execution]] (the Intake Analyst slots between PROVISIONING and AWAITING_APPROVAL).
