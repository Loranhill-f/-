from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Mapping

from models.llm import ChatMessage, LLMClient


PROMPT_SYSTEM_MARKER = "[[SYSTEM]]"
PROMPT_USER_MARKER = "[[USER]]"


@dataclass(frozen=True)
class OutlineInputs:
    gaeme_name: str
    article_type: str
    word: int | str
    requirements: str
    search_result: str = ""

    @property
    def game_name(self) -> str:
        return self.gaeme_name


class OutlineAgent:
    """Generate an article outline from the Dify workflow's outline node."""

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

    def run(self, inputs: OutlineInputs | Mapping[str, Any]) -> str:
        normalized_inputs = self._normalize_inputs(inputs)
        user_prompt = self.render_user_prompt(normalized_inputs)
        messages = self.build_messages(user_prompt)
        return self.llm_client.generate(messages, temperature=self.temperature)

    def render_user_prompt(self, inputs: OutlineInputs | Mapping[str, Any]) -> str:
        normalized_inputs = self._normalize_inputs(inputs)
        return self.user_prompt_template.format_map(asdict(normalized_inputs))

    def build_messages(self, user_prompt: str) -> list[ChatMessage]:
        return [
            ChatMessage(role="system", content=self.system_prompt),
            ChatMessage(role="user", content=user_prompt),
        ]

    @staticmethod
    def _default_prompt_path() -> Path:
        return Path(__file__).resolve().parents[1] / "prompts" / "outline_prompt.txt"

    @staticmethod
    def _load_prompt_sections(prompt_path: Path) -> tuple[str, str]:
        prompt_text = prompt_path.read_text(encoding="utf-8").strip()
        if PROMPT_SYSTEM_MARKER not in prompt_text or PROMPT_USER_MARKER not in prompt_text:
            raise ValueError(
                "Outline prompt must include both [[SYSTEM]] and [[USER]] sections."
            )

        _, after_system = prompt_text.split(PROMPT_SYSTEM_MARKER, maxsplit=1)
        system_section, user_section = after_system.split(PROMPT_USER_MARKER, maxsplit=1)
        system_prompt = system_section.strip()
        user_prompt = user_section.strip()
        if not system_prompt or not user_prompt:
            raise ValueError("Outline prompt sections cannot be empty.")
        return system_prompt, user_prompt

    @staticmethod
    def _normalize_inputs(inputs: OutlineInputs | Mapping[str, Any]) -> OutlineInputs:
        if isinstance(inputs, OutlineInputs):
            return inputs

        gaeme_name = inputs.get("gaeme_name") or inputs.get("game_name")
        article_type = inputs.get("article_type")
        word = inputs.get("word")
        requirements = inputs.get("requirements", "")

        missing_fields = [
            field_name
            for field_name, value in {
                "gaeme_name": gaeme_name,
                "article_type": article_type,
                "word": word,
            }.items()
            if value in (None, "")
        ]
        if missing_fields:
            raise ValueError(
                f"Missing required outline inputs: {', '.join(missing_fields)}"
            )

        return OutlineInputs(
            gaeme_name=str(gaeme_name).strip(),
            article_type=str(article_type).strip(),
            word=word,
            requirements=str(requirements).strip(),
            search_result=str(inputs.get("search_result", "")).strip(),
        )
