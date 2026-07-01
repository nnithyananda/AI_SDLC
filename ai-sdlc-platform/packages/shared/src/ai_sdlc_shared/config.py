from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="AISDLC_", env_file=".env", extra="ignore")

    environment: str = "local"
    database_url: str = "postgresql+asyncpg://aisdlc:aisdlc@localhost:5432/aisdlc"
    oidc_issuer: str = "http://localhost:8080/realms/ai-sdlc"
    oidc_jwks_url: str = "http://localhost:8080/realms/ai-sdlc/protocol/openid-connect/certs"
    oidc_audience: str = "control-api"
    temporal_target: str = "localhost:7233"
    temporal_task_queue: str = "engagement-spine"
    gitea_base_url: str = "http://localhost:3000"
    gitea_admin_token: str = ""
    vault_addr: str = "http://localhost:8200"
    vault_token: str = ""
    agent_image: str = "ai-sdlc/agent-runtime:dev"
    agent_network: str = ""
    model_haiku: str = "claude-haiku-4-5-20251001"


def get_settings() -> Settings:
    return Settings()
