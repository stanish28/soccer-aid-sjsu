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

Next: make the supplier's unit cost comparable with the market price. Right now a blank $0.69 promo tote is set against $18.99 handmade Etsy totes, so the margin looks too good to be true. The Demo Supplier change is in PR https://github.com/stanish28/soccer-aid-sjsu/pull/1, waiting on lane A.

## Done

- **Apify cost cut 38%:** a new founder now costs $0.13 (supplier $0.036, Maps $0.030, Etsy $0.064, measured on live runs), down from $0.21. The free $5 a month covers about 33 new founders.
  - Supplier reads 12 Alibaba listings instead of 20; the pick was identical at 12. Market reads 6 Maps places and 10 Etsy listings instead of 10 and 16; the suggested price moved $2 at most.
  - Each run carries a spending cap that Apify enforces (`max_charge_usd`).
  - The cache lasts 72 hours instead of 24, and ignores case and extra spaces.
  - If a live run fails (out of credit, Apify down), an older cached result for the same search is used, up to 30 days old.
  - `python -m launchkit.tools.apify` prints credit used, credit left and roughly how many new founders that covers.
- `launchkit/agents/market.py`: real local competitors from Google Maps (`compass/google-maps-extractor`, 10 places) plus Etsy prices and live demand (`yumitori/etsy-search-scraper`, 16 listings), run in parallel with each capped at 24 seconds. Returns `competitors` (name, rating, reviews, address, Maps `url`, website), `suggested_price_usd` (just under the typical Etsy price) and `trend`, built from real Etsy signals: listings sold in the last day, carts and Bestseller badges. Extras: `price_range_usd`, `typical_price_usd`, `online_competitors` (top Etsy shops, each with a `url`). If Etsy fails it raises, because there's no price without it. If Maps fails it says it couldn't check local shops. **Tested live:** tote bags in San Jose ($18.99, with Micado.bag, Made By Mocha and Makers Market nearby, 12 of 16 sold today) and soy candles in Austin, 17.9 seconds with nothing cached. Google Trends was tried and dropped: its run sat queued for 40 seconds.
- `launchkit/tools/apify.py` now starts the run, waits until the deadline, then stops the run on Apify (so we stop paying) and returns whatever it found so far. Only finished runs are cached.
- `launchkit/tools/apify.py`: `run_actor(actor, input)` runs any Apify actor over plain HTTP (`aiohttp`, no new package) and returns its dataset items. It caches results for 24h in the temp dir, keyed by actor and input (`LAUNCHKIT_CACHE_HOURS=0` turns the cache off), and raises `ApifyError` when there's no token, an HTTP error, a timeout or no results.
- `launchkit/agents/supplier.py`: Alibaba listings via `piotrv1001/alibaba-listings-scraper`, 20 per search, about $0.06. It strips words like "handmade" and "custom" from the search term. The unit cost is the top of Alibaba's price range, the usual price at the minimum order, before shipping. It drops machinery and listings sold by the kilo or metre. The pick is the trusted supplier with the best track record whose first order fits within 60% of the budget. Returns `suppliers` (top 5, each with a source `url`), `unit_cost_usd` and `moq`, and raises when nothing real comes back. **Tested live:** "handmade tote bags" picks a verified canvas tote supplier (4.9 stars from 771 reviews) at $0.69 a unit, minimum 100. "hand-poured soy candles" gives 20 listings in 20 seconds. The contract checks pass and Finance chains off the result. Ranking goes by track record (rating weighted by review count, plus years and verified status), not the lowest price, because the cheapest listing is usually a promo giveaway bag. Alibaba shows no delivery estimate in search results, so `lead_time_days` is `null` rather than a guess.

## Blocked

## Requests for other lanes

- **D:** `README.md` still lists market and supplier as "Stub" (lines 26–27, and line 141 under "Not done yet"). Both work with live data now; your `docs/agents/market.md` and `supplier.md` already describe them correctly.
- **D:** after today's cost cut, those two pages need four numbers changed: Maps reads up to **6** shops (not 10), Etsy **10** listings (not 16), Alibaba **12** listings (not 20), and results are cached for **72 hours** (not a day).
- **A:** please merge https://github.com/stanish28/soccer-aid-sjsu/pull/1 (Demo Supplier quotes about 10% over the researched unit cost, as you asked) together with the `tests/sim.py` edit in its description: $6.50→$6.82, $6.18→$6.48, $32.00→$34.00, $618.00→$648.00, $185.40→$194.40. Merging it alone turns `test_flow` red. Checked: both sims pass with those numbers.

## Notes for everyone

- **A / Finance:** the supplier's `unit_cost_usd` is the Alibaba list price at the minimum order, *before shipping and import duty*. `data["price_note"]` says so. Finance may want a line about shipping.
- **Apify credit:** $0.13 per new product and city, free for repeats within 72 hours. Check what's left with `python -m launchkit.tools.apify`. The machine that runs the submission agents needs `APIFY_TOKEN` in its `.env`. Ask lane B for the token, privately, never in the repo.
- **Market preview speed:** about 18 seconds cold, instant from the cache. Running the demo persona once before recording makes the recording instant.
- Each supplier row also has `first_order_usd`, `fits_budget`, `verified`, `review_score`, `country`, `product`, `image` and `source`, if a card wants them.
