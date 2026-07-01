---
title: "Code Reference — workflow-worker service"
type: code-reference
tags: [code, workflow-worker, temporal]
package: workflow-worker
updated: 2026-07-01
---

# Code Reference — `workflow-worker`

Temporal worker service (`services/workflow-worker/`). Depends on [[code-shared-package]]. Built in M2 ([[m2-progress]]) from [[spine-m2-engagement-temporal]].

## Module: `workflow_worker.workflows`
- **`EngagementSpineWorkflow`** (`@workflow.defn`): durable lifecycle for one engagement.
  - `run(engagement_id, tenant_id, name) -> clone_url`: set `provisioning` → `provision_repo` → set `awaiting_approval` → `wait_condition(approved)` → set `spec_approved`.
  - `spec_approved` (`@workflow.signal`): flips the gate. Started/signaled by name from control-api (decoupled).
  - Activities use `RetryPolicy(maximum_attempts=5)`, 60s start-to-close.
  - The **Intake Analyst agent (M3)** slots between `provisioning` and `awaiting_approval`.

## Module: `workflow_worker.activities`
- `set_status(engagement_id, status)` — updates `engagements.status` (DB).
- `provision_repo(engagement_id, tenant_id, name)` — creates a Gitea repo, stores `gitea_repo_url`, returns clone URL.
- `run_intake(engagement_id, tenant_id, repo)` *(M3)* — fetches the tenant Anthropic key from Vault, spawns the Intake Analyst via `DockerJobRunner` (fake mode if no key). See [[code-agent-runtime]].

## Module: `workflow_worker.jobrunner` *(M3)*
- `JobSpec(image, env, network, name)` + `JobRunner` protocol.
- `DockerJobRunner(client?, network?)` — runs the agent as a sibling container via the Docker API; waits, removes, raises on nonzero exit. The seam that lifts to K8s Jobs (M7). See [[job-runner-abstraction]].

## Module: `workflow_worker.vault` *(M3)*
- `get_tenant_anthropic_key(tenant_id)` — reads `secret/tenants/{id}/anthropic` (Vault KV v2).

## Module: `workflow_worker.gitea`
- `create_repo(*, org, repo) -> clone_url` — httpx client; creates org (idempotent: 201/422) then a private auto-init repo under it. Uses `Settings.gitea_base_url` + `gitea_admin_token`.

## Module: `workflow_worker.worker`
- `main()` — connects to `Settings.temporal_target`, runs a `Worker` on task queue `engagement-spine` with the workflow + activities. Container CMD: `python -m workflow_worker.worker`.

## Tests
- `tests/test_workflow.py` — full lifecycle via Temporal **time-skipping `WorkflowEnvironment`** + mocked activities.
- `tests/test_gitea.py` — org-then-repo creation + existing-org tolerance (respx).
- Live end-to-end: `deploy/compose/smoke-engagement.sh`.
