"""LLM client for any OpenAI-compatible API (Groq, Gemini, OpenRouter)."""
import asyncio
import os

import httpx


class LLMError(Exception):
    pass


async def call_llm(messages: list, tools: list) -> dict:
    base = os.environ["LLM_BASE_URL"].rstrip("/")
    async with httpx.AsyncClient(timeout=60) as client:
        for attempt in range(3):
            response = await client.post(
                f"{base}/chat/completions",
                headers={"Authorization": f"Bearer {os.environ['LLM_API_KEY']}"},
                json={"model": os.environ["LLM_MODEL"], "messages": messages,
                      "tools": tools, "temperature": 0},
            )
            if response.is_success:
                data = response.json()
                return {**data["choices"][0]["message"], "usage": data.get("usage") or {}}
            # rate limit, server error or a badly formed tool call: try again
            if response.status_code not in (400, 429, 500, 502, 503) or attempt == 2:
                break
            wait = float(response.headers.get("retry-after", 2))
            if wait > 30:
                break
            await asyncio.sleep(wait)
    raise LLMError(f"AI service error {response.status_code}: {response.text[:200]}")
