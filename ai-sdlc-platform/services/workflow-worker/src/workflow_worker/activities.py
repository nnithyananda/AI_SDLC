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


@activity.defn
async def run_intake(engagement_id: str, tenant_id: str, repo: str) -> None:
    """Run the Intake Analyst agent in an isolated container (tenant-scoped key)."""
    from ai_sdlc_shared.config import get_settings
    from workflow_worker.jobrunner import DockerJobRunner, JobSpec
    from workflow_worker.vault import get_tenant_anthropic_key

    s = get_settings()
    env = {
        "AISDLC_TENANT_ID": tenant_id,
        "AISDLC_REPO": repo,
        "AISDLC_GITEA_BASE_URL": s.gitea_base_url,
        "AISDLC_GITEA_ADMIN_TOKEN": s.gitea_admin_token,
    }
    try:
        env["ANTHROPIC_API_KEY"] = get_tenant_anthropic_key(tenant_id)
    except Exception:  # noqa: BLE001 - no key => agent runs in fake mode
        env["AISDLC_FAKE_MODEL"] = "1"
    DockerJobRunner(network=s.agent_network or None).run(
        JobSpec(image=s.agent_image, env=env, name=f"intake-{engagement_id[:8]}")
    )
