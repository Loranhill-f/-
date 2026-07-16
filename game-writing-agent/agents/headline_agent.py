from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Mapping

from models.llm import ChatMessage, LLMClient


PROMPT_SYSTEM_MARKER = "[[SYSTEM]]"
PROMPT_USER_MARKER = "[[USER]]"


@dataclass(frozen=True)
class HeadlineInputs:
    article: str


class HeadlineAgent:
    """Generate candidate headlines from article body text."""

    def __init__(
        self,
        llm_client: LLMClient,
        prompt_path: str | Path | None = None,
        temperature: float = 0.7,
    ) -> None:
        self.llm_client = llm_client
        self.prompt_path = Path(prompt_path) if prompt_path else self._default_prompt_path()
        self.temperature = temperature
        self.system_prompt, self.user_prompt_template = self._load_prompt_sections(
            self.prompt_path
        )

    def run(self, inputs: HeadlineInputs | Mapping[str, Any]) -> str:
        normalized_inputs = self._normalize_inputs(inputs)
        user_prompt = self.render_user_prompt(normalized_inputs)
        messages = self.build_messages(user_prompt)
        return self.llm_client.generate(messages, temperature=self.temperature)

    def render_user_prompt(self, inputs: HeadlineInputs | Mapping[str, Any]) -> str:
        normalized_inputs = self._normalize_inputs(inputs)
        return self.user_prompt_template.format_map(asdict(normalized_inputs))

    def build_messages(self, user_prompt: str) -> list[ChatMessage]:
        return [
            ChatMessage(role="system", content=self.system_prompt),
            ChatMessage(role="user", content=user_prompt),
        ]

    @staticmethod
    def _default_prompt_path() -> Path:
        return Path(__file__).resolve().parents[1] / "prompts" / "headline_prompt.txt"

    @staticmethod
    def _load_prompt_sections(prompt_path: Path) -> tuple[str, str]:
        prompt_text = prompt_path.read_text(encoding="utf-8").strip()
        if PROMPT_SYSTEM_MARKER not in prompt_text or PROMPT_USER_MARKER not in prompt_text:
            raise ValueError(
                "Headline prompt must include both [[SYSTEM]] and [[USER]] sections."
            )

        _, after_system = prompt_text.split(PROMPT_SYSTEM_MARKER, maxsplit=1)
        system_section, user_section = after_system.split(PROMPT_USER_MARKER, maxsplit=1)
        system_prompt = system_section.strip()
        user_prompt = user_section.strip()
        if not system_prompt or not user_prompt:
            raise ValueError("Headline prompt sections cannot be empty.")
        return system_prompt, user_prompt

    @staticmethod
    def _normalize_inputs(inputs: HeadlineInputs | Mapping[str, Any]) -> HeadlineInputs:
        if isinstance(inputs, HeadlineInputs):
            return inputs

        article = inputs.get("article") or inputs.get("writer") or inputs.get("body")
        if article in (None, ""):
            raise ValueError("Missing required headline input: article")

        return HeadlineInputs(article=str(article).strip())
