---
title: Phase-1 Decomposition (Sub-projects A–H)
type: plan
tags: [plan, decomposition]
updated: 2026-05-30
---

# Phase-1 Decomposition

Phase-1 Foundation is 8 interlocking sub-projects. Each gets its own design → plan → build cycle. Build order is spine-first so B–H extend a live system. Decision [[decision-log|D3]].

| # | Sub-project | Core TSD/BRD anchors | Depends on | Status |
|---|---|---|---|---|
| A | [[subproject-a-platform-spine]] — Control API + Temporal + Auth + Postgres + audit + 1 agent | C1, C4, C5, §7.1–7.3 | — | **building** |
| B | [[subproject-b-agent-runtime]] — Claude Agent SDK host, K8s Jobs, tool allow-lists, tiering, tagging | C6, §7.4 | A | pending |
| C | [[subproject-c-governance-plane]] — full audit, kill switch, approval workflows, risk register | C13,C14,C16, §7.10–7.13 | A | pending |
| D | [[subproject-d-knowledge-plane]] — Patterns+PAL, Scaffolds, Prompt lib, pgvector RAG | C8–C12, §7.6–7.9 | — | pending |
| E | [[subproject-e-eval-harness]] — inspect-ai 5-layer, golden tasks, regression gate | C17,C18, §7.14 | B | pending |
| F | [[subproject-f-five-agents]] — Intake, Architect, Scaffolder, Implementer, Code Reviewer | §7.4 contracts | B,C,D,E | pending |
| G | [[subproject-g-tenant-provisioning]] — cloud/vault/repo/key per engagement, isolation | C20, §7.16, §10.3 | A | pending |
| H | [[subproject-h-integration-adapters]] — GitHub, GH Actions, Jira, Datadog, Slack, scanners | C21, §7.17 | B | pending |

## Build order
1. **A — spine** (now): de-risk architecture end-to-end.
2. **B + C** in parallel once A is green (runtime depth + governance depth).
3. **D** (mostly content/IP, buildable alongside).
4. **E** (needs B), then **F** (needs B,C,D,E).
5. **G** hardens isolation; **H** adds client tooling as engagements onboard.
