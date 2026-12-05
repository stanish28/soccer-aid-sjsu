# LaunchKit Supplier: wholesale suppliers with unit cost and minimum order

![tag:innovationlab](https://img.shields.io/badge/innovationlab-3D8BD3)
![tag:hackathon](https://img.shields.io/badge/hackathon-5F43F1)

A specialist agent inside LaunchKit. Given a product and a budget, it searches real Alibaba listings and recommends the supplier to start with, with a unit cost and minimum order the other LaunchKit agents build on.

**To use it, chat with LaunchKit (`@launchkit`) in ASI:One.** This agent doesn't chat. It only answers task requests from the orchestrator.

## What it does

- Turns the product into a wholesale search term: "custom printed tote bags" becomes "tote bags", because the founder adds the printing.
- Reads up to 12 Alibaba listings through the Apify actor `piotrv1001/alibaba-listings-scraper`. Results are cached for 72 hours.
- Keeps only listings priced in US dollars, sold in countable units such as pieces, sets or pairs (not by the kilo or metre), with a clear unit price and minimum order. It drops machinery and bulk lots whose unit price is more than a quarter of the budget.
- Uses the top of each listing's price range as the unit cost at the minimum order.
- Ranks suppliers: first order within 60% of the budget first, then how well the listing title matches the product (a steel camping cup isn't a ceramic mug), then real stock over giveaway stock (promotional, non-woven, takeaway), then trusted ones (verified, well reviewed, or three or more years on Alibaba), then by track record, then by price.
- Returns the top five, one listing per supplier, each with a link to the listing.

## Input and output

It receives a `TaskRequest` with the founder's brief:

```json
{"task": "supplier",
 "brief": {"product": "custom printed tote bags", "location": "San Jose, CA", "budget_usd": 2000, "sales_channel": "online"}}
```

It replies with a `TaskResult`. Its `data` holds:

| Key | What it is |
|---|---|
| `suppliers` | Up to five suppliers, best first, each with `name`, `unit_cost_usd`, `moq`, `first_order_usd`, `url` and trust details |
| `unit_cost_usd` | Unit cost of the recommended supplier. The finance agent uses it |
| `moq` | Minimum order of the recommended supplier. The finance agent and the first order use it |
| `price_note` | That prices are before shipping and import duty |

## Limitations

- Prices are Alibaba factory prices at the minimum order, before shipping, import duty and anything the founder adds, such as printing. The summary says so.
- Alibaba only, for now.
- If no listing has a clear unit price and minimum order, it reports that the step didn't finish rather than guessing.

## About

Part of LaunchKit, built at SJSU Fetch-a-thon 2026. Source: [github.com/stanish28/soccer-aid-sjsu](https://github.com/stanish28/soccer-aid-sjsu)
