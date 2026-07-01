import yaml

from agent_runtime.model import ModelClient


def build_spec_yaml(brd_text: str, client: ModelClient) -> str:
    spec = client.extract_spec(brd_text)
    if not spec.get("schemaVersion"):
        raise ValueError("spec must have schemaVersion")
    if not spec.get("stories"):
        raise ValueError("spec must have at least one story")
    return yaml.safe_dump(spec, sort_keys=False)
