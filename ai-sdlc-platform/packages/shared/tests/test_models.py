from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from ai_sdlc_shared.models import AgentKillFlag, Base, Engagement, Tenant


def test_create_all_and_defaults():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as s:
        s.add(
            Tenant(
                tenant_id="t1",
                display_name="T1",
                gitea_org="t1",
                vault_path="tenants/t1",
                pg_schema="t1",
                minio_prefix="t1/",
            )
        )
        e = Engagement(tenant_id="t1", name="demo", created_by="tm@x")
        s.add(e)
        s.add(AgentKillFlag(agent_id="intake-analyst"))
        s.commit()
        assert e.engagement_id  # uuid default populated
        assert e.status == "created"
        assert s.get(AgentKillFlag, ("intake-analyst", "*")).enabled is True
