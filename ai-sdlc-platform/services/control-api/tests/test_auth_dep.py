import pytest


@pytest.mark.asyncio
async def test_no_token_is_401(client):
    resp = await client.get("/v1/whoami")
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_valid_token_returns_principal(client, make_token):
    resp = await client.get("/v1/whoami", headers={"Authorization": f"Bearer {make_token()}"})
    assert resp.status_code == 200
    assert resp.json()["tenant"] == "tenant-a"
    assert "tm" in resp.json()["roles"]


@pytest.mark.asyncio
async def test_garbage_token_is_401(client):
    resp = await client.get("/v1/whoami", headers={"Authorization": "Bearer not-a-jwt"})
    assert resp.status_code == 401
