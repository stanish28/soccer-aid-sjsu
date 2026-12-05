"""Settings shared by every agent. Reads .env once; nothing here talks to the network."""

import os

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

KIT_PRICE_USD = float(os.getenv("KIT_PRICE_USD", "49"))
# Seconds the orchestrator waits for one specialist before moving on without it.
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


def agent_kwargs(name: str) -> dict:
    kwargs = {
        "name": f"launchkit-{name.replace('_', '-')}",
        "seed": seed(name),
        "port": int(os.getenv(f"{name.upper()}_PORT", PORTS[name])),
        "mailbox": not LOCAL,
        "publish_agent_details": not LOCAL,
    }
    if LOCAL:
        # Point at a closed local port so test agents never register anywhere.
        kwargs["agentverse"] = "http://127.0.0.1:9"
    return kwargs


def require_test_mode(provider: str) -> None:
    """Call at the top of any tool that moves money or files something."""
    if LIVE_MODE:
        raise RuntimeError(f"{provider}: live mode is not supported in this build.")
