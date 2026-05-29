from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="AISDLC_", env_file=".env", extra="ignore")

    environment: str = "local"
    database_url: str = "postgresql+asyncpg://aisdlc:aisdlc@localhost:5432/aisdlc"


def get_settings() -> Settings:
    return Settings()
