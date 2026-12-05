"""ASI:One (OpenAI-compatible) calls. Every helper returns None on failure so callers can fall back."""

import json
import logging
import re

from launchkit import config

log = logging.getLogger("launchkit.llm")
_client = None


def _get_client():
    global _client
    if _client is None:
        from openai import AsyncOpenAI

        _client = AsyncOpenAI(base_url=config.ASI1_BASE_URL, api_key=config.ASI1_API_KEY, timeout=45)
    return _client


async def chat(system: str, user: str, max_tokens: int = 1200) -> str | None:
    if not config.ASI1_API_KEY:
        return None
    try:
        response = await _get_client().chat.completions.create(
            model=config.ASI1_MODEL,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
            max_tokens=max_tokens,
        )
        return (response.choices[0].message.content or "").strip() or None
    except Exception:
        log.exception("ASI:One call failed")
        return None


async def chat_json(system: str, user: str, max_tokens: int = 1200) -> dict | None:
    """Ask for a JSON object and parse it, tolerating code fences and stray prose."""
    raw = await chat(system + "\nReply with one JSON object and nothing else.", user, max_tokens)
    if not raw:
        return None
    match = re.search(r"\{.*\}", raw, re.DOTALL)
    try:
        value = json.loads(match.group(0)) if match else None
    except ValueError:
        return None
    return value if isinstance(value, dict) else None
