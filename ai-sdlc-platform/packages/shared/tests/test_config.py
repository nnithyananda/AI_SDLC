import importlib

from ai_sdlc_shared import config


def test_default_database_url_is_local():
    settings = config.Settings()
    assert settings.database_url.startswith("postgresql+asyncpg://")


def test_env_overrides_database_url(monkeypatch):
    monkeypatch.setenv("AISDLC_DATABASE_URL", "postgresql+asyncpg://u:p@db:5432/x")
    importlib.reload(config)
    assert config.Settings().database_url == "postgresql+asyncpg://u:p@db:5432/x"
