"""Supplier agent: who can make or wholesale this, at what price and minimum order? Owner: lane B.

Real Alibaba listings through the Apify actor `piotrv1001/alibaba-listings-scraper`
($0.003 a listing, 12 per search so about $0.04, cached for 72 hours). Prices are Alibaba's list price
at the minimum order, before shipping. Nothing is invented: no usable listing means we raise.

`data` keys other agents read:
  suppliers: [{"name", "unit_cost_usd", "moq", "lead_time_days", "url", ...}]  best first
  unit_cost_usd: float   # the recommended option; Finance uses it
  moq: int               # its minimum order; Finance and the supplier deal use it
"""

import math
import re

from uagents import Context

from launchkit.models import Brief
from launchkit.tools import apify
from launchkit.worker import make_worker

ACTOR = "piotrv1001/alibaba-listings-scraper"
LISTINGS = 12         # $0.003 each; the pick was the same at 12 as at 20 in live tests
MAX_CHARGE_USD = 0.06  # Apify stops charging past this, whatever the actor does
SHOW = 5              # suppliers handed on to the founder
FIRST_ORDER_SHARE = 0.6  # leave 40% of the budget for shipping, site, packaging and ads
# Words that describe how the founder sells, not what a factory makes.
_NOT_WHOLESALE = re.compile(r"\b(hand[- ]?(?:made|poured|crafted|sewn|knit|painted)|homemade|artisan(al)?|local|small[- ]batch|"
                            r"custom(ized)?|personali[sz]ed|my|own|brand(ed)?|sell(ing)?)\b", re.I)
# Minimum orders counted in things you can sell one at a time.
_COUNTABLE = re.compile(r"piece|pc|set|bag|unit|pair|box|bottle|dozen|roll|sheet|item|card|pack", re.I)


def search_term(product: str) -> str:
    """'handmade tote bags' -> 'tote bags'. Falls back to the original if nothing is left."""
    cleaned = re.sub(r"\s+", " ", _NOT_WHOLESALE.sub(" ", product)).strip(" ,.-")
    cleaned = re.sub(r"^(?:(?:of|for|a|an|the)\s+)+", "", cleaned, flags=re.I)
    return cleaned or product.strip()


def _number(value) -> float | None:
    try:
        n = float(value)
    except (TypeError, ValueError):
        return None
    return n if n > 0 else None


def _price_from_text(text) -> float | None:
    """'US$1.20-2.50' -> 2.50 (the higher end, which is usually the price at the minimum order)."""
    found = re.findall(r"\d+(?:\.\d+)?", str(text or "").replace(",", ""))
    return float(found[-1]) if found else None


def _lead_days(estimate) -> int | None:
    match = re.search(r"(\d+)\s*(?:-\s*\d+\s*)?days?", str(estimate or ""), re.I)
    return int(match.group(1)) if match else None


def to_supplier(item: dict, budget: float) -> dict | None:
    """One Alibaba listing -> one supplier row, or None if it can't be priced honestly."""
    if (item.get("currency") or "USD").upper() not in ("USD", "US$", "$"):
        return None
    # The higher end of the range is the conservative price at the minimum order.
    unit = _number(item.get("priceMax")) or _number(item.get("priceMin")) or _price_from_text(item.get("price"))
    moq = _number(item.get("moqValue"))
    url = item.get("productUrl") or item.get("supplierStoreUrl")
    name = (item.get("companyName") or "").strip()
    if not unit or not moq or not url or not name:
        return None
    if item.get("moqUnit") and not _COUNTABLE.search(str(item["moqUnit"])):
        return None  # sold by the kilo or the metre: not a unit cost a founder can price
    if unit > budget / 4:
        return None  # machinery or a bulk lot, not stock for a side hustle
    if url.startswith("//"):
        url = "https:" + url
    moq = int(moq)
    return {
        "name": name,
        "unit_cost_usd": round(unit, 2),
        "moq": moq,
        "lead_time_days": _lead_days(item.get("deliveryEstimate")),
        "url": url,
        "product": (item.get("title") or "").strip(),
        "price_range": item.get("price"),
        "first_order_usd": round(unit * moq, 2),
        "country": item.get("countryCode"),
        "verified": bool(item.get("isVerifiedSupplier") or item.get("isVerifiedProSupplier")),
        "review_score": _number(item.get("reviewScore")),
        "review_count": int(_number(item.get("reviewCount")) or 0),
        "years_on_alibaba": int(_number(item.get("supplierYears") or item.get("goldSupplierYears")) or 0),
        "image": item.get("mainImage"),
        "source": "Alibaba",
    }


def _trusted(s: dict) -> bool:
    return (s["verified"] or ((s["review_score"] or 0) >= 4.5 and s["review_count"] >= 3)
            or s["years_on_alibaba"] >= 3)


def track_record(s: dict) -> float:
    """How much buyers have trusted this supplier: rating weighted by how many reviews, plus years.

    The cheapest listing is usually a promo giveaway (a $0.16 non-woven bag when you asked for
    canvas totes), so a long, well-reviewed record beats the lowest price.
    """
    reviews = (s["review_score"] or 0) * math.log1p(s["review_count"])
    return reviews + min(s["years_on_alibaba"], 10) * 0.5 + (2 if s["verified"] else 0)


def rank(suppliers: list[dict], budget: float) -> list[dict]:
    """Best first: fits the budget, then trustworthy, then best track record, then cheapest per unit."""
    limit = budget * FIRST_ORDER_SHARE
    seen, unique = set(), []
    for s in suppliers:
        s["fits_budget"] = s["first_order_usd"] <= limit
    key = lambda s: (not s["fits_budget"], not _trusted(s), -track_record(s), s["unit_cost_usd"])  # noqa: E731
    for s in sorted(suppliers, key=key):  # one row per supplier: their best listing
        if s["name"].lower() not in seen:
            seen.add(s["name"].lower())
            unique.append(s)
    return unique


def summarize(best: dict, count: int, budget: float) -> str:
    where = f" in {best['country']}" if best.get("country") else ""
    trust = [w for w in ("verified" if best["verified"] else "",
                         f"{best['review_score']:.1f} stars from {best['review_count']} reviews"
                         if best["review_count"] else "") if w]
    trust = f" ({', '.join(trust)})" if trust else ""
    first = (f"First order: {best['moq']} units for about ${best['first_order_usd']:,.0f} before shipping"
             + ("." if best["fits_budget"] else f", which is more of your ${budget:,.0f} than I'd spend on stock. "
                "Ask them for a smaller trial order."))
    return (f"Found {count} suppliers on Alibaba. Best fit: {best['name']}{where}{trust} at "
            f"${best['unit_cost_usd']:.2f} a unit, minimum {best['moq']}. {first}")


async def run(ctx: Context, brief: Brief, inputs: dict) -> tuple[str, dict]:
    term = search_term(brief.product)
    items = await apify.run_actor(ACTOR, {"search": term, "limit": LISTINGS}, timeout_secs=90,
                                  max_items=LISTINGS, max_charge_usd=MAX_CHARGE_USD, logger=ctx.logger)
    rows = [s for s in (to_supplier(i, brief.budget_usd) for i in items) if s]
    if not rows:
        raise RuntimeError(f"Alibaba had no listings for '{term}' with a clear unit price and minimum order")
    ranked = rank(rows, brief.budget_usd)
    best = ranked[0]
    data = {
        "suppliers": ranked[:SHOW],
        "unit_cost_usd": best["unit_cost_usd"],
        "moq": best["moq"],
        "recommended": best["name"],
        "search_term": term,
        "source": "Alibaba via Apify",
        "price_note": "Alibaba list price at the minimum order, before shipping and import duty.",
    }
    return summarize(best, len(ranked), brief.budget_usd), data


agent = make_worker("supplier", run)

if __name__ == "__main__":
    agent.run()
