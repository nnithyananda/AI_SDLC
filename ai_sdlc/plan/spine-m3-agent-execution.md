---
title: "Spine M3 — JobRunner + Intake Analyst Agent Execution (Implementation Plan)"
type: plan
tags: [plan, spine, milestone-3]
branch: spine/m3
updated: 2026-07-01
---

# Spine M3 — JobRunner + Agent Execution Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:subagent-driven-development. Steps use checkbox (`- [ ]`).

**Goal:** The `EngagementSpineWorkflow` runs a real **Intake Analyst** agent in an isolated container (spawned via `DockerJobRunner`, with a tenant-scoped Anthropic key issued from **Vault**) that makes a real Claude (Haiku) call and commits a `spec.yaml` to the engagement's Gitea repo — slotting between `provision_repo` and the approval gate.

**Architecture:** New `agent-runtime` member: an Intake Analyst whose model call sits behind a `ModelClient` interface (`AnthropicModelClient` real + `FakeModelClient`, selected by `AISDLC_FAKE_MODEL`). The worker gains a `JobRunner` abstraction (`DockerJobRunner` spawns the agent image via the mounted Docker socket) and a Vault client. A `run_intake` activity fetches the tenant key from Vault and runs the agent. Everything is testable without a key (fake mode); the live smoke supplies a real key via Vault.

**Tech Stack:** `anthropic` SDK (Haiku `claude-haiku-4-5-20251001`), `docker` (docker-py), `hvac` or httpx for Vault, httpx for Gitea contents API.

> Branch `spine/m3`. Repo root `d:/AI SDLC`; code in `ai-sdlc-platform/`. Commit trailer required.
> Builds on M2. Roadmap: [[spine-milestone-roadmap]]. Status: [[m3-progress]].

---

## Workflow change
```
CREATED → PROVISIONING → provision_repo → RUN_INTAKE (spawn agent → spec.yaml) → AWAITING_APPROVAL → (spec_approved) → SPEC_APPROVED
```

## Files
```
packages/shared/src/ai_sdlc_shared/config.py    (modify: vault_addr, vault_token, agent_image, model_haiku)
services/agent-runtime/                          (NEW member)
  pyproject.toml
  src/agent_runtime/{__init__,model,intake,gitea,main}.py
  tests/{test_intake.py, test_model.py}
  Dockerfile
services/workflow-worker/src/workflow_worker/
  vault.py            (create: get_tenant_anthropic_key)
  jobrunner.py        (create: JobRunner protocol + DockerJobRunner)
  activities.py       (modify: add run_intake)
  workflows.py        (modify: call run_intake after provision)
  tests/{test_vault.py, test_jobrunner.py}       (create)
deploy/compose/
  docker-compose.yml  (modify: add vault; mount docker socket into worker; agent image built)
  .env.example        (modify: vault + anthropic vars)
  smoke-engagement.sh (modify: seed anthropic key into vault; assert spec.yaml committed)
```

---

## Task 1: agent-runtime — ModelClient + IntakeAnalyst core

**Files:** create `services/agent-runtime/pyproject.toml`, `src/agent_runtime/__init__.py`, `model.py`, `intake.py`; tests `test_model.py`, `test_intake.py`. Add member to root `[tool.uv.sources]`.

- [ ] **Step 1: pyproject** (`services/agent-runtime/pyproject.toml`):
```toml
[project]
name = "agent-runtime"
version = "0.1.0"
requires-python = ">=3.12"
dependencies = ["ai-sdlc-shared", "anthropic>=0.40", "httpx>=0.27", "pyyaml>=6"]

[project.optional-dependencies]
test = ["pytest>=8", "pytest-asyncio>=0.23", "respx>=0.21"]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["src/agent_runtime"]
```
Add `agent-runtime = { workspace = true }` to root `[tool.uv.sources]`. `uv sync --all-packages --all-extras`.

- [ ] **Step 2: model.py** — provider interface + fake + anthropic:
```python
from typing import Protocol


class ModelClient(Protocol):
    def extract_spec(self, brd_text: str) -> dict: ...


class FakeModelClient:
    def extract_spec(self, brd_text: str) -> dict:
        return {
            "schemaVersion": "1.0",
            "engagement": {"name": "demo", "domain": "sample"},
            "stories": [
                {"id": "S1", "title": "sample story",
                 "description": brd_text[:120], "acceptanceCriteria": ["works"],
                 "securityTier": "T2"}
            ],
            "ambiguities": [],
            "assumptions": [],
        }


class AnthropicModelClient:
    def __init__(self, api_key: str, model: str) -> None:
        import anthropic

        self._client = anthropic.Anthropic(api_key=api_key)
        self._model = model

    def extract_spec(self, brd_text: str) -> dict:
        import json

        tool = {
            "name": "emit_spec",
            "description": "Emit a spec.yaml object from the BRD.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "engagement": {"type": "object"},
                    "stories": {"type": "array"},
                    "ambiguities": {"type": "array"},
                    "assumptions": {"type": "array"},
                },
                "required": ["engagement", "stories"],
            },
        }
        msg = self._client.messages.create(
            model=self._model,
            max_tokens=1024,
            tools=[tool],
            tool_choice={"type": "tool", "name": "emit_spec"},
            messages=[{"role": "user", "content": f"Extract a spec from this BRD:\n{brd_text}"}],
        )
        block = next(b for b in msg.content if b.type == "tool_use")
        data = block.input if isinstance(block.input, dict) else json.loads(block.input)
        return {"schemaVersion": "1.0", **data,
                "ambiguities": data.get("ambiguities", []),
                "assumptions": data.get("assumptions", [])}


def get_model_client() -> ModelClient:
    import os

    if os.getenv("AISDLC_FAKE_MODEL") or not os.getenv("ANTHROPIC_API_KEY"):
        return FakeModelClient()
    from ai_sdlc_shared.config import get_settings

    return AnthropicModelClient(os.environ["ANTHROPIC_API_KEY"], get_settings().model_haiku)
```

- [ ] **Step 3: intake.py** — produce a validated spec.yaml string:
```python
import yaml

from agent_runtime.model import ModelClient


def build_spec_yaml(brd_text: str, client: ModelClient) -> str:
    spec = client.extract_spec(brd_text)
    assert spec.get("schemaVersion"), "spec must have schemaVersion"
    assert spec.get("stories"), "spec must have at least one story"
    return yaml.safe_dump(spec, sort_keys=False)
```

- [ ] **Step 4: tests** (`test_intake.py`, `test_model.py`) using `FakeModelClient` — assert `build_spec_yaml` yields YAML with `schemaVersion: '1.0'` and a story; `get_model_client()` returns Fake when `AISDLC_FAKE_MODEL=1`. Run → pass. Lint + commit.

---

## Task 2: agent-runtime — Gitea commit + entrypoint + Dockerfile

**Files:** create `src/agent_runtime/gitea.py`, `src/agent_runtime/main.py`, `Dockerfile`.

- [ ] **Step 1: gitea.py** — commit a file via the contents API:
```python
import base64

import httpx


def commit_file(*, base_url: str, token: str, owner: str, repo: str, path: str,
                content: str, message: str) -> None:
    headers = {"Authorization": f"token {token}"}
    body = {"content": base64.b64encode(content.encode()).decode(), "message": message}
    with httpx.Client(base_url=base_url, headers=headers, timeout=30) as c:
        r = c.post(f"/api/v1/repos/{owner}/{repo}/contents/{path}", json=body)
        r.raise_for_status()
```

- [ ] **Step 2: main.py** — entrypoint reading context from env:
```python
import os

from agent_runtime.gitea import commit_file
from agent_runtime.intake import build_spec_yaml
from agent_runtime.model import get_model_client


def main() -> int:
    tenant = os.environ["AISDLC_TENANT_ID"]
    repo = os.environ["AISDLC_REPO"]           # e.g. engagement-xxxxxxxx
    brd = os.environ.get("AISDLC_BRD_TEXT", "Build a simple todo API.")
    gitea_base = os.environ["AISDLC_GITEA_BASE_URL"]
    gitea_token = os.environ["AISDLC_GITEA_ADMIN_TOKEN"]

    spec_yaml = build_spec_yaml(brd, get_model_client())
    commit_file(base_url=gitea_base, token=gitea_token, owner=tenant, repo=repo,
                path="spec.yaml", content=spec_yaml, message="intake: add spec.yaml")
    print(f"intake complete: {tenant}/{repo}/spec.yaml")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

- [ ] **Step 3: Dockerfile** (mirror worker's; `--package agent-runtime`; copy all member manifests; CMD `uv run python -m agent_runtime.main`). Build image `ai-sdlc/agent-runtime:dev`. Smoke-run in fake mode against a throwaway is optional here (covered in Task 4/6).
- [ ] **Step 4: Commit.**

---

## Task 3: Vault client + Vault in compose

**Files:** create `services/workflow-worker/src/workflow_worker/vault.py`, `tests/test_vault.py`; modify `config.py`, compose, `.env.example`.

- [ ] **Step 1: config** — add `vault_addr: str = "http://localhost:8200"`, `vault_token: str = ""`, `agent_image: str = "ai-sdlc/agent-runtime:dev"`, `model_haiku: str = "claude-haiku-4-5-20251001"` to `Settings`.
- [ ] **Step 2: test (respx)** → `test_vault.py`: mock `GET {addr}/v1/secret/data/tenants/{tenant}/anthropic` returning `{"data":{"data":{"api_key":"sk-x"}}}`; assert `get_tenant_anthropic_key("tenant-a") == "sk-x"`.
- [ ] **Step 3: vault.py** (KV v2 read):
```python
import httpx

from ai_sdlc_shared.config import get_settings


def get_tenant_anthropic_key(tenant_id: str) -> str:
    s = get_settings()
    headers = {"X-Vault-Token": s.vault_token}
    url = f"{s.vault_addr}/v1/secret/data/tenants/{tenant_id}/anthropic"
    with httpx.Client(headers=headers, timeout=15) as c:
        r = c.get(url)
        r.raise_for_status()
        return r.json()["data"]["data"]["api_key"]
```
- [ ] **Step 4: compose** — add `vault` (image `hashicorp/vault:1.17`, dev mode, `VAULT_DEV_ROOT_TOKEN_ID=${VAULT_TOKEN}`, cap IPC_LOCK, port 8200). Add `AISDLC_VAULT_ADDR`, `VAULT_TOKEN` to `.env.example`. Run → pass. Commit.

---

## Task 4: JobRunner + DockerJobRunner

**Files:** create `services/workflow-worker/src/workflow_worker/jobrunner.py`, `tests/test_jobrunner.py`. Add `docker>=7` to worker deps.

- [ ] **Step 1: test (mocked docker client)** → assert `DockerJobRunner.run(spec)` calls `containers.run` with the image, env, network, `remove=True`, and returns exit 0 on success; raises on nonzero. Use a fake docker client object injected via constructor.
- [ ] **Step 2: jobrunner.py:**
```python
from dataclasses import dataclass, field
from typing import Any, Protocol


@dataclass
class JobSpec:
    image: str
    env: dict[str, str] = field(default_factory=dict)
    network: str | None = None
    name: str | None = None


class JobRunner(Protocol):
    def run(self, spec: JobSpec) -> int: ...


class DockerJobRunner:
    def __init__(self, client: Any = None, network: str | None = None) -> None:
        if client is None:
            import docker

            client = docker.from_env()
        self._client = client
        self._network = network

    def run(self, spec: JobSpec) -> int:
        container = self._client.containers.run(
            spec.image,
            detach=True,
            environment=spec.env,
            network=spec.network or self._network,
            name=spec.name,
        )
        result = container.wait()
        status = int(result.get("StatusCode", 1))
        logs = container.logs().decode(errors="replace")
        try:
            container.remove(force=True)
        except Exception:  # noqa: BLE001
            pass
        if status != 0:
            raise RuntimeError(f"agent job failed ({status}): {logs[-500:]}")
        return status
```
- [ ] **Step 3: run → pass. Lint + commit.**

---

## Task 5: run_intake activity + workflow wiring

**Files:** modify `activities.py`, `workflows.py`; extend `tests/test_workflow.py`.

- [ ] **Step 1: add `run_intake` activity** to `activities.py`:
```python
@activity.defn
async def run_intake(engagement_id: str, tenant_id: str, repo: str) -> None:
    from workflow_worker.jobrunner import DockerJobRunner, JobSpec
    from workflow_worker.vault import get_tenant_anthropic_key
    from ai_sdlc_shared.config import get_settings

    s = get_settings()
    env = {
        "AISDLC_TENANT_ID": tenant_id,
        "AISDLC_REPO": repo,
        "AISDLC_GITEA_BASE_URL": s.gitea_base_url,
        "AISDLC_GITEA_ADMIN_TOKEN": s.gitea_admin_token,
    }
    try:
        env["ANTHROPIC_API_KEY"] = get_tenant_anthropic_key(tenant_id)
    except Exception:  # noqa: BLE001 - no key => agent runs in fake mode
        env["AISDLC_FAKE_MODEL"] = "1"
    DockerJobRunner(network=s.agent_network or None).run(
        JobSpec(image=s.agent_image, env=env, name=f"intake-{engagement_id[:8]}")
    )
```
(Add `agent_network: str = ""` to config for the compose network name.)

- [ ] **Step 2: wire into workflow** — in `workflows.py` `run()`, after `provision_repo` returns `clone_url`, derive `repo = f"engagement-{engagement_id[:8]}"` and:
```python
        await workflow.execute_activity(
            run_intake, args=[engagement_id, tenant_id, f"engagement-{engagement_id[:8]}"],
            start_to_close_timeout=timedelta(minutes=5), retry_policy=_RETRY,
        )
```
between provision and the `awaiting_approval` status. Import `run_intake` in the `imports_passed_through()` block.

- [ ] **Step 3: extend the time-skipping test** — add a `run_intake` mock (name="run_intake") to the mocked activities; assert the workflow still completes and calls it. Run → pass. Lint + commit.

---

## Task 6: Compose wiring + end-to-end smoke

**Files:** modify `docker-compose.yml` (mount docker socket into worker; build agent image; worker on a named network the spawned agent shares; add vault + anthropic env), `.env.example`, `smoke-engagement.sh`.

- [ ] **Step 1: worker service** — add `volumes: - /var/run/docker.sock:/var/run/docker.sock`, `AISDLC_VAULT_ADDR`, `VAULT_TOKEN`, `AISDLC_AGENT_IMAGE=ai-sdlc/agent-runtime:dev`, `AISDLC_AGENT_NETWORK=ai-sdlc-spine_default`. Ensure the agent image is built (`docker build` in the smoke, or a compose `agent-runtime` build-only profile).
- [ ] **Step 2: extend smoke** — after minting the Gitea token: (a) build the agent image; (b) enable Vault KV + seed the key: `vault kv put secret/tenants/tenant-a/anthropic api_key=$ANTHROPIC_API_KEY` (if `$ANTHROPIC_API_KEY` unset, the activity falls back to fake mode). After creating the engagement, **poll the Gitea repo for `spec.yaml`** (assert the agent committed it) before/at awaiting_approval, then approve → spec_approved. Print `SMOKE OK`.
- [ ] **Step 3: run smoke** — first in **fake mode** (no key) to prove the JobRunner+agent+commit path green; then, with `ANTHROPIC_API_KEY` exported, a **real-Claude run** (Haiku). Tear down. Commit.

---

## M3 Definition of Done
- `agent-runtime` Intake Analyst: `ModelClient` interface with Fake + Anthropic (Haiku); `build_spec_yaml` validated; commits `spec.yaml` to Gitea. Unit-tested (fake, Docker-free).
- Worker: Vault client (tenant key), `JobRunner`/`DockerJobRunner`; `run_intake` activity wired into the workflow between provision and approval. Unit-tested (mocked docker + respx + time-skipping).
- Full suite green without any key (fake mode). CI green.
- Live smoke: fake-mode end-to-end green; with a real key, the agent makes a real Haiku call and commits a real `spec.yaml`, engagement reaches `spec_approved`.

**Next:** [[spine-milestone-roadmap|M4 — Audit hash-chain + MinIO]] (every step, incl. the agent invocation, writes a tamper-evident audit record).
