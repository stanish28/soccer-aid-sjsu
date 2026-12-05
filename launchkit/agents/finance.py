"""Finance agent: unit economics and break-even, from the supplier and market results."""

import math

from uagents import Context

from launchkit.models import Brief
from launchkit.worker import make_worker

# Stripe's standard US online card rate, used as the payment-fee assumption.
CARD_FEE_PERCENT = 2.9
CARD_FEE_FIXED = 0.30
# Used only when the Market agent has no price: sell at this multiple of unit cost.
DEFAULT_MARKUP = 2.5


def marketplace_fee(price: float, fees: dict) -> float:
    """What a marketplace keeps per sale (listing + transaction + payment processing), from Market's fee table."""
    return round(float(fees.get("listing_usd", 0)) + float(fees.get("payment_fixed_usd", 0))
                 + price * (float(fees.get("transaction_percent", 0)) + float(fees.get("payment_percent", 0))) / 100, 2)


def compute(budget: float, unit_cost: float, moq: int, price: float | None = None,
            selling_fees: dict | None = None) -> dict:
    """Pure math, no I/O. Raises ValueError when the inputs can't make a business.

    With `selling_fees` (Market's marketplace fee table) the per-sale fee is the marketplace's, which already
    includes payment processing; without it, Stripe's card rate."""
    if unit_cost <= 0 or moq <= 0:
        raise ValueError("unit cost and minimum order must be positive")
    price_is_assumed = price is None or price <= 0
    if price_is_assumed:
        price = round(unit_cost * DEFAULT_MARKUP, 2)
    if selling_fees:
        fee, fee_label = marketplace_fee(price, selling_fees), f"{selling_fees.get('marketplace', 'marketplace')} fees"
    else:
        fee, fee_label = round(price * CARD_FEE_PERCENT / 100 + CARD_FEE_FIXED, 2), "card fees"
    margin = round(price - unit_cost - fee, 2)
    if margin <= 0:
        raise ValueError(f"at ${price:.2f} each sale loses money (cost ${unit_cost:.2f}, fees ${fee:.2f})")
    first_order = round(unit_cost * moq, 2)
    affordable_units = int(budget // unit_cost)
    return {
        "unit_cost_usd": unit_cost,
        "price_usd": price,
        "price_is_assumed": price_is_assumed,
        "payment_fee_usd": fee,
        "fee_label": fee_label,
        "margin_per_unit_usd": margin,
        "margin_percent": round(100 * margin / price, 1),
        "first_order_units": moq,
        "first_order_cost_usd": first_order,
        "fits_budget": first_order <= budget,
        "affordable_units": affordable_units,
        "left_after_first_order_usd": round(budget - first_order, 2),
        # Sales needed to earn back what the first order cost.
        "break_even_units": math.ceil(first_order / (price - fee)),
        "profit_if_first_order_sells_usd": round(margin * moq, 2),
    }


def summarize(m: dict, budget: float) -> str:
    price_note = " (assumed at 2.5x cost, no market price yet)" if m["price_is_assumed"] else ""
    lines = [
        f"Cost ${m['unit_cost_usd']:.2f} per unit, sell at ${m['price_usd']:.2f}{price_note}.",
        f"After {m.get('fee_label', 'card fees')} you keep ${m['margin_per_unit_usd']:.2f} per sale ({m['margin_percent']}%).",
        f"First order: {m['first_order_units']} units for ${m['first_order_cost_usd']:,.2f}.",
    ]
    if m["fits_budget"]:
        lines.append(f"That fits your ${budget:,.0f} budget with ${m['left_after_first_order_usd']:,.2f} left.")
    else:
        lines.append(f"That is over your ${budget:,.0f} budget. You can afford {m['affordable_units']} units, "
                     "so ask the supplier for a smaller first order.")
    lines.append(f"You break even after selling {m['break_even_units']} units. Selling the whole first order "
                 f"earns ${m['profit_if_first_order_sells_usd']:,.2f} profit.")
    return " ".join(lines)


async def run(ctx: Context, brief: Brief, inputs: dict) -> tuple[str, dict]:
    supplier = inputs.get("supplier") or {}
    if not supplier.get("unit_cost_usd") or not supplier.get("moq"):
        raise RuntimeError("needs a supplier unit cost and minimum order first")
    market = inputs.get("market") or {}
    price = market.get("suggested_price_usd")
    fees = market.get("selling_fees") if brief.sales_channel != "in_person" else None
    model = compute(brief.budget_usd, float(supplier["unit_cost_usd"]), int(supplier["moq"]),
                    float(price) if price else None, fees if isinstance(fees, dict) else None)
    summary = summarize(model, brief.budget_usd)
    if supplier.get("price_note"):  # e.g. Alibaba list price before shipping and import duty
        p = brief.product.lower()
        extra = ("printing" if "print" in p else "embroidery" if "embroider" in p
                 else "engraving" if "engrav" in p else "")
        costs = "shipping, import duty" + (f" and your own {extra}" if extra else "")
        summary += (f" These numbers use the supplier's list price, before {costs}, "
                    "so your real margin will be lower.")
        model["price_note"] = supplier["price_note"]
        model["costs_not_included"] = costs
    return summary, model


agent = make_worker("finance", run)

if __name__ == "__main__":
    agent.run()
