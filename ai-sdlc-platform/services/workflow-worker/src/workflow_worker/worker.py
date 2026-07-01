import asyncio

from temporalio.client import Client
from temporalio.worker import Worker

from ai_sdlc_shared.config import get_settings
from workflow_worker.activities import provision_repo, run_intake, set_status
from workflow_worker.workflows import EngagementSpineWorkflow


async def main() -> None:
    s = get_settings()
    client = await Client.connect(s.temporal_target)
    worker = Worker(
        client,
        task_queue=s.temporal_task_queue,
        workflows=[EngagementSpineWorkflow],
        activities=[set_status, provision_repo, run_intake],
    )
    await worker.run()


if __name__ == "__main__":
    asyncio.run(main())
