import httpx

from ai_sdlc_shared.config import get_settings


def get_tenant_anthropic_key(tenant_id: str) -> str:
    """Read the per-tenant Anthropic key from Vault KV v2 (secret/tenants/{id}/anthropic)."""
    s = get_settings()
    headers = {"X-Vault-Token": s.vault_token}
    url = f"{s.vault_addr}/v1/secret/data/tenants/{tenant_id}/anthropic"
    with httpx.Client(headers=headers, timeout=15) as c:
        r = c.get(url)
        r.raise_for_status()
        return r.json()["data"]["data"]["api_key"]
