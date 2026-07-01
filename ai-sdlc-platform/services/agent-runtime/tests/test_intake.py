import yaml
from agent_runtime.intake import build_spec_yaml
from agent_runtime.model import FakeModelClient


def test_build_spec_yaml_valid():
    out = build_spec_yaml("Build a simple todo API.", FakeModelClient())
    data = yaml.safe_load(out)
    assert data["schemaVersion"] == "1.0"
    assert data["stories"][0]["id"] == "S1"
