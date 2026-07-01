---
title: AI-Orchestrated SDLC Platform — Build Knowledge Base
type: moc
tags: [home, moc]
updated: 2026-05-30
---

# AI-Orchestrated SDLC Platform — Build Knowledge Base

The persistent knowledge base for **building** Opteamix's AI-Orchestrated SDLC Platform.
This vault tracks decisions, designs, and progress as we build the platform in slices.

## Start here
- [[decision-log]] — every choice made, with rationale (source of truth for "why")
- [[phase-1-decomposition]] — the 8 buildable sub-projects (A–H) and build order
- [[log]] — chronological build log

## Current focus
> **Slice 1 of Phase 1: the Platform Spine (production-grade walking skeleton).**
> **M0 ✅ · M1 (Auth) ✅ · M2 (Engagement+Temporal) ✅ · M3 (Agent execution) ✅** — see [[m0-progress]], [[m1-progress]], [[m2-progress]], [[m3-progress]]. Next: **M4 (Audit hash-chain + MinIO)**.
> See [[subproject-a-platform-spine]].

### Spine design
- 📋 **[[2026-05-30-platform-spine-design]]** — consolidated spec ✅ approved
- [[spine-checkpoint-1-architecture]] ✅ · [[spine-checkpoint-2-contracts]] ✅ · [[spine-checkpoint-3-quality]] ✅

### Spine build plan
- 🗺️ **[[spine-milestone-roadmap]]** — M0–M7 milestones
- 🔨 **[[spine-m0-bootstrap]]** — M0 full task plan ✅ executed

### Build progress & code knowledge base
- 📈 **[[m0-progress]]** · **[[m1-progress]]** · **[[m2-progress]]** · **[[m3-progress]]** — milestone changelogs
- 🔨 **[[spine-m1-auth]]** · **[[spine-m2-engagement-temporal]]** · **[[spine-m3-agent-execution]]** — milestone plans
- 💻 **[[code-shared-package]]** — `ai_sdlc_shared` (config, models, db, auth)
- 💻 **[[code-control-api]]** — control-api (health, auth, tenants, engagements)
- 💻 **[[code-workflow-worker]]** — Temporal worker (workflow, activities, Gitea, **JobRunner, Vault**)
- 💻 **[[code-agent-runtime]]** — Intake Analyst agent (model, intake, Gitea commit)

## Sub-projects (Phase 1)
- [[subproject-a-platform-spine]] ← building now
- [[subproject-b-agent-runtime]]
- [[subproject-c-governance-plane]]
- [[subproject-d-knowledge-plane]]
- [[subproject-e-eval-harness]]
- [[subproject-f-five-agents]]
- [[subproject-g-tenant-provisioning]]
- [[subproject-h-integration-adapters]]

## Key concepts
- [[job-runner-abstraction]]
- [[audit-hash-chain]]
- [[tenant-isolation]]
- [[provider-abstraction-layer]]

## Reference
- [[source-documents]] — BRD, TSD, Training Guide, strategy docs
