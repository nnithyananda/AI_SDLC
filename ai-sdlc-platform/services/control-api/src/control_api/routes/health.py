from fastapi import APIRouter, HTTPException

from ai_sdlc_shared.db import check_database

router = APIRouter(tags=["health"])


@router.get("/healthz")
async def healthz() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/readyz")
async def readyz() -> dict[str, str]:
    try:
        await check_database()
    except Exception as exc:  # noqa: BLE001 - readiness must report any failure as 503
        raise HTTPException(status_code=503, detail="database unavailable") from exc
    return {"status": "ready"}
