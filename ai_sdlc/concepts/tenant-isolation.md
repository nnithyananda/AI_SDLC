---
title: Tenant Isolation
type: concept
tags: [concept, security, multi-tenant]
updated: 2026-05-30
---

# Tenant Isolation

No cross-tenant access via models, vector stores, logs, repos, or keys (BR-NF-101, BR-F-1209, TSD §10.3). `tenant_id` is threaded through every layer: OIDC token claim → Control API → Temporal workflow → agent container identity → audit record → Gitea namespace → MinIO prefix + per-tenant KMS key → Postgres schema.

Per-tenant isolated resources:
| Resource | Mechanism |
|---|---|
| SCM repo | Gitea namespace / org per tenant |
| Secrets | Vault path/namespace per tenant |
| Anthropic key | separate key per tenant |
| Audit + artifacts | MinIO prefix + per-tenant CMK |
| Metadata/vector | Postgres schema per tenant |
| Network | egress allow-list per agent Job |

**Cross-tenant isolation probe** (decision [[decision-log|D12]]): automated test asserting tenant-a's token/key/connection cannot reach tenant-b's resources. Runs in CI (fails the build on violation) and as a deployable job. Satisfies acceptance **A15**. Spine ([[subproject-a-platform-spine]]) proves it for 2 tenants; [[subproject-g-tenant-provisioning]] automates provisioning + closure.
