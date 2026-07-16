from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from typing import Any, Callable, Mapping, Protocol

from agents.headline_agent import HeadlineAgent, HeadlineInputs
from agents.outline_agent import OutlineAgent, OutlineInputs
from agents.reviewer_agent import ReviewerAgent, ReviewerInputs
from agents.writer_agent import WriterAgent, WriterInputs
from agents.tag_agent import TagAgent, TagInputs
from workflow.formatter import ArticleFormatter, FormatterInputs


class SearchToolProtocol(Protocol):
    def search(self, query: str) -> str: ...


@dataclass(frozen=True)
class WorkflowInput:
    gaeme_name: str
    article_type: str
    word: int | str
    requirements: str = ""

    @property
    def game_name(self) -> str:
        return self.gaeme_name

    def to_outline_inputs(self, search_result: str = "") -> OutlineInputs:
        return OutlineInputs(
            gaeme_name=self.gaeme_name,
            article_type=self.article_type,
            word=self.word,
            requirements=self.requirements,
            search_result=search_result,
        )


@dataclass(frozen=True)
class PipelineState:
    request: WorkflowInput
    search_query: str
    search_result: str
    outline: str
    body: str
    headline: str
    tags: str
    review: str
    article: str


class WorkflowPipeline:
    """
    Full workflow slice that mirrors the Dify graph through the formatter node.

    Current behavior:
    - collects the Dify-style input fields
    - optionally runs Tavily-style search by game name
    - injects search results into the outline prompt
    - generates the outline and then the article body
    - fans out to headline, tags, and reviewer
    - formats the final Markdown article
    """

    def __init__(
        self,
        outline_agent: OutlineAgent,
        writer_agent: WriterAgent,
        headline_agent: HeadlineAgent,
        tag_agent: TagAgent,
        reviewer_agent: ReviewerAgent,
        formatter: ArticleFormatter,
        search_tool: SearchToolProtocol | Callable[[str], str] | None = None,
    ) -> None:
        self.outline_agent = outline_agent
        self.writer_agent = writer_agent
        self.headline_agent = headline_agent
        self.tag_agent = tag_agent
        self.reviewer_agent = reviewer_agent
        self.formatter = formatter
        self.search_tool = search_tool

    def run(self, workflow_input: WorkflowInput | Mapping[str, Any]) -> PipelineState:
        request = self._normalize_input(workflow_input)
        search_query = request.gaeme_name
        search_result = self._run_search(search_query)
        outline = self.outline_agent.run(
            request.to_outline_inputs(search_result=search_result)
        )
        body = self.writer_agent.run(WriterInputs(outline=outline))

        with ThreadPoolExecutor(max_workers=3) as executor:
            headline_future = executor.submit(
                self.headline_agent.run, HeadlineInputs(article=body)
            )
            tags_future = executor.submit(self.tag_agent.run, TagInputs(article=body))
            review_future = executor.submit(
                self.reviewer_agent.run,
                ReviewerInputs(article=body, outline=outline, search_result=search_result),
            )

            headline = headline_future.result()
            tags = tags_future.result()
            review = review_future.result()

        article = self.formatter.format(
            FormatterInputs(
                headline=headline,
                article=body,
                tags=tags,
                review=review,
            )
        )

        return PipelineState(
            request=request,
            search_query=search_query,
            search_result=search_result,
            outline=outline,
            body=body,
            headline=headline,
            tags=tags,
            review=review,
            article=article,
        )

    def _run_search(self, query: str) -> str:
        if not self.search_tool:
            return ""

        if callable(self.search_tool):
            result = self.search_tool(query)
        else:
            result = self.search_tool.search(query)

        return str(result).strip()

    @staticmethod
    def _normalize_input(workflow_input: WorkflowInput | Mapping[str, Any]) -> WorkflowInput:
        if isinstance(workflow_input, WorkflowInput):
            return workflow_input

        gaeme_name = workflow_input.get("gaeme_name") or workflow_input.get("game_name")
        article_type = workflow_input.get("article_type")
        word = workflow_input.get("word")
        requirements = workflow_input.get("requirements", "")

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
                f"Missing required workflow inputs: {', '.join(missing_fields)}"
            )

        return WorkflowInput(
            gaeme_name=str(gaeme_name).strip(),
            article_type=str(article_type).strip(),
            word=word,
            requirements=str(requirements).strip(),
        )
