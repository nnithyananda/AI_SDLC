---
title: "M3 Build Progress & Changelog"
type: progress
tags: [build, changelog, milestone-3]
branch: spine/m3
updated: 2026-07-01
---

# M3 Build Progress & Changelog

Tracker for [[spine-m3-agent-execution]] on branch `spine/m3`. Code: [[code-agent-runtime]], [[code-workflow-worker]].

## Task status
| Task | Description | Status | Commits |
|---|---|---|---|
| 1 | agent-runtime member + ModelClient (Fake+Anthropic Haiku) + intake core | ✅ done | (task 1) |
| 2 | agent Gitea commit + entrypoint + Dockerfile | ✅ done | (task 2) |
| 3 | Vault client + Vault in compose | ✅ done | (task 3) |
| 4 | JobRunner + DockerJobRunner | ✅ done | (task 4) |
| 5 | run_intake activity + workflow wiring | ✅ done | (task 5) |
| 6 | compose wiring (docker socket, vault, agent) + e2e smoke | ✅ done | (task 6) |

> **M3 COMPLETE ✅** — 30 unit/component tests green; **live e2e smoke passed (fake mode)**:
> create → provision → `running_intake` → **agent container writes spec.yaml (HTTP 200)** → awaiting_approval → approve 202 → spec_approved. Real Claude (Haiku) call runs the same path when `ANTHROPIC_API_KEY` is seeded into Vault.

## What M3 delivered
- **`agent-runtime`** (new member): Intake Analyst. `ModelClient` interface with **`FakeModelClient`** (deterministic, offline) + **`AnthropicModelClient`** (Haiku tool-call spec extraction); selected by `AISDLC_FAKE_MODEL`/key presence. Commits `spec.yaml` to Gitea. Runs as a short-lived container.
- **Vault client** (worker): `get_tenant_anthropic_key` reads `secret/tenants/{id}/anthropic` (KV v2). Vault (dev) in compose.
- **`JobRunner` / `DockerJobRunner`**: spawns the agent as a sibling container via the Docker socket (env/network/name, wait, raise-on-nonzero). The seam that lifts to K8s Jobs (M7).
- **`run_intake` activity** wired into `EngagementSpineWorkflow` between `provision_repo` and the approval gate: Vault key → JobRunner → agent.

## Design decisions / adaptations
- **Fake-mode agent** (`AISDLC_FAKE_MODEL` / no key) makes the whole thread — incl. the Compose smoke and CI — green **without any Anthropic key**; the real key only enters at live-smoke time via Vault.
- **worker.py must register `run_intake`** — the first smoke stalled in `running_intake` because the entrypoint's activity list was stale (fixed).
- **uv-workspace 4th member**: all Dockerfiles copy every member manifest for `--frozen` resolution.
- **DockerJobRunner** uses the host Docker socket mounted into the worker; spawned agent joins `ai-sdlc-spine_default` to reach `gitea`.

## Deferred to later milestones
- **Audit hash-chain** on each step (incl. the agent invocation) → M4 ([[audit-hash-chain]]).
- Per-invocation tagging (agent_id/prompt_hash/model) into the audit record → M4.
- K8sJobRunner (Jobs, NetworkPolicy, workload identity) → M7.
- Prompt caching + model tiering polish; the Agent SDK tool-use loop (M3 uses a single Messages tool-call).
