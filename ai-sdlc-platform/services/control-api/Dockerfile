FROM python:3.12-slim AS base
COPY --from=ghcr.io/astral-sh/uv:0.11 /uv /usr/local/bin/uv
ENV UV_SYSTEM_PYTHON=1 PYTHONUNBUFFERED=1
WORKDIR /app

# Copy workspace manifests first for layer caching
COPY pyproject.toml uv.lock ./
COPY packages/shared/pyproject.toml packages/shared/pyproject.toml
COPY services/control-api/pyproject.toml services/control-api/pyproject.toml
COPY services/workflow-worker/pyproject.toml services/workflow-worker/pyproject.toml
COPY services/agent-runtime/pyproject.toml services/agent-runtime/pyproject.toml

# Copy sources and migrations
COPY packages/shared packages/shared
COPY services/control-api services/control-api
COPY migrations migrations

RUN uv sync --frozen --no-dev --package control-api

EXPOSE 8000
CMD ["sh", "-c", "uv run alembic -c migrations/alembic.ini upgrade head && uv run uvicorn control_api.app:app --host 0.0.0.0 --port 8000"]
