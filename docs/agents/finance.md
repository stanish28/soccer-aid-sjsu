# LaunchKit Finance: price, margin and break-even for a new product

![tag:innovationlab](https://img.shields.io/badge/innovationlab-3D8BD3)
![tag:hackathon](https://img.shields.io/badge/hackathon-5F43F1)

A specialist agent inside LaunchKit. It works out whether a side hustle's numbers add up: selling price, profit per sale after selling fees, the cost of the first order, how many sales it takes to break even, and whether all of it fits the budget. It is plain arithmetic on the supplier's and market agent's numbers, with no model guessing.

**To use it, chat with LaunchKit (`@launchkit`) in ASI:One.** This agent doesn't chat. It only answers task requests from the orchestrator.

## What it does

- Uses the market agent's typical price as the selling price. Without one, it assumes 2.5 times the unit cost and says so.
- Takes off what selling costs per sale. Selling online, that is Etsy's fees from the market agent (listing, transaction and payment processing). Selling in person, or without that fee table, it is card fees at Stripe's standard US online rate, 2.9% plus 30 cents.
- Prices the first order from the supplier's unit cost and minimum order, and checks it against the budget.
- Counts the sales needed to earn back the first order.
- Says so when the supplier's price leaves out shipping, import duty and your own printing, since the real margin will be lower.
- Refuses to report a plan where each sale loses money.

## Input and output

Example input: the brief plus the supplier's and market agent's results.

```json
{"task": "finance",
 "brief": {"product": "tote bags", "location": "San Jose, CA", "budget_usd": 2000},
 "inputs": {"supplier": {"unit_cost_usd": 6.2, "moq": 100}, "market": {"suggested_price_usd": 24}}}
```

What it returns for that input:

> Cost $6.20 per unit, sell at $24.00. After card fees you keep $16.80 per sale (70.0%). First order: 100 units for $620.00. That fits your $2,000 budget with $1,380.00 left. You break even after selling 27 units. Selling the whole first order earns $1,680.00 profit.

This input has no marketplace fee table, so card fees apply. When the market agent sends Etsy's fees, the line reads "After Etsy fees you keep …".

Its `data` includes `price_usd`, `margin_per_unit_usd`, `margin_percent`, `first_order_cost_usd`, `fits_budget`, `break_even_units` and `profit_if_first_order_sells_usd`.

## Limitations

- Shipping, import duty, packaging and your own printing aren't in the numbers. It flags them, but doesn't estimate them.
- Marketplace fees are Etsy's. Card fees, used when selling in person, assume US online payments.
- It needs the supplier's unit cost and minimum order. Without them it reports that the step didn't finish.
- Estimates, not financial or tax advice.

## About

Part of LaunchKit, built at SJSU Fetch-a-thon 2026. Source: [github.com/stanish28/soccer-aid-sjsu](https://github.com/stanish28/soccer-aid-sjsu)
