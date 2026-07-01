import uuid

import pytest
from temporalio import activity
from temporalio.testing import WorkflowEnvironment
from temporalio.worker import Worker
from workflow_worker.workflows import EngagementSpineWorkflow


@pytest.mark.asyncio
async def test_workflow_provisions_then_waits_then_completes():
    calls: list = []

    @activity.defn(name="set_status")
    async def set_status_mock(engagement_id: str, status: str) -> None:
        calls.append(("status", status))

    @activity.defn(name="provision_repo")
    async def provision_repo_mock(engagement_id: str, tenant_id: str, name: str) -> str:
        calls.append(("provision", tenant_id))
        return "http://gitea/x/engagement.git"

    @activity.defn(name="run_intake")
    async def run_intake_mock(engagement_id: str, tenant_id: str, repo: str) -> None:
        calls.append(("intake", repo))

    async with await WorkflowEnvironment.start_time_skipping() as env:
        eid = str(uuid.uuid4())
        async with Worker(
            env.client,
            task_queue="t",
            workflows=[EngagementSpineWorkflow],
            activities=[set_status_mock, provision_repo_mock, run_intake_mock],
        ):
            handle = await env.client.start_workflow(
                EngagementSpineWorkflow.run,
                args=[eid, "tenant-a", "demo"],
                id=f"e-{eid}",
                task_queue="t",
            )
            await env.client.get_workflow_handle(handle.id).signal(
                EngagementSpineWorkflow.spec_approved
            )
            result = await handle.result()

    assert result == "http://gitea/x/engagement.git"
    assert ("provision", "tenant-a") in calls
    assert any(c[0] == "intake" for c in calls)
    assert ("status", "running_intake") in calls
    assert ("status", "awaiting_approval") in calls
    assert calls[-1] == ("status", "spec_approved")
