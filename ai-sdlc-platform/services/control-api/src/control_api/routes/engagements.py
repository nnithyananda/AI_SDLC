import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from temporalio.client import Client

from ai_sdlc_shared.auth import Principal
from ai_sdlc_shared.models import Engagement
from control_api.deps import get_principal, get_session, get_temporal_client

router = APIRouter(prefix="/v1/engagements", tags=["engagements"])
_ROLES = {"tm", "principal-architect", "auditor"}


class CreateEngagement(BaseModel):
    name: str
    tenant: str


def _check(principal: Principal, tenant: str, *, roles: set[str]) -> None:
    if not (principal.roles & roles):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "role not permitted")
    if principal.tenant != tenant:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "cross-tenant access denied")


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_engagement(
    body: CreateEngagement,
    principal: Principal = Depends(get_principal),  # noqa: B008
    session: AsyncSession = Depends(get_session),  # noqa: B008
    temporal: Client = Depends(get_temporal_client),  # noqa: B008
) -> dict:
    _check(principal, body.tenant, roles={"tm"})
    eid = str(uuid.uuid4())
    wid = f"engagement-{eid}"
    session.add(
        Engagement(
            engagement_id=eid,
            tenant_id=body.tenant,
            name=body.name,
            status="created",
            created_by=principal.subject,
            workflow_id=wid,
        )
    )
    await session.commit()
    # Start by workflow type name (string) to keep the control plane decoupled
    # from the worker's code. The name matches @workflow.defn class name.
    await temporal.start_workflow(
        "EngagementSpineWorkflow",
        args=[eid, body.tenant, body.name],
        id=wid,
        task_queue="engagement-spine",
    )
    return {"engagement_id": eid, "status": "created"}


@router.get("/{engagement_id}")
async def get_engagement(
    engagement_id: str,
    principal: Principal = Depends(get_principal),  # noqa: B008
    session: AsyncSession = Depends(get_session),  # noqa: B008
) -> dict:
    row = (
        await session.execute(select(Engagement).where(Engagement.engagement_id == engagement_id))
    ).scalar_one_or_none()
    if row is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "engagement not found")
    _check(principal, row.tenant_id, roles=_ROLES)
    return {
        "engagement_id": row.engagement_id,
        "tenant_id": row.tenant_id,
        "name": row.name,
        "status": row.status,
        "gitea_repo_url": row.gitea_repo_url,
    }


@router.post("/{engagement_id}/spec/approve", status_code=status.HTTP_202_ACCEPTED)
async def approve_spec(
    engagement_id: str,
    principal: Principal = Depends(get_principal),  # noqa: B008
    session: AsyncSession = Depends(get_session),  # noqa: B008
    temporal: Client = Depends(get_temporal_client),  # noqa: B008
) -> dict:
    row = (
        await session.execute(select(Engagement).where(Engagement.engagement_id == engagement_id))
    ).scalar_one_or_none()
    if row is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "engagement not found")
    _check(principal, row.tenant_id, roles={"principal-architect"})
    # Signal by name (string) — no dependency on the worker package.
    await temporal.get_workflow_handle(row.workflow_id).signal("spec_approved")
    return {"engagement_id": engagement_id, "decision": "approved"}
