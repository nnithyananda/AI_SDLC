FROM python:3.12-slim AS base
COPY --from=ghcr.io/astral-sh/uv:0.11 /uv /usr/local/bin/uv
ENV UV_SYSTEM_PYTHON=1 PYTHONUNBUFFERED=1
WORKDIR /app

# Copy workspace manifests first for layer caching (all members for workspace resolution)
COPY pyproject.toml uv.lock ./
COPY packages/shared/pyproject.toml packages/shared/pyproject.toml
COPY services/control-api/pyproject.toml services/control-api/pyproject.toml
COPY services/workflow-worker/pyproject.toml services/workflow-worker/pyproject.toml
COPY services/agent-runtime/pyproject.toml services/agent-runtime/pyproject.toml

# Copy only the sources this image needs
COPY packages/shared packages/shared
COPY services/workflow-worker services/workflow-worker

RUN uv sync --frozen --no-dev --package workflow-worker

CMD ["uv", "run", "python", "-m", "workflow_worker.worker"]
