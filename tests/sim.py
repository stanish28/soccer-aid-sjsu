"""Plays a founder against every agent in one process, the way ASI:One would talk to the orchestrator.

Run: python -m tests.sim paid   (or: free, or: page for the pay-by-link fallback)
Nothing leaves the machine: no mailbox, fake LLM, fake Stripe. Exits 0 when the whole flow checks out.
"""

import json
import os
import sys
import tempfile
import threading

SCENARIO = sys.argv[1] if len(sys.argv) > 1 else "paid"
os.environ.update(LAUNCHKIT_LOCAL="1", TASK_TIMEOUT="4", ASI1_API_KEY="", VERCEL_TOKEN="", LIVE_MODE="false",
                  STRIPE_SECRET_KEY="sk_test_sim" if SCENARIO != "free" else "",
                  STRIPE_PUBLISHABLE_KEY="pk_test_sim" if SCENARIO != "free" else "")
os.chdir(tempfile.mkdtemp(prefix="launchkit-sim-"))  # agent storage files land here

from uagents import Agent, Bureau, Context, Protocol  # noqa: E402
from uagents_core.contrib.protocols.chat import (  # noqa: E402
    ChatAcknowledgement, ChatMessage, MetadataContent, TextContent, chat_protocol_spec)
from uagents_core.contrib.protocols.payment import (  # noqa: E402
    CancelPayment, CommitPayment, CompletePayment, RequestPayment, payment_protocol_spec)

from launchkit import config, llm  # noqa: E402
from launchkit.agents import brand, demo_supplier, finance, orchestrator, website  # noqa: E402
from launchkit.models import TaskRequest  # noqa: E402
from launchkit.tools import payment_link, stripe_kit, vercel  # noqa: E402
from launchkit.worker import make_worker  # noqa: E402


# --- Fakes -----------------------------------------------------------------

async def fake_chat_json(system: str, user: str, max_tokens: int = 0):
    if "name small consumer brands" in system:
        return {"options": [{"name": "Willow Tote", "tagline": "Bags that carry your week."},
                            {"name": "Santa Clara Canvas", "tagline": "Made down the street."}],
                "colors": ["#FAF7F2", "#1F2933", "#C2410C"]}
    if "landing page copy" in system:
        return {"headline": "Totes made to be used", "subhead": "Hand-cut canvas from San Jose.",
                "features": [{"title": "Sturdy", "text": "Double-stitched handles."}] * 3, "about": "A small studio."}
    return None  # intake falls back to its own parsing


llm.chat_json = fake_chat_json


async def no_domain_lookups(domains):  # keep the simulation off the network
    return [{"domain": d, "available": None} for d in domains]


brand.check_domains = no_domain_lookups
stripe_kit.create_checkout = lambda user, job_id, description: {
    "id": "cs_test_good", "checkout_session_id": "cs_test_good", "client_secret": "secret",
    "publishable_key": "pk_test_sim", "currency": "usd", "amount_cents": "4900", "ui_mode": "embedded"}
stripe_kit.create_payment_page = lambda user, job_id, description: {
    "id": "cs_test_page", "url": "https://checkout.stripe.com/c/pay/cs_test_page"}
paid_sessions = set() if SCENARIO == "page" else {"cs_test_good"}  # what "Stripe" says has been paid
stripe_kit.verify_paid = lambda transaction_id, job_id: transaction_id in paid_sessions


deployed: list[str] = []  # every page the website agent put "online"
links: dict = {"made": [], "off": []}

if SCENARIO == "paid":  # the paid run also has hosting and a Buy link; the free run has neither
    async def fake_deploy(name: str, html: str) -> str:
        deployed.append(html)
        return "https://willow-tote.vercel.app"

    def fake_create_link(name, price_usd, job_id, attempt=1):
        links["made"].append((name, price_usd))
        return {"id": "plink_sim", "url": "https://buy.stripe.com/test_sim"}

    vercel.configured = lambda: True
    vercel.deploy_site = fake_deploy
    payment_link.create_link = fake_create_link
    payment_link.verify_link = lambda link_id, price_usd: []
    payment_link.deactivate = lambda link_id: links["off"].append(link_id)


async def fake_market(ctx, brief, inputs):
    return ("3 tote sellers nearby, typical price $24.", {"competitors": [], "suggested_price_usd": 24.0})


async def fake_supplier(ctx, brief, inputs):
    return ("Best option: $6.20 per unit, minimum 100.", {"suppliers": [], "unit_cost_usd": 6.20, "moq": 100})


market_agent = make_worker("market", fake_market)
supplier_agent = make_worker("supplier", fake_supplier)
silent_social = Agent(**config.agent_kwargs("social"))  # never answers, to exercise the timeout


@silent_social.on_message(TaskRequest)
async def swallow(ctx: Context, sender: str, msg: TaskRequest):
    pass


# --- The scripted founder --------------------------------------------------

user = Agent(name="founder", seed="launchkit-sim-founder", agentverse="http://127.0.0.1:9")
chat = Protocol(spec=chat_protocol_spec)
pay = Protocol(spec=payment_protocol_spec, role="buyer")
TARGET = orchestrator.agent.address
seen: dict = {"texts": [], "step": 0, "cancelled": [], "request": None}


def fail(why: str):
    print("SIM FAILED:", why, "\n", json.dumps(seen, indent=1, default=str)[:4000], flush=True)
    os._exit(1)


# A conversation that stalls should say where, not just hang until the test runner kills it.
_stall = threading.Timer(60, lambda: fail(f"stalled at step {seen['step']}"))
_stall.daemon = True
_stall.start()


async def send(ctx: Context, text: str):
    await ctx.send(TARGET, ChatMessage(content=[TextContent(text)]))


@user.on_event("startup")
async def begin(ctx: Context):
    seen["step"] = 1
    await send(ctx, "@launchkit I want to sell custom printed tote bags in San Jose with $2,000")


@chat.on_message(ChatAcknowledgement)
async def on_ack(ctx: Context, sender: str, msg: ChatAcknowledgement):
    pass


@chat.on_message(ChatMessage)
async def on_message(ctx: Context, sender: str, msg: ChatMessage):
    await ctx.send(sender, ChatAcknowledgement(acknowledged_msg_id=msg.msg_id))
    text = msg.text()
    meta = next((c.metadata for c in msg.content if isinstance(c, MetadataContent)), None)
    kind = meta["card_kind"] if meta else None
    payload = json.loads(meta["card_payload"]) if meta else {}
    seen["texts"].append(text)
    step = seen["step"]

    if step == 1 and kind == "custom":
        fields = {c["name"]: c.get("default") for c in payload["root"]["children"] if c["type"] == "input"}
        if fields.get("location") != "San Jose" or fields.get("budget_usd") != "2000" or fields.get("product"):
            fail(f"intake form prefill wrong: {fields}")
        seen["step"] = 2
        await send(ctx, json.dumps({"action": "submit_brief", "product": "custom printed tote bags",
                                    "location": "San Jose, CA", "budget_usd": "2000", "sales_channel": "online"}))
    elif step == 2 and kind == "review":
        rows = {r["label"]: r["value"] for r in payload["summary_rows"]}
        if rows != {"Selling": "custom printed tote bags", "Where": "San Jose, CA", "Budget": "$2,000", "Channel": "Online"}:
            fail(f"review card wrong: {rows}")
        seen["step"] = 3
        await send(ctx, "The user confirmed the brief.")  # planner-style prose instead of JSON
    elif step == 3 and kind == "review" and payload["title"].startswith("Unlock"):
        # The free preview and the price come first; the checkout opens only when the founder asks.
        rows = {r["label"]: r["value"] for r in payload["summary_rows"]}
        if "Free preview of your market" not in text or rows.get("Price") != "$49, one time" or "test mode" not in rows.get("Paid with", ""):
            fail(f"kit offer wrong: {text!r} {rows}")
        seen["offer"] = text
        seen["step"] = 3.05
        await send(ctx, "Unlock for $49" if SCENARIO == "page" else json.dumps(payload["approve_cta"]["selection"]))
    elif step == 3 and SCENARIO == "free" and "at no charge" in text:
        seen["step"] = 4
    elif step == 3.05 and SCENARIO == "page" and "checkout.stripe.com/c/pay/cs_test_page" in text:
        seen["page_offer"] = text
        seen["step"] = 3.1
        await send(ctx, "paid")  # claims to have paid before paying; Stripe disagrees
    elif step == 3.1 and "hasn't confirmed" in text:
        seen["early_claim_refused"] = True
        paid_sessions.add("cs_test_page")  # now the founder really pays on Stripe's page
        seen["step"] = 3.2
        await send(ctx, "ok I've paid now")
    elif step == 3.2 and "Payment received" in text:
        seen["step"] = 4
    elif step == 4 and kind == "custom" and payload["root"]["title"] == "Your Launch Kit":
        seen["kit"] = text + "\n" + "\n".join(c.get("value", "") for c in payload["root"]["children"] if c["type"] == "text")
        seen["kit_buttons"] = [c["label"] for c in payload["root"]["children"][-1]["children"]]
        seen["step"] = 5
        await send(ctx, json.dumps({"action": "start_deal"}))
    elif step == 5 and kind == "review":
        seen["approval"] = {r["label"]: r["value"] for r in payload["summary_rows"]}
        seen["approval_id"] = payload["approve_cta"]["selection"]["id"]
        seen["step"] = 6
        await send(ctx, json.dumps(payload["approve_cta"]["selection"]))
    elif step == 6 and "Order confirmed" in text:
        seen["confirmed"] = text
        seen["step"] = 7
        await send(ctx, "what have you done so far?")
    elif step == 7 and text.startswith("Here's everything"):
        seen["log"] = text
        seen["step"] = 8
        await send(ctx, json.dumps({"action": "approve", "id": seen["approval_id"]}))  # replay the approval
    elif step == 8 and "nothing waiting" in text:
        if SCENARIO != "paid":
            finish()
        seen["step"] = 9
        await send(ctx, json.dumps({"action": "buy_link"}))
    elif step == 9 and kind == "review":
        seen["buy_card"] = {r["label"]: r["value"] for r in payload["summary_rows"]}
        seen["step"] = 10
        await send(ctx, "yes, approve it")  # prose, the way ASI:One's planner relays a button press
    elif step == 10 and "Your Buy link is live" in text:
        seen["buy_live"] = text
    elif step == 10 and "now has a Shop button" in text:
        seen["shop"] = text
        seen["step"] = 11
        await send(ctx, "please turn off my buy link")
    elif step == 11 and "switched off" in text:
        seen["step"] = 12
        await send(ctx, "what have you done so far?")
    elif step == 12 and text.startswith("Here's everything"):
        seen["log2"] = text
        finish()


@pay.on_message(RequestPayment)
async def on_request(ctx: Context, sender: str, msg: RequestPayment):
    if seen["step"] != 3.05 or SCENARIO == "free":
        fail("unexpected payment request")
    if SCENARIO == "page":  # the chat client never shows the checkout, so the founder asks for a link
        await send(ctx, "the checkout isn't showing up")
        return
    seen["request"] = {"amount": msg.accepted_funds[0].amount, "method": msg.accepted_funds[0].payment_method,
                       "stripe_id": msg.metadata["stripe"]["id"]}
    # First try to pay with a checkout that isn't ours; the orchestrator must refuse it.
    await ctx.send(sender, CommitPayment(funds=msg.accepted_funds[0], recipient=msg.recipient,
                                         transaction_id="cs_test_someone_elses", reference=msg.reference))


@pay.on_message(CancelPayment)
async def on_cancel(ctx: Context, sender: str, msg: CancelPayment):
    seen["cancelled"].append(msg.transaction_id)
    if msg.transaction_id != "cs_test_someone_elses":
        fail("the genuine payment was cancelled")
    await ctx.send(sender, CommitPayment(funds={"amount": "49.00", "currency": "USD", "payment_method": "stripe"},
                                         recipient=TARGET, transaction_id="cs_test_good"))


@pay.on_message(CompletePayment)
async def on_complete(ctx: Context, sender: str, msg: CompletePayment):
    if msg.transaction_id != "cs_test_good":
        fail("completed the wrong payment")
    seen["step"] = 4


def finish():
    kit, log, approval = seen["kit"], seen["log"], seen["approval"]
    checks = {
        "kit has finance numbers": "keep $16.80 per sale" in kit and "break even after selling 27 units" in kit,
        "kit has brand": "Willow Tote" in kit,
        "kit reports the site": ("Your site is live: https://willow-tote.vercel.app" if SCENARIO == "paid"
                                 else "not online yet") in kit,
        "kit reports the silent agent": "Not available (timed out)" in kit,
        "kit text is short": len(seen["kit"].split("\n")[0]) < 120 and "**" not in kit.split("action log.")[-1],
        "kit counts finished parts": "5 of 6 parts finished" in kit,
        "approval shows negotiated price": approval["Unit price"].startswith("$6.48 (first quote $6.82, saves $34.00)"),
        "approval shows deposit": approval["Deposit due now"] == "$194.40 (30%)" and approval["Order total"] == "$648.00",
        "approval says test funds": "No real money" in approval["Money"],
        "approval says whether it can be undone": "can't be recalled" in approval.get("Can it be undone", ""),
        "supplier is called simulated when asked": any("Demo Supplier's agent (simulated)" in t for t in seen["texts"]),
        "order confirmed with numbers": "100 units at $6.48, deposit $194.40" in seen["confirmed"],
        "log has purchase order": "Sent a purchase order" in log and "(you approved)" in log,
        "log has deposit": "Paid the $194.40 deposit" in log,
        "log has verification": "Verified the order" in log,
    }
    if SCENARIO != "free":
        checks["preview and price shown before any checkout"] = "Free preview of your market" in seen.get("offer", "")
    if SCENARIO == "paid":
        checks["kit payment requested"] = seen["request"] == {"amount": "49.00", "method": "stripe", "stripe_id": "cs_test_good"}
        checks["foreign checkout refused"] = seen["cancelled"] == ["cs_test_someone_elses"]
        checks["log has kit payment"] = "Took payment for the Launch Kit ($49)" in log
        card, log2 = seen["buy_card"], seen["log2"]
        checks["kit offers a Buy link"] = "Create a Buy link" in seen["kit_buttons"]
        checks["buy card shows product and price"] = (card["Product"] == "Willow Tote: custom printed tote bags"
                                                      and card["Price"].startswith("$24.00 each"))
        checks["buy card says test mode and undoable"] = "Test mode" in card["Mode"] and card["Can it be undone"].startswith("Yes")
        checks["buy link made once at the approved price"] = links["made"] == [("Willow Tote: custom printed tote bags", 24.0)]
        checks["buy link reported"] = "https://buy.stripe.com/test_sim" in seen["buy_live"]
        checks["site rebuilt with the Shop button"] = (len(deployed) == 2 and "buy.stripe.com/test_sim" not in deployed[0]
                                                       and 'href="https://buy.stripe.com/test_sim"' in deployed[1])
        checks["shop card shows the approved price"] = "$24" in deployed[1] and "$24" not in deployed[0]
        checks["buy link switched off"] = links["off"] == ["plink_sim"]
        checks["log has the buy link steps"] = all(part in log2 for part in (
            "Created a Buy link", "Added a Shop button to your website", "Switched off the Buy link"))
    elif SCENARIO == "page":
        checks["payment page offered in test mode"] = "no real money moves" in seen.get("page_offer", "")
        checks["claim of payment checked with Stripe first"] = seen.get("early_claim_refused") is True
        checks["log has kit payment by page"] = "Stripe confirmed it, reference cs_test_page" in log
    else:
        checks["log says no payment taken"] = "No payment taken" in log
        checks["no Buy link offered without Stripe"] = "Create a Buy link" not in seen["kit_buttons"]
    failed = [name for name, ok in checks.items() if not ok]
    if failed:
        fail("checks failed: " + ", ".join(failed))
    print(f"SIM OK ({SCENARIO}): {len(checks)} checks passed", flush=True)
    os._exit(0)


user.include(chat)
user.include(pay)

if __name__ == "__main__":
    bureau = Bureau(port=8799, agentverse="http://127.0.0.1:9")
    for a in (orchestrator.agent, market_agent, supplier_agent, finance.agent, brand.agent, website.agent,
              silent_social, demo_supplier.agent, user):
        bureau.add(a)
    bureau.run()
