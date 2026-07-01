import httpx

from ai_sdlc_shared.config import get_settings


async def create_repo(*, org: str, repo: str) -> str:
    """Create a Gitea org (idempotent) and a repo under it; return the clone URL."""
    s = get_settings()
    headers = {"Authorization": f"token {s.gitea_admin_token}"}
    async with httpx.AsyncClient(base_url=s.gitea_base_url, headers=headers, timeout=30) as client:
        # create org — 201 created, 422 already exists (both acceptable)
        resp = await client.post("/api/v1/orgs", json={"username": org})
        if resp.status_code not in (201, 422):
            resp.raise_for_status()
        # create repo under the org
        resp = await client.post(
            f"/api/v1/orgs/{org}/repos",
            json={"name": repo, "private": True, "auto_init": True},
        )
        resp.raise_for_status()
        return resp.json()["clone_url"]
