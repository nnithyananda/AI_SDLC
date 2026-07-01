from datetime import timedelta

from temporalio import workflow
from temporalio.common import RetryPolicy

with workflow.unsafe.imports_passed_through():
    from workflow_worker.activities import provision_repo, run_intake, set_status

_RETRY = RetryPolicy(maximum_attempts=5)
_TIMEOUT = timedelta(seconds=60)
_INTAKE_TIMEOUT = timedelta(minutes=5)


@workflow.defn
class EngagementSpineWorkflow:
    def __init__(self) -> None:
        self._approved = False

    @workflow.run
    async def run(self, engagement_id: str, tenant_id: str, name: str) -> str:
        await workflow.execute_activity(
            set_status,
            args=[engagement_id, "provisioning"],
            start_to_close_timeout=_TIMEOUT,
            retry_policy=_RETRY,
        )
        clone_url = await workflow.execute_activity(
            provision_repo,
            args=[engagement_id, tenant_id, name],
            start_to_close_timeout=_TIMEOUT,
            retry_policy=_RETRY,
        )
        await workflow.execute_activity(
            set_status,
            args=[engagement_id, "running_intake"],
            start_to_close_timeout=_TIMEOUT,
            retry_policy=_RETRY,
        )
        await workflow.execute_activity(
            run_intake,
            args=[engagement_id, tenant_id, f"engagement-{engagement_id[:8]}"],
            start_to_close_timeout=_INTAKE_TIMEOUT,
            retry_policy=_RETRY,
        )
        await workflow.execute_activity(
            set_status,
            args=[engagement_id, "awaiting_approval"],
            start_to_close_timeout=_TIMEOUT,
            retry_policy=_RETRY,
        )
        await workflow.wait_condition(lambda: self._approved)
        await workflow.execute_activity(
            set_status,
            args=[engagement_id, "spec_approved"],
            start_to_close_timeout=_TIMEOUT,
            retry_policy=_RETRY,
        )
        return clone_url

    @workflow.signal
    def spec_approved(self) -> None:
        self._approved = True
