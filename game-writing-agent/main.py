from __future__ import annotations

import argparse
import os

from agents.headline_agent import HeadlineAgent
from agents.outline_agent import OutlineAgent
from agents.reviewer_agent import ReviewerAgent
from agents.tag_agent import TagAgent
from agents.writer_agent import WriterAgent
from models.llm import LLMClient
from tools.search_tool import TavilySearchTool
from workflow.formatter import ArticleFormatter
from workflow.pipeline import WorkflowPipeline


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run the game writing workflow.")
    parser.add_argument("--gaeme_name", default=os.getenv("GAEME_NAME") or os.getenv("GAME_NAME"))
    parser.add_argument("--article_type", default=os.getenv("ARTICLE_TYPE"))
    parser.add_argument("--word", default=os.getenv("WORD", "1200"))
    parser.add_argument("--requirements", default=os.getenv("REQUIREMENTS", ""))
    return parser


def prompt_if_missing(value: str | None, prompt_text: str, default: str = "") -> str:
    if value and str(value).strip():
        return str(value).strip()

    suffix = f" [{default}]" if default else ""
    user_input = input(f"{prompt_text}{suffix}: ").strip()
    if user_input:
        return user_input
    return default


def build_pipeline() -> WorkflowPipeline:
    llm_client = LLMClient()
    outline_agent = OutlineAgent(llm_client)
    writer_agent = WriterAgent(llm_client)
    headline_agent = HeadlineAgent(llm_client)
    tag_agent = TagAgent(llm_client)
    reviewer_agent = ReviewerAgent(llm_client)
    formatter = ArticleFormatter()
    search_tool = TavilySearchTool()
    return WorkflowPipeline(
        outline_agent=outline_agent,
        writer_agent=writer_agent,
        headline_agent=headline_agent,
        tag_agent=tag_agent,
        reviewer_agent=reviewer_agent,
        formatter=formatter,
        search_tool=search_tool,
    )


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    args.gaeme_name = prompt_if_missing(args.gaeme_name, "请输入游戏名称")
    args.article_type = prompt_if_missing(args.article_type, "请输入文章类型")
    args.word = prompt_if_missing(str(args.word), "请输入目标字数", "1200")
    args.requirements = prompt_if_missing(args.requirements, "请输入额外要求", "")

    if not args.gaeme_name or not args.article_type:
        parser.error("Missing required arguments: gaeme_name and article_type")

    pipeline = build_pipeline()
    state = pipeline.run(
        {
            "gaeme_name": args.gaeme_name,
            "article_type": args.article_type,
            "word": args.word,
            "requirements": args.requirements,
        }
    )
    print(state.article)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
