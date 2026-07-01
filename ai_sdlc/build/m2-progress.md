---
title: "M2 Build Progress & Changelog"
type: progress
tags: [build, changelog, milestone-2]
branch: spine/m2
updated: 2026-07-01
---

# M2 Build Progress & Changelog

Tracker for [[spine-m2-engagement-temporal]] on branch `spine/m2`. Code reference: [[code-workflow-worker]], [[code-control-api]].

## Task status
| Task | Description | Status | Commits |
|---|---|---|---|
| 1 | workflow-worker member + Temporal/Gitea config + compose | ✅ done | `dd3d9e3` |
| 2 | EngagementSpineWorkflow + activities + time-skipping test | ✅ done | `e43a4e8` |
| 3 | Gitea client (create org+repo) + respx tests | ✅ done | `9573503` |
| 4 | control-api engagement endpoints (create/get/approve) | ✅ done | `5550046`, `be27f6e` (decouple) |
| 5 | workflow-worker image + end-to-end compose smoke | ✅ done | `bb9fc3b` |

> **M2 COMPLETE ✅** — 23 unit/component tests green; **live end-to-end smoke passed**:
> `created → awaiting_approval (real Gitea repo provisioned) → approve 202 → spec_approved`,
> driven through real Temporal + Gitea + Keycloak.

## What M2 delivered
- **`workflow-worker`** (new uv-workspace member): a Temporal worker hosting **`EngagementSpineWorkflow`** (CREATED → PROVISIONING → AWAITING_APPROVAL → SPEC_APPROVED → COMPLETED) with a `spec_approved` signal gate; activities `set_status` + `provision_repo`; an async **Gitea client**.
- **control-api engagement endpoints**: `POST /v1/engagements` (tm, tenant-matched) creates + starts the workflow; `GET /v1/engagements/{id}` (tenant-scoped state); `POST /{id}/spec/approve` (principal-architect) signals the workflow.
- **Compose**: Gitea + Temporal (auto-setup) + workflow-worker; `smoke-engagement.sh` proving the live thread.

## Design decisions / adaptations
- **Decoupled planes:** control-api starts/signals workflows by **string name** (`"EngagementSpineWorkflow"` / `"spec_approved"`) — it does NOT import the worker package. Cleaner and simplifies images (`be27f6e`).
- **Workflow tested** with the Temporal **time-skipping `WorkflowEnvironment`** + mocked activities (no live server needed for tests).
- **uv-workspace-in-Docker:** both Dockerfiles copy all member manifests so `uv sync --frozen --package X` resolves the workspace.
- **Gitea CLI** must run as `-u git` (image refuses `gitea admin` as root).
- **alice** gained `principal-architect` in the realm so one user can create + approve in the smoke.

## Deferred to later milestones
- The **Intake Analyst agent** slots between PROVISIONING and AWAITING_APPROVAL → [[subproject-b-agent-runtime]] / M3 ([[spine-milestone-roadmap]]).
- Audit hash-chain on each step → M4. Tenant provisioning automation (smoke seeds tenant-a) → [[subproject-g-tenant-provisioning]].
- Gitea admin-token bootstrap is manual in the smoke; production uses provisioned per-tenant creds.
