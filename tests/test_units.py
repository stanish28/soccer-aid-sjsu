"""Fast checks for the pure logic. Run: python -m pytest tests/test_units.py"""

import asyncio
import json

import pytest

from launchkit import cards, intake
from launchkit.agents import finance
from launchkit.agents.demo_supplier import answer_counter, list_price
from launchkit.agents.website import render
from launchkit.models import Brief

BRIEF = Brief(idea="x", product="tote bags", location="San Jose, CA", budget_usd=2000)


def test_budget_parsing():
    assert intake.parse_budget("$2,000") == 2000
    assert intake.parse_budget("50k") == 50000
    assert intake.parse_budget(1500) == 1500
    assert intake.parse_budget("none") is None
    assert intake.parse_budget(0) is None


def test_guess_without_llm_reads_budget_and_city():
    draft = asyncio.run(intake.guess("I want to sell tote bags in San Jose with $2,000"))
    assert draft["budget_usd"] == 2000
    assert draft["location"] == "San Jose"


def test_guess_keeps_existing_fields():
    draft = asyncio.run(intake.guess("make it $3k", {"product": "tote bags", "location": "San Jose"}))
    assert draft == {"product": "tote bags", "location": "San Jose", "budget_usd": 3000}


def test_to_brief_reports_missing_fields():
    brief, missing = intake.to_brief("idea", {"product": "bags"})
    assert brief is None and missing == ["location", "budget"]
    brief, missing = intake.to_brief("idea", {"product": "bags", "location": "SJ", "budget_usd": "1,500",
                                              "sales_channel": "In Person"})
    assert missing == [] and brief.budget_usd == 1500 and brief.sales_channel == "in_person"


def test_finance_within_budget():
    m = finance.compute(budget=2000, unit_cost=6.0, moq=100, price=20.0)
    assert m["payment_fee_usd"] == 0.88
    assert m["margin_per_unit_usd"] == 13.12
    assert m["first_order_cost_usd"] == 600 and m["fits_budget"] and m["left_after_first_order_usd"] == 1400
    assert m["break_even_units"] == 32  # 600 / (20 - 0.88) = 31.4
    assert m["profit_if_first_order_sells_usd"] == 1312


def test_finance_over_budget_and_assumed_price():
    m = finance.compute(budget=500, unit_cost=6.0, moq=100)
    assert m["price_is_assumed"] and m["price_usd"] == 15.0
    assert not m["fits_budget"] and m["affordable_units"] == 83
    assert "over your $500 budget" in finance.summarize(m, 500)


def test_finance_rejects_losing_price():
    with pytest.raises(ValueError):
        finance.compute(budget=1000, unit_cost=10, moq=50, price=10)
    with pytest.raises(ValueError):
        finance.compute(budget=1000, unit_cost=0, moq=50)


def test_supplier_pricing_and_floor():
    assert list_price("custom printed tote bags", 100) == 6.50
    assert list_price("custom printed tote bags", 500) == 5.98
    assert list_price("widgets", 100) == 8.00
    assert answer_counter(6.50, 6.18)[0] == 6.18   # 5% under list is above the 93% floor
    assert answer_counter(6.50, 5.00)[0] == 6.05   # held at the floor
    assert answer_counter(6.50, 7.00)[0] == 6.50   # never charges more than list


def test_selection_parsing():
    assert cards.parse_selection('{"action": "approve", "id": "ab"}') == {"action": "approve", "id": "ab"}
    assert cards.parse_selection("The user confirmed the brief.") == {}
    assert cards.parse_selection("[1, 2]") == {}


def test_card_metadata_is_all_strings_and_small():
    msg = cards.card_message("hi", "custom", cards.intake_form({"product": "tote bags", "budget_usd": 2000.0}))
    meta = msg.content[1].metadata
    assert all(isinstance(v, str) for v in meta.values())
    assert meta["card_protocol_version"] == "1" and meta["card_kind"] == "custom"
    payload = json.loads(meta["card_payload"])
    assert "root" in payload and len(meta["card_payload"]) < 64_000
    inputs = [c for c in payload["root"]["children"] if c["type"] == "input"]
    assert inputs[0]["default"] == "tote bags" and inputs[2]["default"] == "2000"
    assert "default" not in inputs[1]


def test_website_escapes_untrusted_text():
    page = render(BRIEF, {"name": "<script>x</script>", "colors": ["#fff", "#000", "#f00"]}, {})
    assert "<script>x" not in page and "&lt;script&gt;" in page


def test_contract_check():
    from launchkit.models import contract_problems

    good = finance.compute(budget=2000, unit_cost=6.2, moq=100, price=24)
    assert contract_problems("finance", good) == []
    assert contract_problems("supplier", {"unit_cost_usd": 6.2, "moq": 100, "suppliers": []}) == []
    assert contract_problems("supplier", {"unit_cost_usd": "6.20", "suppliers": []}) == [
        "'unit_cost_usd' has the wrong type (str)", "missing 'moq'"]


def test_intake_flattens_structured_answers(monkeypatch):
    async def fake(system, user, max_tokens=0):
        return {"product": "candles", "location": {"city": "Austin", "state": None}, "budget_usd": "800 bucks",
                "sales_channel": None}

    monkeypatch.setattr(intake.llm, "chat_json", fake)
    assert asyncio.run(intake.guess("candles in austin, 800 bucks")) == {
        "product": "candles", "location": "Austin", "budget_usd": 800.0}


def test_kit_payment_verification_reads_real_stripe_objects(monkeypatch):
    """Stripe's own object type has no .get(); verifying a paid session must not depend on it."""
    import stripe

    from launchkit import config
    from launchkit.tools import stripe_kit

    monkeypatch.setattr(config, "STRIPE_SECRET_KEY", "sk_test_unit")
    session = {"id": "cs_test_1", "payment_status": "paid", "amount_total": 4900, "livemode": False,
               "metadata": {"job_id": "job1", "user_address": "agent1q"}}

    def fake_retrieve(values):
        return lambda session_id: stripe.checkout.Session.construct_from(values, "sk_test_unit")

    monkeypatch.setattr(stripe.checkout.Session, "retrieve", fake_retrieve(session))
    assert stripe_kit.verify_paid("cs_test_1", "job1") is True
    assert stripe_kit.verify_paid("cs_test_1", "someone_elses_job") is False
    for change in ({"payment_status": "unpaid"}, {"amount_total": 100}, {"livemode": True}, {"metadata": {}}):
        monkeypatch.setattr(stripe.checkout.Session, "retrieve", fake_retrieve({**session, **change}))
        assert stripe_kit.verify_paid("cs_test_1", "job1") is False, change


def test_env_setup_keeps_existing_values_and_refuses_live_keys(tmp_path, capsys):
    import shutil
    from pathlib import Path

    from launchkit import run_all

    shutil.copy(Path(run_all.__file__).resolve().parent.parent / ".env.example", tmp_path / ".env.example")
    (tmp_path / ".env").write_text("ORCHESTRATOR_SEED=keep-me\nMY_OWN_SETTING=1\nAPIFY_TOKEN=apify_kept\n")
    answers = iter(["sk_abc…masked…xyz", "asi-key-0123456789abcdef", "sk_live_nope", "sk_test_good_0123456789",
                    "pk_test_good_0123456789", "vercel-token-0123456789", ""])
    asked = []

    def ask(prompt):
        asked.append(prompt)
        return next(answers)

    env = run_all._read_env(run_all.setup(tmp_path, ask=ask))
    assert env["ORCHESTRATOR_SEED"] == "keep-me" and env["MY_OWN_SETTING"] == "1" and env["APIFY_TOKEN"] == "apify_kept"
    assert len(env["MARKET_SEED"]) > 30 and len({env[f"{n.upper()}_SEED"] for n in run_all.config.PORTS}) == 8
    assert env["STRIPE_SECRET_KEY"] == "sk_test_good_0123456789" and env["STRIPE_PUBLISHABLE_KEY"] == "pk_test_good_0123456789"
    assert env["ASI1_API_KEY"] == "asi-key-0123456789abcdef"                 # the masked paste was refused
    assert env["VERCEL_TOKEN"] == "vercel-token-0123456789" and env["VERCEL_TEAM_ID"] == ""
    assert env["LIVE_MODE"] == "false"
    assert not any("Apify" in prompt for prompt in asked)                      # already set, so never asked
    out = capsys.readouterr().out
    assert "sk_live" not in out and "sk_test_good" not in out and "asi-key" not in out   # nothing typed is echoed
    # asking again for one key keeps everything else
    again = run_all._read_env(run_all.setup(tmp_path, ask=lambda prompt: "asi-key-replacement-0123456789", redo=("ASI1_API_KEY",)))
    assert again["ASI1_API_KEY"] == "asi-key-replacement-0123456789"
    assert again["ORCHESTRATOR_SEED"] == "keep-me" and again["STRIPE_SECRET_KEY"] == "sk_test_good_0123456789"
    assert (tmp_path / ".env").stat().st_mode & 0o077 == 0
