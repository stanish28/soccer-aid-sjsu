"""The Orchestrator: the only agent the founder talks to in ASI:One.

Stages: new -> intake -> review -> preview -> offer -> awaiting_payment -> working -> ready.
It asks, confirms, hands work to the specialists, and runs actions only after an approval card.
"""

import asyncio
import re
import time
from datetime import datetime, timezone
from uuid import uuid4

from uagents import Agent, Context, Protocol
from uagents_core.contrib.protocols.chat import ChatAcknowledgement, ChatMessage, chat_protocol_spec
from uagents_core.contrib.protocols.payment import (
    CancelPayment,
    CommitPayment,
    CompletePayment,
    Funds,
    RejectPayment,
    RequestPayment,
    payment_protocol_spec,
)

from launchkit import actions, cards, config, intake, state
from launchkit.models import (
    Brief,
    CounterOffer,
    OrderConfirmed,
    PurchaseOrder,
    Quote,
    QuoteRequest,
    TaskRequest,
    TaskResult,
    cents,
    deposit_due,
    order_total,
)
from launchkit.tools import payment_link, stripe_kit  # importing payment_link registers its executor

agent = Agent(**config.agent_kwargs("orchestrator"))
chat = Protocol(spec=chat_protocol_spec)
kit_sales = Protocol(spec=payment_protocol_spec, role="seller")  # the founder pays us for the kit
purchasing = Protocol(spec=payment_protocol_spec, role="buyer")  # we pay suppliers for the founder

# task -> tasks whose results it builds on
PLAN: dict[str, list[str]] = {
    "market": [],
    "supplier": [],
    "brand": [],
    "finance": ["market", "supplier"],
    "website": ["brand"],
    "social": ["brand"],
}
PREVIEW_TASK = "market"  # runs free, before the founder pays
LABELS = {"market": "Market", "supplier": "Suppliers", "finance": "Finances",
          "brand": "Brand", "website": "Website", "social": "Social kit"}
DEFAULT_ORDER_QUANTITY = 100

WELCOME = ("I'm LaunchKit. Tell me what you want to start and I'll research the market, find suppliers, "
           "work out the numbers, and put your brand and website online.")
GREETINGS = {"hi", "hello", "hey", "start", "help", "what can you do", "what can you do?"}
RESTART = {"restart", "start over", "reset", "new idea"}
_YES = re.compile(r"\b(yes|yep|yeah|confirm\w*|approv\w*|correct|go ahead|looks (good|right)|start)\b")
_NO = re.compile(r"\b(no|nope|cancel\w*|reject\w*|declin\w*|edit\w*|change\w*|wrong)\b")
_LOG = re.compile(r"what have you done|action log|what did you do")
_DEAL = re.compile(r"\b(supplier quote|get a quote|negotiat\w*|order from)\b")
_PAID = re.compile(r"\bpaid\b|\bpayment (is |went )?(done|through|complete\w*)\b")
_PAY_PAGE = re.compile(r"\b(link|page)\b|not? (show|see|load|appear|work)|n't (show|see|load|appear|work)|nothing (show|appear|happen)")
_UNLOCK = re.compile(r"\b(unlock\w*|pay|buy|purchase|checkout|retry|full (launch )?kit)\b")
_LATER = re.compile(r"\b(not now|later|maybe)\b")
_MENTION = re.compile(r"^\s*(@[\w.-]+[\s,:]*)+")  # "@launchkit I want to sell..." must not put the mention in the brief
_BUY_OFF = re.compile(r"\b(turn|switch)\w* off\b.*\bbuy link\b|\b(remove|disable|deactivate)\b.*\bbuy link\b")
_BUY = re.compile(r"\b(buy link|buy button|payment link|take payments|checkout link)\b")

_background: set[asyncio.Task] = set()


def says_yes(low: str) -> bool:
    return bool(_YES.search(low)) and not _NO.search(low)


def says_no(low: str) -> bool:
    return bool(_NO.search(low))


async def say(ctx: Context, user: str, text: str) -> None:
    await ctx.send(user, cards.text_message(text))


# --- Intake and review -------------------------------------------------------


async def send_intake(ctx: Context, user: str, st: dict, note: str) -> None:
    st["stage"] = "intake"
    await ctx.send(user, cards.card_message(
        f"{note}\nFill in the card, or reply with what you'll sell, your city and your budget.",
        "custom", cards.intake_form(st.get("draft") or {})))


async def send_review(ctx: Context, user: str, st: dict, brief: Brief) -> None:
    st["brief"] = brief.model_dump()
    st["stage"] = "review"
    await ctx.send(user, cards.card_message(
        f"Here's what I have: {brief.product} in {brief.location}, ${brief.budget_usd:,.0f} budget, "
        f"selling {brief.sales_channel.replace('_', ' ')}. Reply **yes** to start, or tell me what to change.",
        "review", cards.brief_review(brief)))


async def take_brief(ctx: Context, user: str, st: dict, text: str, sel: dict) -> None:
    """Fold a form submission or a free-text reply into the draft, then review it or ask for the rest."""
    draft = dict(st.get("draft") or {})
    if sel.get("action") == "submit_brief":
        draft.update({k: sel[k] for k in intake.FIELDS if sel.get(k) not in (None, "")})
    else:
        draft = await intake.guess(text, draft)
        st["idea"] = st.get("idea") or text
    st["draft"] = draft
    brief, missing = intake.to_brief(st.get("idea") or text, draft)
    if brief:
        await send_review(ctx, user, st, brief)
    else:
        await send_intake(ctx, user, st, f"I still need your {', '.join(missing)}.")


# --- Running the specialists -------------------------------------------------


def settled(st: dict, task: str) -> bool:
    return task in st["results"]


async def dispatch(ctx: Context, user: str, st: dict, task: str, extra: dict | None = None) -> None:
    st["pending"][task] = time.time()
    inputs = {dep: st["results"][dep]["data"] for dep in PLAN[task] if st["results"][dep]["ok"]}
    inputs.update(extra or {})
    await ctx.send(config.address(task), TaskRequest(
        job_id=st["job_id"], task=task, brief=Brief(**st["brief"]), inputs=inputs))
    watchdog = asyncio.create_task(_watchdog(ctx, user, st["job_id"], task))
    _background.add(watchdog)
    watchdog.add_done_callback(_background.discard)


async def _watchdog(ctx: Context, user: str, job_id: str, task: str) -> None:
    """Move on without a specialist that never answers, so one failure can't hang the chat."""
    await asyncio.sleep(config.TASK_TIMEOUT)
    st = state.load(ctx, user)
    if st.get("job_id") == job_id and task in st.get("pending", {}):
        await record(ctx, user, st, TaskResult(job_id=job_id, task=task, ok=False, error="timed out"))
        state.save(ctx, user, st)


async def advance(ctx: Context, user: str, st: dict) -> None:
    """Start every task whose inputs are ready; deliver the kit once all are settled."""
    for task, deps in PLAN.items():
        if settled(st, task) or task in st["pending"]:
            continue
        if task != PREVIEW_TASK and not st["paid"]:
            continue
        if all(settled(st, dep) for dep in deps):
            await dispatch(ctx, user, st, task)
    if st["stage"] == "working" and all(settled(st, task) for task in PLAN):
        await deliver_kit(ctx, user, st)


async def record(ctx: Context, user: str, st: dict, res: TaskResult) -> None:
    st["pending"].pop(res.task, None)
    if res.task == "website" and st.pop("site_update", False):
        url = (res.data or {}).get("url") if res.ok else ""
        if url:
            st["results"]["website"] = {"ok": True, "summary": res.summary, "data": res.data, "error": ""}
            state.log_action(st, "Added a Shop button to your website", f"It opens your Buy link. Site: {url}")
            await say(ctx, user, f"Your website now has a Shop button that opens your Buy link: {url}")
        else:
            await say(ctx, user, "I couldn't add the Shop button to your website this time. "
                                 "Your Buy link still works on its own, and your site is unchanged.")
        return
    st["results"][res.task] = {"ok": res.ok, "summary": res.summary, "data": res.data, "error": res.error}
    label = LABELS[res.task]
    if res.task == PREVIEW_TASK and st["stage"] == "preview":
        await offer_kit(ctx, user, st, res)
    elif res.ok:
        await say(ctx, user, f"**{label}** done. {res.summary}")
    else:
        await say(ctx, user, f"**{label}** didn't finish ({res.error}). I'll carry on without it.")
    await advance(ctx, user, st)


def section_text(st: dict, task: str) -> str:
    result = st["results"][task]
    return result["summary"] if result["ok"] else f"Not available ({result['error']})."


async def deliver_kit(ctx: Context, user: str, st: dict) -> None:
    st["stage"] = "ready"
    brief = Brief(**st["brief"])
    sections = [(LABELS[task], section_text(st, task)) for task in LABELS]
    website_url = (st["results"]["website"]["data"] or {}).get("url", "") if st["results"]["website"]["ok"] else ""
    done = sum(1 for task in PLAN if st["results"][task]["ok"])
    # Each part was posted as it landed and the card repeats them all, so the text stays short.
    plain = f"Your site is live: {website_url}\n\n" if website_url else ""
    link = st.get("buy_link") or {}
    buy_url = link.get("url", "") if link.get("active") else ""
    # Offer the Buy link only when it could work: Stripe is set up and the kit has a price.
    can_sell = bool(config.STRIPE_SECRET_KEY) and not buy_url and not isinstance(payment_link.offer(st), str)
    hint = "Say **get a supplier quote** to order stock from the simulated demo supplier"
    if can_sell:
        hint += ", **create a buy link** to take payments"
    elif buy_url:
        plain += f"Your Buy link: {buy_url}\n\n"
    await ctx.send(user, cards.card_message(
        f"Your Launch Kit is ready ({done} of {len(PLAN)} parts finished). It's all in the card below.\n\n{plain}"
        f"{hint}, or **what have you done so far?** for the action log.",
        "custom", cards.launch_kit(brief, sections, website_url, can_sell=can_sell, buy_url=buy_url)))


async def add_shop_button(ctx: Context, user: str, st: dict) -> None:
    """A Buy link was just created: rebuild the site so its Shop button opens it."""
    site = st["results"].get("website") or {}
    if not site.get("ok") or not (site.get("data") or {}).get("url") or "website" in st["pending"]:
        return  # no live site to update
    st["site_update"] = True
    link = st["buy_link"]
    await dispatch(ctx, user, st, "website", extra={
        "buy_url": link["url"], "buy_price_usd": link.get("price_usd"), "buy_name": link.get("name", "")})
    await say(ctx, user, "Adding a Shop button to your website that opens the Buy link. One moment.")


# --- Selling the kit (we are the seller) -------------------------------------


async def offer_kit(ctx: Context, user: str, st: dict, preview: TaskResult) -> None:
    lead = (f"Free preview of your market: {preview.summary}" if preview.ok
            else f"I couldn't run the free market preview ({preview.error}).")
    if not stripe_kit.configured():
        # No Stripe keys on this deployment: say so plainly and build the kit rather than block.
        st.update(paid=True, stage="working")
        state.log_action(st, "Launch Kit unlocked", "No payment taken: Stripe isn't configured on this deployment.")
        await say(ctx, user, f"{lead}\nPayments aren't set up on this deployment, so I'm building your "
                             "full Launch Kit now at no charge.")
        return
    # The checkout is its own step: ASI:One replaces the text of a turn that ends in a payment request,
    # so a preview sent together with the checkout never reaches the founder.
    st["stage"] = "offer"
    await ctx.send(user, cards.card_message(
        f"{lead}\n\nThe full Launch Kit (suppliers, finances, brand, website, social kit) is "
        f"${config.KIT_PRICE_USD:,.0f}, one time. Reply **unlock** and I'll open the checkout.",
        "review", cards.kit_offer(config.KIT_PRICE_USD, test_mode=not config.LIVE_MODE)))


async def open_checkout(ctx: Context, user: str, st: dict) -> None:
    try:
        checkout = await asyncio.to_thread(
            stripe_kit.create_checkout, user, st["job_id"], f"Launch Kit for {st['brief']['product']}")
    except Exception as exc:
        ctx.logger.exception("could not create the Stripe checkout")
        st["stage"] = "payment_failed"
        await say(ctx, user, f"I couldn't open the checkout ({exc}). Reply **retry** to try again.")
        return
    st.update(checkout=checkout, stage="awaiting_payment")
    await say(ctx, user, f"Opening the ${config.KIT_PRICE_USD:,.0f} checkout. I'll start as soon as it's paid. "
                         "If no checkout shows up, say **payment link**.")
    await ctx.send(user, kit_payment_request(ctx, st))


def kit_payment_request(ctx: Context, st: dict) -> RequestPayment:
    return RequestPayment(
        accepted_funds=[Funds(currency="USD", amount=f"{config.KIT_PRICE_USD:.2f}", payment_method="stripe")],
        recipient=ctx.agent.address,
        deadline_seconds=1800,
        reference=st["job_id"],
        description=f"LaunchKit Launch Kit (${config.KIT_PRICE_USD:,.0f}, one time)",
        metadata={"stripe": st["checkout"], "service": "launch_kit"},
    )


@kit_sales.on_message(CommitPayment)
async def on_kit_paid(ctx: Context, sender: str, msg: CommitPayment):
    st = state.load(ctx, sender)
    checkout = st.get("checkout") or {}
    # Only the checkout we created for this founder's current job counts, and only once.
    if st.get("stage") != "awaiting_payment" or msg.transaction_id != checkout.get("id"):
        await ctx.send(sender, CancelPayment(transaction_id=msg.transaction_id,
                                             reason="This payment doesn't match an open Launch Kit checkout."))
        return
    try:
        paid = await asyncio.to_thread(stripe_kit.verify_paid, msg.transaction_id, st["job_id"])
    except Exception:
        ctx.logger.exception("could not verify the Stripe payment")
        paid = False
    if not paid:
        await ctx.send(sender, CancelPayment(transaction_id=msg.transaction_id,
                                             reason="Stripe hasn't confirmed this payment yet. Please finish the checkout."))
        return
    await ctx.send(sender, CompletePayment(transaction_id=msg.transaction_id))
    await kit_unlocked(ctx, sender, st, msg.transaction_id)
    state.save(ctx, sender, st)


async def kit_unlocked(ctx: Context, user: str, st: dict, reference: str) -> None:
    """Stripe has confirmed the payment: start the paid work."""
    st.update(paid=True, stage="working", checkout=None, pay_page=None)
    state.log_action(st, f"Took payment for the Launch Kit (${config.KIT_PRICE_USD:,.0f})",
                     f"Stripe confirmed it, reference {reference}.", approved=True)
    await say(ctx, user, "Payment received, thank you. Your agents are starting now. I'll post each result as it lands.")
    await advance(ctx, user, st)


async def send_payment_page(ctx: Context, user: str, st: dict) -> None:
    """The chat didn't show the checkout: give the founder an ordinary Stripe link to the same $49 purchase."""
    page = st.get("pay_page")
    if not page:
        try:
            page = await asyncio.to_thread(stripe_kit.create_payment_page, user, st["job_id"],
                                           f"Launch Kit for {st['brief']['product']}")
        except Exception:
            ctx.logger.exception("could not create the Stripe payment page")
            await say(ctx, user, "I couldn't open a payment page just now. Say **payment link** to try again.")
            return
        st["pay_page"] = page
    await say(ctx, user, f"Pay on Stripe's own page: {page['url']}\n"
                         "It's test mode, so no real money moves. Tell me **paid** when you're done and I'll check with Stripe.")


async def check_kit_payment(ctx: Context, user: str, st: dict) -> None:
    """The founder says they paid. Believe Stripe, not the chat: check both of our own sessions for this job."""
    sessions = [(st.get("pay_page") or {}).get("id"), (st.get("checkout") or {}).get("id")]
    for session_id in filter(None, sessions):
        try:
            if await asyncio.to_thread(stripe_kit.verify_paid, session_id, st["job_id"]):
                await kit_unlocked(ctx, user, st, session_id)
                return
        except Exception:
            ctx.logger.exception("could not verify the Stripe payment")
    await say(ctx, user, "Stripe hasn't confirmed a payment for your Launch Kit yet, so I haven't started. "
                         "Finish the checkout and tell me **paid**, or say **payment link** for a link to pay.")


@kit_sales.on_message(RejectPayment)
async def on_kit_declined(ctx: Context, sender: str, msg: RejectPayment):
    st = state.load(ctx, sender)
    if st.get("stage") == "awaiting_payment":
        await say(ctx, sender, "No problem, I haven't charged you. Reply **pay** whenever you want the full Launch Kit.")


# --- Buying from a supplier's agent (we are the buyer) ------------------------


def supplier_address() -> str:
    """Any supplier agent that speaks SupplierRFQ; the demo one unless SUPPLIER_AGENT_ADDRESS is set."""
    import os
    return os.getenv("SUPPLIER_AGENT_ADDRESS") or config.address("demo_supplier")


async def start_deal(ctx: Context, user: str, st: dict) -> None:
    deal = st.get("deal") or {}
    if deal.get("stage") in {"quoting", "countered", "awaiting_approval", "ordered", "deposit_sent"}:
        await say(ctx, user, "A supplier order is already in progress. I'll update you as soon as they answer.")
        return
    supplier_data = st["results"]["supplier"]["data"] if st["results"]["supplier"]["ok"] else {}
    quantity = int(supplier_data.get("moq") or DEFAULT_ORDER_QUANTITY)
    deal_id = uuid4().hex[:10]
    st["deal"] = {"id": deal_id, "stage": "quoting", "supplier": supplier_address(), "quantity": quantity}
    state.link_job(ctx, deal_id, user)
    researched = supplier_data.get("unit_cost_usd")
    await ctx.send(supplier_address(), QuoteRequest(
        deal_id=deal_id, product=st["brief"]["product"], quantity=quantity,
        reference_unit_price_usd=float(researched) if researched else None))
    await say(ctx, user, f"Asking the Demo Supplier's agent (simulated) for a quote on {quantity} units. One moment.")


def deal_for(ctx: Context, deal_id: str, sender: str) -> tuple[str, dict, dict] | None:
    """The founder, their state and the deal, but only if this message really comes from that deal's supplier."""
    user = state.user_for_job(ctx, deal_id)
    if not user:
        return None
    st = state.load(ctx, user)
    deal = st.get("deal") or {}
    if deal.get("id") != deal_id or deal.get("supplier") != sender:
        return None
    return user, st, deal


@agent.on_message(Quote)
async def on_quote(ctx: Context, sender: str, quote: Quote):
    found = deal_for(ctx, quote.deal_id, sender)
    if not found:
        return
    user, st, deal = found
    if not quote.final and deal["stage"] == "quoting":
        counter = cents(quote.unit_price_usd * (1 - config.NEGOTIATION_TARGET))
        deal.update(stage="countered", first_price=quote.unit_price_usd, supplier_name=quote.supplier_name)
        await ctx.send(sender, CounterOffer(deal_id=quote.deal_id, unit_price_usd=counter, quantity=quote.quantity))
        await say(ctx, user, f"{quote.supplier_name} quoted ${quote.unit_price_usd:.2f} per unit. "
                             f"I'm countering at ${counter:.2f}.")
    elif quote.final and deal["stage"] == "countered":
        total = order_total(quote.unit_price_usd, quote.quantity)
        deposit = deposit_due(quote.unit_price_usd, quote.quantity, quote.deposit_percent)
        saved = cents((deal["first_price"] - quote.unit_price_usd) * quote.quantity)
        deal.update(stage="awaiting_approval", unit_price=quote.unit_price_usd, quantity=quote.quantity,
                    total=total, deposit=deposit)
        await actions.propose(ctx, user, st, "supplier_po", f"Order {quote.quantity} units from {quote.supplier_name}", [
            ("Supplier", quote.supplier_name),
            ("Product", quote.product),
            ("Unit price", f"${quote.unit_price_usd:.2f} (first quote ${deal['first_price']:.2f}, saves ${saved:,.2f})"),
            ("Order total", f"${total:,.2f}"),
            ("Deposit due now", f"${deposit:,.2f} ({quote.deposit_percent:.0f}%)"),
            ("Delivery", f"about {quote.lead_time_days} days after the deposit"),
            ("Money", "Test funds only. No real money moves."),
            ("Can it be undone", "The purchase order can't be recalled once sent. The deposit is test funds, so there is "
                                 "nothing to refund. A real deposit would need the supplier to refund it."),
        ], {"deal_id": quote.deal_id}, approve_label="Approve and pay deposit",
            brief=f"{quote.quantity} units at ${quote.unit_price_usd:.2f} each, ${total:,.2f} in total. "
                  f"A ${deposit:,.2f} deposit goes to {quote.supplier_name} now, in test funds, so no real money moves. "
                  "The order can't be recalled once it's sent. The card has every detail.")
    state.save(ctx, user, st)


@actions.executor("supplier_po")
async def send_purchase_order(ctx: Context, user: str, st: dict, payload: dict) -> None:
    deal = st.get("deal") or {}
    if deal.get("id") != payload["deal_id"] or deal.get("stage") != "awaiting_approval":
        await say(ctx, user, "That quote is no longer open. Say **get a supplier quote** for a fresh one.")
        return
    deal["stage"] = "ordered"
    state.log_action(st, f"Sent a purchase order to {deal['supplier_name']} for {deal['quantity']} units "
                         f"at ${deal['unit_price']:.2f}", "Waiting for their deposit request.", approved=True)
    await ctx.send(deal["supplier"], PurchaseOrder(
        deal_id=deal["id"], product=st["brief"]["product"], quantity=deal["quantity"],
        unit_price_usd=deal["unit_price"], deposit_usd=deal["deposit"]))
    await say(ctx, user, "Purchase order sent. Paying the deposit as soon as the supplier requests it.")


@purchasing.on_message(RequestPayment)
async def on_deposit_request(ctx: Context, sender: str, msg: RequestPayment):
    found = deal_for(ctx, msg.reference or "", sender)
    if not found:
        await ctx.send(sender, RejectPayment(reason="No open order matches this payment request."))
        return
    user, st, deal = found
    approved = f"{deal.get('deposit', 0):.2f}"
    funds = next((f for f in msg.accepted_funds if f.currency == "USD" and f.payment_method == "test"), None)
    # Pay only the exact deposit the founder approved, only once, and only in test funds.
    if deal["stage"] != "ordered" or funds is None or funds.amount != approved:
        state.log_action(st, f"Refused a payment request from {deal.get('supplier_name', 'the supplier')}",
                         f"It did not match the ${approved} deposit you approved.")
        await ctx.send(sender, RejectPayment(reason="Amount or method differs from the approved deposit."))
        await say(ctx, user, "The supplier asked for a payment that doesn't match what you approved, so I refused it.")
        state.save(ctx, user, st)
        return
    config.require_test_mode("Supplier deposit")
    transaction_id = f"test_{uuid4().hex[:16]}"
    deal.update(stage="deposit_sent", transaction_id=transaction_id)
    state.log_action(st, f"Paid the ${approved} deposit to {deal['supplier_name']}",
                     f"Test funds, transaction {transaction_id}.", approved=True)
    state.save(ctx, user, st)
    await ctx.send(sender, CommitPayment(funds=funds, recipient=msg.recipient, transaction_id=transaction_id,
                                         reference=deal["id"], description=msg.description))


@purchasing.on_message(CompletePayment)
async def on_deposit_complete(ctx: Context, sender: str, msg: CompletePayment):
    ctx.logger.info(f"supplier acknowledged deposit {msg.transaction_id}")


@purchasing.on_message(CancelPayment)
async def on_deposit_cancelled(ctx: Context, sender: str, msg: CancelPayment):
    ctx.logger.warning(f"supplier cancelled payment {msg.transaction_id}: {msg.reason}")


@agent.on_message(OrderConfirmed)
async def on_order_confirmed(ctx: Context, sender: str, msg: OrderConfirmed):
    found = deal_for(ctx, msg.deal_id, sender)
    if not found:
        return
    user, st, deal = found
    if deal["stage"] != "deposit_sent" or abs(msg.deposit_usd - deal["deposit"]) > 0.001:
        return
    deal.update(stage="confirmed", order_ref=msg.order_ref, ship_by=msg.ship_by)
    state.log_action(st, f"Verified the order with {deal['supplier_name']}",
                     f"Confirmed as {msg.order_ref}, ships by {msg.ship_by}.")
    state.save(ctx, user, st)
    await say(ctx, user, f"Order confirmed by {deal['supplier_name']}: reference **{msg.order_ref}**, "
                         f"{deal['quantity']} units at ${deal['unit_price']:.2f}, deposit ${deal['deposit']:,.2f} "
                         f"received, ships by {msg.ship_by}.")


# --- Results from the specialists ---------------------------------------------


@agent.on_message(TaskResult)
async def on_task_result(ctx: Context, sender: str, res: TaskResult):
    user = state.user_for_job(ctx, res.job_id)
    if not user or res.task not in PLAN or sender != config.address(res.task):
        return
    st = state.load(ctx, user)
    # Ignore answers for an old job, or ones that arrive after we already gave up waiting.
    if st.get("job_id") != res.job_id or res.task not in st.get("pending", {}):
        return
    await record(ctx, user, st, res)
    state.save(ctx, user, st)


# --- The chat ---------------------------------------------------------------


@chat.on_message(ChatMessage)
async def on_chat(ctx: Context, sender: str, msg: ChatMessage):
    await ctx.send(sender, ChatAcknowledgement(timestamp=datetime.now(timezone.utc), acknowledged_msg_id=msg.msg_id))
    text = _MENTION.sub("", msg.text()).strip()
    if not text:
        return  # session start/end markers
    st = state.load(ctx, sender)
    sel = cards.parse_selection(text)
    action = sel.get("action", "")
    low = "" if sel else text.lower()

    if action == "restart" or low in RESTART:
        st = state.reset(ctx, sender)
        await send_intake(ctx, sender, st, "Starting fresh. " + WELCOME)
    elif action == "show_log" or _LOG.search(low):
        await say(ctx, sender, state.format_log(st))
    else:
        await STAGES[st.get("stage", "new")](ctx, sender, st, text, sel, low)
    state.save(ctx, sender, st)


async def stage_new(ctx, user, st, text, sel, low):
    if low in GREETINGS:
        await send_intake(ctx, user, st, WELCOME)
        return
    st["idea"] = text
    st["draft"] = await intake.guess(text)
    brief, _ = intake.to_brief(text, st["draft"])
    if brief:
        await send_review(ctx, user, st, brief)
    else:
        await send_intake(ctx, user, st, WELCOME + " I've filled in what I caught from your message.")


async def stage_intake(ctx, user, st, text, sel, low):
    await take_brief(ctx, user, st, text, sel)


async def stage_review(ctx, user, st, text, sel, low):
    action = sel.get("action", "")
    if action == "confirm_brief" or says_yes(low):
        job_id = uuid4().hex[:10]
        st.update(job_id=job_id, results={}, pending={}, paid=False, stage="preview", deal=None, pending_action=None)
        state.link_job(ctx, job_id, user)
        await say(ctx, user, "Great. First a free look at your local market. This takes a minute.")
        await advance(ctx, user, st)
    else:
        # "Edit", or a free-text correction such as "make the budget 3000".
        current = {k: st["brief"][k] for k in intake.FIELDS}
        st["draft"] = dict(current) if action == "edit_brief" else await intake.guess(text, current)
        if st["draft"] == current:
            await send_intake(ctx, user, st, "No problem, change anything below.")
        else:
            await take_brief(ctx, user, st, "", {"action": "submit_brief"})


async def stage_preview(ctx, user, st, text, sel, low):
    await say(ctx, user, "Still working on your market preview. I'll post it here as soon as it's back.")


async def stage_offer(ctx, user, st, text, sel, low):
    action = sel.get("action", "")
    if action == "decline_kit" or (not action and (says_no(low) or _LATER.search(low))):
        await say(ctx, user, "No problem, nothing was charged. Your free preview stays above. "
                             "Say **unlock** whenever you want the full Launch Kit.")
    elif action == "unlock_kit" or says_yes(low) or _UNLOCK.search(low):
        await open_checkout(ctx, user, st)
    else:
        await show_offer(ctx, user, st)


async def show_offer(ctx, user, st):
    preview = st["results"][PREVIEW_TASK]
    st["stage"] = "preview"
    await offer_kit(ctx, user, st, TaskResult(job_id=st["job_id"], task=PREVIEW_TASK, ok=preview["ok"],
                                              summary=preview["summary"], error=preview["error"]))


async def stage_awaiting_payment(ctx, user, st, text, sel, low):
    if _PAID.search(low):
        await check_kit_payment(ctx, user, st)
    elif _PAY_PAGE.search(low):
        await send_payment_page(ctx, user, st)
    else:
        await say(ctx, user, f"Your Launch Kit is waiting on the ${config.KIT_PRICE_USD:,.0f} checkout. Here it is again. "
                             "If no checkout shows up, say **payment link**.")
        await ctx.send(user, kit_payment_request(ctx, st))


async def stage_payment_failed(ctx, user, st, text, sel, low):
    await open_checkout(ctx, user, st)


async def stage_working(ctx, user, st, text, sel, low):
    done = [LABELS[t] for t in PLAN if settled(st, t)]
    waiting = [LABELS[t] for t in PLAN if not settled(st, t)]
    await say(ctx, user, f"Still building. Done: {', '.join(done) or 'nothing yet'}. "
                         f"Working on: {', '.join(waiting)}.")


def _has_buy_link(st: dict) -> bool:
    return bool((st.get("buy_link") or {}).get("active"))


async def stage_ready(ctx, user, st, text, sel, low):
    action = sel.get("action", "")
    had_link = _has_buy_link(st)
    if action in {"approve", "reject"}:
        await actions.resolve(ctx, user, st, action == "approve", sel.get("id"))
    elif st.get("pending_action") and (says_yes(low) or says_no(low)):
        await actions.resolve(ctx, user, st, says_yes(low))
    elif action == "start_deal" or _DEAL.search(low):
        await start_deal(ctx, user, st)
    elif action == "buy_link_off" or _BUY_OFF.search(low):
        await payment_link.switch_off(ctx, user, st)
    elif action == "buy_link" or _BUY.search(low):
        await payment_link.propose(ctx, user, st)
    else:
        await deliver_kit(ctx, user, st)
    if not had_link and _has_buy_link(st):
        await add_shop_button(ctx, user, st)


STAGES = {
    "new": stage_new,
    "intake": stage_intake,
    "review": stage_review,
    "preview": stage_preview,
    "offer": stage_offer,
    "awaiting_payment": stage_awaiting_payment,
    "payment_failed": stage_payment_failed,
    "working": stage_working,
    "ready": stage_ready,
}


@chat.on_message(ChatAcknowledgement)
async def on_ack(ctx: Context, sender: str, msg: ChatAcknowledgement):
    pass


agent.include(chat, publish_manifest=not config.LOCAL)
agent.include(kit_sales, publish_manifest=not config.LOCAL)
agent.include(purchasing, publish_manifest=not config.LOCAL)

if __name__ == "__main__":
    print(f"Orchestrator address: {agent.address}")
    agent.run()
