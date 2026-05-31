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
| 8 | control-api Dockerfile | ⏳ in progress | — |
| 9 | Docker Compose stack | ⬜ pending | — |
| 10 | CI pipeline | ⬜ pending | — |

## Plan corrections made during execution
- **testcontainers extra:** plan said `testcontainers[postgresql]>=4.5`; the `[postgresql]` extra doesn't exist in testcontainers 4.x (modules merged into base). Corrected to `testcontainers>=4.5` in plan + both `pyproject.toml`.
- **uv workspace sync:** bare `uv sync --all-extras` doesn't install member test deps in a workspace; corrected plan to `uv sync --all-packages --all-extras` (Task 1, Task 7, CI).
- **db.py import:** ruff reformatted the `sqlalchemy.ext.asyncio` import to multi-line (cosmetic; functionally identical to plan).
- **alembic `script_location`:** plan said `.`; corrected to `%(here)s` so `alembic -c migrations/alembic.ini` resolves env.py/versions regardless of CWD (required for the Dockerfile/compose which run it from `/app`).

## Execution method
Subagent-driven (superpowers): fresh implementer subagent per task, strict TDD; controller verifies spec compliance against the committed diff. Docker daemon required for Tasks 4, 6, 8, 9.

## Notes
- Each implementer ran red→green TDD with real evidence (failing test first, then passing).
- All commits carry the `Co-Authored-By: Claude Opus 4.8` trailer.
