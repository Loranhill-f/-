from __future__ import annotations

import json
import os
from dataclasses import dataclass
from typing import Any
from urllib import error, request


@dataclass(frozen=True)
class TavilySearchTool:
    api_key: str | None = None
    base_url: str = "https://api.tavily.com/search"
    max_results: int = 5
    search_depth: str = "advanced"
    topic: str = "general"
    timeout: int = 30

    def search(self, query: str) -> str:
        resolved_api_key = self.api_key or os.getenv("TAVILY_API_KEY", "")
        if not resolved_api_key:
            return ""

        payload = {
            "query": query,
            "search_depth": self.search_depth,
            "max_results": self.max_results,
            "topic": self.topic,
            "include_answer": False,
            "include_raw_content": False,
            "include_images": False,
            "include_image_descriptions": False,
            "include_favicon": False,
            "include_domains": [],
            "exclude_domains": [],
            "country": None,
            "auto_parameters": False,
            "exact_match": False,
            "include_usage": False,
            "safe_search": False,
        }

        data = json.dumps(payload).encode("utf-8")
        req = request.Request(
            self.base_url,
            data=data,
            headers={
                "Authorization": f"Bearer {resolved_api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )

        try:
            with request.urlopen(req, timeout=self.timeout) as resp:
                response_data = json.loads(resp.read().decode("utf-8"))
        except (error.URLError, TimeoutError, json.JSONDecodeError):
            return ""

        return self._format_response(response_data)

    @staticmethod
    def _format_response(response_data: Any) -> str:
        results = response_data.get("results", []) if isinstance(response_data, dict) else []
        if not results:
            return ""

        lines: list[str] = []
        for index, item in enumerate(results, start=1):
            title = item.get("title", "")
            url = item.get("url", "")
            content = item.get("content", "") or item.get("raw_content", "")
            block = [f"{index}. {title}".strip()]
            if url:
                block.append(f"URL: {url}")
            if content:
                block.append(f"摘要: {content}")
            lines.append("\n".join(block).strip())
        return "\n\n".join(lines).strip()
