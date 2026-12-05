"""Settings shared by every agent. Reads .env once; nothing here talks to the network."""

import os
from pathlib import Path

from dotenv import find_dotenv, load_dotenv
from uagents_core.identity import Identity

load_dotenv(find_dotenv(usecwd=True))


def _flag(name: str, default: str = "false") -> bool:
    return os.getenv(name, default).strip().lower() in {"1", "true", "yes"}


# False means every money or legal tool must use a provider's test or sandbox mode.
LIVE_MODE = _flag("LIVE_MODE")

# Local runs (tests, Bureau): no mailbox, nothing published, default seeds allowed.
LOCAL = _flag("LAUNCHKIT_LOCAL")

ASI1_API_KEY = os.getenv("ASI1_API_KEY", "")
ASI1_BASE_URL = os.getenv("ASI1_BASE_URL", "https://api.asi1.ai/v1")
ASI1_MODEL = os.getenv("ASI1_MODEL", "asi1")

STRIPE_SECRET_KEY = os.getenv("STRIPE_SECRET_KEY", "")
STRIPE_PUBLISHABLE_KEY = os.getenv("STRIPE_PUBLISHABLE_KEY", "")
STRIPE_SUCCESS_URL = os.getenv("STRIPE_SUCCESS_URL", "https://agentverse.ai/payment-success")

VERCEL_TOKEN = os.getenv("VERCEL_TOKEN", "")
VERCEL_TEAM_ID = os.getenv("VERCEL_TEAM_ID", "")

APIFY_TOKEN = os.getenv("APIFY_TOKEN", "")

KIT_PRICE_USD = float(os.getenv("KIT_PRICE_USD", "49"))
# Seconds the orchestrator waits for one specialist before moving on without it.
DISPLAY_TZ = os.getenv("DISPLAY_TZ", "America/Los_Angeles")  # times in the action log
TASK_TIMEOUT = float(os.getenv("TASK_TIMEOUT", "120"))
# How far below the supplier's first quote the orchestrator counters.
NEGOTIATION_TARGET = float(os.getenv("NEGOTIATION_TARGET", "0.05"))

PORTS = {
    "orchestrator": 8000,
    "market": 8001,
    "supplier": 8002,
    "finance": 8003,
    "brand": 8004,
    "website": 8005,
    "social": 8006,
    "demo_supplier": 8010,
}


def seed(name: str) -> str:
    value = os.getenv(f"{name.upper()}_SEED", "")
    if value:
        return value
    if LOCAL:
        return f"launchkit-local-{name}"
    raise SystemExit(f"Set {name.upper()}_SEED in .env (see .env.example).")


def address(name: str) -> str:
    """An agent's address, derived from its seed, so agents can find each other."""
    return Identity.from_seed(seed(name), 0).address


# One line per agent, shown on its Agentverse profile.
DESCRIPTIONS = {
    "orchestrator": "LaunchKit helps you start a side hustle on under $2,000: a market check, real suppliers, "
                    "your price and break-even, a brand name and a live one-page website, all in one chat. "
                    "It asks before anything costs money.",
    "market": "LaunchKit market research: local competitors, typical price and demand for a product.",
    "supplier": "LaunchKit supplier research: who can make or wholesale a product, unit cost and minimum order.",
    "finance": "LaunchKit finances: margin after card fees, first order cost, break-even and budget fit.",
    "brand": "LaunchKit branding: name options, tagline and colors for a new side hustle.",
    "website": "LaunchKit website: writes a one page site for a new brand and puts it online.",
    "social": "LaunchKit social kit: bio, first posts and sign-up links for a new brand.",
    "demo_supplier": "Demo Supplier (simulated): a pretend factory that quotes, negotiates and takes a test deposit "
                     "from other agents. Not a real business.",
}
_REPO = Path(__file__).resolve().parent.parent

AVATAR_URL = "https://raw.githubusercontent.com/stanish28/soccer-aid-sjsu/main/docs/assets/launchkit-avatar.png"

# @handles on Agentverse: at most 20 characters, lowercase letters, digits and hyphens.
HANDLES = {"orchestrator": "launchkit", "demo_supplier": "lk-demo-supplier"}


def handle(name: str) -> str:
    return HANDLES.get(name, f"launchkit-{name}")


def display_name(name: str) -> str:
    """The orchestrator is the product, so it is just LaunchKit. The address comes from the seed, not the name."""
    return "LaunchKit" if name == "orchestrator" else f"launchkit-{name.replace('_', '-')}"


def readme_path(name: str) -> str | None:
    """The README published to the agent's Agentverse profile, if one has been written."""
    path = _REPO / "docs" / ("agent_readme.md" if name == "orchestrator" else f"agents/{name}.md")
    return str(path) if path.is_file() else None


def agent_kwargs(name: str) -> dict:
    kwargs = {
        "name": display_name(name),
        "handle": handle(name),
        "seed": seed(name),
        "port": int(os.getenv(f"{name.upper()}_PORT", PORTS[name])),
        "mailbox": not LOCAL,
        "publish_agent_details": not LOCAL,
        "description": DESCRIPTIONS[name],
        "avatar_url": AVATAR_URL,
    }
    if readme_path(name):
        kwargs["readme_path"] = readme_path(name)
    if LOCAL:
        # Point at a closed local port so test agents never register anywhere.
        kwargs["agentverse"] = "http://127.0.0.1:9"
    return kwargs


def require_test_mode(provider: str) -> None:
    """Call at the top of any tool that moves money or files something."""
    if LIVE_MODE:
        raise RuntimeError(f"{provider}: live mode is not supported in this build.")
