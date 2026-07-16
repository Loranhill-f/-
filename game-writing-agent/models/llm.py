from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from config.settings import API_KEY, BASE_URL, MODEL_NAME

try:
    from openai import OpenAI
except ImportError:  # pragma: no cover - handled at runtime
    OpenAI = None


DEFAULT_TEMPERATURE = 0.7


@dataclass(frozen=True)
class ChatMessage:
    role: str
    content: str


class LLMClient:
    """Thin wrapper around the OpenAI-compatible chat completions API."""

    def __init__(
        self,
        api_key: str | None = None,
        base_url: str | None = None,
        model_name: str | None = None,
        temperature: float = DEFAULT_TEMPERATURE,
    ) -> None:
        if OpenAI is None:
            raise ImportError(
                "The 'openai' package is required to use LLMClient. "
                "Install it before running the workflow."
            )

        resolved_api_key = api_key or API_KEY
        if not resolved_api_key:
            raise ValueError("Missing API key. Set API_KEY in the environment.")

        self.client = OpenAI(api_key=resolved_api_key, base_url=base_url or BASE_URL)
        self.model_name = model_name or MODEL_NAME
        self.temperature = temperature

    def generate(
        self,
        messages: Sequence[ChatMessage | Mapping[str, str]],
        *,
        model_name: str | None = None,
        temperature: float | None = None,
        extra_params: Mapping[str, Any] | None = None,
    ) -> str:
        normalized_messages = [self._normalize_message(message) for message in messages]
        payload: dict[str, Any] = {
            "model": model_name or self.model_name,
            "messages": normalized_messages,
            "temperature": self.temperature if temperature is None else temperature,
        }
        if extra_params:
            payload.update(dict(extra_params))

        response = self.client.chat.completions.create(**payload)
        content = self._extract_text(response)
        if not content:
            raise RuntimeError("LLM returned an empty response.")
        return content

    @staticmethod
    def _normalize_message(message: ChatMessage | Mapping[str, str]) -> dict[str, str]:
        if isinstance(message, ChatMessage):
            return {"role": message.role, "content": message.content}

        role = message.get("role", "").strip()
        content = message.get("content", "")
        if not role:
            raise ValueError("Each message must include a non-empty role.")
        return {"role": role, "content": content}

    @staticmethod
    def _extract_text(response: Any) -> str:
        choices = getattr(response, "choices", None) or []
        if not choices:
            return ""

        message = getattr(choices[0], "message", None)
        content = getattr(message, "content", "")
        if isinstance(content, str):
            return content.strip()

        if isinstance(content, Iterable):
            parts: list[str] = []
            for item in content:
                text = getattr(item, "text", None)
                if text:
                    parts.append(str(text))
                elif isinstance(item, Mapping) and item.get("text"):
                    parts.append(str(item["text"]))
            return "\n".join(parts).strip()

        return str(content).strip()
