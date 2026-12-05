"""ASI:One interactive cards. Every card also carries a plain-text line so it works without the drawer."""

import json
from datetime import datetime, timezone
from uuid import uuid4

from uagents_core.contrib.protocols.chat import ChatMessage, MetadataContent, TextContent

from launchkit.models import Brief

CHANNELS = [
    {"value": "online", "label": "Online"},
    {"value": "in_person", "label": "In person (markets, pop-ups)"},
    {"value": "both", "label": "Both"},
]


def text_message(text: str) -> ChatMessage:
    return ChatMessage(
        timestamp=datetime.now(timezone.utc),
        msg_id=uuid4(),
        content=[TextContent(type="text", text=text)],
    )


def card_message(narration: str, card_kind: str, payload: dict) -> ChatMessage:
    """One text bubble plus one card. If ASI:One rejects the card, the text still shows."""
    return ChatMessage(
        timestamp=datetime.now(timezone.utc),
        msg_id=uuid4(),
        content=[
            TextContent(type="text", text=narration),
            MetadataContent(
                type="metadata",
                metadata={
                    "card_protocol_version": "1",
                    "requires_card_interaction": "true",
                    "card_kind": card_kind,
                    "card_payload": json.dumps(payload),
                    "preferred_drawer_width_px": "540",
                },
            ),
        ],
    )


def parse_selection(text: str) -> dict:
    """A card tap arrives as JSON on a direct @mention and as prose via the planner.

    Returns the JSON object, or {} when the text is prose (callers then read the words).
    """
    try:
        value = json.loads(text)
    except (ValueError, TypeError):
        return {}
    return value if isinstance(value, dict) else {}


def intake_form(draft: dict) -> dict:
    """Custom card rather than the built-in form, so fields can be pre-filled."""

    def default(key: str) -> dict:
        value = draft.get(key)
        if value in (None, ""):
            return {}
        if isinstance(value, float) and value.is_integer():
            value = int(value)
        return {"default": str(value)}

    return {
        "root": {
            "type": "section",
            "title": "Your launch brief",
            "subtitle": "Check what I understood and fill in the rest.",
            "children": [
                {"type": "input", "name": "product", "kind": "text", "label": "What will you sell?",
                 "required": True, "placeholder": "custom printed tote bags", **default("product")},
                {"type": "input", "name": "location", "kind": "text", "label": "City and state",
                 "required": True, "placeholder": "San Jose, CA", **default("location")},
                {"type": "input", "name": "budget_usd", "kind": "number", "label": "Starting budget (USD)",
                 "required": True, "placeholder": "2000", **default("budget_usd")},
                {"type": "input", "name": "sales_channel", "kind": "select", "label": "Where will you sell?",
                 "options": CHANNELS, "default": str(draft.get("sales_channel") or "online")},
                {"type": "button", "label": "Continue", "primary": True,
                 "action": {"selection": {"action": "submit_brief"}}},
            ],
        }
    }


def brief_review(brief: Brief) -> dict:
    channel = next((c["label"] for c in CHANNELS if c["value"] == brief.sales_channel), brief.sales_channel)
    return {
        "title": "Is this right?",
        "summary_rows": [
            {"label": "Selling", "value": brief.product},
            {"label": "Where", "value": brief.location},
            {"label": "Budget", "value": f"${brief.budget_usd:,.0f}"},
            {"label": "Channel", "value": channel},
        ],
        "approve_cta": {"label": "Yes, start", "primary": True, "selection": {"action": "confirm_brief"}},
        "reject_cta": {"label": "Edit", "selection": {"action": "edit_brief"}},
    }


def kit_offer(price_usd: float, test_mode: bool = True) -> dict:
    """Shown under the free market preview. The Stripe checkout opens only after the founder asks for it."""
    price = f"${price_usd:,.0f}"
    return {
        "title": "Unlock your full Launch Kit?",
        "summary_rows": [
            {"label": "You get", "value": "Suppliers, finances, brand, a live website, social kit"},
            {"label": "Price", "value": f"{price}, one time"},
            {"label": "Paid with", "value": "Stripe" + (" (test mode, no real money moves)" if test_mode else "")},
        ],
        "approve_cta": {"label": f"Unlock for {price}", "primary": True, "selection": {"action": "unlock_kit"}},
        "reject_cta": {"label": "Not now", "selection": {"action": "decline_kit"}},
    }


def approval(action_id: str, title: str, rows: list[tuple[str, str]], approve_label: str = "Approve") -> dict:
    """The one card every money or legal action goes through."""
    return {
        "title": title,
        "summary_rows": [{"label": label, "value": value} for label, value in rows],
        "approve_cta": {"label": approve_label, "primary": True,
                        "selection": {"action": "approve", "id": action_id}},
        "reject_cta": {"label": "Cancel", "selection": {"action": "reject", "id": action_id}},
    }


def launch_kit(brief: Brief, sections: list[tuple[str, str]], website_url: str = "", can_order: bool = True,
               can_sell: bool = False, buy_url: str = "") -> dict:
    children: list[dict] = []
    for title, body in sections:
        children.append({"type": "heading", "value": title, "level": 3})
        children.append({"type": "text", "value": body.replace("**", "")})  # cards show markdown marks as typed
        children.append({"type": "divider"})
    buttons: list[dict] = []
    if website_url:
        buttons.append({"type": "button", "label": "Open your website", "primary": True,
                        "action": {"redirect": website_url}})
    if can_order:
        buttons.append({"type": "button", "label": "Get a supplier quote", "primary": not website_url,
                        "action": {"selection": {"action": "start_deal"}}})
    if buy_url:
        buttons.append({"type": "button", "label": "Open your Buy link", "action": {"redirect": buy_url}})
    elif can_sell:
        buttons.append({"type": "button", "label": "Create a Buy link",
                        "action": {"selection": {"action": "buy_link"}}})
    buttons.append({"type": "button", "label": "What have you done so far?",
                    "action": {"selection": {"action": "show_log"}}})
    children.append({"type": "group", "direction": "row", "gap": 8, "children": buttons})
    return {"root": {"type": "section", "title": "Your Launch Kit",
                     "subtitle": f"{brief.product} · {brief.location}", "children": children}}
