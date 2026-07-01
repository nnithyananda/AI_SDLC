import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from ai_sdlc_shared.models import Base


class _FakeHandle:
    def __init__(self, wid):
        self.id = wid

    async def signal(self, *a, **k):
        _FakeClient.signals.append((self.id, a, k))


class _FakeClient:
    started: list = []
    signals: list = []

    async def start_workflow(self, *a, **k):
        _FakeClient.started.append(k.get("id"))
        return _FakeHandle(k.get("id"))

    def get_workflow_handle(self, wid):
        return _FakeHandle(wid)


@pytest_asyncio.fixture
async def client_db(app):
    from control_api.deps import get_session, get_temporal_client

    _FakeClient.started = []
    _FakeClient.signals = []
    engine = create_async_engine("sqlite+aiosqlite://")
    async with engine.begin() as c:
        await c.run_sync(Base.metadata.create_all)
    factory = async_sessionmaker(engine, expire_on_commit=False)

    async def _sess():
        async with factory() as s:
            yield s

    app.dependency_overrides[get_session] = _sess
    app.dependency_overrides[get_temporal_client] = lambda: _FakeClient()
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


@pytest.mark.asyncio
async def test_create_engagement_starts_workflow(client_db, make_token):
    r = await client_db.post(
        "/v1/engagements",
        json={"name": "demo", "tenant": "tenant-a"},
        headers={"Authorization": f"Bearer {make_token(tenant='tenant-a')}"},
    )
    assert r.status_code == 201
    body = r.json()
    assert body["status"] == "created"
    assert body["engagement_id"]
    assert _FakeClient.started


@pytest.mark.asyncio
async def test_create_cross_tenant_denied(client_db, make_token):
    r = await client_db.post(
        "/v1/engagements",
        json={"name": "x", "tenant": "tenant-b"},
        headers={"Authorization": f"Bearer {make_token(tenant='tenant-a')}"},
    )
    assert r.status_code == 403


@pytest.mark.asyncio
async def test_get_and_approve(client_db, make_token):
    tok = make_token(tenant="tenant-a")
    created = (
        await client_db.post(
            "/v1/engagements",
            json={"name": "demo", "tenant": "tenant-a"},
            headers={"Authorization": f"Bearer {tok}"},
        )
    ).json()
    eid = created["engagement_id"]
    g = await client_db.get(f"/v1/engagements/{eid}", headers={"Authorization": f"Bearer {tok}"})
    assert g.status_code == 200 and g.json()["tenant_id"] == "tenant-a"
    pa = make_token(tenant="tenant-a", realm_access={"roles": ["principal-architect"]})
    a = await client_db.post(
        f"/v1/engagements/{eid}/spec/approve", headers={"Authorization": f"Bearer {pa}"}
    )
    assert a.status_code == 202
    assert _FakeClient.signals
