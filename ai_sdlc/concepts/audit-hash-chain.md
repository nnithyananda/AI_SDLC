---
title: Audit Hash-Chain
type: concept
tags: [concept, governance, security]
updated: 2026-05-30
---

# Audit Hash-Chain

Tamper-evident audit log (BR-NF-602, TSD §7.10). One immutable record per agent invocation / human decision.

- **Append-only Postgres table** per tenant; each record carries `prev_hash` (chain to prior record) and `record_hash`.
- **Input/output blobs** stored in **MinIO Object Lock (Compliance Mode)**, keyed by hash — enables replay (BR-NF-603).
- **Daily Merkle root** published to a separate write-once bucket for cross-check.
- Schema fields: `audit_id, timestamp, tenant_id, engagement_id, agent_id, agent_version, prompt_hash, prompt_template_refs[], model_id, model_version, input_hash, output_hash, tool_calls[], human_reviewer_id, decision, classification_tier, cost_usd, prev_hash, record_hash`.

Built in core form in [[subproject-a-platform-spine]] (decision [[decision-log|D10]]); completed in [[subproject-c-governance-plane]]. Underpins KPI **K7** (100% traceability).
