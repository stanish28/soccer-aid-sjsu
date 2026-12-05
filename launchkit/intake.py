"""Turn the founder's words into a draft brief. The form card lets them fix whatever this gets wrong."""

import re

from launchkit import llm
from launchkit.models import Brief

FIELDS = ("product", "location", "budget_usd", "sales_channel")
_SYSTEM = (
    "Extract a launch brief from the user's message. Keys: product (what they will sell, short), "
    "location (city and state), budget_usd (number), sales_channel (online, in_person or both). "
    "Use null for anything the user did not say. Do not guess."
)


def parse_budget(value) -> float | None:
    """'$2,000', '50k', 1500 -> dollars. None when there is no usable number."""
    if isinstance(value, (int, float)):
        return float(value) if value > 0 else None
    match = re.search(r"(\d[\d,]*(?:\.\d+)?)\s*(k|thousand)?", str(value or ""), re.IGNORECASE)
    if not match:
        return None
    amount = float(match.group(1).replace(",", ""))
    if match.group(2):
        amount *= 1000
    return amount if amount > 0 else None


def _heuristic(text: str) -> dict:
    draft: dict = {}
    money = re.search(r"\$\s*\d[\d,]*(?:\.\d+)?\s*k?|\b\d[\d,]*\s*(?:k|thousand|dollars|usd)\b", text, re.IGNORECASE)
    if money:
        draft["budget_usd"] = parse_budget(money.group(0))
    place = re.search(r"\bin ([A-Z][\w.]*(?:[ ,]+[A-Z][\w.]*)*)", text)
    if place:
        draft["location"] = place.group(1).strip(" ,")
    return draft


def _as_text(value) -> str:
    """The model sometimes answers {"city": "Austin", "state": null} where a string was asked for."""
    if isinstance(value, dict):
        value = list(value.values())
    if isinstance(value, (list, tuple)):
        return ", ".join(part for part in (_as_text(v) for v in value) if part)
    text = "" if value is None else str(value).strip()
    return "" if text.lower() in {"null", "none"} else text


async def guess(text: str, draft: dict | None = None) -> dict:
    """Merge what this message says into the draft. Never overwrites a field with nothing."""
    merged = dict(draft or {})
    found = await llm.chat_json(_SYSTEM, text, max_tokens=200) or _heuristic(text)
    for key in FIELDS:
        value = found.get(key)
        if value in (None, "", "null"):
            continue
        value = parse_budget(value) if key == "budget_usd" else _as_text(value)
        if not value:
            continue
        merged[key] = value
    return merged


def to_brief(idea: str, draft: dict) -> tuple[Brief | None, list[str]]:
    """Validate a draft. Returns the brief, or the list of fields still missing."""
    missing = [k for k in ("product", "location") if not str(draft.get(k) or "").strip()]
    budget = parse_budget(draft.get("budget_usd"))
    if budget is None:
        missing.append("budget")
    if missing:
        return None, missing
    channel = str(draft.get("sales_channel") or "online").strip().lower().replace(" ", "_")
    if channel not in {"online", "in_person", "both"}:
        channel = "online"
    return Brief(idea=idea, product=str(draft["product"]).strip(), location=str(draft["location"]).strip(),
                 budget_usd=budget, sales_channel=channel), []
