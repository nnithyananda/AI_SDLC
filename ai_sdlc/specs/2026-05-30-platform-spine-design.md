---
title: "Design Spec — Platform Spine (Production-Grade Walking Skeleton)"
type: spec
status: for-review
slice: "Sub-project A — Platform Spine"
tags: [spec, spine, phase-1]
created: 2026-05-30
updated: 2026-05-30
---

# Design Spec — Platform Spine (Production-Grade Walking Skeleton)

Consolidated from [[spine-checkpoint-1-architecture]], [[spine-checkpoint-2-contracts]], [[spine-checkpoint-3-quality]]. Slice [[subproject-a-platform-spine]] of [[phase-1-decomposition]]. Source requirements: [[source-documents]]. Rationale: [[decision-log]].

---

## 1. Purpose & scope

Build the **load-bearing spine** of the AI-Orchestrated SDLC Platform: a production-grade, on-prem-deployable system that runs **one real thread end-to-end** and proves every architecturally risky assumption exactly once. Sub-projects B–H extend this live spine rather than integrating big-bang.

**The single thread:** create a tenant-scoped engagement → run a minimal-but-real Intake Analyst agent through a durable Temporal workflow (isolated container, tenant-scoped key, tool allow-list) → write `spec.yaml` to Gitea + an immutable hash-chained audit record → pause at a human approval gate → approve via API → query the full audit trail. A cross-tenant isolation probe proves tenant-b cannot read tenant-a.

**In scope:** Control API, Auth/RBAC (Keycloak), Temporal workflow + worker, JobRunner (Docker + K8s), minimal real Intake Analyst, audit hash-chain + MinIO Object Lock + Merkle root, Gitea engagement repo, Vault tenant keys, two-tenant isolation + probe, mTLS, full CLI + web UI, Compose (dev) + Helm/K8s (deploy).

**Out of scope (deferred):** the other four agents and full spec.yaml schema ([[subproject-f-five-agents]]), RAG/vector ([[subproject-d-knowledge-plane]]), eval harness ([[subproject-e-eval-harness]]), self-service tenant provisioning UI + closure automation ([[subproject-g-tenant-provisioning]]), integration adapters beyond Gitea/Anthropic ([[subproject-h-integration-adapters]]), two-person-approval workflow + kill-switch drills + risk register ([[subproject-c-governance-plane]]), SOC2/EU-AI-Act tooling.

## 2. Stack & posture

Self-hostable / on-prem, production-grade, dual-target (decisions [[decision-log|D4–D8, D12]]):
Python 3.12 + FastAPI (control-api, agent-runtime, CLI), TypeScript + React/Vite (web), Temporal (OSS), PostgreSQL 16, Keycloak (OIDC), HashiCorp Vault (OSS), Gitea (SCM), MinIO (S3 + Object Lock), Redis (rate-limit/idempotency), Anthropic API (per-tenant key). No cloud-vendor lock-in.

## 3. Architecture

Nine logical services, two deployment manifests sharing one config contract under `deploy/config/`.

| Concern | Local dev (Compose) | Deploy (Helm/K8s) |
|---|---|---|
| Services | Compose services | Deployments + HPA, mTLS sidecar |
| Agent invocation | Docker API container | K8s `Job` (NetworkPolicy, scoped SA, read-only rootfs) |
| Vault | server mode, file/raft, init-unseal | raft HA, auto-unseal |
| MinIO | Object Lock bucket | Object Lock Compliance Mode + retention |
| Secrets → agent | Vault-issued tenant key | Vault Agent/CSI + workload identity (OIDC) |

**Load-bearing decisions:** (1) agent runs as a separate container/Job via the [[job-runner-abstraction|JobRunner]] interface, never in the worker process; (2) stateless agent, stateful artifacts; (3) `tenant_id` threaded through every layer (see [[tenant-isolation]]); (4) Temporal owns durability and the human gate (`await signal`, not polling).

**Production-grade deltas:** mTLS between all services; full audit immutability ([[audit-hash-chain]]); two real isolated tenants; automated cross-tenant probe as a CI gate; workload identity, no static creds in agent pods.

## 4. Data model

**Control DB (Postgres):**
```sql
engagements(engagement_id PK, tenant_id, name,
  status,   -- created|intake_running|awaiting_approval|spec_approved|failed
  gitea_repo_url, workflow_id, created_by, created_at)
tenants(tenant_id PK, display_name, gitea_org, vault_path, pg_schema,
  minio_prefix, kms_key_id, created_at)
agent_kill_flags(agent_id, tenant_id?, enabled, updated_by, updated_at)
```
**Audit chain** (append-only, per-tenant) — full schema in [[audit-hash-chain]]: `audit_id, timestamp, tenant_id, engagement_id, agent_id, agent_version, prompt_hash, prompt_template_refs[], model_id, model_version, input_hash, output_hash, tool_calls[], human_reviewer_id, decision, classification_tier, cost_usd, prev_hash, record_hash`.

**`spec.yaml` (skeleton subset; full schema deferred to F):**
```yaml
schemaVersion: "1.0"
engagement: { name, domain }
stories: [ { id, title, description, acceptanceCriteria: [..], securityTier } ]
ambiguities: [ {id, description, blocking, resolution} ]
assumptions: [ {id, description, initialedBy} ]
```

## 5. Control API (FastAPI, OpenAPI 3.1)

| Method + path | Role | Effect |
|---|---|---|
| `POST /v1/engagements` | tm | create engagement, provision Gitea repo, start `EngagementSpineWorkflow` |
| `GET /v1/engagements/{id}` | tm/principal-architect/auditor | engagement state |
| `POST /v1/engagements/{id}/intake` | tm | signal workflow → run Intake Analyst |
| `GET /v1/engagements/{id}/spec` | tm/principal-architect/auditor | fetch spec.yaml |
| `GET /v1/engagements/{id}/approvals` | tenant roles | pending gates |
| `POST /v1/engagements/{id}/spec/approve` | principal-architect | write audit + signal `spec-approved` |
| `POST /v1/agents/{agent_id}/kill` | devsecops | kill switch (BR-F-1207) |
| `GET /v1/audit?engagement_id=` | auditor | hash-chained trail |
| `GET /healthz`, `/readyz` | — | probes |

Cross-cutting: OIDC bearer auth; `(user, role, tenant, resource) → allow/deny` per request; idempotency keys on POST; per-tenant Redis rate limit.

## 6. Agent runtime contract (Intake Analyst)

- **Inputs (context bundle):** engagement_id, tenant_id, classification_tier, gitea_repo_url, source BRD ref, tool allow-list, model tier.
- **Tools (allow-listed only):** `read_brd`, `write_spec_yaml`, `flag_ambiguity`, `commit_artifact`.
- **Outputs:** `spec.yaml` committed to Gitea; one audit record.
- **Tagging (every model call + commit):** tenant_id, engagement_id, agent_id, agent_version, prompt_hash, model, model_version (BR-F-504, BR-F-1206).
- **Identity & egress:** tenant-scoped Anthropic key from Vault; egress allow-list = Anthropic + Gitea + MinIO only.
- **Model tier:** Sonnet default for Intake (BR-F-506 routing applies in F).

## 7. Workflow — `EngagementSpineWorkflow` (Temporal)

- **States:** CREATED → INTAKE_RUNNING → AWAITING_APPROVAL → SPEC_APPROVED → COMPLETED (/ FAILED).
- **Signals:** `run_intake`, `spec_approved`, `spec_rejected`.
- **Activities (idempotent, retried w/ backoff + max-attempt cap):** `provision_repo`, `issue_tenant_key`, `spawn_agent` (via JobRunner), `record_audit`.
- Human gate = durable `await spec_approved`.

## 8. Auth / RBAC (Keycloak)

- Realm `ai-sdlc`; clients: `control-api` (confidential), `web` (PKCE), `cli` (device/PKCE).
- Roles: tm, principal-architect, engineer-senior, devsecops, qe-lead, auditor, client-po, platform-engineer.
- Model: Role × Tenant × Resource. Tenant resolved from token claim **and** path; mismatch → deny.
- Privileged ops role-gated now; two-person approval deferred to C. MFA + 8h sessions for privileged roles.

## 9. Failure modes

See [[spine-checkpoint-3-quality]] §1 for the full table. Principles: every attempt (incl. failures) writes an audit record; no false success on partial writes; idempotency keys dedupe; kill switch and cross-tenant attempts produce explicit states + audit entries; audit writes verify `prev_hash`.

## 10. Testing

- **Unit:** API handlers, RBAC resolver, hash-chain, JobRunner (Docker/K8s mocked).
- **Component:** agent runtime with mocked Claude responses; spec.yaml schema validation.
- **Integration:** full thread on ephemeral Compose (real infra; Claude mocked + one live smoke).
- **E2E:** nightly Compose thread; Helm install smoke on kind/k3d.
- **Isolation probe (CI gate):** cross-tenant denial (acceptance A15).
- **Audit immutability:** mutate blocked; chain verify; replay (BR-NF-603).
- **Security in CI:** secret scan, dependency scan, egress allow-list test.

## 11. Repo layout (monorepo, polyglot)

```
ai-sdlc-platform/
  services/  control-api/  workflow-worker/  agent-runtime/  web/
  packages/  cli/  shared/        # schemas, auth, tagging
  deploy/    compose/  helm/  config/   # one config contract, two targets
  tests/     integration/ e2e/ isolation/
  docs/                            # specs; mirrors the ai_sdlc vault
  .github/workflows/               # CI pipeline
```
CI order: lint → unit → component → build images → integration (Compose) → isolation probe → Helm smoke (kind) → security scans → manual deploy.

## 12. Requirements traceability (this slice)

| Requirement | Where satisfied |
|---|---|
| BR-F-101/102/103 (intake → spec, ambiguities, assumptions) | §6 agent contract, §4 spec.yaml |
| BR-F-202 (human approval gate) | §7 workflow, §5 approve endpoint |
| BR-F-504, BR-F-1206 (per-invocation tagging, audit) | §6 tagging, §4 audit, [[audit-hash-chain]] |
| BR-F-1207 (kill switch) | §5 kill endpoint, §4 agent_kill_flags |
| BR-F-1209, BR-NF-101 (tenant isolation) | §3, [[tenant-isolation]], isolation probe |
| BR-NF-602 (tamper-evident audit) | [[audit-hash-chain]] |
| BR-NF-603 (replayability) | §10 replay test |
| K7 / A14 (100% traceability) | every step writes audit |
| A15 (isolation control test) | §10 isolation probe CI gate |

## 13. Acceptance criteria (slice "done")

1. `docker compose up` brings the full stack green; `helm install` on kind passes the smoke test.
2. CLI and web can: create engagement, trigger intake, view pending approval, approve, view audit trail.
3. A real Intake Analyst run produces a valid `spec.yaml` committed to Gitea, tagged per §6.
4. Every step (incl. a forced failure) produces a hash-chained audit record; chain verifies; one record is replayable.
5. The cross-tenant isolation probe passes in CI and fails the build if isolation is broken.
6. All tests in §10 pass in CI.
