---
title: "Sub-project A — Platform Spine"
type: subproject
status: building
tags: [subproject, spine]
updated: 2026-05-30
---

# Sub-project A — Platform Spine

The load-bearing skeleton. A production-grade, dual-target (Compose dev + Helm/K8s deploy) spine that runs one real thread end-to-end. Everything else ([[subproject-b-agent-runtime|B]]–[[subproject-h-integration-adapters|H]]) plugs into it.

> **Build status:** M0 (bootstrap + infra + CI) complete ✅ on branch `spine/m0` — see [[m0-progress]]. Milestones M1–M7 pending in [[spine-milestone-roadmap]].

## The single thread it proves
Create tenant-scoped engagement → run minimal real Intake Analyst via a durable Temporal workflow (isolated container, tenant-scoped key, tool allow-list) → write `spec.yaml` to Gitea + immutable hash-chained audit record → pause at human approval gate → approve via API → query the audit trail. Plus a cross-tenant isolation probe proving tenant-b can't read tenant-a.

## Design checkpoints
- [[spine-checkpoint-1-architecture]] — topology, thread, decisions ✅
- [[spine-checkpoint-2-contracts]] — data model, contracts, auth *(in progress)*
- [[spine-checkpoint-3-quality]] — error handling, testing, repo layout *(pending)*

## Key decisions
D3, D5, D6, D7, D8, D9, D10, D11, D12 in [[decision-log]].

## Proves these requirements on day one
- **K7** 100% traceability, **A14**
- **BR-NF-101** tenant isolation, **A15** (via [[tenant-isolation]] probe)
- **BR-NF-602** tamper-evident audit (via [[audit-hash-chain]])
- **BR-F-1206** audit per invocation; **BR-F-202** human approval gate

## Out of scope (deferred)
Other 4 agents (F), RAG (D), eval harness (E), self-service provisioning UI (G), adapters beyond Gitea/Anthropic (H), compliance tooling.
