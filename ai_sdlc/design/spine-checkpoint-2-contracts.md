---
title: "Spine — Checkpoint 2: Data Model, Contracts & Auth"
type: design
status: in-review
tags: [design, spine, contracts, auth]
updated: 2026-05-30
---

# Spine — Checkpoint 2: Data Model, Contracts & Auth

Part of [[subproject-a-platform-spine]]. Follows [[spine-checkpoint-1-architecture]].

## 1. Data model

### Control DB (Postgres, shared schema, row-filtered by `tenant_id`)
```sql
engagements(
  engagement_id UUID PK, tenant_id TEXT, name TEXT,
  status TEXT,            -- created|intake_running|awaiting_approval|spec_approved|failed
  gitea_repo_url TEXT, workflow_id TEXT,
  created_by TEXT, created_at TIMESTAMPTZ
)
tenants(tenant_id PK, display_name, gitea_org, vault_path, pg_schema, minio_prefix, kms_key_id, created_at)
agent_kill_flags(agent_id, tenant_id NULL, enabled BOOL, updated_by, updated_at)
```
Audit chain table: see [[audit-hash-chain]] (append-only, per-tenant).

### `spec.yaml` (skeleton subset — full schema is [[subproject-f-five-agents]])
```yaml
schemaVersion: "1.0"
engagement: { name, domain }
stories: [ { id, title, description, acceptanceCriteria: [..], securityTier } ]
ambiguities: [ { id, description, blocking, resolution } ]
assumptions: [ { id, description, initialedBy } ]
```

## 2. Control API contract (spine subset; FastAPI, OpenAPI 3.1)
| Method + path | Role | Effect |
|---|---|---|
| `POST /v1/engagements` | tm | create engagement, provision Gitea repo, start `EngagementSpineWorkflow` |
| `GET /v1/engagements/{id}` | tm, architect, auditor | engagement state |
| `POST /v1/engagements/{id}/intake` | tm | signal workflow to run Intake Analyst |
| `GET /v1/engagements/{id}/spec` | tm, architect, auditor | fetch parsed spec.yaml |
| `GET /v1/engagements/{id}/approvals` | any tenant role | pending approval gates |
| `POST /v1/engagements/{id}/spec/approve` | principal-architect | write audit + signal `spec-approved` |
| `POST /v1/agents/{agent_id}/kill` | devsecops | toggle kill switch (BR-F-1207) |
| `GET /v1/audit?engagement_id=` | auditor | hash-chained trail |
| `GET /healthz`, `/readyz` | — | probes |

Cross-cutting: OIDC bearer auth; per-request `(user, role, tenant, resource) → allow/deny`; idempotency keys on POST; per-tenant Redis rate limit.

## 3. Agent runtime contract (Intake Analyst, spine)
- **Inputs (context bundle):** engagement_id, tenant_id, classification_tier, gitea_repo_url, source BRD ref, tool allow-list, model tier.
- **Tools allow-listed:** `read_brd`, `write_spec_yaml`, `flag_ambiguity`, `commit_artifact`. No other egress.
- **Outputs:** `spec.yaml` committed to Gitea; one [[audit-hash-chain|audit record]].
- **Tagging (every model call + commit):** `tenant_id, engagement_id, agent_id, agent_version, prompt_hash, model, model_version` (BR-F-504, BR-F-1206).
- **Identity:** tenant-scoped Anthropic key from Vault; workload identity; egress allow-list = Anthropic + Gitea + MinIO only.

## 4. Temporal workflow — `EngagementSpineWorkflow`
- **States:** CREATED → INTAKE_RUNNING → AWAITING_APPROVAL → SPEC_APPROVED → COMPLETED (or FAILED).
- **Signals:** `run_intake`, `spec_approved`, `spec_rejected`.
- **Activities (idempotent, retried w/ backoff):** `provision_repo`, `issue_tenant_key`, `spawn_agent` (via [[job-runner-abstraction|JobRunner]]), `record_audit`.
- Human gate = `await spec_approved` signal (durable; survives restarts).

## 5. Auth / RBAC (Keycloak)
- **Realm** `ai-sdlc`; clients: `control-api` (confidential), `web` (PKCE), `cli` (device/PKCE).
- **Roles:** tm, principal-architect, engineer-senior, devsecops, qe-lead, auditor, client-po, platform-engineer.
- **Model:** Role × Tenant × Resource. Tenant resolved from token claim AND path; mismatch → deny (enforces [[tenant-isolation]]).
- **Privileged ops** (kill switch) role-gated now; two-person approval workflow deferred to [[subproject-c-governance-plane]].
- MFA + 8h sessions for devsecops/principal-architect/platform-engineer (TSD §7.2).
