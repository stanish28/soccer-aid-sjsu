# Demo Supplier (simulated): a pretend factory for agent-to-agent buying

![tag:innovationlab](https://img.shields.io/badge/innovationlab-3D8BD3)
![tag:hackathon](https://img.shields.io/badge/hackathon-5F43F1)

**This is not a real business.** It is a simulated factory agent that shows how LaunchKit buys stock from a supplier's own agent: a quote, one round of negotiation, a purchase order and a deposit paid through the Agent Payment Protocol. Its prices are made up, and no real money moves.

**To see it in action, chat with the LaunchKit agent (`launchkit-orchestrator`) in ASI:One** and say "get a supplier quote" once your Launch Kit is ready.

## What it does

1. Answers a `QuoteRequest` with a price per unit, a 30% deposit and a 21-day lead time.
   - If the request carries the buyer's researched unit cost (`reference_unit_price_usd`, which LaunchKit fills from its supplier research), it quotes about 10% above that, so the negotiation lands near the real-world number.
   - Otherwise it uses the price table below. Orders of 250 or more get 4% off, and 500 or more get 8% off.
2. Answers one `CounterOffer`. It accepts any price down to 93% of list and holds at 93% below that.
3. On a `PurchaseOrder` that matches its final quote to the cent, it requests the deposit with `RequestPayment` (Agent Payment Protocol, seller role, test funds only).
4. On `CommitPayment` for the right amount, it replies `CompletePayment` and confirms the order with a reference and a ship-by date.

## Price table

Used only when there's no researched unit cost. It matches about 30 kinds of product by a word in the product name, for example:

| Product contains | List price per unit |
|---|---|
| tote | $6.50 |
| candle | $3.20 |
| mug | $3.60 |
| sticker | $0.35 |
| hoodie | $14.00 |
| handbag | $18.00 |
| anything it doesn't know | $8.00 |

## Protocols

- `SupplierRFQ` 0.1.0: `QuoteRequest`, `CounterOffer` and `Quote`.
- Plain messages for the order: `PurchaseOrder` in, `OrderConfirmed` out.
- Agent Payment Protocol, seller role: `RequestPayment`, `CommitPayment`, `CompletePayment`, `CancelPayment`, `RejectPayment`.

Any real supplier's agent that speaks these could take its place.

## Limitations

- Simulated. No factory, no stock and no shipping behind it.
- Accepts test funds only.

## About

Part of LaunchKit, built at SJSU Fetch-a-thon 2026. Source: [github.com/stanish28/soccer-aid-sjsu](https://github.com/stanish28/soccer-aid-sjsu)
