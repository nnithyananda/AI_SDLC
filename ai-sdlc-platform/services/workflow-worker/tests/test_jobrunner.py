import pytest
from workflow_worker.jobrunner import DockerJobRunner, JobSpec


class _FakeContainer:
    def __init__(self, code):
        self._code = code
        self.removed = False

    def wait(self):
        return {"StatusCode": self._code}

    def logs(self):
        return b"log output"

    def remove(self, force=False):
        self.removed = True


class _FakeContainers:
    def __init__(self, code):
        self._code = code
        self.calls = []

    def run(self, image, **kwargs):
        self.calls.append((image, kwargs))
        return _FakeContainer(self._code)


class _FakeClient:
    def __init__(self, code=0):
        self.containers = _FakeContainers(code)


def test_jobrunner_success_passes_env_and_network():
    client = _FakeClient(0)
    rc = DockerJobRunner(client=client).run(
        JobSpec(image="img", env={"A": "1"}, network="net", name="n")
    )
    assert rc == 0
    image, kwargs = client.containers.calls[0]
    assert image == "img"
    assert kwargs["environment"] == {"A": "1"}
    assert kwargs["network"] == "net"
    assert kwargs["detach"] is True


def test_jobrunner_nonzero_raises():
    client = _FakeClient(1)
    with pytest.raises(RuntimeError):
        DockerJobRunner(client=client).run(JobSpec(image="img"))
