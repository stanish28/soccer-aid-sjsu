"""Supplier agent: who can make or wholesale this, at what price and minimum order? Owner: person 2."""

from uagents import Context

from launchkit.models import Brief
from launchkit.worker import make_worker


async def run(ctx: Context, brief: Brief, inputs: dict) -> tuple[str, dict]:
    """TODO (Apify): real supplier listings for brief.product.

    Return (summary, data). `data` keys other agents read:
      suppliers: [{"name", "unit_cost_usd", "moq", "lead_time_days", "url"}]
      unit_cost_usd: float   # the option you recommend; Finance uses it
      moq: int               # its minimum order; Finance and the supplier deal use it
    Only real, sourced results. Raise instead of inventing suppliers.
    """
    raise NotImplementedError("Supplier research isn't built yet")


agent = make_worker("supplier", run)

if __name__ == "__main__":
    agent.run()
