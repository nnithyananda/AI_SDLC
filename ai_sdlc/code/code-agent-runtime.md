---
title: "Code Reference — agent-runtime service"
type: code-reference
tags: [code, agent-runtime, anthropic]
package: agent-runtime
updated: 2026-07-01
---

# Code Reference — `agent-runtime`

The Intake Analyst agent (`services/agent-runtime/`). Runs as a short-lived container spawned by the worker's [[code-workflow-worker|DockerJobRunner]]. Built in M3 ([[m3-progress]]).

## Module: `agent_runtime.model`
- **`ModelClient`** (Protocol): `extract_spec(brd_text) -> dict`.
- **`FakeModelClient`** — deterministic offline spec (tests + no-key/fake mode).
- **`AnthropicModelClient(api_key, model)`** — Anthropic Messages API with a forced `emit_spec` tool call; model = `Settings.model_haiku` (`claude-haiku-4-5-20251001`).
- **`get_model_client()`** — returns Fake when `AISDLC_FAKE_MODEL` set or no `ANTHROPIC_API_KEY`, else Anthropic.

## Module: `agent_runtime.intake`
- `build_spec_yaml(brd_text, client) -> str` — calls the model, validates `schemaVersion` + ≥1 story, returns YAML.

## Module: `agent_runtime.gitea`
- `commit_file(*, base_url, token, owner, repo, path, content, message)` — Gitea contents API (base64).

## Module: `agent_runtime.main`
- Container entrypoint: reads context from env (`AISDLC_TENANT_ID`, `AISDLC_REPO`, `AISDLC_BRD_TEXT`, gitea base+token, optional `ANTHROPIC_API_KEY`), builds the spec, commits `spec.yaml`. `python -m agent_runtime.main`.

## Tests
- `tests/test_model.py`, `tests/test_intake.py` — fake client, Docker-free. Live path proven by `deploy/compose/smoke-engagement.sh`.
