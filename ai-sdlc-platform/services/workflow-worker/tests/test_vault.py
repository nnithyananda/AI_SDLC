import importlib

import httpx
import pytest
import respx
from workflow_worker.vault import get_tenant_anthropic_key


@pytest.mark.asyncio
@respx.mock
async def test_get_tenant_anthropic_key(monkeypatch):
    monkeypatch.setenv("AISDLC_VAULT_ADDR", "http://vault:8200")
    monkeypatch.setenv("AISDLC_VAULT_TOKEN", "root")
    from ai_sdlc_shared import config

    importlib.reload(config)

    respx.get("http://vault:8200/v1/secret/data/tenants/tenant-a/anthropic").mock(
        return_value=httpx.Response(200, json={"data": {"data": {"api_key": "sk-test"}}})
    )
    assert get_tenant_anthropic_key("tenant-a") == "sk-test"
