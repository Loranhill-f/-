from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping


@dataclass(frozen=True)
class FormatterInputs:
    headline: str
    article: str
    tags: str
    review: str = ""


class ArticleFormatter:
    """Render the final Markdown article."""

    def format(self, inputs: FormatterInputs | Mapping[str, Any]) -> str:
        normalized_inputs = self._normalize_inputs(inputs)
        return f"#{normalized_inputs.headline}\n\n{normalized_inputs.article}\n**标签：**\n{normalized_inputs.tags}".strip()

    @staticmethod
    def _normalize_inputs(inputs: FormatterInputs | Mapping[str, Any]) -> FormatterInputs:
        if isinstance(inputs, FormatterInputs):
            return inputs

        headline = inputs.get("headline")
        article = inputs.get("article")
        tags = inputs.get("tags")
        review = inputs.get("review", "")

        missing_fields = [
            field_name
            for field_name, value in {
                "headline": headline,
                "article": article,
                "tags": tags,
            }.items()
            if value in (None, "")
        ]
        if missing_fields:
            raise ValueError(
                f"Missing required formatter inputs: {', '.join(missing_fields)}"
            )

        return FormatterInputs(
            headline=str(headline).strip(),
            article=str(article).strip(),
            tags=str(tags).strip(),
            review=str(review).strip(),
        )
