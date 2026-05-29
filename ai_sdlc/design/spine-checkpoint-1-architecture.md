---
title: "Spine — Checkpoint 1: Architecture, Topology & Data Flow"
type: design
status: approved
tags: [design, spine, architecture]
updated: 2026-05-30
---

# Spine — Checkpoint 1: Architecture, Topology & Data Flow

Part of [[subproject-a-platform-spine]]. **Approved.** Decisions [[decision-log|D5–D12]].

## What this slice is
A production-shaped, dual-target, on-prem-deployable spine running one real thread end-to-end: create a tenant-scoped engagement → run a minimal real Intake Analyst through a durable workflow → write `spec.yaml` (Gitea commit) + immutable hash-chained audit record → pause at a human approval gate → approve → read the audit trail back. Driven by a real CLI and web UI.

## Topology — dual-target

Nine logical services, two deployment manifests sharing one config contract:

| | Local dev (Compose) | Deploy (Helm/K8s) |
|---|---|---|
| Services (API, web, Temporal, worker, Keycloak, Vault, Gitea, MinIO, Postgres) | Compose services | Deployments + HPA, mTLS via mesh/sidecar |
| Agent invocation | spawned via Docker API | spawned as K8s `Job` (NetworkPolicy, scoped SA, read-only rootfs) |
| Vault | server mode, file/raft, init-unseal | raft HA, auto-unseal |
| MinIO | Object Lock bucket | Object Lock Compliance Mode + retention |
| Secrets→agent | Vault-issued tenant key | Vault Agent/CSI + K8s workload identity (OIDC) |

## Load-bearing decisions
1. **Agent runs as a separate container/Job, not in the worker process** — the seam that lifts to K8s in [[subproject-b-agent-runtime]] unchanged. See [[job-runner-abstraction]].
2. **Stateless agent, stateful artifacts** (BRD principles 1–2).
3. **`tenant_id` threaded through every layer** — token → API → workflow → agent → audit → Gitea ns. See [[tenant-isolation]].
4. **Temporal owns durability + the human gate** (`await signal`, not polling).

## Production-grade deltas
1. **mTLS** between all services (TSD §11.1).
2. **Full audit immutability** — hash-chain + MinIO Object Lock Compliance + daily Merkle root. See [[audit-hash-chain]].
3. **Two real tenants** (`tenant-a`, `tenant-b`), each fully isolated.
4. **Automated cross-tenant isolation probe** in CI + as a job (BR-NF-101, acceptance A15).
5. **Workload identity, no static creds** in agent pods.

## End-to-end thread
```
1. POST /v1/engagements {name, tenant}              [tm]
2. API → provision Gitea repo, create engagement row, start EngagementSpineWorkflow → engagement_id
3. POST /v1/engagements/{id}/intake                  → signal workflow
4. Workflow: Vault issues tenant key → JobRunner spawns Intake Analyst (scoped identity, egress allow-list)
5. Agent: read sample BRD → real Claude call → emit spec.yaml → commit to Gitea → hash-chained audit record (blobs → MinIO Object-Lock)
6. Workflow → AWAITING_APPROVAL, await "spec-approved"
7. Approver (web): POST .../spec/approve [principal-architect] → API writes audit + signals workflow
8. Workflow completes; engagement.status = spec-approved
9. GET /v1/audit?engagement_id=...                   [auditor] → full chain
   + cross-tenant probe proves tenant-b cannot read it
```
Demonstrates **K7**, **BR-NF-101/602**, **A14/A15** on the skeleton.

## Out of this slice
Other 4 agents (F), RAG (D), eval harness (E), self-service provisioning UI (G), adapters beyond Gitea/Anthropic (H), compliance tooling.
