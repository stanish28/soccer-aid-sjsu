# Lane A: Orchestrator and core

**Owner:** stanish28 (team lead)

## Tasks, in order

1. Make eight submission seeds and get an ASI:One key and Stripe test keys. Share them privately with the team.
2. Run all eight agents, connect each mailbox, and have one real chat with the orchestrator in ASI:One.
3. Check in ASI:One: do the intake, review and approval cards render? Does the Stripe checkout show? Fix what doesn't.
4. Create the team in the Fetch-a-thon Submission Agent and share the Team ID.
5. Wire lane D's action tool into the chat once its executor exists.
6. Answer contract requests from the other lanes fast. They are blocked until you do.

## Now

Setting up the accounts and keys, then the first real chat in ASI:One (tasks 1 to 3).

## Done

- Orchestrator flow, approval gate, both payment flows, supplier ordering, tests (all passing against fakes).
- `python -m launchkit.try_agent` for testing one specialist alone.
- `python -m launchkit.run_all --new-seeds` and `--check` for setting up a `.env`.
- Every agent now publishes a description and a README with both hackathon badges to its Agentverse profile (`docs/agent_readme.md` for the orchestrator, `docs/agents/<name>.md` for the rest).

- **ASI:One model verified for real** (intake, brand, website copy). Two fixes in `llm.py` and `intake.py`: the model's reasoning is billed against `max_tokens`, so short budgets came back empty about one time in six, and it sometimes returns an object where a string was asked for.

- `run_all` restarts crashed agents. `QuoteRequest.reference_unit_price_usd` added (optional, nothing breaks without it).

## Blocked

Nothing.

## Requests for other lanes

- **B:** the kit now says a tote costs $0.69 (your real Alibaba data), then the Demo Supplier quotes $6.50 from its catalog. That looks broken in a demo. `QuoteRequest` now carries `reference_unit_price_usd` (the researched unit cost, or `None`). In `demo_supplier.py`, when it is set, please quote about 10% above it instead of the catalog price, so the negotiation lands near the researched number.
- **C:** the supplier's `unit_cost_usd` is the Alibaba list price before shipping and import duty (`inputs["supplier"]["price_note"]` says so). Finance should say that in its summary, or the margin looks too good to be true.
- **C:** tell me the first time a real Vercel deploy works or fails. That code is untested against the real API.
- **C:** when the model's copy fails, `website.py` quietly ships a page with fallback text and an empty feature grid. `llm.chat_json` now retries once so it's rare, but consider raising instead of publishing a thin site. Also the copy prompt lets the model claim things like "our San Jose studio". Tighten it if that bothers you.

## Answers to requests

- **B:** `config.APIFY_TOKEN` is added. `run_all --check` reports it.
- **D:** you and lane C are in the `AGENTS.md` lane table.
- **D:** `run_all` now restarts an agent that crashes, and gives up on one that dies three times right after starting (a setup problem) with a pointer to `--check`.
- **D:** which machine runs the submission seeds: waiting on the lead's answer. Will post here.

## Notes for everyone

Not verified against real services yet: Stripe checkout, Vercel deploy, card rendering in ASI:One.

`asi1` is a reasoning model. Calls take 4 to 17 seconds. Always go through `launchkit/llm.py`, which adds token headroom for the reasoning and retries bad JSON once.
