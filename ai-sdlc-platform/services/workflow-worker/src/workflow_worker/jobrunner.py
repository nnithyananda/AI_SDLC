from dataclasses import dataclass, field
from typing import Any, Protocol


@dataclass
class JobSpec:
    image: str
    env: dict[str, str] = field(default_factory=dict)
    network: str | None = None
    name: str | None = None


class JobRunner(Protocol):
    def run(self, spec: JobSpec) -> int: ...


class DockerJobRunner:
    """Runs an agent as a short-lived sibling container via the Docker API.

    This is the seam that lifts to a K8s Job in M7 without changing callers.
    """

    def __init__(self, client: Any = None, network: str | None = None) -> None:
        if client is None:
            import docker

            client = docker.from_env()
        self._client = client
        self._network = network

    def run(self, spec: JobSpec) -> int:
        container = self._client.containers.run(
            spec.image,
            detach=True,
            environment=spec.env,
            network=spec.network or self._network,
            name=spec.name,
        )
        result = container.wait()
        status = int(result.get("StatusCode", 1))
        logs = container.logs().decode(errors="replace")
        try:
            container.remove(force=True)
        except Exception:  # noqa: BLE001 - best-effort cleanup
            pass
        if status != 0:
            raise RuntimeError(f"agent job failed ({status}): {logs[-500:]}")
        return status
