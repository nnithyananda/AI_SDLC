---
title: "M0 Build Progress & Changelog"
type: progress
tags: [build, changelog, milestone-0]
branch: spine/m0
updated: 2026-05-30
---

# M0 Build Progress & Changelog

Live tracker for executing [[spine-m0-bootstrap]] on branch `spine/m0`. Code lives in `ai-sdlc-platform/` (subdir of the repo). Code reference: [[code-shared-package]], [[code-control-api]].

## Task status
| Task | Description | Status | Commits |
|---|---|---|---|
| 1 | Repo + uv workspace bootstrap | ✅ done | `49545df`, `4411f72` (testcontainers fix) |
| 2 | shared — Settings (config) | ✅ done | `375ecad` |
| 3 | shared — ORM models | ✅ done | `8d51de2` |
| 4 | shared — async DB engine + check_database | ✅ done | `7b57f76`, `784bb1f` (ruff) |
| 5 | control-api — app factory + /healthz | ✅ done | `a426e3e` |
| 6 | control-api — /readyz integration test | ✅ done | `9477d45` |
| 7 | Alembic migration for core tables | ✅ done | `702c38b` |
| 8 | control-api Dockerfile | ✅ done | `d436e5c` |
| 9 | Docker Compose stack | ✅ done | `8854a48` |
| 10 | CI pipeline | ✅ done | `d10ce95`, `c6da5f6` (relocate to repo root) |

> **M0 COMPLETE ✅** — 15 commits on `spine/m0`. 7 tests green, ruff clean, `docker compose up` → `/healthz`+`/readyz` 200, migration creates all 3 tables, image builds. Final independent review: **APPROVED_WITH_NITS**.

## Plan corrections made during execution
- **testcontainers extra:** plan said `testcontainers[postgresql]>=4.5`; the `[postgresql]` extra doesn't exist in testcontainers 4.x (modules merged into base). Corrected to `testcontainers>=4.5` in plan + both `pyproject.toml`.
- **uv workspace sync:** bare `uv sync --all-extras` doesn't install member test deps in a workspace; corrected plan to `uv sync --all-packages --all-extras` (Task 1, Task 7, CI).
- **db.py import:** ruff reformatted the `sqlalchemy.ext.asyncio` import to multi-line (cosmetic; functionally identical to plan).
- **alembic `script_location`:** plan said `.`; corrected to `%(here)s` so `alembic -c migrations/alembic.ini` resolves env.py/versions regardless of CWD (required for the Dockerfile/compose which run it from `/app`).
- **uv image in Dockerfile:** bumped `ghcr.io/astral-sh/uv:0.4` → `:0.11` to match the `uv.lock` format (host uv 0.11.8), else `--frozen` fails.
- **CI workflow location:** plan assumed `ai-sdlc-platform/` was the repo root, but the git repo root is the parent `d:/AI SDLC`. Moved `ci.yml` to `<root>/.github/workflows/` with `defaults.run.working-directory: ai-sdlc-platform`, and added `--frozen` to `uv sync`. (Found by final review.)

## Final review (APPROVED_WITH_NITS) — deferred to later milestones
- Alembic `env.py` lacks an offline-mode guard (`context.is_offline_mode()`) — add when autogenerate is used.
- `engagements.engagement_id` has app-level UUID default only; add a PG `server_default` (`gen_random_uuid()::text`) for raw-insert safety in a later milestone.
- Container runs as root — add a non-root `appuser` during hardening ([[subproject-a-platform-spine]] M6).
- `db._engine` module-level singleton + test reload pattern — replace with lifespan-managed engine / DI in M1–M2; move deferred test imports into a `conftest.py` fixture.
- Compose services lack `restart` policy (local-dev only; fine).
- No FK `engagements.tenant_id → tenants.tenant_id` (intentional for multi-tenancy flexibility).

## Execution method
Subagent-driven (superpowers): fresh implementer subagent per task, strict TDD; controller verifies spec compliance against the committed diff. Docker daemon required for Tasks 4, 6, 8, 9.

## Notes
- Each implementer ran red→green TDD with real evidence (failing test first, then passing).
- All commits carry the `Co-Authored-By: Claude Opus 4.8` trailer.
