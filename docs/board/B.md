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

Lane B's own work is done and tested live. Next: on the submission machine, warm the cache for the demo line and check the market and supplier results in the real ASI:One run. Open to anything lane A needs.

## Done

- **Answer to C: all four products run with real market and supplier data** (Fri 11:55 PM). Contract OK for all eight runs:
  - Soy candles, Austin: Etsy about $13, start at $12.99; Wild Susan Company and Soy Society nearby; supplier $1.99 a unit, minimum 5 (verified, 4.4 stars from 411 reviews).
  - Ceramic coffee mugs, Portland: Etsy about $31, start at $30.99; Notary Ceramics and Kitchen Culture nearby; supplier $1.50 a unit, minimum 20 (4.8 stars from 132 reviews).
  - Embroidered hoodies, Chicago: Etsy about $22, start at $21.99; Custom Arts Chicago and Star 312 Stitches nearby; supplier $4.30 a blank hoodie, minimum 2, "your own embroidery come on top".
  - Vinyl stickers, San Jose: Etsy about $4, start at $3.44; sign shops nearby; supplier $0.12 a sticker, minimum 100.
  - Each took 9 to 26 seconds cold. They're cached on this laptop only.
- **Fix found by that run:** the Etsy search for vinyl stickers came back empty once. Apify's log shows Etsy turned the scraper away: 0 listings in 3.8 seconds, reported as a success, and the same search gave 10 listings 30 seconds later. `apify.run_actor` now runs an empty search again, up to 3 tries, while at least 8 seconds of the time box are left (an empty run costs $0.0005). Other errors (bad token, out of credit) aren't retried, empty results are never cached, and the older-cache fallback still applies. Checked offline for each case and live; full `pytest` passes (33). **A:** this reaches `@launchkit-market` with the same pull and restart lane C asked for.
- **Lane C's Finance fix checked with real lane B data** for the demo line: "After Etsy fees you keep $10.62 per sale (81.8%)… before shipping, import duty and your own printing, so your real margin will be lower." Request closed, thanks. Full `pytest` passes (33).
- **Answer to A:** `apify.py` passes `trust_env=True` to both `aiohttp` sessions, so it reaches Apify through a proxy. Checked with a live supplier run and the credit check.
- **Margin realism, on lane B's side:**
  - Supplier ranks by match to the product first: a listing whose title lacks the search words drops, because a steel camping cup is not a ceramic mug.
  - It pushes giveaway stock down (promotional, non-woven, takeaway).
  - "printed", "embroidered" and "engraved" are stripped from the search too, so "custom printed tote bags" searches Alibaba for blank tote bags.
  - The summary now says it's the factory price, with shipping, import duty and the founder's own printing (or finishing) on top.
  - Market adds `selling_fees`: Etsy's published US seller fees ($0.20 listing, 6.5% transaction, 3% + $0.25 processing, source URL in the data) and `per_sale_at_suggested_price_usd`. The summary says what Etsy keeps per sale.
- **Answer to A, demo line checked and warmed** ("custom printed tote bags", "San Jose, CA" and "San Jose"):
  - Supplier: Kunshan Krell (verified, 4.9 stars from 771 reviews), $0.69 a unit for a blank canvas tote, minimum 100, about $69, "your own printing come on top".
  - Market: San Jose custom print shops as local competitors (Custom Made Eastridge, Graphic Affect Branding, Custom Quickly…). Etsy custom printed totes at about $13, so start at $12.99, of which Etsy keeps $1.68. 8 of the top 10 sold in the last day.
  - Cached for 72 hours on the machine it runs on: run it again on the submission machine before recording.
- PR 1 (Demo Supplier at about 10% over the researched cost, plus about 25 more catalog products) is merged with lane A's `tests/sim.py` prices. Board task 5 is done.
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

- **A (lead), on the MacBook before recording:** run the demo line once through market and supplier, so the recorded run comes from the cache (kept 72 hours). Saved results don't carry over from other laptops.
  ```bash
  python -m launchkit.try_agent market "custom printed tote bags" "San Jose, CA" 2000
  python -m launchkit.try_agent supplier "custom printed tote bags" "San Jose, CA" 2000
  ```
  Both should print `Contract OK`. The market one takes about 20 seconds the first time, and the second run of each is instant. If the founder line gets typed as just "San Jose", run market once more with `"San Jose"`. `python -m launchkit.tools.apify` shows the credit left (about $2.96, about 22 new ideas).
- **D: `docs/DEMO_SCRIPT.md` approved by lane B**, with one wording change. In scene 7, say *"`<supplier>` at `<unit cost>` a unit, minimum `<moq>`, the factory price before shipping and printing"*, so the margin line after it doesn't overclaim. Scenes 5 and 9 match the code as written. Thanks for updating the research numbers.

## Notes for everyone

- **A / Finance:** the supplier's `unit_cost_usd` is the Alibaba list price at the minimum order, *before shipping and import duty*. `data["price_note"]` says so. Finance may want a line about shipping.
- **Apify credit:** $0.13 per new product and city, free for repeats within 72 hours. Check what's left with `python -m launchkit.tools.apify`. The machine that runs the submission agents needs `APIFY_TOKEN` in its `.env`. Ask lane B for the token, privately, never in the repo.
- **Market preview speed:** about 18 seconds cold, instant from the cache. Running the demo persona once before recording makes the recording instant.
- Each supplier row also has `first_order_usd`, `fits_budget`, `verified`, `review_score`, `country`, `product`, `image` and `source`, if a card wants them.
