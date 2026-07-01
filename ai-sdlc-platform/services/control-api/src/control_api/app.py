from fastapi import Depends, FastAPI

from ai_sdlc_shared.auth import Principal
from control_api.deps import get_principal
from control_api.routes import engagements, health, tenants


def create_app() -> FastAPI:
    app = FastAPI(title="AI-SDLC Control API", version="0.1.0")
    app.include_router(health.router)
    app.include_router(tenants.router)
    app.include_router(engagements.router)

    @app.get("/v1/whoami")
    async def whoami(principal: Principal = Depends(get_principal)) -> dict:  # noqa: B008
        return {
            "subject": principal.subject,
            "roles": sorted(principal.roles),
            "tenant": principal.tenant,
        }

    return app


app = create_app()
