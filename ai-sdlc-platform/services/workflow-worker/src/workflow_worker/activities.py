from sqlalchemy import update
from temporalio import activity

from ai_sdlc_shared.db import get_sessionmaker
from ai_sdlc_shared.models import Engagement


@activity.defn
async def set_status(engagement_id: str, status: str) -> None:
    async with get_sessionmaker()() as session:
        await session.execute(
            update(Engagement)
            .where(Engagement.engagement_id == engagement_id)
            .values(status=status)
        )
        await session.commit()


@activity.defn
async def provision_repo(engagement_id: str, tenant_id: str, name: str) -> str:
    from workflow_worker.gitea import create_repo

    clone_url = await create_repo(org=tenant_id, repo=f"engagement-{engagement_id[:8]}")
    async with get_sessionmaker()() as session:
        await session.execute(
            update(Engagement)
            .where(Engagement.engagement_id == engagement_id)
            .values(gitea_repo_url=clone_url)
        )
        await session.commit()
    return clone_url
