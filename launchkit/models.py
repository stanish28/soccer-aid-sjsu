"""Messages the agents send each other. Change these only with the whole team."""

from decimal import ROUND_HALF_UP, Decimal
from typing import Any

from uagents import Model


class Brief(Model):
    """What the founder wants to launch, confirmed by them on the review card."""

    idea: str  # their first message, word for word
    product: str  # what they sell, e.g. "custom printed tote bags"
    location: str  # city and state
    budget_usd: float
    sales_channel: str = "online"  # online | in_person | both


class TaskRequest(Model):
    """Orchestrator -> specialist."""

    job_id: str
    task: str  # market | supplier | finance | brand | website | social
    brief: Brief
    # Results of the tasks this one depends on, keyed by task name (their `data`).
    inputs: dict[str, Any] = {}


class TaskResult(Model):
    """Specialist -> orchestrator."""

    job_id: str
    task: str
    ok: bool
    summary: str = ""  # short markdown shown to the founder
    data: dict[str, Any] = {}  # structured output other agents build on
    error: str = ""


# --- Supplier purchasing (orchestrator <-> a supplier's agent) ---


class QuoteRequest(Model):
    deal_id: str
    product: str
    quantity: int
    deliver_by: str = ""
    # What the buyer's own research says a unit costs, if it has any. A supplier may ignore it.
    reference_unit_price_usd: float | None = None


class CounterOffer(Model):
    deal_id: str
    unit_price_usd: float
    quantity: int


class Quote(Model):
    deal_id: str
    supplier_name: str
    product: str
    quantity: int
    unit_price_usd: float
    deposit_percent: float
    lead_time_days: int
    final: bool = False  # True once the supplier has answered a counter-offer
    note: str = ""


class PurchaseOrder(Model):
    deal_id: str
    product: str
    quantity: int
    unit_price_usd: float
    deposit_usd: float


class OrderConfirmed(Model):
    deal_id: str
    order_ref: str
    deposit_usd: float
    ship_by: str


# --- Money maths both sides of a deal must agree on, to the cent --------------


def cents(amount: float) -> float:
    """Round to cents the way an invoice does (half up), not the way binary floats do."""
    return float(Decimal(repr(amount)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def order_total(unit_price_usd: float, quantity: int) -> float:
    return cents(unit_price_usd * quantity)


def deposit_due(unit_price_usd: float, quantity: int, deposit_percent: float) -> float:
    return cents(order_total(unit_price_usd, quantity) * deposit_percent / 100)


# --- What each specialist's `data` must contain, because another agent reads it ---

CONTRACT: dict[str, dict[str, type | tuple[type, ...]]] = {
    "market": {"suggested_price_usd": (int, float), "competitors": list, "trend": str},
    "supplier": {"unit_cost_usd": (int, float), "moq": int, "suppliers": list},
    "finance": {"price_usd": (int, float), "margin_per_unit_usd": (int, float)},
    "brand": {"name": str, "tagline": str, "colors": list},
    "website": {"url": str},
    "social": {"handles": list, "bio": str, "posts": list},
}


def contract_problems(task: str, data: dict) -> list[str]:
    """Empty when `data` has every key the rest of the team relies on, with the right type."""
    problems = []
    for key, kind in CONTRACT.get(task, {}).items():
        if key not in data:
            problems.append(f"missing '{key}'")
        elif isinstance(data[key], bool) or not isinstance(data[key], kind):
            problems.append(f"'{key}' has the wrong type ({type(data[key]).__name__})")
    return problems
