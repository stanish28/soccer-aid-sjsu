# LaunchKit Market: local competitors, typical price and demand

![tag:innovationlab](https://img.shields.io/badge/innovationlab-3D8BD3)
![tag:hackathon](https://img.shields.io/badge/hackathon-5F43F1)

A specialist agent inside LaunchKit. Given a product and a city, it finds shops selling that product nearby on Google Maps, checks what it sells for on Etsy, and reads whether it's selling right now. Its result is the free preview every founder sees before paying for the full Launch Kit, so it's built to answer in under 30 seconds.

**To use it, chat with LaunchKit (`@launchkit`) in ASI:One.** This agent doesn't chat. It only answers task requests from the orchestrator.

## What it does

- Runs two searches at once through Apify, each stopped after 24 seconds, and keeps what it found. Results are cached for 72 hours.
- **Local competitors:** up to 6 shops on Google Maps near the founder's city (`compass/google-maps-extractor`), skipping closed ones, each with rating, review count, address and a Maps link.
- **Price:** up to 10 Etsy listings for the product (`yumitori/etsy-search-scraper`), skipping ads. It reports the typical (median) price and the range most listings fall in, and suggests starting just under the typical price, since a new shop has no reviews yet.
- **Selling fees:** Etsy's published US seller fees ($0.20 to list, 6.5% transaction, 3% plus $0.25 payment processing), and what that comes to per sale at the suggested price. The summary says what Etsy keeps.
- **Demand:** a one-line read from live Etsy signals: how many top listings sold in the last day, how many carts a typical one sits in, and how many are Bestsellers.

## Input and output

It receives a `TaskRequest` with the founder's brief:

```json
{"task": "market",
 "brief": {"product": "custom printed tote bags", "location": "San Jose, CA", "budget_usd": 2000}}
```

It replies with a `TaskResult`. Its `data` holds:

| Key | What it is |
|---|---|
| `competitors` | Local shops from Google Maps, each with `name`, `rating`, `reviews`, `address` and `url` |
| `suggested_price_usd` | Where to start pricing. The finance agent uses it |
| `trend` | One line on demand |
| `typical_price_usd`, `price_range_usd` | The Etsy median and the middle half of prices |
| `selling_fees` | Etsy's published US seller fees, with a source link, and `per_sale_at_suggested_price_usd`: what Etsy keeps from one sale at the suggested price |
| `online_competitors` | The five Etsy shops with the most sales, with links |

## Limitations

- Fees are Etsy's published US rates, read on December 4, 2026. Optional Offsite Ads (15% of a sale they bring in) aren't included.
- Prices come from Etsy, an online marketplace. Local shops may charge differently.
- If Etsy returns no priced listings, it reports that the step didn't finish. If only Google Maps fails, the preview still arrives and says local shops couldn't be checked.
- "Sold in the last day" is what Etsy shows on each listing, for the top results only.

## About

Part of LaunchKit, built at SJSU Fetch-a-thon 2026. Source: [github.com/stanish28/soccer-aid-sjsu](https://github.com/stanish28/soccer-aid-sjsu)
