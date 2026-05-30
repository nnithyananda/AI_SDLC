import pytest
from testcontainers.postgres import PostgresContainer


@pytest.mark.asyncio
async def test_check_database_true_against_real_pg(monkeypatch):
    with PostgresContainer("postgres:16-alpine", driver="asyncpg") as pg:
        monkeypatch.setenv("AISDLC_DATABASE_URL", pg.get_connection_url())
        import importlib

        from ai_sdlc_shared import config, db

        importlib.reload(config)
        importlib.reload(db)

        assert await db.check_database() is True
