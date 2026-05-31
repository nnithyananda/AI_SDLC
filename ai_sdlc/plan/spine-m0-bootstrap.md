---
title: "Spine M0 — Bootstrap + Infra + CI (Implementation Plan)"
type: plan
tags: [plan, spine, milestone-0]
updated: 2026-05-30
---

# Spine M0 — Bootstrap + Infra + CI Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Stand up the monorepo skeleton with a FastAPI Control API whose `/healthz` and `/readyz` endpoints run green under Docker Compose against a migrated Postgres, with lint + tests passing in CI.

**Architecture:** uv-workspace Python monorepo. A `shared` package holds config (pydantic-settings), the async SQLAlchemy engine, and ORM models. The `control-api` service is a thin FastAPI app depending on `shared`. Alembic migrates the three M0 tables. Docker Compose runs Postgres + Control API; GitHub Actions runs ruff + pytest (Postgres via testcontainers) + image build.

**Tech Stack:** Python 3.12, uv, FastAPI, SQLAlchemy 2.0 (async, asyncpg), Alembic (sync, psycopg), pydantic-settings, pytest + pytest-asyncio + httpx, testcontainers, ruff, Docker Compose, GitHub Actions.

> Repo commit convention: end every commit message with a trailer line
> `Co-Authored-By: Claude Opus 4.8 (1M context) <noreply@anthropic.com>`.
> Commit code blocks below omit it for brevity — add it when you run them.

> Spec: [[2026-05-30-platform-spine-design]] · Roadmap: [[spine-milestone-roadmap]]

---

## File structure produced by M0

```
ai-sdlc-platform/
  .python-version                       # "3.12"
  pyproject.toml                        # uv workspace root + ruff/pytest config
  packages/shared/
    pyproject.toml
    src/ai_sdlc_shared/__init__.py
    src/ai_sdlc_shared/config.py        # Settings
    src/ai_sdlc_shared/db.py            # engine, sessionmaker, check_database()
    src/ai_sdlc_shared/models.py        # Base, Tenant, Engagement, AgentKillFlag
    tests/test_config.py
    tests/test_models.py
  services/control-api/
    pyproject.toml
    src/control_api/__init__.py
    src/control_api/app.py              # create_app()
    src/control_api/routes/__init__.py
    src/control_api/routes/health.py    # /healthz, /readyz
    tests/test_health.py
    tests/test_readyz_integration.py
    Dockerfile
  migrations/
    alembic.ini
    env.py
    versions/0001_m0_core_tables.py
  deploy/compose/docker-compose.yml
  deploy/compose/.env.example
  .github/workflows/ci.yml
```

---

## Task 1: Repo + uv workspace bootstrap

**Files:**
- Create: `ai-sdlc-platform/.python-version`
- Create: `ai-sdlc-platform/pyproject.toml`
- Create: `ai-sdlc-platform/packages/shared/pyproject.toml`
- Create: `ai-sdlc-platform/packages/shared/src/ai_sdlc_shared/__init__.py`
- Create: `ai-sdlc-platform/services/control-api/pyproject.toml`
- Create: `ai-sdlc-platform/services/control-api/src/control_api/__init__.py`

- [ ] **Step 1: Create the directory skeleton**

Run (from the repo parent dir):
```bash
mkdir -p ai-sdlc-platform/packages/shared/src/ai_sdlc_shared ai-sdlc-platform/packages/shared/tests \
  ai-sdlc-platform/services/control-api/src/control_api/routes ai-sdlc-platform/services/control-api/tests \
  ai-sdlc-platform/migrations/versions ai-sdlc-platform/deploy/compose ai-sdlc-platform/.github/workflows
cd ai-sdlc-platform
echo "3.12" > .python-version
touch packages/shared/src/ai_sdlc_shared/__init__.py services/control-api/src/control_api/__init__.py \
  services/control-api/src/control_api/routes/__init__.py
```

- [ ] **Step 2: Write the workspace root `pyproject.toml`**

```toml
# pyproject.toml
[project]
name = "ai-sdlc-platform"
version = "0.1.0"
requires-python = ">=3.12"

[tool.uv.workspace]
members = ["packages/*", "services/*"]

[tool.uv.sources]
ai-sdlc-shared = { workspace = true }

[tool.ruff]
target-version = "py312"
line-length = 100
src = ["packages/shared/src", "services/control-api/src"]

[tool.ruff.lint]
select = ["E", "F", "I", "UP", "B", "ASYNC"]

[tool.pytest.ini_options]
asyncio_mode = "auto"
addopts = "-q"
```

- [ ] **Step 3: Write `packages/shared/pyproject.toml`**

```toml
# packages/shared/pyproject.toml
[project]
name = "ai-sdlc-shared"
version = "0.1.0"
requires-python = ">=3.12"
dependencies = [
  "pydantic-settings>=2.2",
  "sqlalchemy[asyncio]>=2.0.30",
  "asyncpg>=0.29",
]

[project.optional-dependencies]
test = ["pytest>=8", "pytest-asyncio>=0.23", "testcontainers>=4.5", "psycopg[binary]>=3.1"]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["src/ai_sdlc_shared"]
```

- [ ] **Step 4: Write `services/control-api/pyproject.toml`**

```toml
# services/control-api/pyproject.toml
[project]
name = "control-api"
version = "0.1.0"
requires-python = ">=3.12"
dependencies = [
  "ai-sdlc-shared",
  "fastapi>=0.111",
  "uvicorn[standard]>=0.30",
]

[project.optional-dependencies]
test = ["pytest>=8", "pytest-asyncio>=0.23", "httpx>=0.27", "testcontainers>=4.5"]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["src/control_api"]
```

- [ ] **Step 5: Resolve the workspace and verify it locks**

Run: `uv sync --all-packages --all-extras`
Expected: creates `.venv` and `uv.lock`; exits 0 with "Resolved N packages".

- [ ] **Step 6: Commit**

```bash
git add .
git commit -m "chore: bootstrap uv workspace monorepo skeleton"
```

---

## Task 2: `shared` — Settings (config)

**Files:**
- Create: `packages/shared/src/ai_sdlc_shared/config.py`
- Test: `packages/shared/tests/test_config.py`

- [ ] **Step 1: Write the failing test**

```python
# packages/shared/tests/test_config.py
import importlib

from ai_sdlc_shared import config


def test_default_database_url_is_local():
    settings = config.Settings()
    assert settings.database_url.startswith("postgresql+asyncpg://")


def test_env_overrides_database_url(monkeypatch):
    monkeypatch.setenv("AISDLC_DATABASE_URL", "postgresql+asyncpg://u:p@db:5432/x")
    importlib.reload(config)
    assert config.Settings().database_url == "postgresql+asyncpg://u:p@db:5432/x"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest packages/shared/tests/test_config.py -v`
Expected: FAIL with `ModuleNotFoundError` / `AttributeError: module 'ai_sdlc_shared.config' has no attribute 'Settings'`.

- [ ] **Step 3: Write minimal implementation**

```python
# packages/shared/src/ai_sdlc_shared/config.py
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="AISDLC_", env_file=".env", extra="ignore")

    environment: str = "local"
    database_url: str = "postgresql+asyncpg://aisdlc:aisdlc@localhost:5432/aisdlc"


def get_settings() -> Settings:
    return Settings()
```

- [ ] **Step 4: Run test to verify it passes**

Run: `uv run pytest packages/shared/tests/test_config.py -v`
Expected: PASS (2 passed).

- [ ] **Step 5: Commit**

```bash
git add packages/shared/src/ai_sdlc_shared/config.py packages/shared/tests/test_config.py
git commit -m "feat(shared): add Settings with env override"
```

---

## Task 3: `shared` — ORM models

**Files:**
- Create: `packages/shared/src/ai_sdlc_shared/models.py`
- Test: `packages/shared/tests/test_models.py`

- [ ] **Step 1: Write the failing test** (uses in-memory SQLite to assert the schema is well-formed and defaults work)

```python
# packages/shared/tests/test_models.py
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from ai_sdlc_shared.models import AgentKillFlag, Base, Engagement, Tenant


def test_create_all_and_defaults():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as s:
        s.add(Tenant(tenant_id="t1", display_name="T1", gitea_org="t1", vault_path="tenants/t1",
                     pg_schema="t1", minio_prefix="t1/"))
        e = Engagement(tenant_id="t1", name="demo", created_by="tm@x")
        s.add(e)
        s.add(AgentKillFlag(agent_id="intake-analyst"))
        s.commit()
        assert e.engagement_id  # uuid default populated
        assert e.status == "created"
        assert s.get(AgentKillFlag, ("intake-analyst", "*")).enabled is True
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest packages/shared/tests/test_models.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'ai_sdlc_shared.models'`.

- [ ] **Step 3: Write minimal implementation**

```python
# packages/shared/src/ai_sdlc_shared/models.py
import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, String, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Tenant(Base):
    __tablename__ = "tenants"
    tenant_id: Mapped[str] = mapped_column(String, primary_key=True)
    display_name: Mapped[str] = mapped_column(String)
    gitea_org: Mapped[str] = mapped_column(String)
    vault_path: Mapped[str] = mapped_column(String)
    pg_schema: Mapped[str] = mapped_column(String)
    minio_prefix: Mapped[str] = mapped_column(String)
    kms_key_id: Mapped[str | None] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Engagement(Base):
    __tablename__ = "engagements"
    engagement_id: Mapped[str] = mapped_column(
        String, primary_key=True, default=lambda: str(uuid.uuid4())
    )
    tenant_id: Mapped[str] = mapped_column(String, index=True)
    name: Mapped[str] = mapped_column(String)
    status: Mapped[str] = mapped_column(String, default="created")
    gitea_repo_url: Mapped[str | None] = mapped_column(String, nullable=True)
    workflow_id: Mapped[str | None] = mapped_column(String, nullable=True)
    created_by: Mapped[str] = mapped_column(String)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class AgentKillFlag(Base):
    __tablename__ = "agent_kill_flags"
    agent_id: Mapped[str] = mapped_column(String, primary_key=True)
    tenant_id: Mapped[str] = mapped_column(String, primary_key=True, default="*")
    enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    updated_by: Mapped[str | None] = mapped_column(String, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
```

- [ ] **Step 4: Run test to verify it passes**

Run: `uv run pytest packages/shared/tests/test_models.py -v`
Expected: PASS (1 passed).

- [ ] **Step 5: Commit**

```bash
git add packages/shared/src/ai_sdlc_shared/models.py packages/shared/tests/test_models.py
git commit -m "feat(shared): add Tenant, Engagement, AgentKillFlag ORM models"
```

---

## Task 4: `shared` — async DB engine + health check

**Files:**
- Create: `packages/shared/src/ai_sdlc_shared/db.py`
- Test: `packages/shared/tests/test_db_integration.py`

- [ ] **Step 1: Write the failing test** (spins a real Postgres via testcontainers)

```python
# packages/shared/tests/test_db_integration.py
import pytest
from testcontainers.postgres import PostgresContainer


@pytest.mark.asyncio
async def test_check_database_true_against_real_pg(monkeypatch):
    with PostgresContainer("postgres:16-alpine", driver="asyncpg") as pg:
        monkeypatch.setenv("AISDLC_DATABASE_URL", pg.get_connection_url())
        import importlib

        from ai_sdlc_shared import config, db
        importlib.reload(config)
        importlib.reload(db)

        assert await db.check_database() is True
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest packages/shared/tests/test_db_integration.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'ai_sdlc_shared.db'` (requires Docker running).

- [ ] **Step 3: Write minimal implementation**

```python
# packages/shared/src/ai_sdlc_shared/db.py
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine

from .config import get_settings

_engine: AsyncEngine | None = None


def get_engine() -> AsyncEngine:
    global _engine
    if _engine is None:
        _engine = create_async_engine(get_settings().database_url, pool_pre_ping=True)
    return _engine


def get_sessionmaker() -> async_sessionmaker[AsyncSession]:
    return async_sessionmaker(get_engine(), expire_on_commit=False)


async def check_database() -> bool:
    async with get_engine().connect() as conn:
        await conn.execute(text("SELECT 1"))
    return True
```

- [ ] **Step 4: Run test to verify it passes**

Run: `uv run pytest packages/shared/tests/test_db_integration.py -v`
Expected: PASS (1 passed). (First run pulls the postgres image.)

- [ ] **Step 5: Commit**

```bash
git add packages/shared/src/ai_sdlc_shared/db.py packages/shared/tests/test_db_integration.py
git commit -m "feat(shared): add async engine, sessionmaker, check_database"
```

---

## Task 5: `control-api` — app factory + `/healthz`

**Files:**
- Create: `services/control-api/src/control_api/app.py`
- Create: `services/control-api/src/control_api/routes/health.py`
- Test: `services/control-api/tests/test_health.py`

- [ ] **Step 1: Write the failing test**

```python
# services/control-api/tests/test_health.py
import pytest
from httpx import ASGITransport, AsyncClient

from control_api.app import create_app


@pytest.mark.asyncio
async def test_healthz_returns_ok():
    transport = ASGITransport(app=create_app())
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/healthz")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest services/control-api/tests/test_health.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'control_api.app'`.

- [ ] **Step 3: Write minimal implementation**

```python
# services/control-api/src/control_api/routes/health.py
from fastapi import APIRouter, HTTPException

from ai_sdlc_shared.db import check_database

router = APIRouter(tags=["health"])


@router.get("/healthz")
async def healthz() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/readyz")
async def readyz() -> dict[str, str]:
    try:
        await check_database()
    except Exception as exc:  # noqa: BLE001 - readiness must report any failure as 503
        raise HTTPException(status_code=503, detail="database unavailable") from exc
    return {"status": "ready"}
```

```python
# services/control-api/src/control_api/app.py
from fastapi import FastAPI

from control_api.routes import health


def create_app() -> FastAPI:
    app = FastAPI(title="AI-SDLC Control API", version="0.1.0")
    app.include_router(health.router)
    return app


app = create_app()
```

- [ ] **Step 4: Run test to verify it passes**

Run: `uv run pytest services/control-api/tests/test_health.py -v`
Expected: PASS (1 passed).

- [ ] **Step 5: Commit**

```bash
git add services/control-api/src/control_api/app.py services/control-api/src/control_api/routes/health.py services/control-api/tests/test_health.py
git commit -m "feat(control-api): app factory and /healthz endpoint"
```

---

## Task 6: `control-api` — `/readyz` integration test (DB up and down)

**Files:**
- Test: `services/control-api/tests/test_readyz_integration.py`

(The `/readyz` route already exists from Task 5; this task proves both branches.)

- [ ] **Step 1: Write the failing test**

```python
# services/control-api/tests/test_readyz_integration.py
import importlib

import pytest
from httpx import ASGITransport, AsyncClient
from testcontainers.postgres import PostgresContainer


@pytest.mark.asyncio
async def test_readyz_ready_when_db_up(monkeypatch):
    with PostgresContainer("postgres:16-alpine", driver="asyncpg") as pg:
        monkeypatch.setenv("AISDLC_DATABASE_URL", pg.get_connection_url())
        from ai_sdlc_shared import config, db
        importlib.reload(config)
        importlib.reload(db)

        from control_api.app import create_app
        transport = ASGITransport(app=create_app())
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get("/readyz")
        assert resp.status_code == 200
        assert resp.json() == {"status": "ready"}


@pytest.mark.asyncio
async def test_readyz_503_when_db_down(monkeypatch):
    monkeypatch.setenv("AISDLC_DATABASE_URL", "postgresql+asyncpg://u:p@127.0.0.1:1/nope")
    from ai_sdlc_shared import config, db
    importlib.reload(config)
    importlib.reload(db)

    from control_api.app import create_app
    transport = ASGITransport(app=create_app())
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/readyz")
    assert resp.status_code == 503
```

- [ ] **Step 2: Run test to verify it passes** (route exists; this validates behavior)

Run: `uv run pytest services/control-api/tests/test_readyz_integration.py -v`
Expected: PASS (2 passed). If the "ready" case fails, ensure `db._engine` is reset by the `importlib.reload(db)` call.

- [ ] **Step 3: Commit**

```bash
git add services/control-api/tests/test_readyz_integration.py
git commit -m "test(control-api): cover /readyz db-up and db-down branches"
```

---

## Task 7: Alembic migration for M0 tables

**Files:**
- Create: `migrations/alembic.ini`
- Create: `migrations/env.py`
- Create: `migrations/versions/0001_m0_core_tables.py`

- [ ] **Step 1: Write `migrations/alembic.ini`**

```ini
# migrations/alembic.ini
[alembic]
script_location = %(here)s
sqlalchemy.url =
[loggers]
keys = root
[handlers]
keys = console
[formatters]
keys = generic
[logger_root]
level = WARN
handlers = console
[handler_console]
class = StreamHandler
args = (sys.stderr,)
formatter = generic
[formatter_generic]
format = %(levelname)-5.5s [%(name)s] %(message)s
```

- [ ] **Step 2: Write `migrations/env.py`** (uses a sync psycopg URL derived from settings)

```python
# migrations/env.py
from alembic import context
from sqlalchemy import engine_from_config, pool

from ai_sdlc_shared.config import get_settings
from ai_sdlc_shared.models import Base

config = context.config
sync_url = get_settings().database_url.replace("+asyncpg", "+psycopg")
config.set_main_option("sqlalchemy.url", sync_url)
target_metadata = Base.metadata


def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


run_migrations_online()
```

- [ ] **Step 3: Write `migrations/versions/0001_m0_core_tables.py`**

```python
# migrations/versions/0001_m0_core_tables.py
import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "tenants",
        sa.Column("tenant_id", sa.String(), primary_key=True),
        sa.Column("display_name", sa.String(), nullable=False),
        sa.Column("gitea_org", sa.String(), nullable=False),
        sa.Column("vault_path", sa.String(), nullable=False),
        sa.Column("pg_schema", sa.String(), nullable=False),
        sa.Column("minio_prefix", sa.String(), nullable=False),
        sa.Column("kms_key_id", sa.String(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_table(
        "engagements",
        sa.Column("engagement_id", sa.String(), primary_key=True),
        sa.Column("tenant_id", sa.String(), nullable=False, index=True),
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("status", sa.String(), nullable=False, server_default="created"),
        sa.Column("gitea_repo_url", sa.String(), nullable=True),
        sa.Column("workflow_id", sa.String(), nullable=True),
        sa.Column("created_by", sa.String(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_table(
        "agent_kill_flags",
        sa.Column("agent_id", sa.String(), primary_key=True),
        sa.Column("tenant_id", sa.String(), primary_key=True, server_default="*"),
        sa.Column("enabled", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("updated_by", sa.String(), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )


def downgrade() -> None:
    op.drop_table("agent_kill_flags")
    op.drop_table("engagements")
    op.drop_table("tenants")
```

- [ ] **Step 4: Add alembic + psycopg to shared deps and re-sync**

Edit `packages/shared/pyproject.toml`: add `"alembic>=1.13"` and `"psycopg[binary]>=3.1"` to `dependencies`.
Run: `uv sync --all-packages --all-extras`
Expected: exits 0; alembic now importable.

- [ ] **Step 5: Verify the migration applies against a throwaway Postgres**

Run:
```bash
docker run --rm -d --name m0pg -e POSTGRES_USER=aisdlc -e POSTGRES_PASSWORD=aisdlc -e POSTGRES_DB=aisdlc -p 55432:5432 postgres:16-alpine
AISDLC_DATABASE_URL="postgresql+asyncpg://aisdlc:aisdlc@localhost:55432/aisdlc" uv run alembic -c migrations/alembic.ini upgrade head
docker exec m0pg psql -U aisdlc -d aisdlc -c "\dt"
docker rm -f m0pg
```
Expected: alembic prints "Running upgrade -> 0001"; `\dt` lists `agent_kill_flags`, `engagements`, `tenants`.

- [ ] **Step 6: Commit**

```bash
git add migrations packages/shared/pyproject.toml uv.lock
git commit -m "feat(db): alembic env and initial M0 core-tables migration"
```

---

## Task 8: Control API Dockerfile

**Files:**
- Create: `services/control-api/Dockerfile`

- [ ] **Step 1: Write the Dockerfile**

```dockerfile
# services/control-api/Dockerfile
FROM python:3.12-slim AS base
COPY --from=ghcr.io/astral-sh/uv:0.11 /uv /usr/local/bin/uv
ENV UV_SYSTEM_PYTHON=1 PYTHONUNBUFFERED=1
WORKDIR /app

# Copy workspace manifests first for layer caching
COPY pyproject.toml uv.lock ./
COPY packages/shared/pyproject.toml packages/shared/pyproject.toml
COPY services/control-api/pyproject.toml services/control-api/pyproject.toml

# Copy sources and migrations
COPY packages/shared packages/shared
COPY services/control-api services/control-api
COPY migrations migrations

RUN uv sync --frozen --no-dev --package control-api

EXPOSE 8000
CMD ["sh", "-c", "uv run alembic -c migrations/alembic.ini upgrade head && uv run uvicorn control_api.app:app --host 0.0.0.0 --port 8000"]
```

- [ ] **Step 2: Build the image**

Run: `docker build -f services/control-api/Dockerfile -t ai-sdlc/control-api:dev .`
Expected: build succeeds; final message `naming to docker.io/ai-sdlc/control-api:dev`.

- [ ] **Step 3: Commit**

```bash
git add services/control-api/Dockerfile
git commit -m "build(control-api): add Dockerfile with migrate-then-serve entrypoint"
```

---

## Task 9: Docker Compose stack (Postgres + Control API)

**Files:**
- Create: `deploy/compose/docker-compose.yml`
- Create: `deploy/compose/.env.example`

- [ ] **Step 1: Write `deploy/compose/.env.example`**

```env
# deploy/compose/.env.example
POSTGRES_USER=aisdlc
POSTGRES_PASSWORD=aisdlc
POSTGRES_DB=aisdlc
AISDLC_DATABASE_URL=postgresql+asyncpg://aisdlc:aisdlc@postgres:5432/aisdlc
```

- [ ] **Step 2: Write `deploy/compose/docker-compose.yml`**

```yaml
# deploy/compose/docker-compose.yml
name: ai-sdlc-spine
services:
  postgres:
    image: postgres:16-alpine
    environment:
      POSTGRES_USER: ${POSTGRES_USER}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
      POSTGRES_DB: ${POSTGRES_DB}
    ports: ["5432:5432"]
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${POSTGRES_USER}"]
      interval: 5s
      timeout: 3s
      retries: 10

  control-api:
    build:
      context: ../..
      dockerfile: services/control-api/Dockerfile
    environment:
      AISDLC_DATABASE_URL: ${AISDLC_DATABASE_URL}
    ports: ["8000:8000"]
    depends_on:
      postgres:
        condition: service_healthy
    healthcheck:
      test: ["CMD-SHELL", "python -c \"import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://localhost:8000/readyz').status==200 else 1)\""]
      interval: 10s
      timeout: 5s
      retries: 12
```

- [ ] **Step 3: Bring the stack up and verify the thread**

Run:
```bash
cp deploy/compose/.env.example deploy/compose/.env
docker compose -f deploy/compose/docker-compose.yml --env-file deploy/compose/.env up -d --build
sleep 25
curl -fsS http://localhost:8000/healthz
curl -fsS http://localhost:8000/readyz
```
Expected: `{"status":"ok"}` then `{"status":"ready"}`.

- [ ] **Step 4: Tear down**

Run: `docker compose -f deploy/compose/docker-compose.yml down -v`
Expected: containers removed.

- [ ] **Step 5: Commit**

```bash
git add deploy/compose/docker-compose.yml deploy/compose/.env.example
git commit -m "feat(deploy): compose stack with postgres and control-api healthchecks"
```

---

## Task 10: CI pipeline (lint + tests + image build)

**Files:**
- Create: `.github/workflows/ci.yml`

- [ ] **Step 1: Write the workflow**

```yaml
# .github/workflows/ci.yml
name: ci
on:
  push: { branches: [main] }
  pull_request:
jobs:
  lint-and-test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v3
        with: { version: "0.11.x" }
      - run: uv sync --all-packages --all-extras
      - name: Lint
        run: uv run ruff check .
      - name: Format check
        run: uv run ruff format --check .
      - name: Unit + integration tests
        run: uv run pytest packages services        # testcontainers uses the runner's Docker
  build-image:
    runs-on: ubuntu-latest
    needs: lint-and-test
    steps:
      - uses: actions/checkout@v4
      - run: docker build -f services/control-api/Dockerfile -t ai-sdlc/control-api:ci .
```

- [ ] **Step 2: Run the same checks locally to confirm green**

Run:
```bash
uv run ruff check .
uv run ruff format --check .
uv run pytest packages services -v
```
Expected: ruff "All checks passed!"; pytest all passed (Docker must be running for testcontainers tests).

- [ ] **Step 3: Commit**

```bash
git add .github/workflows/ci.yml
git commit -m "ci: lint, ruff-format check, pytest, and image build"
```

- [ ] **Step 4: Push and confirm CI green**

Run: `git push -u origin main`
Expected: GitHub Actions `ci` workflow completes green (both jobs).

---

## M0 Definition of Done
- `uv run pytest packages services` → all green locally (Docker running).
- `docker compose -f deploy/compose/docker-compose.yml up` → `/healthz` and `/readyz` return 200.
- `alembic upgrade head` creates `tenants`, `engagements`, `agent_kill_flags`.
- CI green on `main` (lint + format + tests + image build).

**Next:** expand [[spine-milestone-roadmap|M1 — Auth & tenancy]] into its own full plan.
