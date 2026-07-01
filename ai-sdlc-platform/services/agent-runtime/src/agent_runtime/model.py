import json
import os
from typing import Protocol


class ModelClient(Protocol):
    def extract_spec(self, brd_text: str) -> dict: ...


class FakeModelClient:
    """Deterministic offline client — used in tests and when no key is present."""

    def extract_spec(self, brd_text: str) -> dict:
        return {
            "schemaVersion": "1.0",
            "engagement": {"name": "demo", "domain": "sample"},
            "stories": [
                {
                    "id": "S1",
                    "title": "sample story",
                    "description": brd_text[:120],
                    "acceptanceCriteria": ["works"],
                    "securityTier": "T2",
                }
            ],
            "ambiguities": [],
            "assumptions": [],
        }


class AnthropicModelClient:
    def __init__(self, api_key: str, model: str) -> None:
        import anthropic

        self._client = anthropic.Anthropic(api_key=api_key)
        self._model = model

    def extract_spec(self, brd_text: str) -> dict:
        tool = {
            "name": "emit_spec",
            "description": "Emit a spec.yaml object from the BRD.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "engagement": {"type": "object"},
                    "stories": {"type": "array"},
                    "ambiguities": {"type": "array"},
                    "assumptions": {"type": "array"},
                },
                "required": ["engagement", "stories"],
            },
        }
        msg = self._client.messages.create(
            model=self._model,
            max_tokens=1024,
            tools=[tool],
            tool_choice={"type": "tool", "name": "emit_spec"},
            messages=[{"role": "user", "content": f"Extract a spec from this BRD:\n{brd_text}"}],
        )
        block = next(b for b in msg.content if b.type == "tool_use")
        data = block.input if isinstance(block.input, dict) else json.loads(block.input)
        return {
            "schemaVersion": "1.0",
            **data,
            "ambiguities": data.get("ambiguities", []),
            "assumptions": data.get("assumptions", []),
        }


def get_model_client() -> ModelClient:
    if os.getenv("AISDLC_FAKE_MODEL") or not os.getenv("ANTHROPIC_API_KEY"):
        return FakeModelClient()
    from ai_sdlc_shared.config import get_settings

    return AnthropicModelClient(os.environ["ANTHROPIC_API_KEY"], get_settings().model_haiku)
