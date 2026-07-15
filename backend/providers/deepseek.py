"""DeepSeek AI provider (uses OpenAI-compatible API)."""

from __future__ import annotations

import json
from collections.abc import AsyncIterator
from typing import Any

from openai import OpenAI

from providers.base import BaseProvider

DEEPSEEK_BASE_URL: str = "https://api.deepseek.com"
DEEPSEEK_MODEL: str = "deepseek-chat"


class DeepSeekProvider(BaseProvider):
    """AI provider for DeepSeek models (OpenAI-compatible API)."""

    def __init__(self, api_key: str) -> None:
        self._client = OpenAI(api_key=api_key, base_url=DEEPSEEK_BASE_URL, timeout=60.0)

    @property
    def name(self) -> str:
        return "deepseek"

    def generate_response(self, messages: list[dict[str, Any]], tools: list[dict[str, Any]] | None = None) -> str:
        try:
            kwargs: dict[str, Any] = {"model": DEEPSEEK_MODEL, "messages": messages}
            if tools:
                kwargs["tools"] = tools
            response = self._client.chat.completions.create(**kwargs)
            choice = response.choices[0]
            message = choice.message
            if message.tool_calls:
                return message.model_dump_json()
            return message.content or ""
        except Exception as exc:
            raise RuntimeError(f"DeepSeek API call failed: {exc}") from exc

    async def generate_response_stream(self, messages: list[dict[str, Any]], tools: list[dict[str, Any]] | None = None) -> AsyncIterator[str]:
        try:
            kwargs: dict[str, Any] = {"model": DEEPSEEK_MODEL, "messages": messages, "stream": True}
            if tools:
                kwargs["tools"] = tools
            stream = self._client.chat.completions.create(**kwargs)
            accumulated: dict[int, dict[str, Any]] = {}
            for chunk in stream:
                delta = chunk.choices[0].delta if chunk.choices else None
                if delta is None:
                    continue
                if delta.content:
                    yield delta.content
                if delta.tool_calls:
                    for tc in delta.tool_calls:
                        idx = tc.index if tc.index is not None else 0
                        if idx not in accumulated:
                            accumulated[idx] = {"id": tc.id or "", "function": {"name": "", "arguments": ""}}
                        if tc.id:
                            accumulated[idx]["id"] = tc.id
                        if tc.function:
                            if tc.function.name:
                                accumulated[idx]["function"]["name"] = tc.function.name
                            if tc.function.arguments:
                                accumulated[idx]["function"]["arguments"] += tc.function.arguments
            if accumulated:
                for tc in accumulated.values():
                    yield json.dumps({"tool_calls": [tc]})
        except Exception as exc:
            raise RuntimeError(f"DeepSeek streaming API call failed: {exc}") from exc
