---
title: "Spine — Implementation Milestone Roadmap"
type: plan
tags: [plan, spine, roadmap]
updated: 2026-05-30
---

# Spine — Implementation Milestone Roadmap

Execution plan for [[2026-05-30-platform-spine-design]] ([[subproject-a-platform-spine]]). The spine is built as a milestone sequence; each milestone produces working, independently testable software. Each gets its own full bite-sized plan, expanded just-in-time.

## Monorepo file structure (locked)
```
ai-sdlc-platform/
  pyproject.toml              # uv workspace root (ruff, pytest config)
  services/
    control-api/              # FastAPI: engagements, approvals, audit query, kill switch
    workflow-worker/          # Temporal worker: EngagementSpineWorkflow + activities + JobRunner
    agent-runtime/            # agent base + intake-analyst; container image
    web/                      # React + Vite (TypeScript)
  packages/
    shared/                   # config, db models, schemas (spec.yaml, audit), auth, tagging
    cli/                      # Typer CLI
  deploy/
    compose/                  # docker-compose.yml + seed scripts
    helm/                     # umbrella chart + subcharts
    config/                   # one config contract for both targets
  tests/  integration/ e2e/ isolation/
  .github/workflows/ci.yml
```

## Milestones
| M | Title | Goal (independently testable outcome) | Key components |
|---|---|---|---|
| **M0** | **Bootstrap + infra up + CI green** | `docker compose up` → control-api `/healthz`+`/readyz` green against Postgres; `pytest` + lint green in CI; DB schema migrated | monorepo, shared(config+db), control-api skeleton, Postgres, Alembic, CI → **[[spine-m0-bootstrap]]** |
| **M1** | Auth & tenancy | Keycloak realm seeded; API enforces `(user,role,tenant,resource)`; cross-tenant request denied (unit + integration) | Keycloak, shared/auth, RBAC dependency, tenants table seed |
| **M2** | Engagement lifecycle + Temporal | `POST /v1/engagements` starts `EngagementSpineWorkflow`; states transition; approval signal resumes; Gitea repo provisioned | workflow-worker, Temporal, Gitea, engagement endpoints |
| **M3** | JobRunner + agent execution | Worker spawns Intake Analyst via DockerJobRunner; Vault issues tenant key; agent writes spec.yaml to Gitea | JobRunner (Docker), Vault, agent-runtime, Anthropic call |
| **M4** | Audit hash-chain + MinIO | Every step writes a hash-chained record; blobs in MinIO Object Lock; chain verify + replay tests pass | audit service, MinIO, Merkle job |
| **M5** | CLI + Web UI | **Repo restructure** (rename `ai-sdlc-platform/`→`backend/`, add `frontend/` React+Vite+TS — decisions D14–D16) + CLI & web drive the full thread: create → intake → approve → audit view. OpenAPI-generated typed client; Keycloak PKCE web client | cli, frontend |
| **M6** | Isolation probe + hardening | Cross-tenant probe is a CI gate; mTLS between services; egress allow-list test | isolation tests, mesh/certs, NetworkPolicy |
| **M7** | Helm/K8s deploy + K8sJobRunner | `helm install` on kind passes smoke; agent runs as K8s Job; E2E nightly | helm charts, K8sJobRunner, kind smoke |

## Acceptance (whole slice) — see [[2026-05-30-platform-spine-design]] §13
Compose + Helm green; CLI/web drive the thread; real Intake Analyst produces tagged spec.yaml; every step (incl. forced failure) is hash-chained + one record replayable; cross-tenant probe gates CI; all tests pass.
