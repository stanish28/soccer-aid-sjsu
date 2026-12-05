"""Market agent: who already sells this nearby, what it sells for, and is it selling? Owner: lane B.

Two Apify actors run in parallel, each time-boxed so the free preview lands in under 30 seconds:
  - Google Maps (`compass/google-maps-extractor`): local shops for brief.product near brief.location.
  - Etsy search (`yumitori/etsy-search-scraper`): what the same product sells for online, and whether
    it's selling right now (sold today, in carts). That gives the price and the trend line.
Both are cached for 72 hours, so a demo rerun is instant and free. A new product costs about $0.09. Nothing is invented: no Etsy prices means we raise.

`data` keys other agents read:
  competitors: [{"name", "rating", "reviews", "address", "url"}]   local shops, Google's order
  suggested_price_usd: float   # a little under the typical Etsy price; Finance uses it
  trend: str                   # one line on demand, from live Etsy signals
"""

import asyncio
import statistics

from uagents import Context

from launchkit.models import Brief
from launchkit.tools import apify
from launchkit.worker import make_worker

MAPS = "compass/google-maps-extractor"
ETSY = "yumitori/etsy-search-scraper"
PLACES = 6           # local shops to look at ($0.005 each)
LISTINGS = 10        # Etsy listings ($0.006 each); the median barely moved from 16 to 10 in live tests
MAX_CHARGE_USD = {"maps": 0.05, "etsy": 0.08}  # Apify stops charging past these
TIME_BOX = 24        # seconds per actor; both run at once
# Etsy's published seller fees for a US shop (help.etsy.com "Etsy Fee Basics" and "Payment Processing
# Fees", read 2026-12-04). The transaction fee also applies to any shipping the seller charges.
ETSY_FEES = {
    "marketplace": "Etsy",
    "listing_usd": 0.20,
    "transaction_percent": 6.5,
    "payment_percent": 3.0,
    "payment_fixed_usd": 0.25,
    "offsite_ads": "optional under $10,000 a year in sales; 15% of a sale an ad brings in, if on",
    "source": "https://help.etsy.com/hc/en-us/articles/360035902374",
}
_RECENT = ("today", "yesterday", "hour", "minute", "just now")


def _num(value) -> float | None:
    try:
        n = float(value)
    except (TypeError, ValueError):
        return None
    return n if n > 0 else None


def to_competitor(place: dict) -> dict | None:
    if place.get("permanentlyClosed") or place.get("temporarilyClosed") or not place.get("title"):
        return None
    reviews = _num(place.get("reviewsCount"))
    return {
        "name": place["title"].strip(),
        "rating": _num(place.get("totalScore")),
        "reviews": int(reviews) if reviews else 0,
        "address": place.get("address") or place.get("street") or "",
        "url": place.get("url") or place.get("searchPageUrl") or "",
        "website": place.get("website"),
        "category": place.get("categoryName"),
        "source": "Google Maps",
    }


def to_listing(item: dict) -> dict | None:
    if item.get("is_ad"):
        return None
    price = _num(item.get("price_after_discount")) or _num(item.get("price"))
    if not price or not item.get("url"):
        return None
    return {
        "name": item.get("shop_name") or "Etsy shop",
        "title": (item.get("title") or "").strip(),
        "price_usd": round(price, 2),
        "url": item["url"],
        "last_sold": item.get("last_sold"),
        "carts": int(_num(item.get("carts")) or 0),
        "favorites": int(_num(item.get("favorites")) or 0),
        "shop_sales": int(_num(item.get("seller_sales")) or 0),
        "bestseller": bool(item.get("is_bestseller")),
        "image": item.get("image"),
        "source": "Etsy",
    }


def price_stats(prices: list[float]) -> dict:
    """Typical price, the middle half of the market, and what to charge as a newcomer."""
    prices = sorted(prices)
    if len(prices) >= 4:
        q1, _, q3 = statistics.quantiles(prices, n=4)
    else:
        q1, q3 = prices[0], prices[-1]
    median = statistics.median(prices)
    # Just under the middle of the market: a new shop without reviews shouldn't price above it.
    suggested = round(median) - 0.01 if median >= 5 else round(median * 0.95, 2)
    return {"median_usd": round(median, 2), "low_usd": round(q1, 2), "high_usd": round(q3, 2),
            "suggested_usd": max(suggested, 0.5)}


def etsy_fees(price: float) -> float:
    """What Etsy keeps from one sale at this price: listing + transaction + payment processing."""
    f = ETSY_FEES
    return round(f["listing_usd"] + f["payment_fixed_usd"]
                 + price * (f["transaction_percent"] + f["payment_percent"]) / 100, 2)


def trend_line(listings: list[dict]) -> str:
    n = len(listings)
    sold_recently = sum(1 for x in listings if any(w in str(x["last_sold"] or "").lower() for w in _RECENT))
    carts = statistics.median(x["carts"] for x in listings)
    bestsellers = sum(x["bestseller"] for x in listings)
    parts = []
    if sold_recently:
        parts.append(f"{sold_recently} of the top {n} Etsy listings sold in the last day")
    if carts:
        parts.append(f"a typical one sits in {carts:.0f} carts")
    if bestsellers:
        parts.append(f"{bestsellers} {'is a' if bestsellers == 1 else 'are'} Bestseller{'s' if bestsellers > 1 else ''}")
    if not parts:
        return f"{n} active Etsy listings, but none show recent sales, so demand looks quiet."
    lead = "Selling now" if sold_recently >= n / 3 else "Steady demand"
    said = parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " and " + parts[-1]
    return f"{lead}: {said}."


async def _search(actor: str, run_input: dict, limit: int, cap: float, ctx: Context):
    try:
        return await apify.run_actor(actor, run_input, timeout_secs=TIME_BOX, max_items=limit,
                                     max_charge_usd=cap, logger=ctx.logger)
    except apify.ApifyError as exc:
        return exc


async def run(ctx: Context, brief: Brief, inputs: dict) -> tuple[str, dict]:
    places, items = await asyncio.gather(
        _search(MAPS, {"searchStringsArray": [brief.product], "locationQuery": brief.location,
                       "maxCrawledPlacesPerSearch": PLACES, "language": "en"}, PLACES, MAX_CHARGE_USD["maps"], ctx),
        _search(ETSY, {"searchTerms": [brief.product], "maxResultsPerTerm": LISTINGS}, LISTINGS,
                MAX_CHARGE_USD["etsy"], ctx),
    )
    if isinstance(items, Exception):
        raise RuntimeError(f"couldn't get Etsy prices for {brief.product}: {items}")
    listings = [x for x in (to_listing(i) for i in items) if x]
    if not listings:
        raise RuntimeError(f"Etsy had no priced listings for {brief.product}")
    maps_failed = isinstance(places, Exception)
    if maps_failed:
        ctx.logger.warning(f"market: couldn't check local shops ({places})")
        places = []
    competitors = [c for c in (to_competitor(p) for p in places) if c]

    stats = price_stats([x["price_usd"] for x in listings])
    trend = trend_line(listings)
    data = {
        "competitors": competitors,
        "suggested_price_usd": stats["suggested_usd"],
        "trend": trend,
        "price_range_usd": [stats["low_usd"], stats["high_usd"]],
        "typical_price_usd": stats["median_usd"],
        "selling_fees": {**ETSY_FEES, "per_sale_at_suggested_price_usd": etsy_fees(stats["suggested_usd"])},
        "online_competitors": sorted(listings, key=lambda x: -x["shop_sales"])[:5],
        "sources": ["Google Maps", "Etsy"],
        "price_note": f"From {len(listings)} Etsy listings for '{brief.product}'.",
    }
    return summarize(brief, competitors, stats, trend, maps_failed), data


def summarize(brief: Brief, competitors: list[dict], stats: dict, trend: str, maps_failed: bool = False) -> str:
    price = (f"{brief.product.capitalize()} sell for about ${stats['median_usd']:.0f} on Etsy "
             f"(most between ${stats['low_usd']:.0f} and ${stats['high_usd']:.0f}), so start at "
             f"${stats['suggested_usd']:.2f}, of which Etsy keeps about ${etsy_fees(stats['suggested_usd']):.2f} in fees.")
    city = brief.location.split(",")[0]
    if competitors:
        names = ", ".join(c["name"] for c in competitors[:3])
        local = f"Near you in {city}: {names}" + (f" and {len(competitors) - 3} more." if len(competitors) > 3 else ".")
    elif maps_failed:
        local = f"I couldn't check local shops in {city} this time."
    else:
        local = f"I didn't find shops selling this in {city}, which is room for you."
    return f"{price} {local} {trend}"


agent = make_worker("market", run)

if __name__ == "__main__":
    agent.run()
