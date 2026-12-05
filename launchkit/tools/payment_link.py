"""Buy link: a Stripe Payment Link for the founder's first product. Owner: lane D.

It follows Prepare -> Approve -> Execute -> Verify through the gate in launchkit/actions.py:

    propose(ctx, user, st)     Prepare: builds the approval card from the Launch Kit results.
                               The chat calls it (lane A wires the trigger).
    execute(...)               Execute + Verify: runs only after the founder approves. Creates the
                               link, checks it with Stripe, reports it in the chat and logs it.
    switch_off(ctx, user, st)  Turns the link off again. Needs no approval: it can't move money.

Importing this module registers the executor, so the one import that wires the trigger also makes
the approval work.

Test mode only. The link lives in LaunchKit's own Stripe test account, so buyers' test payments land
there, not with the founder. A live version would create it on the founder's own Stripe account
(Stripe Connect).

Try it alone with a Stripe test key in .env. It creates a real test-mode link, checks it, prints it
and switches it off again:

    python -m launchkit.tools.payment_link --try "Willow Tote: handmade tote bags" 24
"""

import argparse
import asyncio
import logging
import sys
from uuid import uuid4

from launchkit import actions, cards, config, state
from launchkit.models import cents

log = logging.getLogger("launchkit.payment_link")

KIND = "payment_link"
MIN_PRICE_USD = 0.50  # Stripe's smallest card charge in US dollars
MAX_QUANTITY = 10  # buyers choose how many, 1 to this
NAME_LIMIT = 120
TEST_CARD = "4242 4242 4242 4242"
INACTIVE_MESSAGE = "This product isn't for sale right now."


class PaymentLinkError(RuntimeError):
    """A problem the founder can be told about in plain words."""


# --- Stripe (blocking calls; the agent runs them in a thread) -----------------


def _key() -> str:
    """The Stripe key to use, or an error. Refuses live mode and live keys."""
    config.require_test_mode("Stripe payment link")
    key = config.STRIPE_SECRET_KEY
    if not key:
        raise PaymentLinkError("Stripe isn't set up on this deployment.")
    if not key.startswith(("sk_test_", "rk_test_")):
        raise PaymentLinkError("this build only works with a Stripe test key.")
    return key


def _amount(price_usd: float) -> int:
    return int(round(cents(price_usd) * 100))


def create_link(name: str, price_usd: float, job_id: str, attempt: int = 1) -> dict:
    """Create the link. The idempotency key makes a retried request return the same link."""
    import stripe

    link = stripe.PaymentLink.create(
        api_key=_key(),
        idempotency_key=f"launchkit-buy-{job_id}-{_amount(price_usd)}-{attempt}",
        line_items=[{
            "price_data": {"currency": "usd", "unit_amount": _amount(price_usd), "product_data": {"name": name}},
            "quantity": 1,
            "adjustable_quantity": {"enabled": True, "minimum": 1, "maximum": MAX_QUANTITY},
        }],
        after_completion={"type": "hosted_confirmation", "hosted_confirmation": {
            "custom_message": f"Thanks for your order of {name}. This was a test payment: no real money moved."}},
        inactive_message=INACTIVE_MESSAGE,
        metadata={"job_id": job_id, "source": "launchkit"},
    )
    return {"id": link.id, "url": link.url}


def verify_link(link_id: str, price_usd: float) -> list[str]:
    """Ask Stripe what it actually made. An empty list means: test mode, active, at the approved price."""
    import stripe

    key = _key()
    link = stripe.PaymentLink.retrieve(link_id, api_key=key)
    items = link.list_line_items(api_key=key, limit=1)
    item = items.data[0] if items.data else None
    problems = []
    if getattr(link, "livemode", True):
        problems.append("it isn't a test-mode link")
    if not getattr(link, "active", False):
        problems.append("it isn't active")
    price = getattr(item, "price", None)
    if price is None or price.unit_amount != _amount(price_usd) or price.currency != "usd":
        problems.append("its price doesn't match what you approved")
    return problems


def deactivate(link_id: str) -> None:
    import stripe

    stripe.PaymentLink.modify(link_id, api_key=_key(), active=False)


def _explain(exc: Exception) -> str:
    """Words for the founder. Never echoes a raw Stripe error, which can name the key."""
    if isinstance(exc, PaymentLinkError):
        return str(exc)
    if type(exc).__module__.startswith("stripe"):
        return getattr(exc, "user_message", None) or "Stripe didn't accept the request."
    if isinstance(exc, RuntimeError) and "live mode" in str(exc):
        return "this build only runs in test mode."
    return "something went wrong on my side."


# --- Prepare --------------------------------------------------------------------


def _data(st: dict, task: str) -> dict:
    result = (st.get("results") or {}).get(task) or {}
    return (result.get("data") or {}) if result.get("ok") else {}


def offer(st: dict) -> tuple[str, list[tuple[str, str]], dict] | str:
    """The approval card for this founder, or the reason there can't be one yet. No network."""
    existing = st.get("buy_link") or {}
    if existing.get("active"):
        return f"You already have a Buy link: {existing['url']}"
    if st.get("stage") != "ready":
        return "I can make a Buy link once your Launch Kit is ready."
    brief = st.get("brief") or {}
    # The finance agent's price; the market agent's suggestion if finance didn't finish.
    raw = _data(st, "finance").get("price_usd") or _data(st, "market").get("suggested_price_usd")
    try:
        price = cents(float(raw))
    except (TypeError, ValueError):
        price = 0.0
    if price < MIN_PRICE_USD:
        return ("I need a selling price before I can make a Buy link, and neither your finances nor the "
                "market preview finished with one.")
    product = str(brief.get("product") or "your product").strip()
    brand = str(_data(st, "brand").get("name") or "").strip()
    name = (f"{brand}: {product}" if brand else product[:1].upper() + product[1:])[:NAME_LIMIT]
    rows = [
        ("Product", name),
        ("Price", f"${price:,.2f} each. Buyers choose 1 to {MAX_QUANTITY}."),
        ("Payments go to", "LaunchKit's Stripe account, in test mode. A live version would pay your own Stripe account."),
        ("Money moved now", "None. Buyers pay later through the link."),
        ("Can it be undone", "Yes. The link can be switched off at any time. Payments already made would need a refund."),
        ("Mode", f"Test mode. Pay with card {TEST_CARD}. No real money moves."),
    ]
    payload = {"job_id": st.get("job_id"), "name": name, "price_usd": price}
    return f"Create a Buy link for {name}", rows, payload


async def propose(ctx, user: str, st: dict) -> None:
    """Show the approval card, or say why there isn't one. The chat trigger calls this."""
    got = offer(st)
    if isinstance(got, str):
        await ctx.send(user, cards.text_message(got))
        return
    title, rows, payload = got
    await actions.propose(ctx, user, st, KIND, title, rows, payload, approve_label="Approve and create link")


# --- Execute and verify -----------------------------------------------------------


@actions.executor(KIND)
async def execute(ctx, user: str, st: dict, payload: dict) -> None:
    """Runs only after the founder approves. Never raises: every outcome is told and logged."""
    name, price = payload["name"], payload["price_usd"]
    if payload.get("job_id") != st.get("job_id"):
        await ctx.send(user, cards.text_message("That approval was for an earlier Launch Kit, so I didn't use it."))
        return
    existing = st.get("buy_link") or {}
    if existing.get("active"):
        await ctx.send(user, cards.text_message(f"You already have a Buy link: {existing['url']}"))
        return
    attempt = int(st.get("buy_link_attempts") or 0) + 1
    st["buy_link_attempts"] = attempt
    try:
        link = await asyncio.to_thread(create_link, name, price, payload["job_id"], attempt)
        problems = await asyncio.to_thread(verify_link, link["id"], price)
        if problems:
            await asyncio.to_thread(deactivate, link["id"])
            raise PaymentLinkError(f"Stripe made a link, but {' and '.join(problems)}, so I switched it off.")
    except Exception as exc:
        log.exception("Buy link failed")
        reason = _explain(exc)
        state.log_action(st, f"Tried to create a Buy link for {name}", f"Failed: {reason}", approved=True)
        await ctx.send(user, cards.text_message(
            f"I couldn't create the Buy link: {reason} Nothing was charged. You can ask me to try again."))
        return
    st["buy_link"] = {**link, "name": name, "price_usd": price, "active": True}
    state.log_action(st, f"Created a Buy link for {name} at ${price:,.2f}",
                     f"Stripe confirmed it's active and in test mode: {link['url']}", approved=True)
    await ctx.send(user, cards.text_message(
        f"Your Buy link is live: {link['url']}\n"
        f"Anyone who opens it can buy {name} for ${price:,.2f} each. It's in test mode, so pay with card "
        f"{TEST_CARD}, any future date and any CVC. No real money moves."))


async def switch_off(ctx, user: str, st: dict) -> None:
    """Turn the Buy link off. No approval needed: switching off can't move money."""
    link = st.get("buy_link") or {}
    if not link.get("active"):
        await ctx.send(user, cards.text_message("You don't have an active Buy link."))
        return
    try:
        await asyncio.to_thread(deactivate, link["id"])
    except Exception as exc:
        log.exception("Switching off the Buy link failed")
        await ctx.send(user, cards.text_message(f"I couldn't switch off the Buy link: {_explain(exc)}"))
        return
    link["active"] = False
    state.log_action(st, f"Switched off the Buy link for {link.get('name', 'your product')}",
                     f"Anyone opening it now sees: \"{INACTIVE_MESSAGE}\"")
    await ctx.send(user, cards.text_message("Done. Your Buy link is switched off and can't take payments."))


# --- Try it alone -------------------------------------------------------------------


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--try", dest="try_it", action="store_true", required=True,
                        help="create a real test-mode link, check it, then switch it off")
    parser.add_argument("name")
    parser.add_argument("price", type=float)
    args = parser.parse_args()
    try:
        # A fresh id each run, so the idempotency key never hands back an earlier, switched-off link.
        link = create_link(args.name[:NAME_LIMIT], args.price, f"try-{uuid4().hex[:8]}")
        print(f"Created {link['id']}: {link['url']}")
        problems = verify_link(link["id"], args.price)
        print("Checked: OK" if not problems else "Checked: " + "; ".join(problems))
        deactivate(link["id"])
        print("Switched it off again.")
        return 0 if not problems else 1
    except Exception as exc:
        print(f"FAILED: {_explain(exc)} ({type(exc).__name__})")
        return 1


if __name__ == "__main__":
    sys.exit(main())
