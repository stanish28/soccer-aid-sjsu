# Lane B: Research

**Owner:** singhprabal1

## Tasks, in order

1. `launchkit/agents/supplier.py`: real suppliers for `brief.product`. Return `suppliers`, plus the one you recommend as `unit_cost_usd` and `moq`. Finance and the supplier order depend on these two numbers, so this comes first.
2. `launchkit/agents/market.py`: real competitors near `brief.location`, a `suggested_price_usd` and a one line `trend`. This is the free preview every user sees before paying, so it has to be fast (aim for under 30 seconds) and look good.
3. Put shared scraping code in `launchkit/tools/apify.py`. Cache results by product and city so a demo rerun is instant.
4. Each result needs a source URL the founder can open.
5. If there's time: more products in the Demo Supplier catalog (`launchkit/agents/demo_supplier.py`).

Test each one alone:

```bash
python -m launchkit.try_agent supplier "handmade tote bags" "San Jose, CA" 2000
```

## Now

Task 1: `supplier.py` with real Alibaba listings through Apify (`piotrv1001/alibaba-listings-scraper`, $0.003 per listing), called over plain HTTP with `aiohttp` so no new package is needed.

## Done

## Blocked

## Requests for other lanes

- **A:** put `singhprabal1` as lane B's owner in the `AGENTS.md` lane table.
- **A:** add `APIFY_TOKEN = os.getenv("APIFY_TOKEN", "")` to `launchkit/config.py`. Until then `launchkit/tools/apify.py` falls back to reading the env var itself.

## Notes for everyone
