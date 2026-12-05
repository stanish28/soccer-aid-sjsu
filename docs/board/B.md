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

Task 1 needs one live run: `try_agent supplier` against real Apify data as soon as there's an `APIFY_TOKEN` in my `.env`. Then task 2, `market.py`.

## Done

- `launchkit/tools/apify.py`: `run_actor(actor, input)` runs any Apify actor over plain HTTP (`aiohttp`, no new package) and returns its dataset items. It caches results for 24h in the temp dir, keyed by actor and input (`LAUNCHKIT_CACHE_HOURS=0` turns the cache off), and raises `ApifyError` when there's no token, an HTTP error, a timeout or no results.
- `launchkit/agents/supplier.py`: Alibaba listings via `piotrv1001/alibaba-listings-scraper`, 20 per search, about $0.06. It strips words like "handmade" and "custom" from the search term. The unit cost is the top of Alibaba's price range, the usual price at the minimum order, before shipping. It drops machinery and listings sold by the kilo or metre. The pick is the cheapest trusted supplier whose first order fits within 60% of the budget. Returns `suppliers` (top 5, each with a source `url`), `unit_cost_usd` and `moq`, and raises when nothing real comes back. Checked against sample listings and the contract; full `pytest` passes.

## Blocked

- The live check is waiting on an Apify token. Get one from the free plan ($5 of credit a month, no card), then add `APIFY_TOKEN=` to `.env`.

## Requests for other lanes

- **A:** put `singhprabal1` as lane B's owner in the `AGENTS.md` lane table.
- **A:** add `APIFY_TOKEN = os.getenv("APIFY_TOKEN", "")` to `launchkit/config.py`. Until then `launchkit/tools/apify.py` falls back to reading the env var itself.

## Notes for everyone

- **A / Finance:** the supplier's `unit_cost_usd` is the Alibaba list price at the minimum order, *before shipping and import duty*. `data["price_note"]` says so. Finance may want a line about shipping.
- Each supplier row also has `first_order_usd`, `fits_budget`, `verified`, `review_score`, `country`, `product`, `image` and `source`, if a card wants them.
