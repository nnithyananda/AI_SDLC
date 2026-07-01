import importlib

import httpx
import pytest
import respx
from workflow_worker.gitea import create_repo


@pytest.mark.asyncio
@respx.mock
async def test_create_repo_creates_org_then_repo(monkeypatch):
    monkeypatch.setenv("AISDLC_GITEA_BASE_URL", "http://gitea:3000")
    monkeypatch.setenv("AISDLC_GITEA_ADMIN_TOKEN", "tok")
    from ai_sdlc_shared import config

    importlib.reload(config)

    respx.post("http://gitea:3000/api/v1/orgs").mock(return_value=httpx.Response(201))
    repo_route = respx.post("http://gitea:3000/api/v1/orgs/tenant-a/repos").mock(
        return_value=httpx.Response(
            201, json={"clone_url": "http://gitea:3000/tenant-a/engagement-x.git"}
        )
    )

    url = await create_repo(org="tenant-a", repo="engagement-x")
    assert url == "http://gitea:3000/tenant-a/engagement-x.git"
    assert repo_route.called


@pytest.mark.asyncio
@respx.mock
async def test_create_repo_tolerates_existing_org(monkeypatch):
    monkeypatch.setenv("AISDLC_GITEA_BASE_URL", "http://gitea:3000")
    monkeypatch.setenv("AISDLC_GITEA_ADMIN_TOKEN", "tok")
    from ai_sdlc_shared import config

    importlib.reload(config)

    respx.post("http://gitea:3000/api/v1/orgs").mock(return_value=httpx.Response(422))
    respx.post("http://gitea:3000/api/v1/orgs/tenant-a/repos").mock(
        return_value=httpx.Response(201, json={"clone_url": "http://gitea:3000/tenant-a/e.git"})
    )

    url = await create_repo(org="tenant-a", repo="e")
    assert url == "http://gitea:3000/tenant-a/e.git"
