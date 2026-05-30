import importlib

import pytest
from httpx import ASGITransport, AsyncClient
from testcontainers.postgres import PostgresContainer


@pytest.mark.asyncio
async def test_readyz_ready_when_db_up(monkeypatch):
    with PostgresContainer("postgres:16-alpine", driver="asyncpg") as pg:
        monkeypatch.setenv("AISDLC_DATABASE_URL", pg.get_connection_url())
        from ai_sdlc_shared import config, db

        importlib.reload(config)
        importlib.reload(db)

        from control_api.app import create_app

        transport = ASGITransport(app=create_app())
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get("/readyz")
        assert resp.status_code == 200
        assert resp.json() == {"status": "ready"}


@pytest.mark.asyncio
async def test_readyz_503_when_db_down(monkeypatch):
    monkeypatch.setenv("AISDLC_DATABASE_URL", "postgresql+asyncpg://u:p@127.0.0.1:1/nope")
    from ai_sdlc_shared import config, db

    importlib.reload(config)
    importlib.reload(db)

    from control_api.app import create_app

    transport = ASGITransport(app=create_app())
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/readyz")
    assert resp.status_code == 503
