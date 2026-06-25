from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ai_sdlc_shared.models import Tenant
from control_api.deps import get_session, require

router = APIRouter(prefix="/v1/tenants", tags=["tenants"])

ALLOWED_ROLES = ("tm", "principal-architect", "auditor")


@router.get("/{tenant_id}")
async def get_tenant(
    tenant_id: str,
    _principal=Depends(require(*ALLOWED_ROLES)),  # noqa: B008
    session: AsyncSession = Depends(get_session),  # noqa: B008
) -> dict:
    row = (
        await session.execute(select(Tenant).where(Tenant.tenant_id == tenant_id))
    ).scalar_one_or_none()
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="tenant not found")
    return {"tenant_id": row.tenant_id, "display_name": row.display_name}
