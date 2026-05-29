---
title: "Spine — Checkpoint 3: Failure Modes, Testing & Repo Layout"
type: design
status: in-review
tags: [design, spine, testing, reliability]
updated: 2026-05-30
---

# Spine — Checkpoint 3: Failure Modes, Testing & Repo Layout

Part of [[subproject-a-platform-spine]]. Follows [[spine-checkpoint-2-contracts]].

## 1. Failure modes & handling

| Failure | Handling |
|---|---|
| Agent container crashes / non-zero exit | Temporal retries (backoff, max-attempts); then `FAILED` surfaced in UI. Failed attempt still writes an audit record (`decision=failed`). |
| Claude API error (429/5xx) | Agent retries within bounds; token-budget + cost surfaced; persistent failure → activity fails → workflow FAILED. |
| Vault key issuance down | `issue_tenant_key` retried; if unavailable, workflow pauses with visible error, no agent spawned. |
| Gitea unavailable | `provision_repo` / `commit_artifact` retried; engagement shows error state, no partial success claimed. |
| Partial artifact write | Agent commits spec.yaml only on full success (atomic commit); audit records the attempt regardless. |
| Spec rejected at gate | `spec_rejected` signal → workflow offers re-run intake or close; recorded in audit. |
| Duplicate POST | Idempotency key dedupes engagement/run creation. |
| Kill switch engaged | Agent invocation refused immediately; workflow → "blocked by kill switch" state. |
| Cross-tenant access attempt | 403 + audit record; caught by [[tenant-isolation]] probe in CI. |
| Audit chain break | Each write verifies `prev_hash`; mismatch raises an integrity alert. |
| mTLS / cert failure | Service fails readiness; traffic not routed. |

## 2. Testing strategy

- **Unit:** API handlers, RBAC resolver, [[audit-hash-chain]] logic, [[job-runner-abstraction|JobRunner]] impls (Docker/K8s mocked).
- **Component:** agent runtime with **fixture/mocked Claude responses** (deterministic) + spec.yaml schema validation.
- **Integration:** full thread (create → intake → artifact + audit → approve → query) against an **ephemeral Compose stack** (real Gitea/Vault/MinIO/Temporal/Postgres; Claude mocked, plus one tiny live smoke).
- **E2E:** nightly full thread on Compose; **Helm install smoke on kind/k3d**.
- **Isolation probe:** cross-tenant denial asserted — **CI gate** (acceptance A15).
- **Audit immutability:** mutate-attempt blocked; chain verification; **replay** test (BR-NF-603).
- **Contract:** OpenAPI schema lint; CLI↔API contract.
- **Security in CI:** secret scan (gitleaks), dependency scan; egress allow-list test.

## 3. Repo layout (monorepo, polyglot)

```
ai-sdlc-platform/
  services/
    control-api/        # FastAPI (Python 3.12)
    workflow-worker/    # Temporal worker: workflows, activities, JobRunner
    agent-runtime/      # agent base + intake-analyst; container image
    web/                # React + Vite (TypeScript)
  packages/
    cli/                # Typer CLI (Python)
    shared/             # schemas (spec.yaml, audit record), auth, tagging, models
  deploy/
    compose/            # docker-compose + seed (keycloak realm, gitea org, minio buckets, vault init)
    helm/               # umbrella chart + subcharts
    config/             # shared config contract (one source for both targets)
  tests/                # integration / e2e / isolation
  docs/                 # specs; mirrors the ai_sdlc vault
  .github/workflows/    # CI: lint → unit → component → build → integration → isolation probe → helm smoke → scans
```

- **Monorepo** (single repo, many services); **Python** backend/agent/CLI, **TypeScript** web.
- **One config contract** under `deploy/config/` consumed by both Compose and Helm (decision [[decision-log|D7]]).

## CI pipeline order
lint → unit → component → build images → integration (ephemeral Compose) → isolation probe → Helm smoke (kind) → security scans → (manual) deploy.
