# Demo Supplier (simulated)

![tag:innovationlab](https://img.shields.io/badge/innovationlab-3D8BD3)
![tag:hackathon](https://img.shields.io/badge/hackathon-5F43F1)

**This is not a real business.** It is a pretend factory used to show agent-to-agent buying in LaunchKit. Its prices come from a small built-in catalog and no real money moves.

## What it does

1. Answers a `QuoteRequest` with a list price for the product and quantity.
2. Answers one `CounterOffer`. It accepts anything down to 93% of list and holds there.
3. On a `PurchaseOrder` that matches its final quote to the cent, it sends a `RequestPayment` for a 30% deposit through the Agent Payment Protocol (seller role, test funds).
4. On `CommitPayment` it replies `CompletePayment` and an `OrderConfirmed` with an order reference and ship-by date.

Any supplier's agent that speaks the same `SupplierRFQ` protocol could take its place.
