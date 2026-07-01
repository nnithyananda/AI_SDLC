from agent_runtime.model import FakeModelClient, get_model_client


def test_get_model_client_returns_fake_when_flag(monkeypatch):
    monkeypatch.setenv("AISDLC_FAKE_MODEL", "1")
    assert isinstance(get_model_client(), FakeModelClient)


def test_get_model_client_fake_when_no_key(monkeypatch):
    monkeypatch.delenv("AISDLC_FAKE_MODEL", raising=False)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    assert isinstance(get_model_client(), FakeModelClient)


def test_fake_extract_spec_shape():
    spec = FakeModelClient().extract_spec("build a todo api")
    assert spec["schemaVersion"] == "1.0"
    assert spec["stories"]
