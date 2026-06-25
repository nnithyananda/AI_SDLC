import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from ai_sdlc_shared.models import Base, Tenant


@pytest_asyncio.fixture
async def seeded_session_factory():
    engine = create_async_engine("sqlite+aiosqlite://")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    factory = async_sessionmaker(engine, expire_on_commit=False)
    async with factory() as s:
        s.add(
            Tenant(
                tenant_id="tenant-a",
                display_name="Tenant A",
                gitea_org="tenant-a",
                vault_path="tenants/tenant-a",
                pg_schema="tenant_a",
                minio_prefix="tenant-a/",
            )
        )
        await s.commit()
    return factory


@pytest_asyncio.fixture
async def client_with_db(app, seeded_session_factory):
    from control_api.deps import get_session

    async def _override():
        async with seeded_session_factory() as s:
            yield s

    app.dependency_overrides[get_session] = _override
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


@pytest.mark.asyncio
async def test_same_tenant_ok(client_with_db, make_token):
    r = await client_with_db.get(
        "/v1/tenants/tenant-a",
        headers={"Authorization": f"Bearer {make_token(tenant='tenant-a')}"},
    )
    assert r.status_code == 200
    assert r.json()["display_name"] == "Tenant A"


@pytest.mark.asyncio
async def test_cross_tenant_denied(client_with_db, make_token):
    r = await client_with_db.get(
        "/v1/tenants/tenant-a",
        headers={"Authorization": f"Bearer {make_token(tenant='tenant-b')}"},
    )
    assert r.status_code == 403


@pytest.mark.asyncio
async def test_missing_role_denied(client_with_db, make_token):
    token = make_token(tenant="tenant-a", realm_access={"roles": ["engineer-junior"]})
    r = await client_with_db.get(
        "/v1/tenants/tenant-a", headers={"Authorization": f"Bearer {token}"}
    )
    assert r.status_code == 403


@pytest.mark.asyncio
async def test_no_token_denied(client_with_db):
    r = await client_with_db.get("/v1/tenants/tenant-a")
    assert r.status_code == 401
