"""The Buy link action (launchkit/tools/payment_link.py) against a fake Stripe. Owner: lane D.

Covers the approval gate end to end: propose -> approve -> create -> verify -> report, plus every
refusal (replay, decline, old job, live mode, live key, no key) and Stripe failures. No network.

Run: python -m pytest tests/test_payment_link.py
"""

import asyncio
import json
import types

import pytest

from launchkit import actions, config
from launchkit.tools import payment_link as pl

USER = "agent1qfounder"


# --- A fake Stripe, installed only for these tests ----------------------------------


class FakeStripeError(Exception):
    def __init__(self, message, user_message=None):
        super().__init__(message)
        self.user_message = user_message


FakeStripeError.__module__ = "stripe._error"  # how payment_link recognises a Stripe error


class FakeStripe:
    def __init__(self):
        self.calls = []
        self.links = {}
        self.livemode = False
        self.wrong_amount = None
        self.fail_create = None
        stripe = self

        class PaymentLink:
            @staticmethod
            def create(**params):
                stripe.calls.append(("create", params))
                if stripe.fail_create:
                    raise stripe.fail_create
                amount = params["line_items"][0]["price_data"]["unit_amount"]
                if stripe.wrong_amount is not None:
                    amount = stripe.wrong_amount
                link_id = f"plink_{len(stripe.links) + 1}"
                price = types.SimpleNamespace(unit_amount=amount, currency="usd")
                link = types.SimpleNamespace(
                    id=link_id, url=f"https://buy.stripe.com/test_{link_id}", livemode=stripe.livemode, active=True,
                    list_line_items=lambda **q: types.SimpleNamespace(data=[types.SimpleNamespace(price=price)]))
                stripe.links[link_id] = link
                return link

            @staticmethod
            def retrieve(link_id, **params):
                stripe.calls.append(("retrieve", params))
                return stripe.links[link_id]

            @staticmethod
            def modify(link_id, **params):
                stripe.calls.append(("modify", params))
                stripe.links[link_id].active = params.get("active", True)
                return stripe.links[link_id]

        self.module = types.SimpleNamespace(PaymentLink=PaymentLink, StripeError=FakeStripeError)

    def created(self):
        return [params for kind, params in self.calls if kind == "create"]


@pytest.fixture
def stripe(monkeypatch):
    fake = FakeStripe()
    monkeypatch.setitem(__import__("sys").modules, "stripe", fake.module)
    monkeypatch.setattr(config, "LIVE_MODE", False)
    monkeypatch.setattr(config, "STRIPE_SECRET_KEY", "sk_test_fake")
    return fake


class Ctx:
    """The part of a uagents Context the tool uses: send() and a logger."""

    logger = __import__("logging").getLogger("test_payment_link")

    def __init__(self):
        self.sent = []

    async def send(self, to, msg):
        self.sent.append(msg)

    def texts(self):
        return [c.text for m in self.sent for c in m.content if getattr(c, "type", "") == "text"]

    def cards(self):
        return [json.loads(c.metadata["card_payload"])
                for m in self.sent for c in m.content if getattr(c, "type", "") == "metadata"]


def kit(**overrides) -> dict:
    """A founder whose Launch Kit is ready."""
    st = {"stage": "ready", "job_id": "job1", "log": [], "pending_action": None,
          "brief": {"product": "custom printed tote bags", "location": "San Jose, CA", "budget_usd": 2000},
          "results": {"finance": {"ok": True, "data": {"price_usd": 24.0}},
                      "brand": {"ok": True, "data": {"name": "Willow Tote"}},
                      "market": {"ok": True, "data": {"suggested_price_usd": 23.99}}}}
    st.update(overrides)
    return st


def propose_and_approve(st: dict) -> Ctx:
    ctx = Ctx()

    async def go():
        await pl.propose(ctx, USER, st)
        if st.get("pending_action"):
            await actions.resolve(ctx, USER, st, True, st["pending_action"]["id"])

    asyncio.run(go())
    return ctx


# --- Prepare ------------------------------------------------------------------------


def test_no_card_before_the_kit_is_ready(stripe):
    ctx = Ctx()
    asyncio.run(pl.propose(ctx, USER, kit(stage="working")))
    assert "once your Launch Kit is ready" in ctx.texts()[0] and not ctx.cards()


def test_needs_a_price_of_at_least_50_cents(stripe):
    st = kit()
    st["results"]["finance"]["ok"] = st["results"]["market"]["ok"] = False
    assert "need a selling price" in pl.offer(st)
    st = kit()
    st["results"]["finance"]["data"]["price_usd"] = 0.3
    assert isinstance(pl.offer(st), str)


def test_falls_back_to_the_market_price(stripe):
    st = kit()
    st["results"]["finance"]["ok"] = False
    assert pl.offer(st)[2]["price_usd"] == 23.99


def test_card_states_amount_recipient_and_undo(stripe):
    ctx = Ctx()
    asyncio.run(pl.propose(ctx, USER, kit()))
    card = ctx.cards()[0]
    rows = {r["label"]: r["value"] for r in card["summary_rows"]}
    assert card["title"] == "Create a Buy link for Willow Tote: custom printed tote bags"
    assert "$24.00" in rows["Price"]
    assert {"Payments go to", "Money moved now", "Can it be undone", "Mode"} <= rows.keys()
    assert not stripe.calls  # nothing happens before approval


# --- Execute and verify -------------------------------------------------------------


def test_approval_creates_checks_and_reports_the_link(stripe):
    st = kit()
    ctx = propose_and_approve(st)
    params = stripe.created()[0]
    assert params["line_items"][0]["price_data"]["unit_amount"] == 2400
    assert params["api_key"] == "sk_test_fake"
    assert params["idempotency_key"] == "launchkit-buy-job1-2400-1"
    assert params["metadata"] == {"job_id": "job1", "source": "launchkit"}
    assert {kind for kind, _ in stripe.calls} >= {"retrieve"}  # verified with Stripe
    assert st["buy_link"]["active"] and st["buy_link"]["url"].startswith("https://buy.stripe.com/test_")
    assert ctx.texts()[-1].startswith("Your Buy link is live: https://buy.stripe.com/test_")
    assert st["log"][-1]["approved"] is True and st["pending_action"] is None


def test_replay_and_second_link_are_refused(stripe):
    st = kit()
    propose_and_approve(st)
    ctx = Ctx()
    asyncio.run(actions.resolve(ctx, USER, st, True, "anything"))
    assert "nothing waiting" in ctx.texts()[0]
    ctx = Ctx()
    asyncio.run(pl.propose(ctx, USER, st))
    assert "already have a Buy link" in ctx.texts()[0]
    assert len(stripe.created()) == 1


def test_switch_off_then_a_new_link_gets_a_new_idempotency_key(stripe):
    st = kit()
    propose_and_approve(st)
    ctx = Ctx()
    asyncio.run(pl.switch_off(ctx, USER, st))
    assert ("modify", {"api_key": "sk_test_fake", "active": False}) in stripe.calls
    assert st["buy_link"]["active"] is False and "Switched off" in st["log"][-1]["what"]
    propose_and_approve(st)
    assert stripe.created()[-1]["idempotency_key"].endswith("-2")


def test_decline_creates_nothing(stripe):
    st, ctx = kit(), Ctx()

    async def go():
        await pl.propose(ctx, USER, st)
        await actions.resolve(ctx, USER, st, False, st["pending_action"]["id"])

    asyncio.run(go())
    assert not stripe.created() and st["log"][-1]["approved"] is False


def test_approval_from_an_earlier_kit_is_refused(stripe):
    st, ctx = kit(), Ctx()

    async def go():
        await pl.propose(ctx, USER, st)
        st["job_id"] = "job2"
        await actions.resolve(ctx, USER, st, True, st["pending_action"]["id"])

    asyncio.run(go())
    assert "earlier Launch Kit" in ctx.texts()[-1] and not stripe.created()


# --- Failures: told plainly, logged, never raised ------------------------------------


def test_stripe_error_is_explained_without_echoing_the_key(stripe):
    stripe.fail_create = FakeStripeError("Invalid API Key provided: sk_test_****fake")
    st = kit()
    text = propose_and_approve(st).texts()[-1]
    assert text.startswith("I couldn't create the Buy link: Stripe didn't accept the request.")
    assert "sk_test" not in text
    assert "Failed" in st["log"][-1]["result"] and not st.get("buy_link")


@pytest.mark.parametrize("problem, words", [("livemode", "isn't a test-mode link"),
                                            ("wrong_amount", "price doesn't match")])
def test_a_link_that_fails_the_check_is_switched_off(stripe, problem, words):
    if problem == "livemode":
        stripe.livemode = True
    else:
        stripe.wrong_amount = 999
    st = kit()
    text = propose_and_approve(st).texts()[-1]
    assert words in text and stripe.calls[-1][0] == "modify" and not st.get("buy_link")


@pytest.mark.parametrize("setting, value, words", [("LIVE_MODE", True, "test mode"),
                                                   ("STRIPE_SECRET_KEY", "sk_live_x", "test key"),
                                                   ("STRIPE_SECRET_KEY", "", "isn't set up")])
def test_live_mode_live_keys_and_no_key_never_reach_stripe(stripe, monkeypatch, setting, value, words):
    monkeypatch.setattr(config, setting, value)
    text = propose_and_approve(kit()).texts()[-1]
    assert words in text and not stripe.calls
