import pytest
from httpx import ASGITransport, AsyncClient

from control_api.app import create_app


@pytest.mark.asyncio
async def test_healthz_returns_ok():
    transport = ASGITransport(app=create_app())
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/healthz")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}
