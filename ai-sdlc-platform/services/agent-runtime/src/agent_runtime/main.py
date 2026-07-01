import os

from agent_runtime.gitea import commit_file
from agent_runtime.intake import build_spec_yaml
from agent_runtime.model import get_model_client


def main() -> int:
    tenant = os.environ["AISDLC_TENANT_ID"]
    repo = os.environ["AISDLC_REPO"]
    brd = os.environ.get("AISDLC_BRD_TEXT", "Build a simple todo API.")
    gitea_base = os.environ["AISDLC_GITEA_BASE_URL"]
    gitea_token = os.environ["AISDLC_GITEA_ADMIN_TOKEN"]

    spec_yaml = build_spec_yaml(brd, get_model_client())
    commit_file(
        base_url=gitea_base,
        token=gitea_token,
        owner=tenant,
        repo=repo,
        path="spec.yaml",
        content=spec_yaml,
        message="intake: add spec.yaml",
    )
    print(f"intake complete: {tenant}/{repo}/spec.yaml")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
