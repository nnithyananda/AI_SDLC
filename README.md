# AI-Orchestrated SDLC Platform

A governed, internal engineering platform in which specialized **AI agents execute the repeatable work of the software development lifecycle** while human architects, technical managers, engineers, and DevSecOps staff retain ownership of intent, governance, and exception handling.

This is **not** a horizontal coding assistant. The value sits in the opinionated layer above commodity components: an approved-patterns library, engagement-shaped scaffold templates, domain-specific agent skills, and a disciplined evaluation + governance framework — all built to be **self-hostable / on-prem** and **vendor-neutral**.

> ⚠️ **Confidentiality.** This repository contains material classified **Restricted — Opteamix Internal** (the BRD and TSD). Keep this repository **private**. Do not distribute its contents externally without approval.

---

## Status

| | |
|---|---|
| **Phase** | Phase 1 — Foundation |
| **Current slice** | Sub-project A — Platform Spine |
| **Milestone** | **M0 (Bootstrap + Infra + CI) — complete ✅** · M1–M7 planned |
| **What runs today** | `docker compose up` → Control API with `/healthz` + `/readyz`, migrated Postgres, CI pipeline. 7 tests green. |

M0 is a deliberately thin but **production-shaped** walking skeleton. The AI agents, workflow engine, audit log, knowledge layer, and tenant isolation described below are **designed and planned but not yet implemented** — they arrive in later milestones (see the roadmap).

---

## What's here

```
AI SDLC/
├── README.md                              ← you are here
├── AI_Orchestrated_SDLC_Platform_BRD.md   Business Requirements (v0.3) — Restricted
├── AI_Orchestrated_SDLC_Platform_TSD.md   Technical Specification (v0.2) — Restricted
├── AI_Orchestrated_SDLC_Platform_Training_Guide.md
├── ai-sdlc-platform/                      ← the platform code (uv-workspace monorepo)
└── ai_sdlc/                               ← Obsidian knowledge base (decisions, designs, plans, build log)
```

### The knowledge base (`ai_sdlc/`)
An Obsidian vault that tracks the build as it happens — the source of truth for *why* decisions were made:
- `decisions/decision-log.md` — every material decision (D1–D13) with rationale
- `plan/phase-1-decomposition.md` — the 8 Phase-1 sub-projects (A–H) and build order
- `specs/2026-05-30-platform-spine-design.md` — the consolidated spine design spec
- `plan/spine-milestone-roadmap.md` + `plan/spine-m0-bootstrap.md` — the milestone roadmap and M0 task plan
- `build/m0-progress.md` — live changelog · `code/` — code reference pages

### The platform (`ai-sdlc-platform/`)
A polyglot **uv-workspace monorepo**:
```
ai-sdlc-platform/
├── packages/
│   └── shared/            ai_sdlc_shared: Settings (config), ORM models, async DB engine
├── services/
│   └── control-api/       FastAPI control plane (/healthz, /readyz)
├── migrations/            Alembic (tenants, engagements, agent_kill_flags)
├── deploy/compose/        Docker Compose stack (Postgres + control-api)
└── pyproject.toml         uv workspace root (ruff + pytest config)
```
> Planned members (later milestones): `services/workflow-worker` (Temporal), `services/agent-runtime` (Claude Agent SDK), `services/web` (React), `packages/cli`, `deploy/helm`.

---

## Quickstart (run the M0 spine)

**Prerequisites:** [Docker](https://docs.docker.com/get-docker/) (daemon running), [uv](https://docs.astral.sh/uv/) ≥ 0.11, Python 3.12.

```bash
cd ai-sdlc-platform

# 1. Install the workspace (all packages + test extras)
uv sync --all-packages --all-extras

# 2. Bring up the stack (Postgres + Control API, migrate-then-serve)
cp deploy/compose/.env.example deploy/compose/.env
docker compose -f deploy/compose/docker-compose.yml --env-file deploy/compose/.env up -d --build

# 3. Verify the thread
curl http://localhost:8000/healthz     # {"status":"ok"}
curl http://localhost:8000/readyz      # {"status":"ready"}  (503 if DB unreachable)

# 4. Tear down
docker compose -f deploy/compose/docker-compose.yml down -v
```

### Develop & test
```bash
cd ai-sdlc-platform

uv run pytest packages services            # full suite (testcontainers tests need Docker)
uv run --with ruff ruff check .            # lint
uv run --with ruff ruff format --check .   # format check

# Apply migrations against a running Postgres
AISDLC_DATABASE_URL="postgresql+asyncpg://aisdlc:aisdlc@localhost:5432/aisdlc" \
  uv run alembic -c migrations/alembic.ini upgrade head
```

**CI** (`.github/workflows/ci.yml`) runs on push/PR: `uv sync --frozen` → ruff lint → ruff format check → `pytest packages services` → control-api image build. The GitHub runners provide Docker, so the testcontainers-based DB tests run there.

---

## Architecture at a glance

The full platform (per the TSD) is three shared planes plus a per-tenant layer:

- **Control plane** — Control API, Auth/RBAC (Keycloak/OIDC), workflow orchestration (Temporal).
- **Agent & knowledge plane** — Claude Agent SDK runtime, approved-patterns library + Provider Abstraction Layer, scaffold/prompt libraries, pgvector RAG, `inspect-ai` eval harness.
- **Governance plane** — immutable hash-chained audit log, per-agent kill switch, approval workflows, AI Risk Register.
- **Per-tenant layer** — isolated repo, secrets path, vector index, model key, and storage prefix per engagement.

**Design principles:** single-agent loop per task · stateless agents / stateful artifacts · per-tenant isolation by default · standards-as-data · append-only audit · procurement over reinvention · **vendor-neutral generated applications** (provider abstraction so cloud/model/DB/bus/storage are swappable).

> The platform itself is built on a **self-hostable, on-prem** stack (no cloud lock-in): Postgres, Temporal (OSS), HashiCorp Vault, Gitea, MinIO, and a Grafana/Tempo/Loki observability stack — replacing the TSD's AWS-centric defaults.

---

## Roadmap — Sub-project A (Platform Spine)

| M | Milestone | Outcome | Status |
|---|---|---|---|
| **M0** | Bootstrap + infra + CI | Compose stack green; control-api health endpoints; migrated DB; CI | **done ✅** |
| M1 | Auth & tenancy | Keycloak realm; `(user, role, tenant, resource)` enforcement; cross-tenant denial test | planned |
| M2 | Engagement lifecycle + Temporal | `EngagementSpineWorkflow`; approval-gate signal; Gitea repo provisioning | planned |
| M3 | JobRunner + agent execution | Intake Analyst runs in an isolated container; Vault-issued tenant key; writes `spec.yaml` | planned |
| M4 | Audit hash-chain + MinIO | Tamper-evident audit record per step; Object Lock blobs; replay test | planned |
| M5 | CLI + Web UI | Drive the full thread: create → intake → approve → audit view | planned |
| M6 | Isolation probe + hardening | Cross-tenant probe as CI gate; mTLS; egress allow-lists | planned |
| M7 | Helm/K8s deploy + K8sJobRunner | `helm install` smoke on kind; agent runs as a K8s Job; nightly E2E | planned |

Phase 1 then continues with sub-projects B–H (agent runtime, governance plane, knowledge plane, eval harness, the five agents, tenant provisioning, integration adapters). See `ai_sdlc/plan/phase-1-decomposition.md`.

---

## Tech stack

| Concern | Choice |
|---|---|
| Language / runtime | Python 3.12 (backend, agents, CLI); TypeScript (web, planned) |
| API | FastAPI (async, OpenAPI 3.1) |
| Data | PostgreSQL 16 · SQLAlchemy 2.0 (async/asyncpg) · Alembic (psycopg) |
| Packaging | uv workspace · hatchling · ruff · pytest + testcontainers |
| Containers / deploy | Docker + Compose (dev) · Helm/Kubernetes (deploy, planned) |
| Workflow / agents (planned) | Temporal · Claude Agent SDK · `inspect-ai` |
| On-prem services (planned) | Keycloak · HashiCorp Vault · Gitea · MinIO |

---

## Conventions
- Trunk-based: milestones are built on short-lived branches, reviewed, then merged to `main`.
- TDD: tests are written before implementation; CI must be green before merge.
- Commits carry a `Co-Authored-By` trailer when produced with AI assistance.

## License
Proprietary — © Opteamix. Internal use only.
