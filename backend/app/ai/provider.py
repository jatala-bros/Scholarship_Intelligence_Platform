"""Thin client for an OpenAI-compatible chat completion provider."""

import logging

import httpx

from app.core.config import settings

logger = logging.getLogger(__name__)


class AIUnavailable(Exception):
    """Raised when no provider is configured or the remote call fails."""


async def generate_text(system_prompt: str, user_prompt: str) -> str:
    if not settings.ai_api_key:
        raise AIUnavailable("No external AI provider is configured")
    url = settings.ai_base_url.rstrip("/") + "/chat/completions"
    headers = {"Authorization": f"Bearer {settings.ai_api_key}", "Content-Type": "application/json"}
    payload = {
        "model": settings.ai_model,
        "temperature": 0.3,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    try:
        async with httpx.AsyncClient(timeout=settings.ai_timeout_seconds) as client:
            response = await client.post(url, headers=headers, json=payload)
            response.raise_for_status()
            data = response.json()
        return data["choices"][0]["message"]["content"].strip()
    except (httpx.HTTPError, KeyError, IndexError, TypeError, ValueError) as exc:
        logger.warning("AI provider request failed: %s", exc)
        raise AIUnavailable("The configured AI provider could not complete the request") from exc
