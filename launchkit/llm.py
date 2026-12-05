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


# asi1 thinks before it answers and that thinking is billed against max_tokens (seen: 500 to 1,500
# tokens for a short JSON reply, more for a long one). Without headroom the answer comes back empty or cut off,
# and the retry doubles the wait (seen: the social kit taking 32 seconds instead of 11).
REASONING_HEADROOM = 4000


async def chat(system: str, user: str, max_tokens: int = 1200) -> str | None:
    """`max_tokens` is the budget for the answer itself; room for the model's reasoning is added on top."""
    if not config.ASI1_API_KEY:
        return None
    try:
        response = await _get_client().chat.completions.create(
            model=config.ASI1_MODEL,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
            max_tokens=max_tokens + REASONING_HEADROOM,
        )
        choice = response.choices[0]
        text = (choice.message.content or "").strip()
        if not text or choice.finish_reason == "length":
            log.warning(f"ASI:One reply was {'empty' if not text else 'cut off'} (finish_reason={choice.finish_reason})")
        return text or None
    except Exception as exc:
        # One line, not a traceback: this fires on every message when a key is wrong.
        log.error(f"{describe_error(exc)}. Test the key with: python -m launchkit.run_all --check")
        return None


def describe_error(exc: Exception) -> str:
    """What ASI:One said, in one line: the status and the start of the reply body. Never the key."""
    response = getattr(exc, "response", None)
    if response is None:
        return f"ASI:One call failed ({type(exc).__name__}: {exc})"
    try:
        body = " ".join(response.text.split())[:200]
    except Exception:
        body = ""
    return f"ASI:One answered {response.status_code}" + (f": {body}" if body else " with an empty reply")


def _parse_object(raw: str | None) -> dict | None:
    match = re.search(r"\{.*\}", raw or "", re.DOTALL)
    try:
        value = json.loads(match.group(0)) if match else None
    except ValueError:
        return None
    return value if isinstance(value, dict) else None


async def chat_json(system: str, user: str, max_tokens: int = 1200) -> dict | None:
    """Ask for a JSON object and parse it, tolerating code fences and stray prose. Tries twice."""
    for attempt in (1, 2):
        value = _parse_object(await chat(system + "\nReply with one JSON object and nothing else.", user, max_tokens))
        if value is not None:
            return value
        log.warning(f"ASI:One didn't return usable JSON (attempt {attempt} of 2)")
    return None
