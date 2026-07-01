import base64

import httpx


def commit_file(
    *, base_url: str, token: str, owner: str, repo: str, path: str, content: str, message: str
) -> None:
    """Create a file in a Gitea repo via the contents API."""
    headers = {"Authorization": f"token {token}"}
    body = {"content": base64.b64encode(content.encode()).decode(), "message": message}
    with httpx.Client(base_url=base_url, headers=headers, timeout=30) as c:
        r = c.post(f"/api/v1/repos/{owner}/{repo}/contents/{path}", json=body)
        r.raise_for_status()
