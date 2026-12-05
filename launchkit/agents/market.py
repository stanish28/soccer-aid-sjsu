"""Market agent: who already sells this nearby, and is demand rising? Owner: person 2."""

from uagents import Context

from launchkit.models import Brief
from launchkit.worker import make_worker


async def run(ctx: Context, brief: Brief, inputs: dict) -> tuple[str, dict]:
    """TODO (Apify): Google Maps competitors near brief.location, plus a demand trend.

    Return (summary, data). `data` keys other agents read:
      competitors: [{"name", "rating", "reviews", "address", "url"}]
      suggested_price_usd: float   # what similar products sell for; Finance uses it
      trend: str                   # one line on demand
    Only real, sourced results. Raise instead of inventing competitors.
    """
    raise NotImplementedError("Market research isn't built yet")


agent = make_worker("market", run)

if __name__ == "__main__":
    agent.run()
