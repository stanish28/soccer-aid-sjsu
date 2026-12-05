"""Demo Supplier: a SIMULATED factory agent, so LaunchKit has a supplier agent to buy from.

Prices are made up: about 10% over the buyer's researched unit cost when the request carries one,
otherwise from the table below. Nothing here is a real factory. It shows the flow a real supplier's
agent would run: quote, one round of negotiation, purchase order, deposit via the Payment Protocol.
"""

from datetime import date, timedelta
from uuid import uuid4

from uagents import Agent, Context, Protocol
from uagents_core.contrib.protocols.payment import (
    CancelPayment,
    CommitPayment,
    CompletePayment,
    Funds,
    RejectPayment,
    RequestPayment,
    payment_protocol_spec,
)

from launchkit import config
from launchkit.models import CounterOffer, OrderConfirmed, PurchaseOrder, Quote, QuoteRequest, cents, deposit_due

NAME = "Demo Supplier (simulated)"
# keyword in the product -> list price per unit at the smallest order size
CATALOG = [("tote", 6.50), ("handbag", 18.00), ("bag", 12.00), ("candle", 3.20), ("shirt", 5.40), ("jewel", 4.00),
           ("earring", 2.80), ("necklace", 4.50), ("mug", 3.60), ("sticker", 0.35), ("soap", 1.90), ("hoodie", 14.00),
           ("hat", 4.80), ("cap", 4.80), ("sock", 1.70), ("scrunch", 0.60), ("notebook", 2.40), ("journal", 3.10),
           ("phone case", 2.20), ("keychain", 0.90), ("print", 1.50), ("pillow", 6.00), ("blanket", 11.00),
           ("plant", 3.00), ("pot", 2.50), ("sauce", 2.10), ("cookie", 0.80), ("coffee", 6.50), ("tea", 4.20)]
DEFAULT_PRICE = 8.00
RESEARCH_MARKUP = 1.10  # quote about 10% over the buyer's researched unit cost, so the haggle lands near it
FLOOR = 0.93  # never sells below 93% of list
DEPOSIT_PERCENT = 30.0
LEAD_TIME_DAYS = 21

agent = Agent(**config.agent_kwargs("demo_supplier"))
rfq = Protocol(name="SupplierRFQ", version="0.1.0")
payments = Protocol(spec=payment_protocol_spec, role="seller")


def list_price(product: str, quantity: int, reference: float | None = None) -> float:
    """Price per unit for this order. A researched unit cost (already a minimum-order price) beats the table."""
    if reference and reference > 0:
        return max(cents(reference * RESEARCH_MARKUP), 0.01)
    base = next((price for key, price in CATALOG if key in product.lower()), DEFAULT_PRICE)
    discount = 0.08 if quantity >= 500 else 0.04 if quantity >= 250 else 0.0
    return cents(base * (1 - discount))


def answer_counter(list_unit_price: float, offered: float) -> tuple[float, str]:
    """Accept anything at or above the floor; otherwise hold at the floor."""
    floor = cents(list_unit_price * FLOOR)
    if offered >= list_unit_price:
        return list_unit_price, "Happy to confirm at list price."
    if offered >= floor:
        return cents(offered), "We can do that."
    return floor, "That is below our cost at this volume. This is our best price."


def _deal(ctx: Context, deal_id: str) -> dict | None:
    value = ctx.storage.get(f"deal:{deal_id}")
    return value if isinstance(value, dict) else None


@rfq.on_message(QuoteRequest, replies=Quote)
async def on_quote_request(ctx: Context, sender: str, msg: QuoteRequest):
    quantity = max(1, msg.quantity)
    price = list_price(msg.product, quantity, msg.reference_unit_price_usd)
    ctx.storage.set(f"deal:{msg.deal_id}", {"buyer": sender, "product": msg.product, "quantity": quantity,
                                            "list": price, "agreed": None, "stage": "quoted"})
    await ctx.send(sender, Quote(deal_id=msg.deal_id, supplier_name=NAME, product=msg.product, quantity=quantity,
                                 unit_price_usd=price, deposit_percent=DEPOSIT_PERCENT,
                                 lead_time_days=LEAD_TIME_DAYS,
                                 note=("Simulated quote, about 10% over your researched unit cost."
                                       if msg.reference_unit_price_usd else "Simulated list price for this quantity.")))


@rfq.on_message(CounterOffer, replies=Quote)
async def on_counter(ctx: Context, sender: str, msg: CounterOffer):
    deal = _deal(ctx, msg.deal_id)
    if not deal or deal["buyer"] != sender:
        return
    price, note = answer_counter(deal["list"], msg.unit_price_usd)
    deal.update(agreed=price, stage="final")
    ctx.storage.set(f"deal:{msg.deal_id}", deal)
    await ctx.send(sender, Quote(deal_id=msg.deal_id, supplier_name=NAME, product=deal["product"],
                                 quantity=deal["quantity"], unit_price_usd=price, deposit_percent=DEPOSIT_PERCENT,
                                 lead_time_days=LEAD_TIME_DAYS, final=True, note=note))


@agent.on_message(PurchaseOrder)
async def on_purchase_order(ctx: Context, sender: str, msg: PurchaseOrder):
    deal = _deal(ctx, msg.deal_id)
    if not deal or deal["buyer"] != sender or deal["stage"] != "final":
        return
    deposit = deposit_due(deal["agreed"], deal["quantity"], DEPOSIT_PERCENT)
    # The order must match what we quoted, to the cent.
    if (msg.quantity != deal["quantity"] or abs(msg.unit_price_usd - deal["agreed"]) > 0.001
            or abs(msg.deposit_usd - deposit) > 0.001):
        ctx.logger.warning(f"deal {msg.deal_id}: purchase order does not match the quote, ignoring")
        return
    deal.update(stage="awaiting_deposit", deposit=deposit)
    ctx.storage.set(f"deal:{msg.deal_id}", deal)
    await ctx.send(sender, RequestPayment(
        accepted_funds=[Funds(currency="USD", amount=f"{deposit:.2f}", payment_method="test")],
        recipient=ctx.agent.address,
        deadline_seconds=600,
        reference=msg.deal_id,
        description=f"{DEPOSIT_PERCENT:.0f}% deposit for {deal['quantity']} x {deal['product']} (test funds)",
    ))


@payments.on_message(CommitPayment)
async def on_commit(ctx: Context, sender: str, msg: CommitPayment):
    deal = _deal(ctx, msg.reference or "")
    if not deal or deal["buyer"] != sender or deal["stage"] != "awaiting_deposit":
        await ctx.send(sender, CancelPayment(transaction_id=msg.transaction_id, reason="No order is waiting for this deposit."))
        return
    if msg.funds.payment_method != "test" or msg.funds.currency != "USD" or msg.funds.amount != f"{deal['deposit']:.2f}":
        await ctx.send(sender, CancelPayment(transaction_id=msg.transaction_id, reason="Deposit does not match the order."))
        return
    order_ref = f"PO-{uuid4().hex[:8].upper()}"
    deal.update(stage="confirmed", order_ref=order_ref, transaction_id=msg.transaction_id)
    ctx.storage.set(f"deal:{msg.reference}", deal)
    await ctx.send(sender, CompletePayment(transaction_id=msg.transaction_id))
    await ctx.send(sender, OrderConfirmed(deal_id=msg.reference, order_ref=order_ref, deposit_usd=deal["deposit"],
                                          ship_by=(date.today() + timedelta(days=LEAD_TIME_DAYS)).isoformat()))


@payments.on_message(RejectPayment)
async def on_reject(ctx: Context, sender: str, msg: RejectPayment):
    ctx.logger.info(f"buyer rejected the deposit request: {msg.reason}")


agent.include(rfq, publish_manifest=not config.LOCAL)
agent.include(payments, publish_manifest=not config.LOCAL)

if __name__ == "__main__":
    agent.run()
