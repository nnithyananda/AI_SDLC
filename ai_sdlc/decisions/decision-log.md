---
title: Decision Log
type: decision-log
tags: [decisions, adr]
updated: 2026-05-30
---

# Decision Log

Every material decision made while planning the build, newest context at the bottom of each section. This is the source of truth for **why** things are the way they are. Links to affected pages in each row.

## D — Scope & sequencing

| # | Decision | Rationale | Affects |
|---|---|---|---|
| D1 | Build the platform in **slices**, not all at once | BRD/TSD describe an 18-month, 3-phase, multi-subsystem program; one mega-spec would be too shallow to build from | [[phase-1-decomposition]] |
| D2 | First target = **real Phase-1 Foundation** (not hackathon demo) | User chose production-grade foundation over a throwaway demo | all sub-projects |
| D3 | First slice = **Platform Spine** (sub-project A) as a walking skeleton | Proves load-bearing architecture once; B–H plug into a live spine instead of big-bang integration | [[subproject-a-platform-spine]] |

## D — Stack & posture

| # | Decision | Rationale | Affects |
|---|---|---|---|
| D4 | **Self-hostable / on-prem** stack | User directive. Also makes the platform eat its own vendor-neutrality dog food | all |
| D5 | Components: **Postgres, Temporal (OSS), HashiCorp Vault, Gitea, MinIO**, self-hosted Grafana/Tempo/Loki — no AWS lock-in | On-prem posture; replaces TSD's AWS-centric defaults (S3→MinIO, Datadog→Grafana, GitHub→Gitea) | [[spine-checkpoint-1-architecture]] |
| D6 | **Production-grade**, not minimal/dev-mode | User directive — no stubbed edges | [[subproject-a-platform-spine]] |
| D7 | Substrate = **Docker Compose for local dev + Helm/Kubernetes for deploy** | Best dev experience + real prod parity; two targets sharing one config contract | [[job-runner-abstraction]] |
| D8 | Agent OIDC: **Keycloak**; engagement SCM: **Gitea** | Self-hostable OIDC + on-prem GitHub-compatible SCM | [[spine-checkpoint-1-architecture]] |

## D — Spine slice shape

| # | Decision | Rationale | Affects |
|---|---|---|---|
| D9 | Skeleton agent = **minimal-but-real Intake Analyst** (real small Claude call) | Proves Claude Agent SDK + tagging + artifact-write on the agent we deepen next | [[subproject-f-five-agents]] |
| D10 | Audit = **Postgres append-only + hash-chain + MinIO Object Lock (Compliance Mode) + daily Merkle root** | Full tamper-evidence now (BR-NF-602) | [[audit-hash-chain]] |
| D11 | Drivers = **full-fledged CLI + web UI** | User wants it demoable and real, not a throwaway driver | [[spine-checkpoint-2-contracts]] |
| D12 | Prod scope for spine = **hardened spine + 2-tenant isolation proof + cross-tenant probe + mTLS** | = Approach 3 fully hardened; same single thread, hardened substance | [[tenant-isolation]] |
| D13 | Track the build in an **Obsidian knowledge base** (this vault) | User directive — persistent decision/design tracking | this vault |

## D — Frontend & repo structure

| # | Decision | Rationale | Affects |
|---|---|---|---|
| D14 | **Single git repo, split into sibling project dirs** — rename `ai-sdlc-platform/` → `backend/` and add `frontend/` (React + Vite + TypeScript SPA). NOT two separate repos | Atomic contract changes (endpoint + generated client + UI in one commit) while the API is still moving; one CI + one vault. Frontend keeps its own node toolchain; OpenAPI is the clean seam | M5, [[spine-milestone-roadmap]] |
| D15 | **Execute the rename + frontend scaffold at M5** (not now) | UI isn't due until M5; renaming mid-milestone gains nothing. Keep momentum on M3/M4 first | M5 |
| D16 | Frontend contract + auth: **OpenAPI-generated typed client** (openapi-typescript/orval) + **Keycloak PKCE `web` client** (oidc-client-ts / keycloak-js) → same `get_principal`/`require` guards | Type-safe, drift-proof client; reuse the M1 auth model | M5, [[code-control-api]] |

## Open questions / TBD
- Embedding model for RAG (deferred to [[subproject-d-knowledge-plane]])
- Secondary model provider for failover (Phase 2)
- Whether to install Obsidian app + configure MCP, or stay filesystem-only (currently filesystem-only)
