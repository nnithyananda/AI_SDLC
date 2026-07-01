---
title: Build Log
type: log
tags: [log]
updated: 2026-05-30
---

# Build Log

Newest entries at the top.

## 2026-07-01 — M3 JobRunner + agent execution ✅ (branch spine/m3)
- Wrote [[spine-m3-agent-execution]]; executed directly (agents stall on downloads).
- ✅ agent-runtime (ModelClient Fake+Anthropic Haiku, intake, Gitea commit, Dockerfile); ✅ Vault client + Vault in compose; ✅ JobRunner/DockerJobRunner; ✅ run_intake wired into the workflow; ✅ compose (docker socket) + e2e smoke.
- 30 tests green; **live smoke (fake mode)**: create → provision → agent container writes spec.yaml (200) → awaiting_approval → approve → spec_approved. Real Haiku call via Vault-seeded key uses the same path. See [[m3-progress]], [[code-agent-runtime]].
- Bug fixed: worker entrypoint must register `run_intake` (first smoke stalled in running_intake).

## 2026-07-01 — M2 Engagement lifecycle + Temporal ✅ (branch spine/m2)
- Wrote [[spine-m2-engagement-temporal]]; executed (mix of subagent + direct, as background agents kept stalling on slow package downloads).
- ✅ Task 1 worker scaffold+config+compose (`dd3d9e3`); ✅ Task 2 EngagementSpineWorkflow+activities, time-skipping test (`e43a4e8`); ✅ Task 3 Gitea client (`9573503`); ✅ Task 4 engagement endpoints (`5550046`) + decouple by name (`be27f6e`); ✅ Task 5 worker image + **live e2e smoke** (`bb9fc3b`).
- 23 tests green; live smoke: created → awaiting_approval (real Gitea repo) → approve 202 → spec_approved. See [[m2-progress]], [[code-workflow-worker]].

## 2026-06-01 — M1 Auth & tenancy (branch spine/m1)
- Wrote [[spine-m1-auth]] plan; executing subagent-driven on branch `spine/m1`.
- ✅ Task 1 `shared.auth` JWT+Principal (`79d80fb`); ✅ Task 2 control-api auth deps (`8bbd7f7`); ✅ Task 3 tenant-scoped endpoint + RBAC matrix (`dd684d5`); ✅ Task 4 Keycloak realm import + live smoke (`616c2d3`).
- 17 unit/component tests green; Keycloak smoke: same-tenant 200, cross-tenant 403. See [[m1-progress]].
- Plan fix: token timestamps were hard-coded in the past → switched to `now(tz=UTC)`.

## 2026-05-31 — M0 complete ✅ (branch spine/m0)
- All 10 M0 tasks done; ✅ Task 5 `/healthz` (`a426e3e`), Task 6 `/readyz` tests (`9477d45`), Task 7 alembic (`702c38b`), Task 8 Dockerfile (`d436e5c`), Task 9 compose stack (`8854a48`), Task 10 CI (`d10ce95`).
- Final independent review: **APPROVED_WITH_NITS**. Fixed the one important issue — CI workflow relocated to repo root with `working-directory` + `--frozen` (`c6da5f6`). Deferred nits recorded in [[m0-progress]].
- M0 outcome: `docker compose up` → `/healthz`+`/readyz` 200; 7 tests green; ruff clean; image builds. Spine skeleton stands.
- Next: expand & execute [[spine-milestone-roadmap|M1 — Auth & tenancy]].

## 2026-05-30 — M0 execution (branch spine/m0)
- Began subagent-driven execution of [[spine-m0-bootstrap]]. Live tracker: [[m0-progress]]; code KB: [[code-shared-package]].
- ✅ Task 1 bootstrap (`49545df`); fixed testcontainers extra (`4411f72`).
- ✅ Task 2 Settings (`375ecad`); ✅ Task 3 ORM models (`8d51de2`); ✅ Task 4 async DB engine + check_database, real-Postgres test (`7b57f76`, `784bb1f`).
- Plan corrections logged in [[m0-progress]] (testcontainers extra, uv `--all-packages` sync).

## 2026-05-30 — planning
- Set up this Obsidian knowledge base ([[index]]) to track the platform build. Decision [[decision-log|D13]].
- Decomposed Phase 1 into 8 sub-projects A–H; chose **Platform Spine (A)** as first slice. See [[phase-1-decomposition]].
- Locked stack posture: self-hostable / on-prem, production-grade, Compose+Helm dual-target. Decisions D4–D8, D12.
- Presented & approved all three design checkpoints: [[spine-checkpoint-1-architecture]], [[spine-checkpoint-2-contracts]], [[spine-checkpoint-3-quality]].
- Consolidated into spec **[[2026-05-30-platform-spine-design]]**; self-reviewed (fixed role-name inconsistency). Approved.
- `git init` + initial commit (7b80c62): docs, vault, spec under version control.
- Wrote implementation plans: **[[spine-milestone-roadmap]]** (M0–M7) and full **[[spine-m0-bootstrap]]** (10 bite-sized TDD tasks). Self-reviewed (fixed ruff-format semicolon issue). Ready to execute M0.
